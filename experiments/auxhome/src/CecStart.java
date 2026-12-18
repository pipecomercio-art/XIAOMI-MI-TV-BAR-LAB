package cl.mitvbar.auxhome;
final class CecStart {
    // Lanza el impostor CEC (control Samsung -> volumen) si no esta corriendo.
    static void ensure() {
        new Thread(new Runnable() { public void run() {
            try {
                Process p = Runtime.getRuntime().exec(new String[]{"su","-c",
                    "ps | grep -q '[c]ecbar' || /data/local/tmp/cecbar 0 0x3000 3 > /data/local/tmp/cecbar.log 2>&1 &"});
                p.waitFor();
            } catch (Exception ignored) {}
        }}).start();
    }
}
