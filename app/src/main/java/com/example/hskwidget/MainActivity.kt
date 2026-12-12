package com.example.hskwidget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.view.View
import android.widget.AdapterView
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.Spinner
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {

    private lateinit var tvStats: TextView
    private lateinit var spinnerDecks: Spinner
    private lateinit var spinnerTheme: Spinner
    private lateinit var etDeckName: EditText
    private lateinit var etJsonInput: EditText
    private var deckNames = listOf<String>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        tvStats = findViewById(R.id.tv_stats)
        spinnerDecks = findViewById(R.id.spinner_decks)
        spinnerTheme = findViewById(R.id.spinner_theme)
        etDeckName = findViewById(R.id.et_deck_name)
        etJsonInput = findViewById(R.id.et_json_input)

        setupSpinners()

        findViewById<Button>(R.id.btn_pin_widget).setOnClickListener { pinWidgetToHome() }

        findViewById<Button>(R.id.btn_reset_srs).setOnClickListener {
            VocabRepository.resetSrs(this)
            VocabWidgetProvider.updateAllWidgets(this)
            refreshStats()
            Toast.makeText(this, "Đã đặt lại tiến độ SRS của Deck này!", Toast.LENGTH_SHORT).show()
        }

        findViewById<Button>(R.id.btn_delete_deck).setOnClickListener {
            val cur = VocabRepository.getCurrentDeckName(this)
            if (VocabRepository.deleteDeck(this, cur)) {
                setupSpinners()
                VocabWidgetProvider.updateAllWidgets(this)
                Toast.makeText(this, "Đã xóa Deck '$cur'", Toast.LENGTH_SHORT).show()
            } else {
                Toast.makeText(this, "Cần giữ lại ít nhất 1 Deck!", Toast.LENGTH_SHORT).show()
            }
        }

        findViewById<Button>(R.id.btn_import_json).setOnClickListener {
            val name = etDeckName.text.toString().trim()
            val json = etJsonInput.text.toString().trim()
            if (name.isBlank() || json.isBlank()) {
                Toast.makeText(this, "Hãy nhập Tên Deck và dán JSON vào nhé!", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            try {
                val (added, skipped) = VocabRepository.importJsonToDeck(this, name, json)
                etJsonInput.setText("")
                setupSpinners()
                VocabWidgetProvider.updateAllWidgets(this)
                Toast.makeText(this, "Đã thêm $added từ (bỏ qua $skipped trùng) vào [$name]", Toast.LENGTH_LONG).show()
            } catch (e: Exception) {
                Toast.makeText(this, "JSON chưa đúng định dạng: ${e.message}", Toast.LENGTH_LONG).show()
            }
        }
    }

    override fun onResume() {
        super.onResume()
        refreshStats()
    }

    private fun setupSpinners() {
        val decks = VocabRepository.loadAllDecks(this)
        deckNames = decks.keys.toList()
        val curDeck = VocabRepository.getCurrentDeckName(this)

        spinnerDecks.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, deckNames)
        spinnerDecks.setSelection(maxOf(0, deckNames.indexOf(curDeck)), false)
        spinnerDecks.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(p: AdapterView<*>?, v: View?, pos: Int, id: Long) {
                val selected = deckNames[pos]
                if (selected != VocabRepository.getCurrentDeckName(this@MainActivity)) {
                    VocabRepository.setCurrentDeck(this@MainActivity, selected)
                    VocabWidgetProvider.updateAllWidgets(this@MainActivity)
                    refreshStats()
                }
            }
            override fun onNothingSelected(p: AdapterView<*>?) {}
        }

        spinnerTheme.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, VocabRepository.THEMES)
        spinnerTheme.setSelection(VocabRepository.getThemeIndex(this), false)
        spinnerTheme.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(p: AdapterView<*>?, v: View?, pos: Int, id: Long) {
                VocabRepository.setThemeIndex(this@MainActivity, pos)
                VocabWidgetProvider.updateAllWidgets(this@MainActivity)
            }
            override fun onNothingSelected(p: AdapterView<*>?) {}
        }

        refreshStats()
    }

    private fun refreshStats() {
        val state = VocabRepository.getWidgetState(this)
        tvStats.text = "Deck đang học: ${state.deckName} • Còn ${state.remainingCount}/${state.totalCount} từ"
    }

    private fun pinWidgetToHome() {
        val manager = AppWidgetManager.getInstance(this)
        val provider = ComponentName(this, VocabWidgetProvider::class.java)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && manager.isRequestPinAppWidgetSupported) {
            val callback = PendingIntent.getBroadcast(
                this, 0, Intent(this, VocabWidgetProvider::class.java),
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            manager.requestPinAppWidget(provider, null, callback)
        } else {
            Toast.makeText(this, "Hãy nhấn giữ màn hình chính điện thoại > Tiện ích (Widgets) > kéo HSK Widget ra ngoài nhé!", Toast.LENGTH_LONG).show()
        }
    }
}
