# Xiaomi 14T · HyperOS 4 evidence

[English](../../../docs/software-tier-gates/degas.md) · [Tiếng Việt](../../../docs/software-tier-gates/degas.vi.md) · [Launcher samples](../../launcher/builds.tsv) · [Stock values](../properties.tsv)

## What can be checked

- [sources.tsv](sources.tsv) records the 2 January 2027 review. T identifies the public TikTok edit by canonical URL. Its playback was observed in a browser. No original file hash is available. S and L are private recordings and R is the JPEG supplied for review. The R digest applies to those JPEG bytes only. C identifies the archived 14T/17T report, not a phone dump. A and P identify the two standalone APKs. Raw captures and proprietary software stay outside this repository.
- [arm64-1383.tsv](arm64-1383.tsv) lists 64 selected instructions from A. D means `libapp.so` and R means `libapp_launcher.so` in this table. Addresses are hexadecimal ELF virtual addresses before relocation. `start` is the function entry, `site` the instruction address and `bytes_le` the four bytes in file order. A dash in `target` indicates no named direct call target. Rows follow the analysis, not execution order.
- The [direct call index](../../launcher/ARM64-calls.tsv) filters by target. This supplement includes calls outside that filter and the comparisons, stores and zeroing instructions that give the calls context. It leaves the original catalog and totals intact.

## Offline verification

From the repository root, with Python 3.11 or newer and the exact local sample A, run the following command.

```sh
python3 tools/check_degas_1383.py /path/to/MiuiHome-1383.apk
```

A matching sample produces this output.

```text
Launcher 1383: SHA-256 OK, V2 key, 64 instructions, 25 BL targets
```

The [checker](../../../tools/check_degas_1383.py) verifies the APK digest before opening the ZIP, maps virtual addresses through file-backed ELF segments, checks the V2 key bytes and compares every listed word. The existing [APK verifier](../../../tools/check_apks.py) decodes the direct BL destinations independently. No APK is installed or executed. A different build, including the [bundled 348](../../roms/bundled-launchers.tsv), requires a new analysis.

The review used Python 3.12, GNU nm 2.44 on the decompressed `.gnu_debugdata` and LLVM 19 for AArch64 disassembly. For surrounding code, follow the [index reconstruction procedure](../../../docs/methods.md) with function entries from the table. In sample P, the relevant DEX `code_item` offsets are `classes.dex` at `0x486c70` (landscape interruption) and `0x404244` (horizontal interruption), and `classes2.dex` at `0x22ea30` (Stack chooser).

Hashes identify inputs. They cannot recreate private recordings or prove a live setting. The checker validates bytes and branch destinations. The interpretation of the instructions, the owner's account and the recorded UI remain separate evidence.
