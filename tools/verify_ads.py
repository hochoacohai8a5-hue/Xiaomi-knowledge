"""Check the published RSA feature study offline. Optionally verify matching APKs or JARs."""

import csv
import hashlib
import json
import lzma
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/software-tier-gates/ads"
FEATURE = "ro.com.miui.rsa.feature"
TRIPLE = {FEATURE, "tier3", "highEndPhone"}
VAULT = "com.mi.globalminusscreen"
FINDER = "com.mi.appfinder"
JAR = "miui-services.jar"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def rows(name):
    path = DATA / name
    with (lzma.open if path.suffix == ".xz" else open)(path, "rt", encoding="utf-8", newline="") as f:
        records = list(csv.DictReader(f, delimiter="\t"))
    check(records and all(None not in r and None not in r.values() for r in records), name)
    return records


def key(row):
    return row["rom"], row["partition"], row["path"]


def match(sample, ref):
    """Classify only against the appropriate reference. Empty digests never match."""
    if sample is None:
        return "unmatched"
    if sample["status"] == "read":
        check(FEATURE in sample["literal_candidates"].split("|"), key(sample))
        if sample["file_sha256"] == ref["file_sha256"]:
            return "file"
        field = "dex_set_sha256"
        return "dex" if sample[field] and sample[field] == ref[field] else "key"
    if sample["status"] == "directory":
        if sample["central_sha256"] == ref["central_sha256"]:
            return "directory"
        field = "dex_crc_list_sha256"
        return "crc" if sample[field] and sample[field] == ref[field] else "metadata"
    return "unread"


def check_builds():
    builds = {r["rom"]: r for r in rows("builds.tsv")}
    check(len(builds) == 7 and len({r["build"] for r in builds.values()}) == 7, "builds")
    init = rows("init.tsv")
    for rom, r in builds.items():
        lines = {(x["path"], x["line"]): x["active_line"] for x in init if x["rom"] == rom}
        rc = "/mi_ext/etc/init/" + r["rc"]
        check(any(k[0] == "/mi_ext/etc/build.prop" and v == "ro.miui.customized_clientid=2"
                  for k, v in lines.items()) and r["customized_clientid"] == "2", rom)
        check(lines[rc, "2"] == "on property:ro.miui.customized_clientid=2", rom)
        for line, suffix in [("3", "search"), ("4", "feature")]:
            tier = "tier3" if rom in {"degas", "pudding"} else "tier2"
            check(lines[rc, line] == f"setprop ro.com.miui.rsa.{suffix} {tier}" and
                  r[suffix] == tier, (rom, suffix))
    regions = rows("getapps-regions.tsv")
    check(len(regions) == 7 and {r["rom"] for r in regions} == set(builds), "GetApps coverage")
    check(len({r["enable_list_sha256"] for r in regions}) == 1, "enable_list digest")
    for r in regions:
        check("VN" in r["rsa_tier2"].split(",") and "VN" in r["rsa4_tier_all"].split(",")
              and len(set(r["rsa4_tier_all"].split(","))) == 16, r["rom"])
    return builds


