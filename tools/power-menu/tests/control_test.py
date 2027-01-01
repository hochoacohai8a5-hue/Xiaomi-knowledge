"""Host-only controller test. Replaces on-device paths and mocks pm/getprop."""
import hashlib, os, pathlib, shutil, subprocess, sys, tempfile
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'module'
dump=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
profiles=[x.split() for x in (src/'profiles.txt').read_text().splitlines()]
assert len(profiles)==11 and len(set(r[0] for r in profiles))==11
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp); m=d/'module'
    shutil.copytree(src,m)
    system=d/'system';system.mkdir()
    (system/'etc').symlink_to(m/'system/etc')
    (system/'framework').mkdir()
    def mock(cmd,txt):
        f=d/cmd;f.write_text('#!/bin/sh\n'+txt+'\n'); f.chmod(0o755)
    mock('getprop','''case "$1" in
ro.build.version.incremental) echo "$VER";;
ro.build.version.sdk) echo "$SDK";;
ro.product.mod_device) echo "$DEV";;
esac''')
    mock('pm','''case "$*" in
*com.android.systemui) echo "package:$UI";;
*miui.systemui.plugin) echo "package:$PL";;
*dev.xk.miuimenu) echo "package:/data/app/dev.xk.miuimenu/base.apk";;
esac''')
    control=m/'control.sh'; start=m/'post-fs-data.sh'
    control.write_text(control.read_text().replace('/system/',str(system)+'/').replace('/data/adb/modules/xk_miui_menu',str(m)))
    cfg=system/'etc/xk_miui_menu_v1'
    ticket=m/'next'
    env=dict(os.environ,PATH=str(d)+':'+os.environ['PATH'])
    def run(*args,ok=True):
        x=subprocess.run(['sh',*args],env=env,capture_output=True,text=True)
        if (x.returncode==0)!=ok: raise AssertionError((args,x.stdout,x.stderr))
        return x.stdout
    def file(target,pattern,key,expected):
        if target.is_symlink() or target.exists(): target.unlink()
        if dump:
            target.symlink_to(next((dump/key).glob('*/'+pattern)))
        else:
            target.write_text(pattern+key)
            f=m/'profiles.txt';f.write_text(f.read_text().replace(expected,hashlib.sha256(target.read_bytes()).hexdigest()))
    for row,key in zip(profiles,'A v B D E fl13 fl3 fo13 sp2 t7 t14'.split()):
        version,sdk,dev,route,host,plug,srv=row
        shutil.copyfile(src/"profiles.txt",m/"profiles.txt")
        ui=system/'ui.apk';pl=system/'pl.apk'
        file(ui,'MiuiSystemUI.apk',key,host);file(pl,'*Plugin.apk',key,plug)
        if srv!='-': file(system/'framework/services.jar','services.jar',key,srv)
        env.update(VER=version,SDK=sdk,DEV=dev,UI=str(ui),PL=str(pl))
        assert route in run(control,'check')
        assert not ticket.exists()
        for mode in ('observe','trial'):
            run(control,mode)
            assert ticket.exists()
            run(start)
            assert not ticket.exists() and cfg.read_text().strip()==' '.join([mode,version,sdk,dev,route])
            run(start)
            assert cfg.read_text()=='off\n'
        for name,bad in [('VER','OS1.0.5.0.TGCMIXM'),('SDK','32'),('DEV','wrong_global'),('UI',str(pl)),('PL',str(ui)),('PL','/data/app/update.apk')]:
            old=env[name];env[name]=bad
            run(control,'trial',ok=False)
            assert not ticket.exists()
            env[name]=old
        run(control,'trial');env['VER']='bad'
        run(start,ok=False)
        assert not ticket.exists() and cfg.read_text()=='off\n'
        env['VER']=version
        run(control,'trial');run(control,'cancel');run(start)
        assert cfg.read_text()=='off\n'
        print('PASS',version,route,'ROM hashes' if dump else 'fixture hashes')
