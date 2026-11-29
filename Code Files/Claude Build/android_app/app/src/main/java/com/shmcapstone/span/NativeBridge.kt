package com.shmcapstone.span

import android.Manifest
import android.app.Activity
import android.content.Context
import android.content.Intent
import android.content.pm.ApplicationInfo
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationManager
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.net.Uri
import android.os.Build
import android.os.CancellationSignal
import android.os.Handler
import android.os.Looper
import android.util.Log
import android.view.HapticFeedbackConstants
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.WebView
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.util.Locale
import java.util.concurrent.Executors
import org.json.JSONArray
import org.json.JSONObject

/**
 * What the page may ask of the phone. Answers go back as JSON through window.spanNative.resolve(id, json); things
 * that happen on their own (speech heard, progress of a download) go through window.spanNative.event(name, json).
 *
 *  - requestLocation   one position fix (asks for the permission the first time).
 *  - fetchArea         the map of an area from OpenStreetMap: Overpass first, then the OpenStreetMap API when
 *                      Overpass is busy, then other Overpass servers. The answer is kept in the app's files and the
 *                      page reads it from https://app.span.local/cache/areas/...; nothing else needs the internet.
 *  - searchPlaces      a place or bridge by name (Nominatim), only when the person presses Search.
 *  - deviceRequest     HTTP to the node on its own access point, bound to the Wi-Fi network because Android would
 *                      otherwise send it over mobile data when that Wi-Fi has no internet.
 *  - storage, files    small JSON documents; "Save as" through Android's own file chooser.
 *  - voice             see VoiceEngine.
 */
class NativeBridge(private val activity: Activity, private val web: WebView) {
    private val worker = Executors.newFixedThreadPool(4)
    private val main = Handler(Looper.getMainLooper())
    private val connectivity = activity.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
    private val store = File(activity.filesDir, "store").apply { mkdirs() }
    val areas = File(activity.filesDir, "areas").apply { mkdirs() }
    private var waitingLocation: Int? = null
    private var waitingSave: Pair<Int, String>? = null
    @Volatile private var wifi: Network? = null
    val voice = VoiceEngine(activity) { payload -> event("voice", payload) }