def verify_ads():
    builds = check_builds()
    inventory = rows("inventory.tsv.xz")
    files = {key(r): r for r in inventory}
    check(len(files) == len(inventory), "duplicate path in ROM partition")
    tokens = defaultdict(set)
    members = defaultdict(dict)
    dex = defaultdict(list)
    for hit in rows("members.tsv"):
        k = key(hit)
        check(files[k]["status"] == "read", k)
        tokens[k].add(hit["token"])
        members[k][hit["member"]] = hit["member_sha256"]
    for d in rows("dex.tsv.xz"):
        k = key(d)
        check(files[k]["status"] == "read", k)
        dex[k].append((d["member"], int(d["bytes"]), d["sha256"]))
        if d["member"] in members[k]:
            check(members[k][d["member"]] == d["sha256"], k)

    apk_hashes = set()
    names = defaultdict(list)
    readers = defaultdict(set)
    by_hash = defaultdict(list)
    for k, f in files.items():
        rom, partition, path = k
        check(rom in builds, rom)
        names[rom, Path(path).name].append(f)
        digest = f["file_sha256"]
        check(f["status"] == ("read" if digest else "directory" if f["central_sha256"] else "unread"), k)
        check(tokens[k] == set(filter(None, f["literal_candidates"].split("|"))), k)
        if not digest:
            continue
        check(len(bytes.fromhex(digest)) == 32, k)
        check(len(dex[k]) == int(f["dex_count"]), k)
        expected = hashlib.sha256(json.dumps(sorted(dex[k])).encode()).hexdigest() if dex[k] else ""
        check(expected == f["dex_set_sha256"], ("DEX set", k))
        if path.endswith(".apk"):
            apk_hashes.add(digest)
            if FEATURE in tokens[k]:
                readers[rom].add(f["package"])
        if FEATURE in tokens[k]:
            by_hash[digest].append(f)
    check(len(apk_hashes) == 746, "distinct APK digests")

    coverage = rows("coverage.tsv")
    check(len(coverage) == len(builds) and {x["rom"] for x in coverage} == set(builds), "coverage")
    for row in coverage:
        rom = row["rom"]
        all_files = [x for x in inventory if x["rom"] == rom]
        apks = [x for x in all_files if x["path"].endswith(".apk")]
        read = [x for x in apks if x["file_sha256"]]
        counts = dict(apk_seen=len(apks), apk_read=len(read), apk_with_plain_dex=sum(
            bool(dex[key(x)]) for x in read), zip_only=sum(x["status"] == "directory" for x in apks),
            unread=sum(x["status"] == "unread" for x in apks),
            other_archives_read=sum(x["status"] == "read" for x in all_files) - len(read),
            bytes_read=sum(int(x["bytes"]) for x in all_files if x["file_sha256"]),
            feature_packages=len(readers[rom]),
            triple_packages=len({x["package"] for x in read if TRIPLE <= tokens[key(x)]}))
        for field, value in counts.items():
            check(value == int(row[field]), (rom, field))
    totals = [sum(int(c[f]) for c in coverage) for f in ("apk_seen", "apk_read", "zip_only", "unread")]
    check(totals == [2988, 1580, 743, 665], totals)
    check(len(set.intersection(*readers.values())) == 9, "shared packages")
    for scope, pair in [(set(builds), (27, 18)), ({"degas"}, (25, 17))]:
        def packages(required):
            return {r["package"] for k, r in files.items() if k[0] in scope
                    and k[2].endswith(".apk") and required <= tokens[k]}
        check((len(packages({FEATURE})), len(packages({FEATURE, "tier3"}))) == pair, scope)
        check(packages(TRIPLE) == {FINDER, VAULT}, "highEndPhone")

    matrix = rows("matrix.tsv")
    check(len(matrix) == 28 and {x["package"] for x in matrix} ==
          set.union(*readers.values()) | {JAR}, "matrix membership")
    for row in matrix:
        ref, = names[row["reference"], row["filename"]]
        check([ref["version"], ref["versionCode"]] == [row["version"], row["version_code"]], row)
        for rom in builds:
            candidates = names[rom, row["filename"]]
            check(len(candidates) <= 1, ("ambiguous filename", rom, row["filename"]))
            sample = candidates[0] if candidates else None
            if sample and sample["file_sha256"]:
                check((sample["package"] or row["filename"]) == row["package"], key(sample))
            check(match(sample, ref) == row[rom], (rom, row["package"]))
    calls = rows("calls.tsv")
    check({c["file_sha256"] for c in calls} == set(by_hash), "untraced feature reader")
    for c in calls:
        copies = by_hash[c["file_sha256"]]
        check({f["rom"] for f in copies} == set(c["roms_same_sha256"].split(",")), c)
        check(all((f["package"] or Path(f["path"]).name) == c["package"]
                  and f["version"] == c["version"] for f in copies), c)

    with (DATA.parent / "services/firmware.tsv").open(encoding="utf-8") as f:
        for old in csv.DictReader(f, delimiter="\t"):
            r, = (x for x in builds.values() if x["build"] == old["build"])
            check(r["rc_sha256"] == old["init_sha256"] and
                  r["buildprop_sha256"] == old["mi_ext_build_prop_sha256"], r["build"])
            check(any(x["rom"] == r["rom"] and x["package"] == VAULT
                      and x["file_sha256"] == old["vault_sha256"] for x in inventory), r["build"])
    print(f"7 RSA builds, 1,580 APK reads, 27 packages + 1 JAR, {len(calls)} indexed locations")


def verify_file(path):
    """Check the user's file digest, then recheck the property-bearing members."""
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    copies = {key(r) for r in rows("inventory.tsv.xz") if r["file_sha256"] == digest}
    hits = [r for r in rows("members.tsv") if key(r) in copies and r["token"] == FEATURE]
    check(hits, f"{path.name}: no matching reader digest")
    with zipfile.ZipFile(path) as archive:
        for member, expected in {(r["member"], r["member_sha256"]) for r in hits}:
            data = archive.read(member.removeprefix("!"))
            check(hashlib.sha256(data).hexdigest() == expected, member)
            check(any(FEATURE.encode(codec) in data.lower() for codec in ("ascii", "utf-16le")), member)
    print(path.name, "matches", ", ".join(sorted({k[0] for k in copies})))


if __name__ == "__main__":
    verify_ads()
    for arg in sys.argv[1:]:
        verify_file(Path(arg))
