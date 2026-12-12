import os

ROOT = "HSKLocketWidget"

FILES = {
    # 1. File tự động build APK trên mây bằng GitHub Actions
    ".github/workflows/build_apk.yml": r"""name: Build HSK Widget APK

on:
  push:
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Setup Java 17
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'

      - name: Setup Gradle 8.10
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.10'

      - name: Build Debug APK
        run: gradle :app:assembleDebug

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: HSK-Locket-Widget-APK
          path: app/build/outputs/apk/debug/app-debug.apk
""",

    # 2. Cấu hình Gradle tổng
    "settings.gradle.kts": r"""pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "HSKLocketWidget"
include(":app")
""",

    "build.gradle.kts": r"""plugins {
    id("com.android.application") version "8.7.2" apply false
    id("org.jetbrains.kotlin.android") version "2.1.20" apply false
}
""",

    "gradle.properties": r"""org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
android.nonTransitiveRClass=true
""",

    "app/build.gradle.kts": r"""plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.example.hskwidget"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.example.hskwidget"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.material:material:1.12.0")
}
""",

    # 3. AndroidManifest.xml
    "app/src/main/AndroidManifest.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK" />

    <queries>
        <intent>
            <action android:name="android.intent.action.TTS_SERVICE" />
        </intent>
    </queries>

    <application
        android:allowBackup="true"
        android:icon="@drawable/ic_app_icon"
        android:label="HSK Widget"
        android:roundIcon="@drawable/ic_app_icon"
        android:supportsRtl="true"
        android:theme="@style/Theme.Material3.DayNight.NoActionBar">

        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <receiver
            android:name=".VocabWidgetProvider"
            android:exported="true">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
                <action android:name="com.example.hskwidget.ACTION_REVEAL" />
                <action android:name="com.example.hskwidget.ACTION_MASTERED" />
                <action android:name="com.example.hskwidget.ACTION_FORGOT" />
                <action android:name="com.example.hskwidget.ACTION_NEXT" />
                <action android:name="com.example.hskwidget.ACTION_PREV" />
                <action android:name="com.example.hskwidget.ACTION_NEW_ROUND" />
            </intent-filter>
            <meta-data
                android:name="android.appwidget.provider"
                android:resource="@xml/vocab_widget_info" />
        </receiver>

        <service
            android:name=".TtsService"
            android:exported="false"
            android:foregroundServiceType="mediaPlayback" />

    </application>
</manifest>
""",

    # 4. XML Widget & Drawables cute bo tròn
    "app/src/main/res/xml/vocab_widget_info.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:initialLayout="@layout/vocab_widget"
    android:minWidth="250dp"
    android:minHeight="180dp"
    android:resizeMode="horizontal|vertical"
    android:targetCellWidth="4"
    android:targetCellHeight="3"
    android:updatePeriodMillis="1800000"
    android:widgetCategory="home_screen" />
""",

    "app/src/main/res/drawable/ic_app_icon.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#FF7E8B"
        android:pathData="M24,0 L84,0 A24,24 0 0,1 108,24 L108,84 A24,24 0 0,1 84,108 L24,108 A24,24 0 0,1 0,84 L0,24 A24,24 0 0,1 24,0 Z" />
    <path
        android:fillColor="#FFFFFF"
        android:pathData="M30,30 L78,30 L78,78 L30,78 Z" />
    <path
        android:fillColor="#FF7E8B"
        android:pathData="M38,42 L70,42 L70,48 L38,48 Z M38,54 L70,54 L70,60 L38,60 Z M51,35 L57,35 L57,72 L51,72 Z" />
</vector>
""",

    "app/src/main/res/drawable/bg_widget_sakura.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#FFF8F6" />
    <stroke android:width="2dp" android:color="#FADCD9" />
    <corners android:radius="26dp" />
</shape>
""",

    "app/src/main/res/drawable/bg_widget_matcha.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#F6FAF5" />
    <stroke android:width="2dp" android:color="#D4E8D1" />
    <corners android:radius="26dp" />
</shape>
""",

    "app/src/main/res/drawable/bg_widget_sky.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#F5F9FF" />
    <stroke android:width="2dp" android:color="#D2E3FC" />
    <corners android:radius="26dp" />
</shape>
""",

    "app/src/main/res/drawable/bg_widget_dark.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#232530" />
    <stroke android:width="2dp" android:color="#3A3E52" />
    <corners android:radius="26dp" />
</shape>
""",

    "app/src/main/res/drawable/bg_inner_box.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#14000000" />
    <corners android:radius="16dp" />
</shape>
""",

    "app/src/main/res/drawable/bg_pill_btn.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#22FF7E8B" />
    <corners android:radius="14dp" />
</shape>
""",

    "app/src/main/res/drawable/bg_accent_btn.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#FF7E8B" />
    <corners android:radius="14dp" />
</shape>
""",

    # 5. Layout Widget & Màn hình chính
    "app/src/main/res/layout/vocab_widget.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/bg_widget_sakura"
    android:orientation="vertical"
    android:padding="14dp">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center_vertical"
        android:orientation="horizontal">

        <TextView
            android:id="@+id/tv_deck_badge"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:ellipsize="end"
            android:maxLines="1"
            android:text="Bài 1 • Còn 4/4"
            android:textColor="#FF7E8B"
            android:textSize="12sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/tv_srs_level"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginEnd="6dp"
            android:text="Lv.0"
            android:textColor="#8C7270"
            android:textSize="11sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/btn_speak"
            android:layout_width="32dp"
            android:layout_height="28dp"
            android:background="@drawable/bg_pill_btn"
            android:clickable="true"
            android:focusable="true"
            android:gravity="center"
            android:text="🔊"
            android:textSize="14sp" />
    </LinearLayout>

    <LinearLayout
        android:id="@+id/layout_word_main"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
        android:gravity="center_vertical"
        android:orientation="horizontal">

        <TextView
            android:id="@+id/tv_hanzi"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="专心"
            android:textColor="#4A3B39"
            android:textSize="32sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/tv_emoji"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginStart="8dp"
            android:text="🎯"
            android:textSize="26sp" />
    </LinearLayout>

    <TextView
        android:id="@+id/tv_recall_hint"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:gravity="center_vertical"
        android:text="🧠 Nhẩm Pinyin &amp; nghĩa, rồi chạm 'Xem đáp án' nhé!"
        android:textColor="#8C7270"
        android:textSize="13sp" />

    <LinearLayout
        android:id="@+id/layout_answer"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:orientation="vertical"
        android:visibility="gone">

        <TextView
            android:id="@+id/tv_pinyin"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:text="zhuānxīn"
            android:textColor="#FF7E8B"
            android:textSize="14sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/tv_meaning"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="1dp"
            android:ellipsize="end"
            android:maxLines="2"
            android:text="Chuyên tâm, tập trung"
            android:textColor="#4A3B39"
            android:textSize="14sp"
            android:textStyle="bold" />

        <LinearLayout
            android:id="@+id/layout_example"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="6dp"
            android:background="@drawable/bg_inner_box"
            android:orientation="vertical"
            android:padding="8dp">

            <TextView
                android:id="@+id/tv_ex_cn"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:ellipsize="end"
                android:maxLines="2"
                android:text="学习的时候要专心，不要看手机。"
                android:textColor="#4A3B39"
                android:textSize="12sp" />

            <TextView
                android:id="@+id/tv_ex_vi"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="2dp"
                android:ellipsize="end"
                android:maxLines="2"
                android:text="↳ Khi học phải tập trung, đừng xem điện thoại."
                android:textColor="#8C7270"
                android:textSize="11sp" />
        </LinearLayout>
    </LinearLayout>

    <LinearLayout
        android:id="@+id/layout_done"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:gravity="center"
        android:orientation="vertical"
        android:visibility="gone">

        <TextView
            android:id="@+id/tv_done_title"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="🎉 Đã thuộc hết toàn bộ từ!"
            android:textColor="#FF7E8B"
            android:textSize="15sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/tv_done_sub"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="4dp"
            android:gravity="center"
            android:text="⏰ Đợt ôn SRS tiếp theo: còn 23 giờ"
            android:textColor="#8C7270"
            android:textSize="12sp" />

        <TextView
            android:id="@+id/btn_new_round"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="10dp"
            android:background="@drawable/bg_accent_btn"
            android:clickable="true"
            android:focusable="true"
            android:paddingHorizontal="16dp"
            android:paddingVertical="8dp"
            android:text="🔄 Ôn vòng mới ngay"
            android:textColor="#FFFFFF"
            android:textSize="13sp"
            android:textStyle="bold" />
    </LinearLayout>

    <LinearLayout
        android:id="@+id/layout_controls"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="8dp"
        android:gravity="center_vertical"
        android:orientation="horizontal">

        <TextView
            android:id="@+id/btn_prev"
            android:layout_width="36dp"
            android:layout_height="34dp"
            android:background="@drawable/bg_pill_btn"
            android:clickable="true"
            android:focusable="true"
            android:gravity="center"
            android:text="◀"
            android:textColor="#4A3B39"
            android:textSize="13sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/btn_reveal"
            android:layout_width="0dp"
            android:layout_height="34dp"
            android:layout_marginHorizontal="6dp"
            android:layout_weight="1"
            android:background="@drawable/bg_accent_btn"
            android:clickable="true"
            android:focusable="true"
            android:gravity="center"
            android:text="👁 Xem đáp án"
            android:textColor="#FFFFFF"
            android:textSize="13sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/btn_forgot"
            android:layout_width="0dp"
            android:layout_height="34dp"
            android:layout_marginStart="6dp"
            android:layout_marginEnd="3dp"
            android:layout_weight="1"
            android:background="@drawable/bg_pill_btn"
            android:clickable="true"
            android:focusable="true"
            android:gravity="center"
            android:text="😵 Quên"
            android:textColor="#4A3B39"
            android:textSize="12sp"
            android:textStyle="bold"
            android:visibility="gone" />

        <TextView
            android:id="@+id/btn_mastered"
            android:layout_width="0dp"
            android:layout_height="34dp"
            android:layout_marginStart="3dp"
            android:layout_marginEnd="6dp"
            android:layout_weight="1"
            android:background="@drawable/bg_accent_btn"
            android:clickable="true"
            android:focusable="true"
            android:gravity="center"
            android:text="✓ Đã nhớ"
            android:textColor="#FFFFFF"
            android:textSize="12sp"
            android:textStyle="bold"
            android:visibility="gone" />

        <TextView
            android:id="@+id/btn_next"
            android:layout_width="36dp"
            android:layout_height="34dp"
            android:background="@drawable/bg_pill_btn"
            android:clickable="true"
            android:focusable="true"
            android:gravity="center"
            android:text="▶"
            android:textColor="#4A3B39"
            android:textSize="13sp"
            android:textStyle="bold" />
    </LinearLayout>
</LinearLayout>
""",

    "app/src/main/res/layout/activity_main.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<ScrollView xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:padding="20dp">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical">

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="📚 HSK Widget (Kiểu Locket)"
            android:textSize="22sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/tv_stats"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="6dp"
            android:text="Đang tải..."
            android:textSize="14sp" />

        <Button
            android:id="@+id/btn_pin_widget"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="14dp"
            android:text="📌 Ghim Widget ra màn hình chính ngay" />

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="18dp"
            android:text="Chọn bài học (Deck):"
            android:textStyle="bold" />

        <Spinner
            android:id="@+id/spinner_decks"
            android:layout_width="match_parent"
            android:layout_height="48dp"
            android:layout_marginTop="4dp" />

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="6dp"
            android:orientation="horizontal">

            <Button
                android:id="@+id/btn_reset_srs"
                style="?android:attr/buttonBarButtonStyle"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:text="🔄 Ôn lại từ đầu" />

            <Button
                android:id="@+id/btn_delete_deck"
                style="?android:attr/buttonBarButtonStyle"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:text="🗑️ Xóa Deck này" />
        </LinearLayout>

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="14dp"
            android:text="Màu Widget (Locket Theme):"
            android:textStyle="bold" />

        <Spinner
            android:id="@+id/spinner_theme"
            android:layout_width="match_parent"
            android:layout_height="48dp"
            android:layout_marginTop="4dp" />

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="18dp"
            android:text="Nhập thêm Deck mới bằng JSON:"
            android:textStyle="bold" />

        <EditText
            android:id="@+id/et_deck_name"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="6dp"
            android:hint="Tên Deck (VD: Bài 2)"
            android:inputType="text" />

        <EditText
            android:id="@+id/et_json_input"
            android:layout_width="match_parent"
            android:layout_height="160dp"
            android:layout_marginTop="8dp"
            android:background="@drawable/bg_inner_box"
            android:gravity="top|start"
            android:hint="Dán nguyên đoạn JSON [...] của Bài 1, Bài 2, Bài 3, Bài 4 vào đây..."
            android:inputType="textMultiLine"
            android:padding="10dp"
            android:textSize="12sp" />

        <Button
            android:id="@+id/btn_import_json"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="10dp"
            android:text="⚡ Nạp danh sách vào Widget" />

    </LinearLayout>
</ScrollView>
""",

    # 6. Kotlin Source Code
    "app/src/main/java/com/example/hskwidget/VocabRepository.kt": r"""package com.example.hskwidget

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

data class VocabWord(
    val hanzi: String,
    val pinyin: String,
    val meaning: String,
    val emoji: String = "✨",
    val exCn: String = "",
    val exPy: String = "",
    val exVi: String = "",
    var srsLevel: Int = 0,
    var roundDone: Boolean = false,
    var nextReview: Long = 0L
)

object VocabRepository {
    private const val PREF_NAME = "hsk_widget_prefs"
    private const val KEY_DATA = "decks_json"
    private const val KEY_CUR_DECK = "current_deck"
    private const val KEY_CUR_HANZI = "current_hanzi"
    private const val KEY_QUEUE = "review_queue_hanzi"
    private const val KEY_REVEALED = "is_revealed"
    private const val KEY_THEME = "theme_idx"

    private val SRS_DAYS = mapOf(1 to 1L, 2 to 3L, 3 to 7L, 4 to 15L, 5 to 30L)
    val THEMES = listOf("🌸 Đào Sữa", "🍵 Matcha", "☁️ Mây Xanh", "🌙 Ban Đêm")

    private fun prefs(ctx: Context) = ctx.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)

    fun getThemeIndex(ctx: Context): Int = prefs(ctx).getInt(KEY_THEME, 0)
    fun setThemeIndex(ctx: Context, idx: Int) {
        prefs(ctx).edit().putInt(KEY_THEME, idx).commit()
    }

    fun isRevealed(ctx: Context): Boolean = prefs(ctx).getBoolean(KEY_REVEALED, false)
    fun setRevealed(ctx: Context, revealed: Boolean) {
        prefs(ctx).edit().putBoolean(KEY_REVEALED, revealed).commit()
    }

    fun loadAllDecks(ctx: Context): LinkedHashMap<String, MutableList<VocabWord>> {
        val raw = prefs(ctx).getString(KEY_DATA, null)
        val map = LinkedHashMap<String, MutableList<VocabWord>>()
        if (!raw.isNullOrBlank()) {
            try {
                val obj = JSONObject(raw)
                val keys = obj.keys()
                while (keys.hasNext()) {
                    val deckName = keys.next()
                    val arr = obj.getJSONArray(deckName)
                    val list = mutableListOf<VocabWord>()
                    for (i in 0 until arr.length()) {
                        val w = arr.getJSONObject(i)
                        list.add(
                            VocabWord(
                                hanzi = w.optString("hanzi"),
                                pinyin = w.optString("pinyin"),
                                meaning = w.optString("meaning"),
                                emoji = w.optString("emoji", "✨").ifBlank { "✨" },
                                exCn = w.optString("ex_cn"),
                                exPy = w.optString("ex_py"),
                                exVi = w.optString("ex_vi"),
                                srsLevel = w.optInt("srs_level", 0),
                                roundDone = w.optBoolean("round_done", false),
                                nextReview = w.optLong("next_review", 0L)
                            )
                        )
                    }
                    map[deckName] = list
                }
            } catch (_: Exception) {
            }
        }
        if (map.isEmpty()) {
            map["Bài 1 (Mẫu)"] = mutableListOf(
                VocabWord("专心", "zhuānxīn", "Chuyên tâm, tập trung", "🎯", "学习的时候要专心，不要看手机。", "", "Khi học phải tập trung, đừng xem điện thoại."),
                VocabWord("积累", "jīlěi", "Tích lũy", "🧱", "记单词需要每天一点一点地积累。", "", "Nhớ từ vựng cần tích lũy từng chút một mỗi ngày."),
                VocabWord("效率", "xiàolǜ", "Hiệu suất, hiệu quả", "⚡", "我们需要提高工作和学习的效率。", "", "Chúng ta cần nâng cao hiệu suất học tập."),
                VocabWord("压力", "yālì", "Áp lực", "🏋️", "要是申请到奖学金，就能减轻经济压力。", "", "Nếu xin được học bổng sẽ giảm bớt áp lực kinh tế.")
            )
            saveAllDecks(ctx, map)
        }
        return map
    }

    fun saveAllDecks(ctx: Context, decks: Map<String, List<VocabWord>>) {
        val root = JSONObject()
        decks.forEach { (name, list) ->
            val arr = JSONArray()
            list.forEach { w ->
                arr.put(JSONObject().apply {
                    put("hanzi", w.hanzi)
                    put("pinyin", w.pinyin)
                    put("meaning", w.meaning)
                    put("emoji", w.emoji)
                    put("ex_cn", w.exCn)
                    put("ex_py", w.exPy)
                    put("ex_vi", w.exVi)
                    put("srs_level", w.srsLevel)
                    put("round_done", w.roundDone)
                    put("next_review", w.nextReview)
                })
            }
            root.put(name, arr)
        }
        prefs(ctx).edit().putString(KEY_DATA, root.toString()).commit()
    }

    fun getCurrentDeckName(ctx: Context): String {
        val decks = loadAllDecks(ctx)
        val saved = prefs(ctx).getString(KEY_CUR_DECK, null)
        return if (saved != null && decks.containsKey(saved)) saved else decks.keys.first()
    }

    fun setCurrentDeck(ctx: Context, deckName: String) {
        prefs(ctx).edit().putString(KEY_CUR_DECK, deckName).commit()
        rebuildQueue(ctx)
    }

    fun importJsonToDeck(ctx: Context, deckName: String, rawJson: String): Pair<Int, Int> {
        val cleaned = rawJson.trim()
            .removePrefix("```json").removePrefix("```")
            .removeSuffix("```").trim()
        val arr = JSONArray(cleaned)
        val decks = loadAllDecks(ctx)
        val list = decks.getOrPut(deckName) { mutableListOf() }
        val existing = list.map { it.hanzi }.toMutableSet()
        var added = 0
        var skipped = 0
        for (i in 0 until arr.length()) {
            val obj = arr.getJSONObject(i)
            val hz = obj.optString("hanzi").trim()
            if (hz.isBlank() || existing.contains(hz)) {
                skipped++
                continue
            }
            existing.add(hz)
            list.add(
                VocabWord(
                    hanzi = hz,
                    pinyin = obj.optString("pinyin").trim(),
                    meaning = obj.optString("meaning").trim(),
                    emoji = obj.optString("emoji", "✨").ifBlank { "✨" },
                    exCn = obj.optString("ex_cn").trim(),
                    exPy = obj.optString("ex_py").trim(),
                    exVi = obj.optString("ex_vi").trim()
                )
            )
            added++
        }
        if (added > 0) {
            saveAllDecks(ctx, decks)
            prefs(ctx).edit().putString(KEY_CUR_DECK, deckName).commit()
            rebuildQueue(ctx)
        }
        return added to skipped
    }

    fun deleteDeck(ctx: Context, deckName: String): Boolean {
        val decks = loadAllDecks(ctx)
        if (decks.size <= 1 || !decks.containsKey(deckName)) return false
        decks.remove(deckName)
        saveAllDecks(ctx, decks)
        prefs(ctx).edit().putString(KEY_CUR_DECK, decks.keys.first()).commit()
        rebuildQueue(ctx)
        return true
    }

    private fun getQueueList(ctx: Context): MutableList<String> {
        val raw = prefs(ctx).getString(KEY_QUEUE, "") ?: ""
        return if (raw.isBlank()) mutableListOf() else raw.split("||").filter { it.isNotBlank() }.toMutableList()
    }

    private fun saveQueueList(ctx: Context, queue: List<String>, currentHanzi: String?) {
        prefs(ctx).edit()
            .putString(KEY_QUEUE, queue.joinToString("||"))
            .putString(KEY_CUR_HANZI, currentHanzi ?: "")
            .commit()
    }

    fun rebuildQueue(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        val words = decks[deckName] ?: mutableListOf()
        val now = System.currentTimeMillis()

        val notDone = words.filter { !it.roundDone }.shuffled().sortedBy { it.srsLevel }.toMutableList()
        val queueWords = if (notDone.isNotEmpty()) {
            notDone
        } else {
            val due = words.filter { it.nextReview <= now }
            if (due.isNotEmpty()) {
                due.forEach { it.roundDone = false }
                saveAllDecks(ctx, decks)
                due.shuffled().sortedBy { it.srsLevel }
            } else {
                emptyList()
            }
        }

        val queueHanzi = queueWords.map { it.hanzi }.toMutableList()
        val first = if (queueHanzi.isNotEmpty()) queueHanzi.removeAt(0) else null
        saveQueueList(ctx, queueHanzi, first)
        setRevealed(ctx, false)
    }

    data class WidgetState(
        val deckName: String,
        val currentWord: VocabWord?,
        val remainingCount: Int,
        val totalCount: Int,
        val nextReviewMillis: Long,
        val isRevealed: Boolean
    )

    fun getWidgetState(ctx: Context): WidgetState {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        val words = decks[deckName] ?: emptyList()
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        var curWord = words.find { it.hanzi == curHz && !it.roundDone }
        val queue = getQueueList(ctx)

        if (curWord == null) {
            if (queue.isNotEmpty()) {
                val nextHz = queue.removeAt(0)
                curWord = words.find { it.hanzi == nextHz && !it.roundDone }
                saveQueueList(ctx, queue, curWord?.hanzi)
            } else if (words.any { !it.roundDone } || words.any { it.nextReview <= System.currentTimeMillis() }) {
                rebuildQueue(ctx)
                val newHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
                curWord = words.find { it.hanzi == newHz }
            }
        }

        val activeQueue = getQueueList(ctx).filter { hz -> words.any { it.hanzi == hz && !it.roundDone } }
        val remaining = activeQueue.size + (if (curWord != null) 1 else 0)
        val soonest = words.map { it.nextReview }.filter { it > System.currentTimeMillis() }.minOrNull() ?: 0L

        return WidgetState(deckName, curWord, remaining, words.size, soonest, isRevealed(ctx))
    }

    fun markMastered(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        val words = decks[deckName] ?: return
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        val word = words.find { it.hanzi == curHz }
        if (word != null) {
            val newLvl = word.srsLevel + 1
            val days = SRS_DAYS[newLvl] ?: 30L
            word.srsLevel = newLvl
            word.roundDone = true
            word.nextReview = System.currentTimeMillis() + days * 86_400_000L
            saveAllDecks(ctx, decks)
        }
        advanceQueue(ctx, putCurrentBack = false, insertAt = -1)
    }

    fun markForgotten(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        val words = decks[deckName] ?: return
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        val word = words.find { it.hanzi == curHz }
        if (word != null) {
            word.srsLevel = 0
            word.roundDone = false
            word.nextReview = 0L
            saveAllDecks(ctx, decks)
        }
        advanceQueue(ctx, putCurrentBack = true, insertAt = 3)
    }

    fun nextWord(ctx: Context) {
        advanceQueue(ctx, putCurrentBack = true, insertAt = -1)
    }

    fun prevWord(ctx: Context) {
        val queue = getQueueList(ctx)
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        if (queue.isNotEmpty()) {
            val last = queue.removeAt(queue.lastIndex)
            if (curHz.isNotBlank()) queue.add(0, curHz)
            saveQueueList(ctx, queue, last)
        }
        setRevealed(ctx, false)
    }

    fun forceNewRound(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        decks[deckName]?.forEach { it.roundDone = false }
        saveAllDecks(ctx, decks)
        rebuildQueue(ctx)
    }

    fun resetSrs(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        decks[deckName]?.forEach {
            it.srsLevel = 0
            it.roundDone = false
            it.nextReview = 0L
        }
        saveAllDecks(ctx, decks)
        rebuildQueue(ctx)
    }

    private fun advanceQueue(ctx: Context, putCurrentBack: Boolean, insertAt: Int) {
        val queue = getQueueList(ctx)
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        if (putCurrentBack && curHz.isNotBlank()) {
            if (insertAt in 0..queue.size) queue.add(insertAt, curHz) else queue.add(curHz)
        }
        if (queue.isEmpty()) {
            saveQueueList(ctx, emptyList(), null)
            rebuildQueue(ctx)
        } else {
            val nextHz = queue.removeAt(0)
            saveQueueList(ctx, queue, nextHz)
            setRevealed(ctx, false)
        }
    }
}
""",

    "app/src/main/java/com/example/hskwidget/TtsService.kt": r"""package com.example.hskwidget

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
""",

    "app/src/main/java/com/example/hskwidget/VocabWidgetProvider.kt": r"""package com.example.hskwidget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.view.View
import android.widget.RemoteViews

data class ThemePalette(val bgRes: Int, val title: Int, val accent: Int, val sub: Int)

class VocabWidgetProvider : AppWidgetProvider() {

    companion object {
        const val ACTION_REVEAL = "com.example.hskwidget.ACTION_REVEAL"
        const val ACTION_MASTERED = "com.example.hskwidget.ACTION_MASTERED"
        const val ACTION_FORGOT = "com.example.hskwidget.ACTION_FORGOT"
        const val ACTION_NEXT = "com.example.hskwidget.ACTION_NEXT"
        const val ACTION_PREV = "com.example.hskwidget.ACTION_PREV"
        const val ACTION_NEW_ROUND = "com.example.hskwidget.ACTION_NEW_ROUND"

        fun updateAllWidgets(context: Context) {
            val manager = AppWidgetManager.getInstance(context)
            val ids = manager.getAppWidgetIds(ComponentName(context, VocabWidgetProvider::class.java))
            ids.forEach { updateWidget(context, manager, it) }
        }

        private fun actionPendingIntent(ctx: Context, action: String, reqCode: Int): PendingIntent {
            val intent = Intent(ctx, VocabWidgetProvider::class.java).apply { this.action = action }
            return PendingIntent.getBroadcast(
                ctx, reqCode, intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        fun updateWidget(ctx: Context, manager: AppWidgetManager, widgetId: Int) {
            val state = VocabRepository.getWidgetState(ctx)
            val themeIdx = VocabRepository.getThemeIndex(ctx)
            val views = RemoteViews(ctx.packageName, R.layout.vocab_widget)

            val palette = when (themeIdx) {
                1 -> ThemePalette(R.drawable.bg_widget_matcha, Color.parseColor("#2F4232"), Color.parseColor("#5CA972"), Color.parseColor("#6A826D"))
                2 -> ThemePalette(R.drawable.bg_widget_sky, Color.parseColor("#2C3E50"), Color.parseColor("#5D9CEC"), Color.parseColor("#6C7F93"))
                3 -> ThemePalette(R.drawable.bg_widget_dark, Color.parseColor("#F4F5F8"), Color.parseColor("#FFB86C"), Color.parseColor("#A6ACCD"))
                else -> ThemePalette(R.drawable.bg_widget_sakura, Color.parseColor("#4A3B39"), Color.parseColor("#FF7E8B"), Color.parseColor("#8C7270"))
            }

            views.setInt(R.id.widget_root, "setBackgroundResource", palette.bgRes)
            views.setTextColor(R.id.tv_deck_badge, palette.accent)
            views.setTextColor(R.id.tv_hanzi, palette.title)
            views.setTextColor(R.id.tv_meaning, palette.title)
            views.setTextColor(R.id.tv_ex_cn, palette.title)
            views.setTextColor(R.id.tv_pinyin, palette.accent)
            views.setTextColor(R.id.tv_done_title, palette.accent)
            views.setTextColor(R.id.tv_srs_level, palette.sub)
            views.setTextColor(R.id.tv_recall_hint, palette.sub)
            views.setTextColor(R.id.tv_ex_vi, palette.sub)
            views.setTextColor(R.id.tv_done_sub, palette.sub)
            views.setTextColor(R.id.btn_prev, palette.title)
            views.setTextColor(R.id.btn_next, palette.title)
            views.setTextColor(R.id.btn_forgot, palette.title)

            val openAppIntent = PendingIntent.getActivity(
                ctx, 100, Intent(ctx, MainActivity::class.java),
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            views.setOnClickPendingIntent(R.id.tv_deck_badge, openAppIntent)
            views.setTextViewText(R.id.tv_deck_badge, "${state.deckName} • Còn ${state.remainingCount}/${state.totalCount}")

            val word = state.currentWord
            if (word == null) {
                views.setViewVisibility(R.id.layout_word_main, View.GONE)
                views.setViewVisibility(R.id.tv_recall_hint, View.GONE)
                views.setViewVisibility(R.id.layout_answer, View.GONE)
                views.setViewVisibility(R.id.layout_controls, View.GONE)
                views.setViewVisibility(R.id.btn_speak, View.GONE)
                views.setViewVisibility(R.id.tv_srs_level, View.GONE)
                views.setViewVisibility(R.id.layout_done, View.VISIBLE)

                val diff = state.nextReviewMillis - System.currentTimeMillis()
                val msg = if (state.totalCount == 0) "Deck trống, chạm tiêu đề để thêm từ!"
                else if (diff > 0) "⏰ Lịch ôn SRS tiếp theo: ${formatRemaining(diff)}"
                else "Đã hoàn thành lượt học!"
                views.setTextViewText(R.id.tv_done_sub, msg)
                views.setOnClickPendingIntent(R.id.btn_new_round, actionPendingIntent(ctx, ACTION_NEW_ROUND, 6))
            } else {
                views.setViewVisibility(R.id.layout_word_main, View.VISIBLE)
                views.setViewVisibility(R.id.layout_controls, View.VISIBLE)
                views.setViewVisibility(R.id.btn_speak, View.VISIBLE)
                views.setViewVisibility(R.id.tv_srs_level, View.VISIBLE)
                views.setViewVisibility(R.id.layout_done, View.GONE)

                views.setTextViewText(R.id.tv_hanzi, word.hanzi)
                views.setTextViewText(R.id.tv_emoji, word.emoji)
                views.setTextViewText(R.id.tv_srs_level, "Lv.${word.srsLevel}")

                val speakIntent = Intent(ctx, TtsService::class.java).apply {
                    putExtra("text", word.hanzi)
                }
                val speakPending = PendingIntent.getForegroundService(
                    ctx, 10, speakIntent,
                    PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
                )
                views.setOnClickPendingIntent(R.id.btn_speak, speakPending)

                if (state.isRevealed) {
                    views.setViewVisibility(R.id.tv_emoji, View.VISIBLE)
                    views.setViewVisibility(R.id.tv_recall_hint, View.GONE)
                    views.setViewVisibility(R.id.layout_answer, View.VISIBLE)

                    views.setTextViewText(R.id.tv_pinyin, word.pinyin)
                    views.setTextViewText(R.id.tv_meaning, word.meaning)
                    if (word.exCn.isNotBlank() || word.exVi.isNotBlank()) {
                        views.setViewVisibility(R.id.layout_example, View.VISIBLE)
                        views.setTextViewText(R.id.tv_ex_cn, word.exCn)
                        views.setTextViewText(R.id.tv_ex_vi, if (word.exVi.isNotBlank()) "↳ ${word.exVi}" else "")
                    } else {
                        views.setViewVisibility(R.id.layout_example, View.GONE)
                    }

                    views.setViewVisibility(R.id.btn_reveal, View.GONE)
                    views.setViewVisibility(R.id.btn_forgot, View.VISIBLE)
                    views.setViewVisibility(R.id.btn_mastered, View.VISIBLE)
                } else {
                    views.setViewVisibility(R.id.tv_emoji, View.GONE)
                    views.setViewVisibility(R.id.tv_recall_hint, View.VISIBLE)
                    views.setViewVisibility(R.id.layout_answer, View.GONE)

                    views.setViewVisibility(R.id.btn_reveal, View.VISIBLE)
                    views.setViewVisibility(R.id.btn_forgot, View.GONE)
                    views.setViewVisibility(R.id.btn_mastered, View.GONE)
                }

                views.setOnClickPendingIntent(R.id.btn_reveal, actionPendingIntent(ctx, ACTION_REVEAL, 1))
                views.setOnClickPendingIntent(R.id.btn_mastered, actionPendingIntent(ctx, ACTION_MASTERED, 2))
                views.setOnClickPendingIntent(R.id.btn_forgot, actionPendingIntent(ctx, ACTION_FORGOT, 3))
                views.setOnClickPendingIntent(R.id.btn_next, actionPendingIntent(ctx, ACTION_NEXT, 4))
                views.setOnClickPendingIntent(R.id.btn_prev, actionPendingIntent(ctx, ACTION_PREV, 5))
            }

            manager.updateAppWidget(widgetId, views)
        }

        private fun formatRemaining(ms: Long): String {
            val mins = ms / 60_000
            val hours = mins / 60
            val days = hours / 24
            return when {
                days >= 1 -> "$days ngày ${hours % 24} giờ"
                hours >= 1 -> "$hours giờ ${mins % 60} phút"
                else -> "${maxOf(1L, mins)} phút"
            }
        }
    }

    override fun onUpdate(context: Context, appWidgetManager: AppWidgetManager, appWidgetIds: IntArray) {
        if (VocabRepository.isRevealed(context)) {
            VocabRepository.nextWord(context)
        }
        appWidgetIds.forEach { updateWidget(context, appWidgetManager, it) }
    }

    override fun onReceive(context: Context, intent: Intent) {
        super.onReceive(context, intent)
        when (intent.action) {
            ACTION_REVEAL -> {
                VocabRepository.setRevealed(context, true)
                updateAllWidgets(context)
            }
            ACTION_MASTERED -> {
                VocabRepository.markMastered(context)
                updateAllWidgets(context)
            }
            ACTION_FORGOT -> {
                VocabRepository.markForgotten(context)
                updateAllWidgets(context)
            }
            ACTION_NEXT -> {
                VocabRepository.nextWord(context)
                updateAllWidgets(context)
            }
            ACTION_PREV -> {
                VocabRepository.prevWord(context)
                updateAllWidgets(context)
            }
            ACTION_NEW_ROUND -> {
                VocabRepository.forceNewRound(context)
                updateAllWidgets(context)
            }
        }
    }
}
""",

    "app/src/main/java/com/example/hskwidget/MainActivity.kt": r"""package com.example.hskwidget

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
"""
}

def main():
    for rel_path, content in FILES.items():
        full_path = os.path.join(ROOT, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content.lstrip("\n"))
    print(f"✅ Đã tạo xong toàn bộ project tại thư mục: {os.path.abspath(ROOT)}")
    print("👉 Bây giờ hãy mở thư mục HSKLocketWidget, chọn tất cả bên trong (Ctrl+A) và kéo thả lên GitHub!")

if __name__ == "__main__":
    main()