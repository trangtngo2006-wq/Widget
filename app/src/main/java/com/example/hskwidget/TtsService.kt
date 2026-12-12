package com.example.hskwidget

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import androidx.core.app.NotificationCompat
import androidx.core.app.ServiceCompat
import java.util.Locale

class TtsService : Service(), TextToSpeech.OnInitListener {
    private var tts: TextToSpeech? = null
    private var pendingText: String = ""
    private val handler = Handler(Looper.getMainLooper())
    private val autoStopRunnable = Runnable { stopCleanly() }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        startForegroundNotification()
        pendingText = intent?.getStringExtra("text").orEmpty()
        handler.removeCallbacks(autoStopRunnable)
        handler.postDelayed(autoStopRunnable, 6000)

        if (pendingText.isBlank()) {
            stopCleanly()
            return START_NOT_STICKY
        }

        if (tts == null) {
            tts = TextToSpeech(this, this)
        } else {
            speakNow(pendingText)
        }
        return START_NOT_STICKY
    }

    private fun startForegroundNotification() {
        val channelId = "hsk_tts_channel"
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val nm = getSystemService(NotificationManager::class.java)
            if (nm.getNotificationChannel(channelId) == null) {
                val ch = NotificationChannel(channelId, "Phát âm HSK", NotificationManager.IMPORTANCE_LOW)
                nm.createNotificationChannel(ch)
            }
        }
        val notif = NotificationCompat.Builder(this, channelId)
            .setSmallIcon(android.R.drawable.ic_lock_silent_mode_off)
            .setContentTitle("HSK Widget")
            .setContentText("Đang phát âm tiếng Trung...")
            .setPriority(NotificationCompat.PRIORITY_LOW)
            .build()

        val fgsType = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK
        } else 0
        ServiceCompat.startForeground(this, 1001, notif, fgsType)
    }

    override fun onInit(status: Int) {
        if (status == TextToSpeech.SUCCESS) {
            tts?.language = Locale.SIMPLIFIED_CHINESE
            tts?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                override fun onStart(utteranceId: String?) {}
                override fun onDone(utteranceId: String?) { stopCleanly() }
                @Deprecated("Deprecated")
                override fun onError(utteranceId: String?) { stopCleanly() }
            })
            speakNow(pendingText)
        } else {
            stopCleanly()
        }
    }

    private fun speakNow(text: String) {
        tts?.speak(text, TextToSpeech.QUEUE_FLUSH, null, "hsk_utterance")
    }

    private fun stopCleanly() {
        handler.removeCallbacks(autoStopRunnable)
        stopForeground(STOP_FOREGROUND_REMOVE)
        stopSelf()
    }

    override fun onDestroy() {
        tts?.stop()
        tts?.shutdown()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null
}
