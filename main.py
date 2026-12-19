import sys

# Important on Windows: import torch before PyQt5.
# If PyQt5 is imported first, PyTorch fails to load c10.dll (WinError 1114).
import torch

from PyQt5.QtWidgets import QApplication, QDialog
from ui import StartMenu
from trainer import TrainerWindow


def train():
    app = QApplication(sys.argv)

    menu = StartMenu()
    result = menu.show()  # exec_() blocks until dialog closes

    if result == QDialog.Rejected or menu.result == 'exit' or menu.result is None:
        return

    trainer = TrainerWindow(
        load_existing=menu.result['load_existing'],
        model_path=menu.result['model_path'],
        game_speed=menu.result['game_speed']
    )
    trainer.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    train()