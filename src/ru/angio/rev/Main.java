package ru.angio.rev;

import android.app.Activity;
import android.content.Intent;
import android.content.res.Configuration;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;

public class Main extends Activity {
  private static final String BASE = "https://appassets.local/";
  private WebView web;
  private volatile boolean inSection;
  private volatile boolean sysDark;

  private static boolean dark(Configuration c) {
    return (c.uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
  }

  /** Мост для index.html: где находится пользователь и какая сейчас тема. */
  public class Bridge {
    @JavascriptInterface public boolean sysDark() { return sysDark; }
    @JavascriptInterface public void place(boolean section) { inSection = section; }
    @JavascriptInterface public void theme(final boolean d) {
      runOnUiThread(new Runnable() { public void run() { paint(d); } });
    }
  }

  private void paint(boolean d) {
    int bg = d ? 0xFF101216 : 0xFFFFFFFF;
    web.setBackgroundColor(bg);
    getWindow().getDecorView().setBackgroundColor(bg);
    try {
      Window.class.getMethod("setStatusBarColor", int.class).invoke(getWindow(), bg);
      // Светлая панель навигации с тёмными значками есть только с Android 8.1
      if (d || android.os.Build.VERSION.SDK_INT >= 27)
        Window.class.getMethod("setNavigationBarColor", int.class).invoke(getWindow(), bg);
    } catch (Exception e) {}
    // LIGHT_STATUS_BAR | LIGHT_NAVIGATION_BAR
    web.setSystemUiVisibility(d ? 0 : (0x2000 | 0x10));
  }

  @Override protected void onCreate(Bundle saved) {
    super.onCreate(saved);
    requestWindowFeature(Window.FEATURE_NO_TITLE);
    sysDark = dark(getResources().getConfiguration());
    web = new WebView(this);
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    web.addJavascriptInterface(new Bridge(), "Android");
    web.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, String url) {
        if (!url.startsWith(BASE)) return null;
        String p = Uri.parse(url).getPath().substring(1);
        String mime = p.endsWith(".html") ? "text/html" : p.endsWith(".css") ? "text/css"
            : p.endsWith(".woff2") ? "font/woff2" : "application/octet-stream";
        try { return new WebResourceResponse(mime, p.endsWith(".woff2") ? null : "UTF-8", getAssets().open(p)); }
        catch (Exception e) { return new WebResourceResponse("text/plain", "UTF-8", new ByteArrayInputStream(new byte[0])); }
      }
      @Override public boolean shouldOverrideUrlLoading(WebView v, String url) {
        if (url.startsWith(BASE)) return false;
        try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); } catch (Exception e) {}
        return true;
      }
    });
    paint(sysDark);
    setContentView(web);
    web.loadUrl(BASE + "index.html");
  }

  @Override public void onConfigurationChanged(Configuration c) {
    super.onConfigurationChanged(c);
    sysDark = dark(c);
    web.loadUrl("javascript:applyTheme()");
  }

  @Override public void onBackPressed() {
    if (inSection) web.loadUrl("javascript:show('')"); else super.onBackPressed();
  }

  @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
}
