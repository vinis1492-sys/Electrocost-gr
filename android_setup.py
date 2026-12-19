from pathlib import Path
from PIL import Image
# Use the existing artwork for all launcher resource densities.
root=Path('android/app/src/main/res')
for folder,size in [('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)]:
    for name in ['ic_launcher','ic_launcher_round']:
        p=root/('mipmap-'+folder)/(name+'.png')
        if p.parent.exists(): Image.open('icon512.png').resize((size,size),Image.Resampling.LANCZOS).save(p)
for p in root.glob('mipmap-anydpi*/ic_launcher*.xml'): p.unlink()
p=Path('android/app/build.gradle');s=p.read_text().replace('versionCode 1','versionCode 21').replace('versionName "1.0"','versionName "1.9.2"');p.write_text(s)

# Keep system bars outside the WebView on Android 15 (target SDK 35).
p=Path("android/app/src/main/res/values/styles.xml")
s=p.read_text();s=s.replace("</style>", '<item name="android:windowOptOutEdgeToEdgeEnforcement">true</item></style>');p.write_text(s)

# Native Capacitor print plugin, generated during the Android build.
java = Path('android/app/src/main/java/gr/electrocost/app')
java.mkdir(parents=True, exist_ok=True)
(java/'MainActivity.java').write_text("""package gr.electrocost.app;
import android.os.Bundle;
import com.getcapacitor.BridgeActivity;
public class MainActivity extends BridgeActivity {
    @Override public void onCreate(Bundle savedInstanceState) {
        registerPlugin(ElectroPrintPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
""")
(java/'ElectroPrintPlugin.java').write_text("""package gr.electrocost.app;
import android.content.Context;
import android.print.PrintAttributes;
import android.print.PrintManager;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
@CapacitorPlugin(name = "ElectroPrint")
public class ElectroPrintPlugin extends Plugin {
    private WebView printView;
    @PluginMethod public void print(PluginCall call) {
        String html = call.getString("html");
        String title = call.getString("title", "ElectroCost");
        if (html == null || html.isEmpty()) { call.reject("Empty document"); return; }
        getActivity().runOnUiThread(() -> {
            try {
                WebView view = new WebView(getActivity());
                printView = view;
                view.getSettings().setJavaScriptEnabled(false);
                view.setWebViewClient(new WebViewClient() {
                    private boolean started = false;
                    @Override public void onPageFinished(WebView v, String url) {
                        if (started) return;
                        started = true;
                        try {
                            PrintManager manager = (PrintManager) getActivity().getSystemService(Context.PRINT_SERVICE);
                            if (manager == null) { call.reject("Print service unavailable"); return; }
                            manager.print(title, v.createPrintDocumentAdapter(title), new PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.ISO_A4).build());
                            call.resolve();
                        } catch (Exception e) { call.reject(e.getMessage(), e); }
                    }
                });
                view.loadDataWithBaseURL(null, html, "text/html", "UTF-8", null);
            } catch (Exception e) { call.reject(e.getMessage(), e); }
        });
    }
}
""")
