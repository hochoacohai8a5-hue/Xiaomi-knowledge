package dev.xk.viewpoint;

import android.content.BroadcastReceiver;
import android.content.ContentResolver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.database.ContentObserver;
import android.os.Handler;
import android.provider.Settings;
import android.util.Log;

final class ProfileObserver extends ContentObserver {
    static final String KEY = "xk_viewpoint_tapas208_v2";
    private final ContentResolver resolver;
    ProfileObserver(ContentResolver resolver, Handler worker) {
        super(worker);
        this.resolver = resolver;
    }
    void start() {
        resolver.registerContentObserver(Settings.Secure.getUriFor(KEY), false, this);
        refresh();
    }
    private String refresh() {
        try {
            String raw=Settings.Secure.getString(resolver, KEY);
            Profile.Selection next=Profile.publish(raw);
            Log.i(Entry.TAG, "CONFIG value="+next.value+" profile="+next.profile.id
                    +" stock="+next.rom.start+" start="+next.start+" pivot="+next.pivotX+","+next.pivotY
                    +" power="+next.power);
            return next.value;
        } catch (RuntimeException | LinkageError e) {
            Profile.publish(null);
            Entry.error("read-stock",e);
            return null;
        }
    }
    @Override public void onChange(boolean selfChange) { refresh(); }

    // The sender must hold our package's signature permission. No user-defined keys or paths.
    void attachPanel(Context app, Handler worker) {
        try {
            app.registerReceiver(new BroadcastReceiver() {
                @Override public void onReceive(Context context, Intent intent) {
                    try {
                        if (!isOrderedBroadcast() || !Profile.ACTION.equals(intent.getAction())) return;
                        String command=intent.getStringExtra("command");
                        if (!"query".equals(command)) {
                            if (Profile.parse(command,Stock.current())==null) return;
                            if (!Settings.Secure.putString(resolver, KEY, command)) return;
                            if (!command.equals(refresh())) return;
                        }
                        setResultData(Stock.current().start+"|"+Profile.snapshot().value+"|"+android.os.Process.myPid());
                        setResultCode(android.app.Activity.RESULT_OK);
                    } catch (RuntimeException | LinkageError e) { Entry.error("panel",e); }
                }
            }, new IntentFilter(Profile.ACTION), Profile.PERMISSION, worker, Context.RECEIVER_EXPORTED);
            Log.i(Entry.TAG,"PANEL registered");
        } catch (RuntimeException | LinkageError e) { Entry.error("panel-cli-available",e); }
    }
}
