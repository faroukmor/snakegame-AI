import os
import json

# Important on Windows: torch must be imported before PyQt5 (DLL conflict / WinError 1114)
import torch

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QFrame, QMessageBox, QButtonGroup,
    QGraphicsDropShadowEffect, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont
from game import SPEED

MODEL_FOLDER = './model'
CONFIG_FILE = 'last_config.json'


STYLE = """
QDialog {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #050814, stop:0.5 #0b1226, stop:1 #121c3a);
}
QLabel {
    background: transparent;
    color: #e2e8f0;
}
QFrame#card {
    background-color: rgba(20, 30, 56, 235);
    border: 1px solid #24365e;
    border-radius: 14px;
}
QLabel#cardTitle {
    color: #7dd3fc;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
}
QPushButton#optionButton {
    background-color: #0f1a33;
    color: #dbeafe;
    border: 1px solid #263a63;
    border-radius: 10px;
    padding: 10px 18px;
    text-align: right;
    font-size: 13px;
    font-weight: 600;
}
QPushButton#optionButton:hover {
    background-color: #16264a;
    border-color: #3b82f6;
}
QPushButton#optionButton:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #22d3ee, stop:1 #34f5c5);
    color: #04121f;
    border: 1px solid #67e8f9;
}
QComboBox {
    background-color: #0f1a33;
    color: #e2e8f0;
    border: 1px solid #263a63;
    border-radius: 8px;
    padding: 7px 12px;
    font-size: 12px;
}
QComboBox:hover {
    border-color: #3b82f6;
}
QComboBox QAbstractItemView {
    background-color: #101a36;
    color: #e2e8f0;
    border: 1px solid #263a63;
    selection-background-color: #22d3ee;
    selection-color: #04121f;
    outline: 0;
}
QPushButton#smallButton {
    background-color: #1d4ed8;
    color: #eff6ff;
    font-weight: 700;
    border-radius: 8px;
    font-size: 11px;
    border: 1px solid #3b82f6;
}
QPushButton#smallButton:hover {
    background-color: #2563eb;
}
QPushButton#startButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #34f5c5, stop:1 #0ea5a5);
    color: #04121f;
    font-size: 15px;
    font-weight: 800;
    border-radius: 12px;
    border: 1px solid #6ee7d8;
}
QPushButton#startButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #5ff7d4, stop:1 #14b8b8);
}
QPushButton#startButton:pressed {
    background: #0d9488;
}
QPushButton#exitButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #fb7185, stop:1 #be123c);
    color: #ffffff;
    font-size: 15px;
    font-weight: 700;
    border-radius: 12px;
    border: 1px solid #fda4af;
}
QPushButton#exitButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #fda4af, stop:1 #e11d48);
}
QPushButton#exitButton:pressed {
    background: #9f1239;
}
"""


def _add_glow(widget, color, blur=28):
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setColor(QColor(color))
    effect.setOffset(0, 0)
    widget.setGraphicsEffect(effect)


