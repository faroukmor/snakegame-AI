# snakegame-AI 🐍

A Snake game with an AI agent that learns to play on its own using **Reinforcement Learning**, powered by a **PyTorch** neural network and a modern **PyQt5** graphical interface.

---

## 📌 Credits & Attribution

- **Base project (the Snake game):** Taken from the popular **freeCodeCamp.org** tutorial video:
  > **Python + PyTorch + Pygame Reinforcement Learning – Train an AI to Play Snake**
  
  Original repository: [patrickloeber/snake-ai-pytorch](https://github.com/patrickloeber/snake-ai-pytorch)
- **Modifications & Graphical Interface:** The game's appearance was redesigned and a **PyQt5 graphical interface** was added using **AI (Artificial Intelligence)** — including the modern start menu, training window, dark theme, save dialog, and model selection screen.

---

## ✨ Features

- 🎮 **Snake game** with a PyQt5 interface and a modern design (dark background, gradient snake, glowing food, subtle grid).
- 🧠 **AI agent** that learns via Deep Q-Learning (DQN) using PyTorch.
- 🚀 **Beautiful start menu** that lets you:
  - Start a new training session from scratch.
  - Continue training from a saved model (`.pth`) with a model picker.
  - Choose training speed: **Normal** (watch the snake move) or **Fast** (much faster training).
- 💾 **Save model** under any name and location from the "File → Save Model As..." menu.
- 📈 **Live plot** of scores and mean scores (Matplotlib) with matching colors.
- 🔁 **Remembers settings** from the last session (mode, model, speed) in `last_config.json`.
- 🏆 **Auto-save** for the best model (`Record`) whenever a new high score is reached.

---

## 🗂️ Project Structure

```
snakegame-AI/
├── main.py          # Entry point (QApplication + wiring UI to training)
├── ui.py            # Start menu (StartMenu) with modern PyQt5 design
├── trainer.py       # Training window (TrainerWindow) + QTimer + File menu
├── agent.py         # AI agent (Agent): state, action, memory, training
├── model.py         # Neural network (Linear_QNet) + QTrainer + save/load
├── game.py          # Snake game (PyQt5 QWidget + custom QPainter rendering)
├── helper.py        # Live score plot (Matplotlib QtAgg)
├── last_config.json # Auto-generated to remember last session settings
├── model/           # Saved models folder (.pth)
├── LICENSE
└── README.md
```

---

## ⚙️ Requirements & Installation

- **Python:** 3.14 (tested) or 3.11+
- **Libraries:**

```bash
pip install torch numpy matplotlib PyQt5
```

> **Important note on Windows:** `torch` must be imported **before** `PyQt5` in the code to avoid the `c10.dll` loading error (`WinError 1114`). This is already handled in `main.py`, `ui.py`, and `trainer.py`.

---

## ▶️ Usage

```bash
python main.py
```

1. The start menu appears: choose the **mode** (New training / Continue from saved model).
2. If you choose to continue, pick a model from the list (`.pth` files inside `model/`).
3. Choose the **training speed** (Normal / Fast).
4. Click **▶ Start Training** to open the game window and begin training.
5. From the **File** menu inside the training window you can save the model under a custom name or exit training.

---

## 🧠 How the AI Works

- **State:** 11 binary values describing dangers around the head, current move direction, and food location.
- **Neural Network:** A simple linear network (11 → 256 → 3) outputting 3 movement options (straight, right, left).
- **Learning:** Deep Q-Learning with:
  - Experience replay memory `MAX_MEMORY = 100_000`.
  - Short-term training after every step, and long-term training with `BATCH_SIZE = 1000` at the end of each game.
  - Epsilon-Greedy exploration that decreases with the number of games.
  - Reward `+10` for eating food and `-10` for collision.

---

## 📄 License

This project is licensed under the terms of the [LICENSE](LICENSE) file.
