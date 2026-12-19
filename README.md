# Snake AI

A Snake game with an AI agent that learns to play on its own using reinforcement learning. The agent is trained with Deep Q-Learning in PyTorch, and the game runs in a PyQt5 desktop interface.

## Credits

The base Snake game comes from the freeCodeCamp.org tutorial video **"Python + PyTorch + Pygame Reinforcement Learning – Train an AI to Play Snake"**. The original project is available at [patrickloeber/snake-ai-pytorch](https://github.com/patrickloeber/snake-ai-pytorch).

The game's appearance was redesigned and the PyQt5 interface was added with AI assistance. This includes the start menu, the training window, the dark theme, the save dialog, and the model selection screen.

## Features

- Snake game rendered with PyQt5, including a gradient background, a color-graded snake, glowing food, and a subtle grid.
- AI agent trained with Deep Q-Learning (DQN) using PyTorch.
- Start menu with the following options:
  - Start a new training session from scratch.
  - Continue training from a saved model (`.pth`), with a model picker.
  - Choose a training speed: Normal (watch the snake move) or Fast (much faster training).
- Save the current model under any name and location from the File menu.
- Live plot of scores and mean scores using Matplotlib.
- Remembers the last session settings (mode, model, speed) in `last_config.json`.
- Automatically saves the best model whenever a new high score is reached.

## Project Structure

```
snakegame-AI/
├── main.py           # Entry point (QApplication and wiring the UI to training)
├── ui.py             # Start menu (StartMenu) built with PyQt5
├── trainer.py        # Training window (TrainerWindow), QTimer, and File menu
├── agent.py          # AI agent: state, action, memory, and training
├── model.py          # Neural network (Linear_QNet) and QTrainer with save/load
├── game.py           # Snake game (PyQt5 QWidget with custom QPainter rendering)
├── helper.py         # Live score plot (Matplotlib with the QtAgg backend)
├── last_config.json  # Generated automatically to store the last settings
├── model/            # Saved models (.pth)
├── LICENSE
└── README.md
```

## Requirements

- Python 3.11 or newer (tested on Python 3.14)
- Required libraries:

```bash
pip install torch numpy matplotlib PyQt5
```

Note for Windows: `torch` must be imported before `PyQt5`, otherwise PyTorch may fail to load `c10.dll` and raise `WinError 1114`. This is already handled in `main.py`, `ui.py`, and `trainer.py`.

## Usage

```bash
python main.py
```

1. The start menu appears. Choose the mode: New training or Continue from a saved model.
2. If you choose to continue, select a model from the list of `.pth` files in the `model/` folder.
3. Choose the training speed: Normal or Fast.
4. Click Start Training to open the game window and begin training.
5. From the File menu inside the training window, you can save the model under a custom name or exit training.

## How It Works

- State: 11 binary values that describe the dangers around the head, the current movement direction, and the food location.
- Neural network: a small linear network (11 to 256 to 3) that outputs three movement options: straight, right, and left.
- Learning: Deep Q-Learning with the following setup:
  - Experience replay memory with `MAX_MEMORY = 100_000`.
  - Short-term training after every step, and long-term training with `BATCH_SIZE = 1000` at the end of each game.
  - Epsilon-Greedy exploration that decreases as the number of games grows.
  - A reward of `+10` for eating food and `-10` for a collision.

## License

This project is licensed under the terms of the [LICENSE](LICENSE) file.