class StartMenu(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Snake AI")
        self.setFixedSize(560, 730)
        self.setStyleSheet(STYLE)
        self.setFont(QFont("Segoe UI", 10))

        self.result = None
        self.last_config = self._load_config()

        self._build_ui()
        self._toggle_model()

    def _load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_config(self, mode, model_name, speed):
        config = {
            'mode': mode,
            'model': model_name,
            'speed': speed
        }
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(34, 28, 34, 24)
        layout.setSpacing(16)

        # ---------- Header ----------
        header = QFrame()
        header.setStyleSheet("QFrame { background: transparent; border: none; }")
        header_layout = QVBoxLayout(header)
        header_layout.setSpacing(2)
        header_layout.setAlignment(Qt.AlignCenter)

        title_row = QHBoxLayout()
        title_row.setSpacing(12)
        title_row.setAlignment(Qt.AlignCenter)

        lbl_snake = QLabel("SNAKE")
        lbl_snake.setStyleSheet(
            "color: #22d3ee; font-size: 50px; font-weight: 900; "
            "letter-spacing: 4px;"
        )
        _add_glow(lbl_snake, QColor(34, 211, 238, 200), 38)

        lbl_ai = QLabel("AI")
        lbl_ai.setStyleSheet(
            "color: #34f5c5; font-size: 50px; font-weight: 900; "
            "letter-spacing: 4px;"
        )
        _add_glow(lbl_ai, QColor(52, 245, 197, 200), 38)

        title_row.addWidget(lbl_snake)
        title_row.addWidget(lbl_ai)

        lbl_sub = QLabel("درّب ذكاءً اصطناعياً على لعب الثعبان")
        lbl_sub.setStyleSheet(
            "color: #94a3b8; font-size: 13px; font-weight: 500;"
        )
        lbl_sub.setAlignment(Qt.AlignCenter)

        header_layout.addLayout(title_row)
        header_layout.addWidget(lbl_sub)
        layout.addWidget(header)

        # ---------- Mode ----------
        mode_card = self._create_card("نمط التشغيل")
        self.mode_group = QButtonGroup(self)
        self.mode_group.setExclusive(True)

        last_mode = self.last_config.get('mode', 'new')
        if last_mode not in ('new', 'continue'):
            last_mode = 'new'

        self.btn_new = self._create_option_button(
            "تدريب جديد", "new", default=(last_mode == 'new')
        )
        self.btn_cont = self._create_option_button(
            "استكمال نموذج محفوظ", "continue", default=(last_mode == 'continue')
        )
        self.btn_cont.setObjectName("optionButton")

        self.mode_group.addButton(self.btn_new)
        self.mode_group.addButton(self.btn_cont)

        mode_card.layout().addWidget(self.btn_new)
        mode_card.layout().addWidget(self.btn_cont)
        layout.addWidget(mode_card)

        # ---------- Saved model ----------
        self.model_card = self._create_card("النموذج المحفوظ")

        model_row = QHBoxLayout()
        model_row.setSpacing(10)

        self.model_combo = QComboBox()
        self.model_combo.setMinimumWidth(240)
        self._refresh_models()

        btn_refresh = QPushButton("تحديث")
        btn_refresh.setObjectName("smallButton")
        btn_refresh.setFixedSize(74, 36)
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.clicked.connect(self._refresh_models)

        model_row.addWidget(self.model_combo)
        model_row.addWidget(btn_refresh)
        model_row.addStretch()

        self.model_card.layout().addLayout(model_row)
        layout.addWidget(self.model_card)

        # ---------- Speed ----------
        speed_card = self._create_card("سرعة التدريب")
        self.speed_group = QButtonGroup(self)
        self.speed_group.setExclusive(True)

        last_speed = self.last_config.get('speed', 'normal')
        if last_speed not in ('normal', 'fast'):
            last_speed = 'normal'

        self.btn_normal = self._create_option_button(
            "عادي  ·  راقب حركة الثعبان", "normal", default=(last_speed == 'normal')
        )
        self.btn_fast = self._create_option_button(
            "سريع  ·  تدريب أسرع بكثير", "fast", default=(last_speed == 'fast')
        )

        self.speed_group.addButton(self.btn_normal)
        self.speed_group.addButton(self.btn_fast)

        speed_card.layout().addWidget(self.btn_normal)
        speed_card.layout().addWidget(self.btn_fast)
        layout.addWidget(speed_card)

        layout.addStretch(1)

        # ---------- Action buttons ----------
        btn_frame = QFrame()
        btn_frame.setStyleSheet("QFrame { background: transparent; border: none; }")
        btn_layout = QHBoxLayout(btn_frame)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.setSpacing(14)

        self.btn_start = QPushButton("▶   بدء التدريب")
        self.btn_start.setObjectName("startButton")
        self.btn_start.setFixedHeight(54)
        self.btn_start.setCursor(Qt.PointingHandCursor)
        self.btn_start.clicked.connect(self._start)
        _add_glow(self.btn_start, QColor(52, 245, 197, 120), 26)

        self.btn_exit = QPushButton("✕   إنهاء")
        self.btn_exit.setObjectName("exitButton")
        self.btn_exit.setFixedHeight(54)
        self.btn_exit.setCursor(Qt.PointingHandCursor)
        self.btn_exit.clicked.connect(self._exit)

        btn_layout.addWidget(self.btn_start, 3)
        btn_layout.addWidget(self.btn_exit, 2)
        layout.addWidget(btn_frame)

        # ---------- Hint ----------
        lbl_hint = QLabel("تُحفظ إعداداتك تلقائياً للجلسة القادمة")
        lbl_hint.setStyleSheet("color: #475569; font-size: 10px;")
        lbl_hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_hint)

    def _create_card(self, title):
        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 12, 16, 14)
        card_layout.setSpacing(8)

        lbl_title = QLabel(title)
        lbl_title.setObjectName("cardTitle")
        card_layout.addWidget(lbl_title)

        return card

    def _create_option_button(self, text, value, default=False):
        btn = QPushButton(text)
        btn.setObjectName("optionButton")
        btn.setCheckable(True)
        btn.setFixedHeight(44)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setProperty("value", value)
        if default:
            btn.setChecked(True)
        btn.toggled.connect(self._on_option_toggled)
        return btn

    def _on_option_toggled(self, checked):
        if checked:
            self._toggle_model()

    def _toggle_model(self):
        if not hasattr(self, 'model_combo') or not hasattr(self, 'model_card'):
            return
        checked = self.mode_group.checkedButton()
        if checked is None:
            return
        state = checked.property("value") == "continue"
        self.model_combo.setEnabled(state)
        self.model_card.setVisible(state)

    def _refresh_models(self):
        if not os.path.exists(MODEL_FOLDER):
            models = []
        else:
            models = [f for f in os.listdir(MODEL_FOLDER) if f.endswith('.pth')]
        self.model_combo.clear()
        self.model_combo.addItems(models)
        if models:
            last_model = self.last_config.get('model', '')
            if last_model in models:
                self.model_combo.setCurrentText(last_model)
            else:
                self.model_combo.setCurrentIndex(0)

    def _start(self):
        mode = self.mode_group.checkedButton().property("value")
        speed = self.speed_group.checkedButton().property("value")
        game_speed = SPEED if speed == "normal" else 1

        load_existing = False
        model_path = None
        model_name = ""

        if mode == "continue":
            selected = self.model_combo.currentText()
            if selected:
                load_existing = True
                model_path = os.path.join(MODEL_FOLDER, selected)
                model_name = selected
            else:
                QMessageBox.warning(self, "تنبيه", "يرجى اختيار نموذج محفوظ أولاً")
                return

        self._save_config(mode, model_name, speed)

        self.result = {
            'load_existing': load_existing,
            'model_path': model_path,
            'game_speed': game_speed,
        }
        self.accept()

    def _exit(self):
        self.result = 'exit'
        self.reject()

    def show(self):
        return self.exec_()