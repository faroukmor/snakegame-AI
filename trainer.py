import os

# Important on Windows: torch must be imported before PyQt5 (DLL conflict / WinError 1114)
import torch

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFrame, QLabel, QHBoxLayout,
    QMenuBar, QFileDialog, QMessageBox
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont

from game import SnakeGameAI, SPEED
from agent import Agent

MODEL_FOLDER = './model'

STYLE = """
QDialog {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #050814, stop:0.5 #0b1226, stop:1 #121c3a);
}
QMenuBar {
    background: transparent;
    color: #cbd5e1;
    padding: 2px;
    font-size: 12px;
}
QMenuBar::item {
    padding: 6px 12px;
    border-radius: 6px;
    background: transparent;
}
QMenuBar::item:selected {
    background: #16264a;
    color: #67e8f9;
}
QMenu {
    background-color: #0f1a33;
    color: #e2e8f0;
    border: 1px solid #263a63;
    padding: 6px;
    font-size: 12px;
}
QMenu::item {
    padding: 8px 26px;
    border-radius: 6px;
}
QMenu::item:selected {
    background-color: #22d3ee;
    color: #04121f;
}
QMenu::separator {
    height: 1px;
    background: #263a63;
    margin: 5px 8px;
}
QLabel#pill {
    background-color: rgba(15, 26, 51, 235);
    border: 1px solid #263a63;
    border-radius: 15px;
    padding: 8px 18px;
    color: #e2e8f0;
    font-size: 13px;
    font-weight: 600;
}
QLabel#pillGreen {
    background-color: rgba(10, 40, 42, 235);
    border: 1px solid #1e7f70;
    border-radius: 15px;
    padding: 8px 18px;
    color: #34f5c5;
    font-size: 13px;
    font-weight: 700;
}
"""


class TrainerWindow(QDialog):
    def __init__(self, load_existing=False, model_path=None, game_speed=SPEED):
        super().__init__()
        self.setWindowTitle("Snake AI — التدريب")
        self.setFixedSize(700, 650)
        self.setStyleSheet(STYLE)
        self.setFont(QFont("Segoe UI", 10))

        self.plot_scores = []
        self.plot_mean_scores = []
        self.total_score = 0
        self.record = 0

        self.agent = Agent(load_existing=load_existing, model_path=model_path)
        self.game = SnakeGameAI()
        self.game_speed = game_speed

        self._setup_ui()
        self._setup_menu()
        self._start_timer()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 14, 28, 22)
        layout.setSpacing(12)

        # Top menu bar
        self.menubar = QMenuBar(self)
        layout.addWidget(self.menubar)

        # Game widget
        layout.addWidget(self.game, 0, Qt.AlignHCenter)

        # Training info bar
        info_frame = QFrame()
        info_frame.setStyleSheet("QFrame { background: transparent; border: none; }")
        info_layout = QHBoxLayout(info_frame)
        info_layout.setContentsMargins(2, 2, 2, 2)
        info_layout.setSpacing(12)

        self.lbl_game = QLabel("GAME    0")
        self.lbl_game.setObjectName("pill")

        self.lbl_score = QLabel("SCORE    0")
        self.lbl_score.setObjectName("pill")

        self.lbl_record = QLabel("RECORD    0")
        self.lbl_record.setObjectName("pillGreen")

        info_layout.addWidget(self.lbl_game)
        info_layout.addStretch(1)
        info_layout.addWidget(self.lbl_score)
        info_layout.addWidget(self.lbl_record)
        layout.addWidget(info_frame)

    def _setup_menu(self):
        file_menu = self.menubar.addMenu("ملف")

        action_save = file_menu.addAction("احفظ النموذج باسم...")
        action_save.triggered.connect(self._save_model_as)

        file_menu.addSeparator()

        action_exit = file_menu.addAction("إنهاء التدريب")
        action_exit.triggered.connect(self._exit)

    def _save_model_as(self):
        os.makedirs(MODEL_FOLDER, exist_ok=True)
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "احفظ النموذج باسم",
            os.path.abspath(MODEL_FOLDER),
            "PyTorch Model (*.pth)"
        )
        if file_path:
            if not file_path.lower().endswith('.pth'):
                file_path += '.pth'
            self.agent.model.save(file_path)
            QMessageBox.information(self, "تم الحفظ", f"تم حفظ النموذج في:\n{file_path}")

    def _exit(self):
        reply = QMessageBox.question(
            self,
            "إنهاء",
            "هل تريد إنهاء التدريب وإغلاق اللعبة؟",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.reject()

    def _start_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.step)
        self.timer.start(self.game_speed)

    def step(self):
        state_old = self.agent.get_state(self.game)
        final_move = self.agent.get_action(state_old)
        reward, done, score = self.game.play_step(final_move)
        state_new = self.agent.get_state(self.game)

        self.agent.train_short_memory(state_old, final_move, reward, state_new, done)
        self.agent.remember(state_old, final_move, reward, state_new, done)

        if done:
            self.game.reset()
            self.agent.n_games += 1
            self.agent.train_long_memory()

            if score > self.record:
                self.record = score
                self.agent.model.save()

            self.lbl_game.setText(f"GAME    {self.agent.n_games}")
            self.lbl_score.setText(f"SCORE    {score}")
            self.lbl_record.setText(f"RECORD    {self.record}")

            print('Game', self.agent.n_games, 'Score', score, 'Record:', self.record)

            self.plot_scores.append(score)
            self.total_score += score
            mean_score = self.total_score / self.agent.n_games
            self.plot_mean_scores.append(mean_score)

            try:
                from helper import plot
                plot(self.plot_scores, self.plot_mean_scores)
            except Exception:
                pass