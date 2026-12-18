package cl.mitvbar.auxhome;
import android.app.Activity;
import android.os.Bundle;
public class AuxHome extends Activity {
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        AuxLaunch.open(this);
        finish();
    }
}
