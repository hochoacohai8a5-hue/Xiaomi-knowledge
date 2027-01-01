[ "$BOOTMODE" = true ] || abort "Install from a booted Android system only."
ui_print "- MIUI menu trial. Separate LSPosed APK required."
[ -z "$KSU" ] || ui_print "- KernelSU needs a system-mount provider and Zygisk."
sh "$MODPATH/control.sh" check || abort "No matching, verified MIUI profile."
set_perm "$MODPATH/post-fs-data.sh" 0 0 0755
set_perm "$MODPATH/control.sh" 0 0 0755
set_perm "$MODPATH/system/etc/xk_miui_menu_v1" 0 0 0644
ui_print "- Installed OFF. Reboot, then run control.sh observe."
