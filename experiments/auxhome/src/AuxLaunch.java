package cl.mitvbar.auxhome;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
final class AuxLaunch {
    static void open(Context c) {
        CecStart.ensure();
        Intent i = new Intent();
        i.setComponent(new ComponentName("com.xiaomi.mitv.tvplayer", "com.xiaomi.mitv.tvplayer.AuxActivity"));
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        try { c.startActivity(i); } catch (Exception e) {
            Intent j = new Intent("com.xiaomi.mitv.tvplayer.AUX_PLAY");
            j.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            try { c.startActivity(j); } catch (Exception ignored) {}
        }
    }
}
