import matplotlib
matplotlib.use("QtAgg")  # Compatible with PyQt5
import matplotlib.pyplot as plt

_figure = None
_axes = None
_line_scores = None
_line_mean = None
_text_scores = None
_text_mean = None


def plot(scores, mean_scores):
    global _figure, _axes, _line_scores, _line_mean, _text_scores, _text_mean

    if _figure is None:
        _figure, _axes = plt.subplots(figsize=(6, 4))
        try:
            _figure.canvas.manager.set_window_title("Snake AI - Training")
        except Exception:
            pass
        _figure.patch.set_facecolor("#0b1428")
        _axes.set_facecolor("#0f1a33")
        _axes.set_title("Training...", color="#e2e8f0", fontweight="bold")
        _axes.set_xlabel("Number of Games", color="#94a3b8")
        _axes.set_ylabel("Score", color="#94a3b8")
        _axes.tick_params(colors="#94a3b8")
        for spine in _axes.spines.values():
            spine.set_color("#263a63")
        _axes.grid(True, color="#1e293b", linewidth=0.6)
        _line_scores, = _axes.plot([], [], label="Score", color="#22d3ee", linewidth=2)
        _line_mean, = _axes.plot([], [], label="Mean Score", color="#34f5c5", linewidth=2)
        _axes.legend(loc="upper left", facecolor="#0f1a33", edgecolor="#263a63", labelcolor="#e2e8f0")
        _text_scores = _axes.text(0, 0, "", color="#22d3ee", fontweight="bold")
        _text_mean = _axes.text(0, 0, "", color="#34f5c5", fontweight="bold")
        _figure.show()

    if not scores:
        return

    xs = list(range(len(scores)))
    _line_scores.set_data(xs, scores)
    _line_mean.set_data(list(range(len(mean_scores))), mean_scores)

    _axes.set_xlim(0, max(1, len(scores) - 1))
    top = max(max(scores), max(mean_scores), 1)
    _axes.set_ylim(0, top * 1.15)

    _text_scores.set_position((xs[-1], scores[-1]))
    _text_scores.set_text(str(scores[-1]))
    _text_mean.set_position((len(mean_scores) - 1, mean_scores[-1]))
    _text_mean.set_text(f"{mean_scores[-1]:.2f}")

    _figure.canvas.draw_idle()
