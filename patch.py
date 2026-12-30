#!/usr/bin/env python3
"""Patch Termux:X11: tombol 'Jalankan JWM' saat not connected + bisa jadi launcher utama."""
import re
from pathlib import Path

JAVA = Path("lorie/src/main/java/com/termux/x11/MainActivity.java")

METHODS = r'''
    private android.widget.Button tombolJwm;

    private void tombolTermux(boolean connected) {
        if (tombolJwm == null) {
            tombolJwm = new android.widget.Button(this);
            tombolJwm.setText("Jalankan JWM");
            tombolJwm.setOnClickListener(v -> jalankanJwm());
            android.widget.FrameLayout.LayoutParams p = new android.widget.FrameLayout.LayoutParams(
                    -2, -2, android.view.Gravity.BOTTOM | android.view.Gravity.CENTER_HORIZONTAL);
            p.bottomMargin = (int) (64 * getResources().getDisplayMetrics().density);
            addContentView(tombolJwm, p);
        }
        tombolJwm.setVisibility(connected ? android.view.View.GONE : android.view.View.VISIBLE);
    }

    private void jalankanJwm() {
        String izin = "com.termux.permission.RUN_COMMAND";
        if (checkSelfPermission(izin) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{izin}, 7);
            return;
        }
        try {
            startActivity(new android.content.Intent()
                    .setClassName("com.termux", "com.termux.app.TermuxActivity")
                    .addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK));
            android.content.Intent i = new android.content.Intent("com.termux.RUN_COMMAND");
            i.setClassName("com.termux", "com.termux.app.RunCommandService");
            i.putExtra("com.termux.RUN_COMMAND_PATH", "/data/data/com.termux/files/usr/bin/bash");
            i.putExtra("com.termux.RUN_COMMAND_ARGUMENTS",
                    new String[]{"/data/data/com.termux/files/home/start-jwm.sh"});
            i.putExtra("com.termux.RUN_COMMAND_BACKGROUND", false);
            i.putExtra("com.termux.RUN_COMMAND_SESSION_ACTION", "0");
            startService(i);
        } catch (Exception e) {
            android.widget.Toast.makeText(this, "Gagal: " + e.getMessage(),
                    android.widget.Toast.LENGTH_LONG).show();
        }
    }
'''

def sisip(text, pola, tambahan):
    hasil, n = re.subn(pola, lambda m: m[0] + tambahan, text, count=1)
    if not n:
        raise SystemExit(f"GAGAL: pola tidak ditemukan: {pola}")
    return hasil

java = JAVA.read_text()
if "tombolTermux" not in java:
    java = sisip(java, r"boolean connected = getLorieView\(\)\.connected\(\);",
                 "\n            tombolTermux(connected);")
    java = sisip(java, r"setContentView\([^;]*\);",
                 "\n        getWindow().getDecorView().post(() -> tombolTermux(getLorieView().connected()));")
    akhir = java.rstrip().rfind("}")
    JAVA.write_text(java[:akhir] + METHODS + "}\n")

pola_activity = r'<activity\b[^>]*?android:name="[^"]*\.MainActivity"[^>]*[^/>]>'
for f in list(Path("lorie/src/main").glob("AndroidManifest.xml")) + \
         list(Path("lorie-app/src/main").glob("AndroidManifest.xml")):
    xml = f.read_text()
    if re.search(pola_activity, xml):
        break
else:
    raise SystemExit("GAGAL: manifest MainActivity tidak ditemukan")

if "category.HOME" not in xml:
    xml = sisip(xml, pola_activity, '''
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.HOME" />
                <category android:name="android.intent.category.DEFAULT" />
            </intent-filter>''')
    xml = sisip(xml, r"<manifest\b[^>]*>",
                '\n    <uses-permission android:name="com.termux.permission.RUN_COMMAND" />')
    f.write_text(xml)
print("Patch berhasil")
