package com.shmcapstone.span

import android.annotation.SuppressLint
import android.app.Activity
import android.content.Intent
import android.content.pm.ApplicationInfo
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.util.Log
import android.view.View
import android.view.WindowInsets
import android.webkit.ConsoleMessage
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.window.OnBackInvokedDispatcher
import android.widget.FrameLayout
import java.io.File
import java.io.IOException
import org.json.JSONObject

/**
 * One screen: a WebView that shows the interface bundled in assets/www. Nothing is loaded from the internet into the
 * page. The page reaches the phone (location, map download, the node's Wi-Fi, files, speech) only through
 * [NativeBridge].
 */
class MainActivity : Activity() {
    private lateinit var web: WebView
    private lateinit var bridge: NativeBridge

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val debuggable = applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE != 0
        WebView.setWebContentsDebuggingEnabled(debuggable)             // debug builds can be inspected over USB; release builds cannot
        web = WebView(this)
        web.setBackgroundColor(FIELD)
        val frame = FrameLayout(this)
        frame.setBackgroundColor(FIELD)
        frame.addView(web, FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))
        setContentView(frame)
        keepClearOfSystemBars(frame)
        web.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            allowFileAccess = false
            allowContentAccess = false
            mediaPlaybackRequiresUserGesture = true
            textZoom = 100
        }
        bridge = NativeBridge(this, web)
        web.addJavascriptInterface(bridge, "Android")
        web.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? =
                if (request.url.host == HOST) asset(request.url) else WebResourceResponse("text/plain", "utf-8", 403, "Blocked", null, null)

            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean = request.url.host != HOST
        }
        web.webChromeClient = object : WebChromeClient() {
            override fun onConsoleMessage(message: ConsoleMessage): Boolean {
                val line = "${message.message()} (${message.sourceId().substringAfterLast('/')}:${message.lineNumber()})"
                when (message.messageLevel()) {
                    ConsoleMessage.MessageLevel.ERROR -> Log.e(PAGE_TAG, line)
                    ConsoleMessage.MessageLevel.WARNING -> Log.w(PAGE_TAG, line)
                    else -> if (debuggable) Log.d(PAGE_TAG, line)
                }
                return true
            }
        }
        // From Android 13 the Back gesture is handed over through a callback; from Android 16 it is the only way.
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            onBackInvokedDispatcher.registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT) { goBack() }
        }
        web.loadUrl("https://$HOST/index.html")
    }

    /** Back closes what is open in the page first (a dialog, VIBE's panel, a screen); only then does it leave the app. */
    private fun goBack() {
        web.evaluateJavascript("(window.spanBack && window.spanBack()) ? 'stay' : 'leave'") { answer ->
            if (answer?.contains("stay") != true) finish()
        }
    }

    /**
     * From Android 15 an app is drawn edge to edge, under the status bar and the navigation bar. The page is kept
     * clear of them, of a display cut-out and of the keyboard by padding its frame with the insets Android reports.
     */
    private fun keepClearOfSystemBars(frame: View) {
        frame.setOnApplyWindowInsetsListener { view, insets ->
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                val bars = insets.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout() or WindowInsets.Type.ime())
                view.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            } else {
                @Suppress("DEPRECATION")
                view.setPadding(insets.systemWindowInsetLeft, insets.systemWindowInsetTop, insets.systemWindowInsetRight, insets.systemWindowInsetBottom)
            }
            insets
        }
        @Suppress("DEPRECATION")
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) window.setDecorFitsSystemWindows(false)
        else window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_LAYOUT_STABLE or View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
        frame.requestApplyInsets()
    }

    /** Serves assets/www under an https origin (which is what lets the page use JavaScript modules), and the map answers kept in the app's files. */
    private fun asset(url: Uri): WebResourceResponse {
        val path = (url.path ?: "/").trimStart('/').ifEmpty { "index.html" }
        if (path.contains("..")) return WebResourceResponse("text/plain", "utf-8", 400, "Bad path", null, null)
        val type = when (path.substringAfterLast('.', "")) {
            "html" -> "text/html"
            "js", "mjs" -> "text/javascript"
            "css" -> "text/css"
            "json" -> "application/json"
            "woff2" -> "font/woff2"
            "svg" -> "image/svg+xml"
            "png" -> "image/png"
            "jpg", "jpeg" -> "image/jpeg"
            "webp" -> "image/webp"
            "txt", "md" -> "text/plain"
            else -> "application/octet-stream"
        }
        val encoding = if (type.startsWith("text") || type.endsWith("json") || type.endsWith("xml")) "utf-8" else null
        return try {
            if (path.startsWith("cache/areas/")) {
                val name = path.removePrefix("cache/areas/")
                if (!name.matches(Regex("[A-Za-z0-9_.-]+"))) throw IOException("bad name")
                WebResourceResponse(type, encoding, File(bridge.areas, name).inputStream())
            } else {
                WebResourceResponse(type, encoding, assets.open("www/$path"))
            }
        } catch (missing: IOException) {
            WebResourceResponse("text/plain", "utf-8", 404, "Not found", null, null)
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        bridge.onPermissionResult(requestCode, grantResults)
    }

    @Deprecated("the platform's own callback is enough for one file chooser")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        bridge.onActivityResult(requestCode, if (resultCode == RESULT_OK) data?.data else null)
    }

    @Deprecated("Android 12 and older still call this")
    override fun onBackPressed() = goBack()

    override fun onPause() {
        super.onPause()
        bridge.voice.onPause()
        bridge.event("app", JSONObject().put("state", "pause"))
        web.onPause()
    }

    override fun onResume() {
        super.onResume()
        web.onResume()
        bridge.voice.onResume()
        bridge.event("app", JSONObject().put("state", "resume"))
    }

    override fun onDestroy() {
        bridge.close()
        web.destroy()
        super.onDestroy()
    }

    companion object {
        const val HOST = "app.span.local"
        const val PAGE_TAG = "SPAN-JS"
        val FIELD = Color.rgb(5, 9, 13)
    }
}
