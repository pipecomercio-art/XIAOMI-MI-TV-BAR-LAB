package cl.mitvbar.auxhome;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.Handler;
import android.os.Looper;
public class BootReceiver extends BroadcastReceiver {
    @Override public void onReceive(final Context c, Intent intent) {
        final Context app = c.getApplicationContext();
        final PendingResult r = goAsync();
        // esperar a que tvservice y el launcher terminen de arrancar
        new Handler(Looper.getMainLooper()).postDelayed(new Runnable() {
            public void run() { AuxLaunch.open(app); r.finish(); }
        }, 8000);
    }
}
