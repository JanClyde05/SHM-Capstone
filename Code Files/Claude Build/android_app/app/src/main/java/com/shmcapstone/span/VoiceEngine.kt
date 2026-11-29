package com.shmcapstone.span

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.util.Log
import java.util.Locale
import org.json.JSONArray
import org.json.JSONObject

/**
 * The ears and the voice of VIBE, the assistant. This class only runs the phone's own speech services and reports
 * what was heard; deciding what the words mean (the wake phrase "hey vibe", the commands) is done in the page
 * (assets/www/js/vibe.js), where it can be read and tested without rebuilding the app.
 *
 * It follows what the RAMS project learned the hard way:
 *  - one recognizer object, made and used on the main thread only;
 *  - never restart faster than about 0.6 s, or the speech service's binder dies;
 *  - stop listening while the phone is speaking, or it hears itself;
 *  - "no match" and "speech timeout" are ordinary silence, not faults.
 *
 * Audio is handled by the speech service installed on the phone (usually Google's). With an offline language pack
 * it stays on the phone; without one the service may send audio to its servers. The app itself stores no audio.
 */
class VoiceEngine(private val activity: Activity, private val emit: (JSONObject) -> Unit) {
    private val main = Handler(Looper.getMainLooper())
    private var recognizer: SpeechRecognizer? = null
    private var speech: TextToSpeech? = null
    private var speechReady = false
    private val waitingToSpeak = ArrayList<Pair<String, String>>()
    private var wanted = false
    private var continuous = false
    private var active = false
    private var speaking = false
    private var paused = false
    private var lastStart = 0L
    private var lastLevel = 0L
    private var faults = 0
    private var language = Locale.getDefault().toLanguageTag().ifBlank { "en-US" }.let { if (it.startsWith("en")) it else "en-US" }
    private var lastPartial = ""
    private var cancelled = 0L           // when listening was last cancelled on purpose

    private val restart = Runnable { begin() }

    fun available(): Boolean = SpeechRecognizer.isRecognitionAvailable(activity)

    fun permitted(): Boolean = activity.checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED

    private fun state(name: String, detail: String = "") {
        emit(JSONObject().put("type", "state").put("state", name).put("detail", detail).put("continuous", continuous))
    }

