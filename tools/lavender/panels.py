"""Replay the two MIUI 12.5.1.0 QFGMIXM applyBlurRatio methods.
Models successful reflection, valid surfaces and the detached-window guard.
The selected ratios are exactly representable binary fractions.
"""

from collections import Counter

from replay import DEX, D, Path, Replay, addcode, file, load, sys, zipfile

U = "Lcom/android/keyguard/utils/DeviceLevelUtils;"
C = "Lcom/android/systemui/miui/statusbar/phone/ControlPanelWindowManager;"
S = "Lcom/android/systemui/statusbar/phone/StatusBarWindowManager;"
B = "Landroid/view/SurfaceControlCompat;"
T = "Landroid/view/SurfaceControl$Transaction;"
P = "Landroid/view/WindowManager$LayoutParams;"
K = S[:-1] + "$State;"


def prepare(root):
    data = load(root)
    jar = next(root.glob("*_MiuiBooster.jar"))
    d = DEX(zipfile.ZipFile(jar).read("classes.dex"))
    fields = {
        f.get_name(): f.get_init_value().get_value()
        for f in d.get_class(D).get_fields()
        if f.get_init_value()
    }
    apk = file(
        root,
        "*_MiuiSystemUI.apk",
        "1b2db85606e20359b22d334f8b6276aa92a5aed22e522bc349f53c7f2ebb5f29",
    )
    d = DEX(zipfile.ZipFile(apk).read("classes.dex"))
    addcode(data[2], d, lambda c: c in (U, C, S, B))
    return data, fields


class Panel(Replay):
    def __init__(self, inputs, raw, ram, animation):
        data, self.fields = inputs
        super().__init__(data, raw, ram)
        self.animation = animation
        self.stat.update(
            {
                "Ljava/lang/Integer;->TYPE Ljava/lang/Class;": "int",
                U + "->applicationContext Landroid/content/Context;": "context",
                U + "->TAG Ljava/lang/String;": "DeviceLevelUtils",
            }
        )
        self.call(U + "-><clinit>()V")
        self.gpu = self.stat[U + "->sGpu I"]
        self.low = self.call(U + "->isLowGpuDevice()Z")

    def call(self, key, *args):
        owner, method = key.split("->")
        fn = method.split("(")[0]
        # Reflection stand-ins for the success path. Do not infer GPU from the overall value.
        if owner.endswith("/ReflectUtil;"):
            if (
                fn == "callStaticObjectMethod"
                and args[2] == "getDeviceLevelForAnimation"
            ):
                return self.animation
            if fn == "getStaticObjectField" and args[1] == "DEVICE_LOW_END":
                return 1
        if fn == "getSystemClassLoader":
            return "system"
        if owner == "Ldalvik/system/PathClassLoader;":
            if fn == "<init>":
                assert args[1] == "/system/framework/MiuiBooster.jar"
                return
            if fn == "loadClass":
                assert args[1] == "com.miui.performance.DeviceLevelUtils"
                return D
        if fn == "getConstructor":
            return "booster-init"
        if fn == "getDeclaredMethod":
            assert args == (D, "getDeviceLevel", ["int", "int"])
            return D + "->getDeviceLevel(I I)I"
        if fn == "getDeclaredField":
            assert args[0] == D
            return args[1]
        if fn == "setAccessible":
            return
        if owner == "Ljava/lang/reflect/Field;" and fn == "get":
            return self.fields[args[0]]
        if fn == "newInstance":
            assert args[0] == "booster-init"
            return self.util
        if fn == "invoke":
            self.reflection_args = tuple(args[2])
            return self.call(args[0], args[1], *args[2])
        if fn == "intValue":
            return args[0]
        # Stop at Android UI operations. No SurfaceFlinger or display is emulated.
        if owner == C and fn == "hasAdded":
            return self.attached
        if owner == C and fn == "apply":
            self.trace.append("apply")
            return
        if fn == "setBackgroundColor":
            self.trace.append(f"#{args[1]:08X}")
            return
        if fn == "getViewRootImpl":
            return "view-root"
        if fn == "getSurfaceControl":
            return "surface"
        if fn == "isValid":
            return 1
        if fn == "iterator":
            return "iterator"
        if fn == "hasNext":
            return 0
        if owner == T:
            if fn == "<init>":
                return
            if fn == "apply":
                self.trace.append("tx.apply")
                return
            if fn in ("setBlur", "setBlurRatio", "setBlurMode"):
                self.trace.append(f"{fn}({args[2]})")
                return args[0]
        if owner == B and fn == "setBlur":
            self.trace.append("setBlur")
        return super().call(key, *args)

    def panel(self, which, ratio, attached=True):
        self.trace = []
        self.attached = int(attached)
        lp = {P + "->flags I": 0}
        view = {which + "->mLpChanged " + P: lp}
        if which == C:
            view[
                C + "->mControlPanel " + C.split("WindowManager")[0] + "WindowView;"
            ] = "panel"
            self.call(C + "->applyBlurRatio(F)V", view, ratio)
        else:
            view[S + "->mNotificationPanel Landroid/view/View;"] = "panel"
            view[S + "->mStatusBarView Landroid/view/ViewGroup;"] = "bar"
            view[S + "->mBlurRatioListeners Ljava/util/List;"] = []
            self.call(
                S + "->applyBlurRatio(" + K + ")V", view, {K + "->blurRatio F": ratio}
            )
        if P + "->blurRatio F" in lp:
            self.trace.append(
                "WM("
                + str(lp[P + "->blurRatio F"])
                + ",flags="
                + str(lp[P + "->flags I"])
                + ")"
            )
        return "/".join(self.trace) or "skip"


if __name__ == "__main__":
    inputs = prepare(Path(sys.argv[1]))
    print(
        "ram_input",
        "animation_stub",
        "raw",
        "saved",
        "gpu",
        "isLowGpu",
        "surface",
        "ratio",
        "observed_calls",
        sep="\t",
    )
    count = Counter()
    for ram in (3, 4, 6):
        for anim in (1, 3):
            for raw in [None, "v1;c3;g3"] + [
                f"v:1,c:{c},g:{g}" for c in range(1, 4) for g in range(1, 4)
            ]:
                v = Panel(inputs, raw, ram, anim)
                assert (
                    v.reflection_args == (1, 3)
                    and v.gpu == int(v.setting[-1])
                    and v.low == (v.gpu == 1)
                )
                assert v.panel(C, 1.0, False) == "skip"
                for surface in (C, S):
                    for r in (0.0, 0.5, 1.0, 1.25):
                        trace = v.panel(surface, r)
                        if r > 1:
                            assert trace == "skip"
                        elif v.gpu == 1:
                            assert trace == f"#{int(255 * r):02X}6E6E6E"
                        else:
                            assert trace.startswith("setBlur/")
                            if r == 0.5:
                                assert "setBlurRatio(0.5)" in trace
                            if r == 1:
                                assert "WM(1.0,flags=4)" in trace
                        count[trace.split("/")[0]] += 1
                        print(
                            ram,
                            anim,
                            raw,
                            v.setting,
                            v.gpu,
                            v.low,
                            "Control Center" if surface == C else "Notification panel",
                            r,
                            trace,
                            sep="\t",
                        )
    print(
        "Validated",
        sum(count.values()),
        "rows plus 66 detached Control Center checks.",
        count,
        file=sys.stderr,
    )
