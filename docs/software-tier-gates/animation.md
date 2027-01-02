# Animation and gesture gates

[Software Tier Gates](README.md) · [Launcher history](../launcher/README.md) · [Device classification](../framework/device-levels.md) · [Blur](blur.md)

Start by identifying what went missing. A tap can be discarded before a transition starts. An accepted transition can use a simpler animation, and a successfully animated window can land on an icon with no animated artwork.

## Identify the decision

| Symptom | First check | Evidence |
| --- | --- | --- |
| Home icons stay still on unlock or a window shrinks toward a fixed point | MiuiHome 5.39.40 on tapas, RAM level, task selection and icon visibility | [Device trace](tapas.md) · [Tiếng Việt](tapas.vi.md) |
| Unlocking returns to an open app with different motion | Keyguard exit flags, framework XML and SystemUI callback | [Animation Viewpoint](../animation-history/animation-viewpoint.md) |
| A quick second Home or Recents action does nothing | Event ID, elapsed time and Launcher build | [G106](../launcher/catalog.md#g106) and [G107](../launcher/catalog.md#g107) |
| Opening an app changes the source tag or spring behavior | Dart open/close branch and its startup checks | [G016](../launcher/catalog.md#g016) and [G021](../launcher/catalog.md#g021) |
| Fast launch is unavailable | Internal Rust open/close result, window context and shortcut type | [G017](../launcher/catalog.md#g017) and [G022](../launcher/catalog.md#g022) |
| A landscape app opens without rotating from its icon | V2 device level, task and Home orientation, transitions during gesture reversal | [G041](../launcher/catalog.md#g041) · [14T recordings and 1383 code](degas.md) · [Tiếng Việt](degas.vi.md) |
| A phone loses stacked Recents | V2 device level, form factor, Lite rules and the stored selection | [G028](../launcher/catalog.md#g028) and [G029](../launcher/catalog.md#g029) |
| Only download progress on an icon is missing | MAML progress checks, platform and build | [G055](../launcher/catalog.md#g055) and [G136](../launcher/catalog.md#g136) |

For example, consider three events in the same supported group at 0, 250 and 500 ms. In the timed path of 2408/2372 below level 5, a rejected event still advances the reference time. Both later events fail the strict 300 ms test. The 10841/11718 branch accepts both gaps above 200 ms. See the [event assumptions](../launcher/README.md#why-a-250-ms-second-tap-can-disappear).

## Three independent checks in 1383

- **Simple animation.** The mapped CPU/GPU minimum supplies Folme F. Low or middle normally selects the simple path. [G137](../launcher/catalog.md#g137) exempts particular names from that clause. [G142](../launcher/catalog.md#g142) can independently force the simple path.
- **Dart open/close.** This path reads a value delivered through the Rust bridge and uses a V1 API result and model checks.
- **Rust open/close.** This path evaluates a V1 property and has distinct fallback rules. It influences fast launch and a wallpaper duration multiplier.

A useful cross-check is `peridot`. Its name appears in the Folme exception list and also in the [three-layer blur exclusion list](../launcher/catalog.md#g138). The two decisions can diverge on the same phone. Likewise, a `dipper` entry records an exception in code. Establishing an official HyperOS release for that model requires separate firmware evidence.

## Separate icon assets from transitions

When a theme restores icon motion, compare the icon pack, artwork, MAML or vector resources and the event that starts playback while keeping the Launcher and app version fixed. A recording of the icon alone cannot establish the window transition decision. Treat reduced stock artwork or theme-specific behavior as a separate asset investigation until the matching files and runtime trigger are established.

The standalone 8.01.03.1383 catalog and the bundled 338/339/348 [service samples](google-revenue-share.md) use different binaries. Keep their addresses separate. For a 14T with a changed saved rating, start with the [ten-build case study](../devices/xiaomi-14t.md).