    /** Starts listening. continuousMode keeps listening after every phrase (for the wake phrase). */
    fun start(continuousMode: Boolean) {
        main.post {
            wanted = true
            continuous = continuousMode
            faults = 0
            if (!permitted()) {
                activity.requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), NativeBridge.MICROPHONE_REQUEST)
                state("asking", "microphone permission")
                return@post
            }
            schedule(0)
        }
    }

    fun onPermission(granted: Boolean) {
        if (!wanted) return
        if (granted) schedule(0) else {
            wanted = false
            state("blocked", "Microphone permission was not given.")
        }
    }

    fun stop() {
        main.post {
            wanted = false
            main.removeCallbacks(restart)
            runCatching { cancelled = SystemClock.elapsedRealtime(); recognizer?.cancel() }
            active = false
            state("off")
        }
    }

    private fun schedule(delayMs: Long) {
        main.removeCallbacks(restart)
        if (!wanted || speaking || paused) return
        val sinceLast = SystemClock.elapsedRealtime() - lastStart
        main.postDelayed(restart, maxOf(delayMs, RESTART_GAP_MS - sinceLast, 0L))
    }

    private fun begin() {
        if (!wanted || speaking || paused || active) return
        if (!permitted()) return state("blocked", "Microphone permission was not given.")
        if (!available()) {
            wanted = false
            return state("unavailable", "This phone has no speech recognition service.")
        }
        val request = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, language)
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 5)
            putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, activity.packageName)
        }
        try {
            val engine = recognizer ?: SpeechRecognizer.createSpeechRecognizer(activity).also {
                it.setRecognitionListener(listener)
                recognizer = it
            }
            lastStart = SystemClock.elapsedRealtime()
            lastPartial = ""
            active = true
            engine.startListening(request)
            state("starting")
        } catch (problem: Throwable) {
            Log.w(TAG, "could not start listening", problem)
            runCatching { recognizer?.destroy() }
            recognizer = null
            active = false
            schedule(1200)
        }
    }

    private val listener = object : RecognitionListener {
        override fun onReadyForSpeech(params: Bundle?) {
            faults = 0
            state("listening")
        }

        override fun onBeginningOfSpeech() = state("hearing")

        override fun onRmsChanged(rmsdB: Float) {
            val now = SystemClock.elapsedRealtime()
            if (now - lastLevel < 110) return
            lastLevel = now
            emit(JSONObject().put("type", "level").put("db", rmsdB.toDouble()))
        }

        override fun onBufferReceived(buffer: ByteArray?) {}

        override fun onEndOfSpeech() = state("thinking")

        override fun onPartialResults(partialResults: Bundle?) {
            val text = partialResults?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull().orEmpty()
            if (text.isBlank() || text == lastPartial) return
            lastPartial = text
            emit(JSONObject().put("type", "partial").put("text", text))
        }

        override fun onResults(results: Bundle?) {
            active = false
            val texts = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION).orEmpty()
            val scores = results?.getFloatArray(SpeechRecognizer.CONFIDENCE_SCORES)
            val list = JSONArray()
            texts.forEach { list.put(it) }
            emit(JSONObject().put("type", "final").put("texts", list).put("confidence", scores?.firstOrNull()?.toDouble() ?: -1.0))
            finishPhrase()
        }

        override fun onError(error: Int) {
            active = false
            val silence = error == SpeechRecognizer.ERROR_NO_MATCH || error == SpeechRecognizer.ERROR_SPEECH_TIMEOUT
            if (silence) {
                if (lastPartial.isNotBlank()) {                      // the service gave up after hearing something: keep it
                    emit(JSONObject().put("type", "final").put("texts", JSONArray().put(lastPartial)).put("confidence", -1.0).put("salvaged", true))
                } else if (!continuous) {
                    emit(JSONObject().put("type", "final").put("texts", JSONArray()).put("confidence", -1.0))
                }
                return finishPhrase()
            }
            if (error == SpeechRecognizer.ERROR_CLIENT && SystemClock.elapsedRealtime() - cancelled < 1500) return   // our own cancel(), not a fault
            Log.w(TAG, "speech recognizer error ${name(error)}")
            when (error) {
                SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> {
                    wanted = false
                    state("blocked", "Microphone permission was not given.")
                }
                SpeechRecognizer.ERROR_RECOGNIZER_BUSY, 10 -> {
                    runCatching { cancelled = SystemClock.elapsedRealtime(); recognizer?.cancel() }
                    schedule(if (error == 10) 2000 else 1000)
                }
                12, 13 -> {                                             // language not supported or not installed
                    if (language != "en-US") {
                        language = "en-US"
                        schedule(700)
                    } else {
                        wanted = false
                        state("unavailable", "The speech service has no English model installed.")
                    }
                }
                else -> {
                    faults++
                    if (faults >= 4) {
                        wanted = false
                        runCatching { recognizer?.destroy() }
                        recognizer = null
                        state("error", "${name(error)}. Speech recognition stopped; tap the VIBE button to try again.")
                    } else {
                        state("retrying", name(error))
                        schedule(800L * faults)
                    }
                }
            }
        }

        override fun onEvent(eventType: Int, params: Bundle?) {}
    }

    private fun finishPhrase() {
        if (continuous && wanted) schedule(250) else {
            wanted = false
            state("off")
        }
    }

    private fun name(error: Int) = when (error) {
        SpeechRecognizer.ERROR_AUDIO -> "audio recording error"
        SpeechRecognizer.ERROR_CLIENT -> "client error"
        SpeechRecognizer.ERROR_NETWORK -> "network error"
        SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> "network timeout"
        SpeechRecognizer.ERROR_SERVER -> "speech server error"
        SpeechRecognizer.ERROR_RECOGNIZER_BUSY -> "recognizer busy"
        10 -> "too many requests"
        11 -> "speech server disconnected"
        12 -> "language not supported"
        13 -> "language not available"
        else -> "error $error"
    }

    // ------------------------------------------------------------------ speaking
    private fun speechEngine(): TextToSpeech {
        speech?.let { return it }
        val created = TextToSpeech(activity) { status ->
            main.post {
                speechReady = status == TextToSpeech.SUCCESS
                if (!speechReady) {
                    waitingToSpeak.forEach { emit(JSONObject().put("type", "spoken").put("id", it.second).put("failed", true)) }
                    waitingToSpeak.clear()
                    return@post
                }
                speech?.let { engine ->
                    val voice = runCatching { engine.setLanguage(Locale.US) }.getOrDefault(TextToSpeech.LANG_NOT_SUPPORTED)
                    if (voice == TextToSpeech.LANG_MISSING_DATA || voice == TextToSpeech.LANG_NOT_SUPPORTED) runCatching { engine.setLanguage(Locale.ENGLISH) }
                    engine.setSpeechRate(1.03f)
                    engine.setPitch(1.0f)
                    engine.setOnUtteranceProgressListener(progress)
                }
                val queued = ArrayList(waitingToSpeak)
                waitingToSpeak.clear()
                queued.forEach { say(it.first, it.second) }
            }
        }
        speech = created
        return created
    }

    private val progress = object : UtteranceProgressListener() {
        override fun onStart(utteranceId: String?) {
            main.post {
                speaking = true
                main.removeCallbacks(restart)
                runCatching { cancelled = SystemClock.elapsedRealtime(); recognizer?.cancel() }
                active = false
                state("speaking")
            }
        }

        override fun onDone(utteranceId: String?) = finished(utteranceId, false)

        @Deprecated("kept for older engines")
        override fun onError(utteranceId: String?) = finished(utteranceId, true)

        override fun onError(utteranceId: String?, errorCode: Int) = finished(utteranceId, true)

        private fun finished(utteranceId: String?, failed: Boolean) {
            main.post {
                if (speech?.isSpeaking == true) return@post               // another queued sentence is still coming
                speaking = false
                emit(JSONObject().put("type", "spoken").put("id", utteranceId ?: "").put("failed", failed))
                if (wanted) schedule(350) else state("off")
            }
        }
    }

    fun speak(text: String, id: String) {
        main.post {
            speechEngine()
            if (!speechReady) waitingToSpeak.add(text to id) else say(text, id)
        }
    }

    private fun say(text: String, id: String) {
        val options = Bundle().apply { putInt(TextToSpeech.Engine.KEY_PARAM_STREAM, AudioManager.STREAM_MUSIC) }
        val code = speech?.speak(text, TextToSpeech.QUEUE_ADD, options, id) ?: TextToSpeech.ERROR
        if (code != TextToSpeech.SUCCESS) emit(JSONObject().put("type", "spoken").put("id", id).put("failed", true))
        main.postDelayed({                                                // a speech engine that never reports back must not block listening
            if (speaking && speech?.isSpeaking != true) {
                speaking = false
                if (wanted) schedule(300)
            }
        }, 1500L + text.length * 90L)
    }

    fun hush() {
        main.post {
            waitingToSpeak.clear()
            runCatching { speech?.stop() }
            speaking = false
            if (wanted) schedule(300)
        }
    }

    /** A short tone when the wake phrase is heard, so the eyes can stay on the bridge. */
    fun chirp() {
        main.post {
            runCatching {
                val tone = ToneGenerator(AudioManager.STREAM_NOTIFICATION, 55)
                tone.startTone(ToneGenerator.TONE_PROP_ACK, 110)
                main.postDelayed({ tone.release() }, 400)
            }
        }
    }

    fun onPause() {
        paused = true
        main.removeCallbacks(restart)
        runCatching { cancelled = SystemClock.elapsedRealtime(); recognizer?.cancel() }
        runCatching { speech?.stop() }
        active = false
        speaking = false
    }

    fun onResume() {
        paused = false
        if (wanted) schedule(500)
    }

    fun close() {
        wanted = false
        main.removeCallbacksAndMessages(null)
        runCatching { recognizer?.destroy() }
        runCatching { speech?.shutdown() }
        recognizer = null
        speech = null
    }

    companion object {
        private const val TAG = "SPAN-VOICE"
        private const val RESTART_GAP_MS = 650L
    }
}