    private val wifiWatch = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) { wifi = network }
        override fun onLost(network: Network) { if (wifi == network) wifi = null }
    }

    init {
        // A Wi-Fi network without internet (the node) is still wanted: ask for one without the INTERNET capability.
        val request = NetworkRequest.Builder()
            .addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
            .removeCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
            .build()
        runCatching { connectivity.requestNetwork(request, wifiWatch) }
    }

    fun close() {
        runCatching { connectivity.unregisterNetworkCallback(wifiWatch) }
        voice.close()
        worker.shutdownNow()
    }

    private fun answer(id: Int, json: String) {
        main.post { web.evaluateJavascript("window.spanNative && window.spanNative.resolve($id, ${JSONObject.quote(json)})", null) }
    }

    private fun fail(id: Int, message: String) = answer(id, JSONObject().put("error", message).toString())

    fun event(name: String, payload: JSONObject) {
        main.post { web.evaluateJavascript("window.spanNative && window.spanNative.event(${JSONObject.quote(name)}, ${JSONObject.quote(payload.toString())})", null) }
    }

    // ------------------------------------------------------------------ location
    @JavascriptInterface
    fun requestLocation(id: Int) {
        main.post {
            if (activity.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED &&
                activity.checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) != PackageManager.PERMISSION_GRANTED) {
                waitingLocation = id
                activity.requestPermissions(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION), LOCATION_REQUEST)
            } else {
                locate(id)
            }
        }
    }

    fun onPermissionResult(requestCode: Int, results: IntArray) {
        if (requestCode == MICROPHONE_REQUEST) return voice.onPermission(results.any { it == PackageManager.PERMISSION_GRANTED })
        if (requestCode != LOCATION_REQUEST) return
        val id = waitingLocation ?: return
        waitingLocation = null
        if (results.any { it == PackageManager.PERMISSION_GRANTED }) locate(id) else fail(id, "Location permission was not given. You can still search by name or pin a bridge by hand.")
    }

    @Suppress("MissingPermission")
    private fun locate(id: Int) {
        val manager = activity.getSystemService(Context.LOCATION_SERVICE) as LocationManager
        val providers = listOf(LocationManager.NETWORK_PROVIDER, LocationManager.GPS_PROVIDER, "fused").filter { runCatching { manager.isProviderEnabled(it) }.getOrDefault(false) }
        if (providers.isEmpty()) return fail(id, "Location is switched off on this phone.")
        var done = false
        val cancels = ArrayList<CancellationSignal>()
        fun finish(location: Location?, how: String) {
            if (done) return
            done = true
            cancels.forEach { runCatching { it.cancel() } }
            if (location == null) fail(id, "No position fix. Step outside, or search for the bridge by name.")
            else answer(id, JSONObject().put("lat", location.latitude).put("lon", location.longitude).put("accuracyM", location.accuracy.toDouble())
                .put("ageS", (System.currentTimeMillis() - location.time) / 1000).put("how", how).toString())
        }
        val last = providers.mapNotNull { runCatching { manager.getLastKnownLocation(it) }.getOrNull() }.maxByOrNull { it.time }
        if (last != null && System.currentTimeMillis() - last.time < 90_000) return finish(last, "recent fix")
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            for (provider in providers) {
                val cancel = CancellationSignal()
                cancels.add(cancel)
                runCatching { manager.getCurrentLocation(provider, cancel, activity.mainExecutor) { fix -> if (fix != null) finish(fix, provider) } }
            }
        } else {
            for (provider in providers) {
                @Suppress("DEPRECATION")
                runCatching { manager.requestSingleUpdate(provider, { fix -> finish(fix, provider) }, Looper.getMainLooper()) }
            }
        }
        main.postDelayed({ finish(last, "last known position") }, 12000)
    }

    // ------------------------------------------------------------------ the map of an area
    @JavascriptInterface
    fun fetchArea(id: Int, key: String, south: Double, west: Double, north: Double, east: Double, overpassQuery: String) {
        worker.execute {
            val safeKey = key.replace(Regex("[^A-Za-z0-9_-]"), "_")
            val attempts = JSONArray()
            fun stage(text: String) = event("area", JSONObject().put("id", id).put("stage", text))
            var result: JSONObject? = null
            try {
                stage("Asking the Overpass map service")
                result = overpass(OVERPASS_SERVERS[0], overpassQuery, safeKey, 6000, 10000, attempts)   // a healthy server answers in a few seconds
                if (result == null) {
                    stage("Overpass is busy. Asking the OpenStreetMap API instead")
                    result = osmApi(safeKey, south, west, north, east, attempts)
                }
                for (server in OVERPASS_SERVERS.drop(1)) {
                    if (result != null) break
                    stage("Trying another Overpass server")
                    result = overpass(server, overpassQuery, safeKey, 6000, 25000, attempts)
                }
            } catch (problem: Exception) {
                attempts.put(JSONObject().put("source", "app").put("problem", problem.toString()))
            }
            Log.i(TAG, "area $safeKey: $attempts")
            if (result != null) answer(id, result.put("attempts", attempts).toString())
            else answer(id, JSONObject().put("error", "The map could not be downloaded. Check the internet connection and try again.").put("attempts", attempts).toString())
        }
    }

    private fun overpass(server: String, query: String, key: String, connectMs: Int, readMs: Int, attempts: JSONArray): JSONObject? {
        val started = System.currentTimeMillis()
        val note = JSONObject().put("source", server)
        attempts.put(note)
        return try {
            val connection = URL(server).openConnection() as HttpURLConnection
            connection.requestMethod = "POST"
            connection.connectTimeout = connectMs
            connection.readTimeout = readMs
            connection.doOutput = true
            connection.setRequestProperty("User-Agent", USER_AGENT)
            connection.setRequestProperty("Content-Type", "application/x-www-form-urlencoded")
            connection.outputStream.use { it.write(("data=" + URLEncoder.encode(query, "UTF-8")).toByteArray()) }
            val code = connection.responseCode
            if (code != 200) {
                note.put("problem", "HTTP $code").put("ms", System.currentTimeMillis() - started)
                return null
            }
            val file = File(areas, "$key.0.json")
            val bytes = connection.inputStream.use { input -> file.outputStream().use { input.copyTo(it) } }
            val head = file.inputStream().use { it.readNBytesCompat(700) }
            if (!head.trimStart().startsWith("{") || head.contains("\"remark\"") && head.contains("error")) {
                note.put("problem", "the server gave an incomplete answer").put("ms", System.currentTimeMillis() - started)
                file.delete()
                return null
            }
            note.put("ok", true).put("bytes", bytes).put("ms", System.currentTimeMillis() - started)
            JSONObject().put("ok", true).put("source", "Overpass (${URL(server).host})").put("files", JSONArray().put("/cache/areas/${file.name}")).put("bytes", bytes)
        } catch (problem: Exception) {
            note.put("problem", problem.javaClass.simpleName + (problem.message?.let { ": $it" } ?: "")).put("ms", System.currentTimeMillis() - started)
            null
        }
    }

    /** The OpenStreetMap API "map" call. It refuses areas with more than 50 000 nodes; such an area is asked for in four parts. */
    private fun osmApi(key: String, south: Double, west: Double, north: Double, east: Double, attempts: JSONArray): JSONObject? {
        val files = JSONArray()
        var total = 0L
        fun part(s: Double, w: Double, n: Double, e: Double, name: String): Int {
            val started = System.currentTimeMillis()
            val note = JSONObject().put("source", "api.openstreetmap.org $name")
            attempts.put(note)
            return try {
                val url = URL(String.format(Locale.US, "https://api.openstreetmap.org/api/0.6/map.json?bbox=%.6f,%.6f,%.6f,%.6f", w, s, e, n))
                val connection = url.openConnection() as HttpURLConnection
                connection.connectTimeout = 10000
                connection.readTimeout = 45000
                connection.setRequestProperty("User-Agent", USER_AGENT)
                val code = connection.responseCode
                if (code != 200) {
                    val why = connection.errorStream?.bufferedReader()?.use { it.readText().take(160) } ?: ""
                    note.put("problem", "HTTP $code $why").put("ms", System.currentTimeMillis() - started)
                    return code
                }
                val file = File(areas, "$key.$name.json")
                val bytes = connection.inputStream.use { input -> file.outputStream().use { input.copyTo(it) } }
                total += bytes
                files.put("/cache/areas/${file.name}")
                note.put("ok", true).put("bytes", bytes).put("ms", System.currentTimeMillis() - started)
                200
            } catch (problem: Exception) {
                note.put("problem", problem.javaClass.simpleName + (problem.message?.let { ": $it" } ?: "")).put("ms", System.currentTimeMillis() - started)
                -1
            }
        }
        val whole = part(south, west, north, east, "0")
        if (whole == 400) {                                            // too many nodes in one request
            val midLat = (south + north) / 2
            val midLon = (west + east) / 2
            val quarters = listOf(
                part(south, west, midLat, midLon, "1"), part(south, midLon, midLat, east, "2"),
                part(midLat, west, north, midLon, "3"), part(midLat, midLon, north, east, "4"))
            if (quarters.any { it != 200 }) return null
        } else if (whole != 200) {
            return null
        }
        return JSONObject().put("ok", true).put("source", "OpenStreetMap API").put("files", files).put("bytes", total)
    }

    private fun java.io.InputStream.readNBytesCompat(count: Int): String {
        val buffer = ByteArray(count)
        var filled = 0
        while (filled < count) {
            val got = read(buffer, filled, count - filled)
            if (got <= 0) break
            filled += got
        }
        return String(buffer, 0, filled, Charsets.UTF_8)
    }

    @JavascriptInterface
    fun searchPlaces(id: Int, text: String) {
        worker.execute {
            try {
                val url = URL("https://nominatim.openstreetmap.org/search?format=jsonv2&limit=8&accept-language=en&q=" + URLEncoder.encode(text.take(120), "UTF-8"))
                val connection = url.openConnection() as HttpURLConnection
                connection.connectTimeout = 10000
                connection.readTimeout = 20000
                connection.setRequestProperty("User-Agent", USER_AGENT)
                if (connection.responseCode != 200) throw IllegalStateException("the search service answered ${connection.responseCode}")
                val found = JSONArray(connection.inputStream.bufferedReader().use { it.readText() })
                val results = JSONArray()
                for (k in 0 until found.length()) {
                    val item = found.getJSONObject(k)
                    results.put(JSONObject().put("name", item.optString("display_name")).put("lat", item.optString("lat").toDoubleOrNull() ?: continue)
                        .put("lon", item.optString("lon").toDoubleOrNull() ?: continue).put("kind", item.optString("type")).put("category", item.optString("category"))
                        .put("osm", item.optString("osm_type") + "/" + item.optString("osm_id")))
                }
                answer(id, JSONObject().put("results", results).toString())
            } catch (problem: Exception) {
                fail(id, "The name search needs the internet (${problem.message ?: problem.javaClass.simpleName}).")
            }
        }
    }

    // ------------------------------------------------------------------ the node
    @JavascriptInterface
    fun deviceRequest(id: Int, method: String, path: String, form: String) {
        worker.execute {
            try {
                if (!path.startsWith("/api/")) throw IllegalArgumentException("not a node route")
                val url = URL(DEVICE + path)
                val connection = (wifi?.openConnection(url) ?: url.openConnection()) as HttpURLConnection
                connection.connectTimeout = 2500
                connection.readTimeout = 8000
                connection.requestMethod = if (method == "POST") "POST" else "GET"
                if (method == "POST") {
                    connection.doOutput = true
                    connection.setRequestProperty("Content-Type", "application/x-www-form-urlencoded")
                    connection.setRequestProperty("X-SHM-Request", "local")   // the firmware refuses a POST without it (web_server.cpp, postForm)
                    connection.outputStream.use { it.write(form.toByteArray()) }
                }
                val code = connection.responseCode
                val body = (if (code in 200..299) connection.inputStream else connection.errorStream)?.bufferedReader()?.use { it.readText() } ?: "{}"
                val parsed = runCatching { JSONObject(body) }.getOrElse { JSONObject().put("text", body.take(400_000)) }
                if (code !in 200..299 && !parsed.has("error")) parsed.put("error", parsed.optString("message", "The node answered $code"))
                answer(id, parsed.toString())
            } catch (problem: Exception) {
                fail(id, if (wifi == null) "Not on the node's Wi-Fi network" else "The node did not answer")
            }
        }
    }

    // ------------------------------------------------------------------ small documents and files
    private fun document(key: String) = File(store, key.replace(Regex("[^A-Za-z0-9_-]"), "_") + ".json")

    @JavascriptInterface
    fun storageGet(key: String): String = document(key).takeIf { it.exists() }?.readText() ?: ""

    @JavascriptInterface
    fun storageSet(key: String, value: String) = document(key).writeText(value)

    @JavascriptInterface
    fun storageRemove(key: String) {
        document(key).delete()
    }

    @JavascriptInterface
    fun share(title: String, text: String) {
        main.post {
            val send = Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_SUBJECT, title).putExtra(Intent.EXTRA_TEXT, text)
            runCatching { activity.startActivity(Intent.createChooser(send, title)) }
        }
    }

    /** "Save as": Android's own file chooser decides where the file goes; the app needs no storage permission. */
    @JavascriptInterface
    fun saveFile(id: Int, name: String, mime: String, text: String) {
        main.post {
            waitingSave = id to text
            val create = Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(mime).putExtra(Intent.EXTRA_TITLE, name)
            runCatching { activity.startActivityForResult(create, SAVE_REQUEST) }.onFailure {
                waitingSave = null
                fail(id, "This phone has no file chooser.")
            }
        }
    }

    fun onActivityResult(requestCode: Int, uri: Uri?) {
        if (requestCode != SAVE_REQUEST) return
        val (id, text) = waitingSave ?: return
        waitingSave = null
        if (uri == null) return fail(id, "Not saved.")
        worker.execute {
            runCatching { activity.contentResolver.openOutputStream(uri)?.use { it.write(text.toByteArray()) } }
                .onSuccess { answer(id, JSONObject().put("ok", true).toString()) }
                .onFailure { fail(id, "The file could not be written.") }
        }
    }

    @JavascriptInterface
    fun openUrl(url: String) {
        if (!url.startsWith("https://")) return
        main.post { runCatching { activity.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) } }
    }

    @JavascriptInterface
    fun appInfo(): String {
        val info = activity.packageManager.getPackageInfo(activity.packageName, 0)
        val webView = runCatching { WebView.getCurrentWebViewPackage()?.versionName }.getOrNull() ?: ""
        return JSONObject().put("version", info.versionName).put("android", Build.VERSION.RELEASE).put("sdk", Build.VERSION.SDK_INT)
            .put("model", Build.MANUFACTURER + " " + Build.MODEL).put("webView", webView)
            .put("debug", activity.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE != 0)
            .put("speech", voice.available()).put("microphone", voice.permitted()).toString()
    }

    @JavascriptInterface
    fun keepAwake(on: Boolean) {
        main.post {
            if (on) activity.window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
            else activity.window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        }
    }

    @JavascriptInterface
    fun haptic() {
        main.post { web.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP) }
    }

    @JavascriptInterface
    fun log(message: String) {
        Log.i(TAG, message.take(2000))
    }

    // ------------------------------------------------------------------ voice
    @JavascriptInterface
    fun voiceStart(continuous: Boolean) = voice.start(continuous)

    @JavascriptInterface
    fun voiceStop() = voice.stop()

    @JavascriptInterface
    fun voiceSpeak(text: String, utteranceId: String) = voice.speak(text.take(1200), utteranceId)

    @JavascriptInterface
    fun voiceHush() = voice.hush()

    @JavascriptInterface
    fun voiceChirp() = voice.chirp()

    companion object {
        const val TAG = "SPAN"
        const val DEVICE = "http://192.168.4.1"
        const val LOCATION_REQUEST = 41
        const val MICROPHONE_REQUEST = 42
        const val SAVE_REQUEST = 43
        const val USER_AGENT = "SPAN-SHM-Capstone/0.2 (Android; student research app, Cagayan State University)"
        val OVERPASS_SERVERS = listOf(
            "https://overpass-api.de/api/interpreter",
            "https://overpass.private.coffee/api/interpreter",
            "https://overpass.kumi.systems/api/interpreter",
        )
    }
}
