"""Index candidate methods and symbols from local, previously decoded inputs. See docs/methods.md."""

from pathlib import Path
import csv, re, collections, shutil, subprocess, os
p = Path('evidence')
events = collections.Counter()
x = re.compile('(?i)(?:^|[.$_])_?(?:can|has|is|check|should|support|allow|enable|disable|use|need|require|show|skip|block|want|must|prefer|reduce|avoid|force|doNot|onLow|atLeast|in[A-Z])')
topic = re.compile('(?i)level|computility|performance|highend|lowend|miuilite|miuimiddle|lowram|lowmemory|anim|rotate|rotation|blur|material|smoothcorner|highperformance|island|prestart|fastlaunch|recents|stacklayout|dock|frame.?rate|refreshrate|wallpaper|quickstart|icon|widget|folder|gesture|lowdevice|devicetype|devicemodel|power.?sav|stackstyle|superellipse|prelaunch|support.*(?:stack|task|dock|split|multiwindow)|screenmode|liteversion|q18|q17|bigscreen|ramdevice|litestock|backdrop|extremepower|stackview|launchapp|shortcut|quick.?switch|motion|transition|texture|usertouch')
sel = set()
for r in csv.DictReader(open('evidence/DEX-calls.tsv'), delimiter='\t'):
    for t, m in [('caller', 'method'), ('owner', 'target')]:
        if r[t].startswith(('com/miui/', 'miuix/', 'com/android/systemui/', 'com/xiaomi/', 'com/mi/')):
            sel.add((r['build'], r[t], r[m].split('(')[0]))
for r in csv.DictReader(open('evidence/DEX-keys.tsv'), delimiter='\t'):
    if re.match('^(?:ro[.]|persist[.]|background_|feature_|support_|.*(anim_rate|stack_view|blur_enable))', r['literal']):
        sel.add((r['build'], r['caller'], r['method'].split('(')[0]))
method = re.compile(b'(?m)^\\.method [^\\n]*? ([^ \\n(]+)(\\([^\\n]+)')
with open(p / 'DEX-bool-index.tsv', 'w') as fp:
    w = csv.writer(fp, delimiter='\t', lineterminator='\n')
    w.writerow('build dex class line method descriptor focus'.split())
    for k in '8367 10841 11718 2408 2372'.split():
        with open(p / ('smali-' + k + '.txt'), 'w') as dst:
            for f in sorted(Path('raw/' + k).glob('smali*/**/*.smali')):
                c = str(f).split('/', 3)[-1][:-6]
                dex = str(f).split('/')[2]
                s = f.read_bytes()
                if not c.startswith(('com/miui/', 'miuix/', 'com/android/systemui/', 'com/xiaomi/', 'com/mi/')):
                    continue
                li = 1
                start = 0
                for g in method.finditer(s):
                    li += s.count(b'\n', start, g.start())
                    start = g.start()
                    m = g[1].decode()
                    desc = g[2].decode()
                    if desc.endswith(')Z'):
                        w.writerow([k, dex, c, li, m, desc, int(bool(x.match(m) and topic.search(c.split('/')[-1] + '.' + m)))])
                        events[k] += 1
                    if (k, c, m) in sel or re.search('^(DeviceLevelUtils|DeviceConfigs|RecentMenuView|SpecificDeviceConfig|ComputilityConfig.*|SfAnimCapability.*|MiuiFeatureUtils|PhoneDeviceUtils|MiuixMaterialBlurUtilities|HyperMaterialUtils|CommonRecentAndGestUtils|FastLaunchUtils.*|NoWordSettingHelperKt|PreLaunchAppUtil|WindowTransitionCallbackHelper|RemoteAnimationFinishCallbackManager|WallpaperStrategy|BlurUtils|RecentsLayoutUtil|SimpleOpenCloseStrategy|MiShadowUtils|DeviceUtils)$', c.rsplit('/', 1)[1]) or m in ('shouldShareTransactionQueue', 'isPowerSaverPreventingAnimation', 'checkIsSupportSplitWindow', 'isSupportCompleteAnimation', 'isSupportHorizontalInterrupt', 'isSupportLandscapeBreakable', 'isUseGesturePriorityThread', 'isNoWordAvailable', 'isShowOrHideTitleWithAnim', 'isUserBlurWhenOpenFolder', 'isUseAndroidTShowTaskMenu', 'getGestureAnimMagicSpeed', 'isSupportFastLaunch', 'canLockTaskView', 'isHyperTransitionSupport', 'isJapanOperators', 'isSupportHyperMaterialBlur', 'isSupportHorizontalInterrupt', 'isSupportPreStartup', 'getBlurType', 'checkAllowSendSerialEvent'):
                        print('\n###', dex + '/' + c + '.smali', li, file=dst)
                        for j, v in enumerate(s[g.start():s.find(b'\n.end method', g.end())].decode().splitlines(), li):
                            if v.strip():
                                print(j, v.strip(), file=dst)
print(events)
with open(p / 'ARM64-broad-index.tsv', 'w') as fp:
    w = csv.writer(fp, delimiter='\t', lineterminator='\n')
    w.writerow('library symbol name'.split())
    for k in ('libapp', 'libapp_launcher', 'libnative_widget_sdk', 'libresources_frb'):
        for ln in open(k + '.nm'):
            z = ln.rstrip().split(' ', 3)
            if len(z) != 4 or z[2] not in 'twTW':
                continue
            n = z[3]
            if len(n) < 350 and topic.search(n.replace('_', '')) and (x.search(n.split('::')[-1]) or re.search('computility|device_?level|low_?ram|[lL]ow_?[mM]emory|HighEndDevice|MiddleVersion|[Hh]ierarchicPolicy', n, re.I)):
                w.writerow([k, '0x' + z[0].lstrip('0'), n])
