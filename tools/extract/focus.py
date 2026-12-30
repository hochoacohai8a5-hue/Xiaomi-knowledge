"""Filter direct ARM64 targets and record heuristics for nearby Dart field loads. See docs/methods.md."""

import arm as a, re, csv, collections, struct, pathlib, contextlib
p = pathlib.Path('evidence')
d = re.compile('^(?:DeviceLevel(?:Utils?|V[012]|Controller)\\.|DevicePerformanceManager\\.|DeviceSmartHubUtil\\.|DeviceModelChecker\\.|BlurUtilities\\.(?:_?is|_?get.*Mode|_?init.*Mode)|BlurCapabilityCheckerImpl\\.|SearchApplicationInfo\\.(?:isHighLevelDevice|isAdvanceDevice|setCpuLevel|setDeviceLevelFromFolmeVersion5)|UninstallAppHelper.getDeviceLevel|DeviceInfo\\.(?:isLowEndDeviceSync|isMaterialEffectivelyEnabled)|DeviceConfig\\.(?:_?is|_?supports?|_?check|_?get.*(?:Level|Blur|Anim|Material))|RecentsSuperellipseConfig\\.|SearchBarDecorationConfig\\.(?:isHighPerformance|shouldUseAdvancedMaterial)|.*\\.(?:canLockTaskView|canShowTaskMenu|isLowDevice|_isLowDevice|_isLowEndDevice|isSupportBlurWallpaper|supportsTextureBlur|isSfAnimSupported|isLandscapeAppRotationEnabled|isHeroRotationAnimationEnabled|isSecurityCenterSupportSideSlideHold|isSupportStackLayout|_isSupportAnimInAT|_isLiteOrMiddleDevice|isPASupportStackWidget|_checkIsRecentsTaskSupportBlurV2|_?isSupport.*(?:Gesture|Launch|Anim|Material|Blur|Stack|Widget|BigIcon|Dock|Shortcut)|_?is.*(?:LowMemory|LowLevel|HighLevel|PowerSave|LowRam|MiuiLite|MiuiMiddle|SimpleAnim|SimpleOpenClose)|canUseSfMode|isFloatingDockDisabled|_?isPreStartupSupport|shouldSkipPreStartup|isPendingPreStartupEnabled|isAnyMaterialActive|_?isBlurActive|shouldUseAnimBlur|isShowingWithBlur|_shouldUseWallpaperBlur|isDragContainerBlurred|enableEditPageBlur|isWCGEnabled|isScrollBlur|isBlackBlur|isBlurWallpaperEnabled|isSfAnimActive|isInPreStart|getSupportHomeBlur|isRecentsTaskSupportBlurV2|_shouldSkipHomeBlurByRecents|isLandscapeBreakable|canPreStart|isSupportPreStartup|shouldShowUserPresentAnimation|shouldShowAlphaAnimation|_calcIsMiuiWidgetSupport|enableMultiWindowElement|is.*(?:Blur|Material)Supported|is.*MaterialActive)|LiteFancyIconConfig\\.|SfAppOnlyEligibility\\.|deviceLevelV[012]|deviceLevelForAnimation|deviceLevelIsScene|getTotalRam|getDeviceLevel|getCompUtility)', re.I)
r = re.compile('device_level_utils::|computility_level::|is_low_middle_lite_level_device|is_use_simple_open_close_anim|is_miui_lite_or_middle_version|::is_support_fast_launch|HierarchicPolicy>|is_recents_task_support_blur_v2|device_level::v[012]|device_level_api::|is_sf_anim_supported|::(?:is|get|has|support|check)_.*(?:device_level|low_ram|low_memory|lite_version|middle_version|computility|sf_anim|support_blur|blur_support|simple_anim|level_device|high_end_device|low_end_device|fast_launch|use_wallpaper_anim|power_sav)|::device_level::|::(?:is_miui_lite|is_miui_middle|get_total_ram)', re.I)

def match(k, n):
    return d.search(n) if k == 'D' else r.search(n) and len(n) < 430

def output(fn, hd):
    w = csv.writer(open(p / (fn + '.tsv'), 'w'), delimiter='\t', lineterminator='\n')
    w.writerow(hd.split())
    return w.writerow
w = output('ARM64-calls', 'lib start caller site instruction destination target')
g = output('ARM64-symbols', 'lib addr size name direct_sites')
m = output('Dart-check', 'site start caller version field_candidate load offset')
h = output('Dart-slots', 'site start caller opcode offset')
md = a.Cs(a.CS_ARCH_ARM64, a.CS_MODE_ARM)
for k in a.libs:
    a.load(k)
    cnt = collections.Counter()
    tot = 0
    for ln in open(k + '.tsv'):
        tot += 1
        line = ln.rstrip('\n').split('\t')
        _, st, fn, site, op, dst, tg = line
        if match(k, tg):
            w(line)
            cnt[int(dst, 16)] += 1
        if k == 'D' and re.fullmatch('DeviceLevelV[012]\\._check', tg):
            ver = tg[12]
            ad = int(site, 16)
            z = ad - a.base
            x = [v for v in md.disasm(a.dat[z - 44:z], ad - 44) if v.mnemonic == 'ldur' and re.search(', \\[x(?!29,)\\d+, #0x\\w+\\]', v.op_str)]
            off = int(x[-1].op_str.split('#')[1][:-1], 16) if x else 0
            name = ({11: 'overall', 15: 'cpu', 19: 'gpu', 23: 'ram', 31: 'Lite', 35: 'Middle', 39: 'LiteVersion', 47: 'MiddleVersion', 55: 'animProp', 63: 'simpleOpenClose'} if ver == '0' else {19: 'property', 31: 'ABI', 11: 'propVersion', 23: 'apiVersion'}).get(off, '?')
            m([site, st, fn, 'V' + ver, name, hex(x[-1].address) if x else '', hex(off)])
    for ad in a.addr:
        if match(k, a.nm[ad]):
            g([k, hex(ad), a.sz[ad], a.nm[ad], cnt[ad]])
    print(k, len(a.nm), len(a.dat), tot, len(cnt), sum(cnt.values()))
    if k != 'D':
        continue
    for i, (x,) in enumerate(struct.iter_unpack('<I', a.dat)):
        if 4 * i + 8 > len(a.dat):
            break
        if x & 4294967264 != 4181737280:
            continue
        y = struct.unpack_from('<I', a.dat, 4 * i + 4)[0]
        off = (y >> 10 & 4095) * 8
        if y & 4290772992 not in (4181721088, 4177526784) or y >> 5 & 31 != x & 31 or off not in (17912, 11576, 11584, 11608, 11616, 11640, 20160):
            continue
        va = a.base + 4 * i + 4
        st = a.caller(va)
        fn = a.nm.get(int(st, 16), '') if st.startswith('0x') else ''
        h([hex(va), st, fn, 'LDR' if y & 4194304 else 'STR', hex(off)])
    with open(p / 'Dart-extra.txt', 'w') as fp, contextlib.redirect_stdout(fp):
        for ad in a.addr:
            n = a.nm[ad]
            if (match(k, n) or re.search('^(?:_TaskWidgetState._buildAltTabFocusWrapper|MiuiWidgetManager._refreshPickerBackgroundColor|(?:Laptop)?WorkspaceGetxController.(?:hide|show)ShortcutTitle|.*ShortcutMenuAnimationFolmeState._isLowDevice|DeviceConfig.initBlur|DeviceInfo.isMaterial|.*BlurUtilities\\..*[Mm]aterial)', n)) and a.sz[ad] <= 7000:
                a.show(ad)
