package ai.teo.code;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * TEO CODE Mobile — casca Android do editor web (docs/app.html).
 * Toda a interface e o mini-interpretador Téo (docs/teo-mini.js) já vêm
 * embutidos no APK como assets: funciona offline, sem servidor.
 */
public class MainActivity extends Activity {
    private WebView visao;

    @Override
    protected void onCreate(Bundle estado) {
        super.onCreate(estado);
        visao = new WebView(this);
        visao.setWebViewClient(new WebViewClient());
        visao.setWebChromeClient(new WebChromeClient());
        visao.getSettings().setJavaScriptEnabled(true);
        visao.getSettings().setDomStorageEnabled(true);
        visao.getSettings().setAllowFileAccess(true);
        visao.loadUrl("file:///android_asset/app.html");
        setContentView(visao);
    }

    @Override
    public void onBackPressed() {
        if (visao.canGoBack()) {
            visao.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
