"""Collect candidate DEX calls, field reads and string literals from Apktool output. See docs/methods.md."""

from pathlib import Path
import csv, re, collections as co, json
p = Path('evidence')
ks = '8367 10841 11718 2408 2372'.split()

def classify(c, m):
    cls = c.rsplit('/', 1)[-1]
    if 'DeviceLevel' in cls or 'Computility' in cls or c == 'miuix/device/DeviceUtils' or (m in ('getDeviceLevel', 'getDeviceLevelForAnimation', 'isAdvanceDevice', 'isHighLevelDevice', 'isSupportCompleteAnimation')):
        return 'TIER'
    if re.search('isMiuiLite|isMiuiMiddle|isLiteV1StockPlus|isSpecialDeviceUsingLowLevelAnim|isLowMemory|isBigScreenLowMemory|isLowRam|isLowEnd|isLowDevice|isLiteDevice|isLowVersion|getTotalRam|is(High|Low|Middle)Performance|isHighEnd|[Ll]owLevelDevice|[Ll]owEndDevice', m):
        return 'RAM_LITE'
    if re.search('isSupportStackLayout|isSupportAnimInAT|isSupportTaskStack|isStackLayout|isStackStyle|isUseStack|isSupportNewRecents|isSupportBlurV2|isRecentsTaskSupportBlur|isSupportLandscapeBreakable|isSupportHorizontalInterrupt|canShowTaskMenu|canShowTaskViewMenu|canLockTask|isSupportSplitWindow|checkIsSupportSplitWindow|checkAllowSendSerialEvent', m):
        return 'RECENTS'
    if re.search('is(Support|System|Using|Use|Middle|Need|Allow).*SfAnim|getShouldUseSf|getUseMultiLayersForSfAnim|isSupportFastLaunch|isFrameworkSupportQuickStart|is(Support|Allow).*FastLaunch|isSupportQuickStart|is(Support|Need|Use|Allow).*PreStart', m) or (cls.startswith('SfAnimApiProxy') and m.startswith('is')):
        return 'SF_FAST'
    if re.search('is.*(Blur|Material).*Support|is.*Support.*(Blur|Material)|isUse.*Blur|isShouldWindowBlur|isAllowUseBlur|getBlurType|isUserBlur', m):
        return 'BLUR'
    if re.search('isPowerSaverPreventingAnimation|isPowerSaveMode|isSuperPowerSave|isCloseAnimator|areAnimatorsEnabled|isAnimationDisabled|isAnimationEnabled|is(High|Low|Middle)AnimationRate|isUseSimple|isSupport.*Anim|isDisable.*Anim|is.*Anim.*Disable|isDeviceSupport.*(Icon|Widget)|isSupportBigIcon|isMiuiWidgetSupport|isSupportWidget|isSupport.*(Wallpaper|Gesture)|isSupport.*Island|getAnimDurationRatio|isUseAdaptiveIcon|isUse.*Wallpaper|isUse.*Anim|isSupport.*Rotation', m):
        return 'ANIM_UI'

def main():
    names = co.Counter()
    with (p / 'DEX-calls.tsv').open('w') as a, (p / 'DEX-fields.tsv').open('w') as b, (p / 'DEX-keys.tsv').open('w') as d:
        wa, wb, wd = [csv.writer(x, delimiter='\t', lineterminator='\n') for x in (a, b, d)]
        wa.writerow('build group dex caller method line owner target descriptor internal'.split())
        wb.writerow('build dex caller method line owner field'.split())
        wd.writerow('build dex caller method line literal'.split())
        ta = re.compile(b'^\\s+invoke-\\S+ \\{.*?\\}, L([^;]+);->([^(]+)(\\(.*)')
        tb = re.compile(b'^\\s+(?:sget|iget)[^ ]* .*?, L([^;]+);->([^:]+):')
        td = re.compile(b'^\\s+const-string[^ ]* \\w+, "([^"]+)"')
        pred = re.compile(b'(?i)level|computility|support|device|power|blur|material|tier|animation|launcher|isMiui|animator|lite|canShow|isUse|Wallpaper|SfAnim|isLow|isHigh|memory|QuickStart|AllowSendSer|fold|fastlaunch|prestart')
        field = re.compile('(?i)LOW_END|ANIM_RATE|LOW_LEVEL|LOW_MEMORY|IS_MIUI_LITE|IS_MIUI_MIDDLE|ANIM_DEVICES|USE_SF|SIMPLE_ANIM|DANDELION|USE.*BLUR.*DEVICE|_RAM_|USE_SIMPLE|highlevel|lowlevel|DEV_STANDARD|COMPUTILITY|DeviceLevel|GpuLevel|CpuLevel|IsMiuiLite|IsMiuiMiddle|isSupportHorizontalInterrupt|FRAMEWORK_SUPPORT_QUICK|SUPPORT.*(?:ANIM|BLUR)|IS_FOLD_DEVICE[23]|IS_MTK|IS_QCOM|SupportSf|serialEventTime|isBeteOs|IS_INTERNATIONAL_BUILD')
        key = re.compile('(?i)^(?:ro\\.|persist\\.|sys\\.(?:miui|mi\\.|perf|device)|debug\\.(?:miui|launcher|home)|feature_)|^(?:\\w*[Bb]lur\\w*|\\w*animation_\\w+|\\w*material_\\w+|\\w*device_level\\w*|deviceLevelList|task_stack_view_layout_style|support_\\w+|.*[Cc]omputility.*|[a-f0-9]{32})$')
        for k in ks:
            counts = co.Counter()
            for f in Path('raw/' + k).glob('smali*/**/*.smali'):
                data = f.read_bytes()
                counts['classes'] += 1
                parts = str(f).split('/', 3)
                c = parts[-1][:-6]
                dex = parts[2]
                counts['methods'] += data.count(b'\n.method ')
                counts['invoke'] += data.count(b'    invoke-')
                mt = ''
                for i, l in enumerate(data.splitlines(), 1):
                    if l.startswith(b'.method '):
                        mt = l.split()[-1].decode(errors='replace')
                        continue
                    if not l.startswith(b'    '):
                        continue
                    g = l[4:8]
                    if g == b'invo':
                        t = ta.match(l)
                        if not t:
                            continue
                        cl, m, desc = [z.decode(errors='replace') for z in t.groups()]
                        cat = classify(cl, m)
                        if not cat:
                            continue
                        if cl.startswith(('androidx/', 'android/', 'java/', 'kotlin/', 'miuix/', 'com/')) and (not cl.startswith(('com/miui/', 'com/xiaomi/', 'com/android/', 'miuix/', 'android/', 'com/mi/'))):
                            continue
                        counts['sites'] += 1
                        wa.writerow([k, cat, dex, c, mt, i, cl, m, desc, int(c == cl)])
                        names[cl + '.' + m] += 1
                    if g in (b'sget', b'iget'):
                        t = tb.match(l)
                        if t:
                            cl, m = [z.decode(errors='replace') for z in t.groups()]
                            if field.search(m) and cl.startswith(('com/miui/', 'com/xiaomi/', 'com/android/', 'miuix/', 'android/')):
                                wb.writerow([k, dex, c, mt, i, cl, m])
                    if g == b'cons':
                        t = td.match(l)
                        if t:
                            s = t[1].decode(errors='replace')
                            if len(s) < 108 and key.search(s):
                                wd.writerow([k, dex, c, mt, i, s])
            print(k, dict(counts), flush=True)
    (p / 'DEX-targets.tsv').write_text('class.method\tcount\n' + ''.join((f'{i}\t{v}\n' for i, v in sorted(names.items()))))
if __name__ == '__main__':
    main()
