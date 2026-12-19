import random
import numpy as np
from enum import Enum
from collections import namedtuple
from PyQt5.QtWidgets import QWidget
from PyQt5.QtGui import (
    QPainter, QColor, QFont, QBrush, QPen,
    QLinearGradient, QRadialGradient
)
from PyQt5.QtCore import Qt, QPointF, QRectF

class Direction(Enum):
    RIGHT = 1
    LEFT = 2
    UP = 3
    DOWN = 4

Point = namedtuple('Point', 'x, y')

BLOCK_SIZE = 20
SPEED = 40


class SnakeGameAI(QWidget):

    def __init__(self, w=640, h=480):
        super().__init__()
        self.w = w
        self.h = h
        self.setFixedSize(w, h)
        self.setWindowTitle("Snake AI")
        self.reset()

    def reset(self):
        self.direction = Direction.RIGHT
        self.head = Point(
            self.w // 2,
            self.h // 2
        )
        self.snake = [
            self.head,
            Point(self.head.x - BLOCK_SIZE, self.head.y),
            Point(self.head.x - 2 * BLOCK_SIZE, self.head.y)
        ]
        self.score = 0
        self.food = None
        self._place_food()
        self.frame_iteration = 0

    def _place_food(self):
        x = random.randint(
            0,
            (self.w - BLOCK_SIZE) // BLOCK_SIZE
        ) * BLOCK_SIZE

        y = random.randint(
            0,
            (self.h - BLOCK_SIZE) // BLOCK_SIZE
        ) * BLOCK_SIZE

        self.food = Point(x, y)

        if self.food in self.snake:
            self._place_food()

    def play_step(self, action):
        self.frame_iteration += 1

        self._move(action)
        self.snake.insert(0, self.head)

        reward = 0
        game_over = False

        if (
            self.is_collision()
            or self.frame_iteration > 100 * len(self.snake)
        ):
            game_over = True
            reward = -10
            return reward, game_over, self.score

        if self.head == self.food:
            self.score += 1
            reward = 10
            self._place_food()
        else:
            self.snake.pop()

        self.update()  # Trigger repaint

        return reward, game_over, self.score

    def is_collision(self, pt=None):
        if pt is None:
            pt = self.head

        if (
            pt.x > self.w - BLOCK_SIZE
            or pt.x < 0
            or pt.y > self.h - BLOCK_SIZE
            or pt.y < 0
        ):
            return True

        if pt in self.snake[1:]:
            return True

        return False

    # ---------- Rendering ----------

    @staticmethod
    def _lerp_color(c1, c2, t):
        t = max(0.0, min(1.0, t))
        return QColor(
            int(c1.red() + (c2.red() - c1.red()) * t),
            int(c1.green() + (c2.green() - c1.green()) * t),
            int(c1.blue() + (c2.blue() - c1.blue()) * t),
        )

    def _draw_eyes(self, painter, pt):
        cx = pt.x + BLOCK_SIZE / 2
        cy = pt.y + BLOCK_SIZE / 2

        if self.direction == Direction.RIGHT:
            fx, fy = 1.0, 0.0
        elif self.direction == Direction.LEFT:
            fx, fy = -1.0, 0.0
        elif self.direction == Direction.UP:
            fx, fy = 0.0, -1.0
        else:
            fx, fy = 0.0, 1.0

        sx, sy = -fy, fx  # perpendicular

        for side in (-1.0, 1.0):
            ex = cx + fx * 4.0 + sx * 4.2 * side
            ey = cy + fy * 4.0 + sy * 4.2 * side

            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor("#ffffff"))
            painter.drawEllipse(QPointF(ex, ey), 2.6, 2.6)

            painter.setBrush(QColor("#06121f"))
            painter.drawEllipse(
                QPointF(ex + fx * 0.9, ey + fy * 0.9), 1.3, 1.3
            )

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        # Gradient background
        bg_gradient = QLinearGradient(0, 0, self.w, self.h)
        bg_gradient.setColorAt(0.0, QColor("#070d1c"))
        bg_gradient.setColorAt(0.55, QColor("#0b1428"))
        bg_gradient.setColorAt(1.0, QColor("#111c3a"))
        painter.fillRect(self.rect(), QBrush(bg_gradient))

        # Subtle grid
        painter.setPen(QPen(QColor(255, 255, 255, 10), 1))
        for x in range(0, self.w + 1, BLOCK_SIZE):
            painter.drawLine(x, 0, x, self.h)
        for y in range(0, self.h + 1, BLOCK_SIZE):
            painter.drawLine(0, y, self.w, y)

        # Food with glow
        food_cx = self.food.x + BLOCK_SIZE / 2
        food_cy = self.food.y + BLOCK_SIZE / 2

        glow = QRadialGradient(food_cx, food_cy, BLOCK_SIZE * 1.1)
        glow.setColorAt(0.0, QColor(255, 99, 132, 135))
        glow.setColorAt(0.55, QColor(255, 99, 132, 45))
        glow.setColorAt(1.0, QColor(255, 99, 132, 0))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(glow))
        painter.drawEllipse(
            QPointF(food_cx, food_cy), BLOCK_SIZE * 1.05, BLOCK_SIZE * 1.05
        )

        food_gradient = QRadialGradient(
            food_cx - 3, food_cy - 4, BLOCK_SIZE * 0.55
        )
        food_gradient.setColorAt(0.0, QColor("#ffb3c1"))
        food_gradient.setColorAt(0.45, QColor("#fb7185"))
        food_gradient.setColorAt(1.0, QColor("#e11d48"))
        painter.setBrush(QBrush(food_gradient))
        painter.drawEllipse(
            QPointF(food_cx, food_cy), BLOCK_SIZE * 0.34, BLOCK_SIZE * 0.34
        )

        # Highlight
        painter.setBrush(QColor(255, 255, 255, 190))
        painter.drawEllipse(QPointF(food_cx - 4.0, food_cy - 4.0), 2.2, 2.2)

        # Snake from tail to head
        total = len(self.snake)
        head_color = QColor("#34f5c5")
        tail_color = QColor("#2563eb")

        for reversed_index, pt in enumerate(reversed(self.snake)):
            index = total - 1 - reversed_index  # 0 = head
            ratio = index / max(1, total - 1) if total > 1 else 0.0
            color = self._lerp_color(head_color, tail_color, ratio)
            is_head = index == 0

            if is_head:
                head_glow = QRadialGradient(
                    pt.x + BLOCK_SIZE / 2,
                    pt.y + BLOCK_SIZE / 2,
                    BLOCK_SIZE * 1.15
                )
                head_glow.setColorAt(0.0, QColor(52, 245, 197, 95))
                head_glow.setColorAt(1.0, QColor(52, 245, 197, 0))
                painter.setPen(Qt.NoPen)
                painter.setBrush(QBrush(head_glow))
                painter.drawEllipse(
                    QPointF(pt.x + BLOCK_SIZE / 2, pt.y + BLOCK_SIZE / 2),
                    BLOCK_SIZE * 0.95, BLOCK_SIZE * 0.95
                )

            margin = 1.6 if is_head else 2.2
            rect = QRectF(
                pt.x + margin,
                pt.y + margin,
                BLOCK_SIZE - margin * 2,
                BLOCK_SIZE - margin * 2
            )

            painter.setPen(
                QPen(QColor(255, 255, 255, 40 if is_head else 20), 1)
            )
            painter.setBrush(color)
            painter.drawRoundedRect(rect, 5.5, 5.5)

            # Inner highlight
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(255, 255, 255, 50 if is_head else 25))
            painter.drawRoundedRect(rect.adjusted(3, 3, -3, -3), 3.5, 3.5)

            if is_head:
                self._draw_eyes(painter, pt)

        # Score pill
        pill_rect = QRectF(14, 12, 150, 34)
        painter.setPen(QPen(QColor(52, 245, 197, 140), 1.2))
        painter.setBrush(QColor(9, 17, 36, 215))
        painter.drawRoundedRect(pill_rect, 17, 17)
        painter.setPen(QColor("#e2e8f0"))
        painter.setFont(QFont("Segoe UI", 12, QFont.Bold))
        painter.drawText(pill_rect, Qt.AlignCenter, f"SCORE   {self.score}")

    def _move(self, action):
        clock_wise = [
            Direction.RIGHT,
            Direction.DOWN,
            Direction.LEFT,
            Direction.UP
        ]

        idx = clock_wise.index(self.direction)

        if np.array_equal(action, [1, 0, 0]):
            new_dir = clock_wise[idx]

        elif np.array_equal(action, [0, 1, 0]):
            next_idx = (idx + 1) % 4
            new_dir = clock_wise[next_idx]

        else:
            next_idx = (idx - 1) % 4
            new_dir = clock_wise[next_idx]

        self.direction = new_dir

        x = self.head.x
        y = self.head.y

        if self.direction == Direction.RIGHT:
            x += BLOCK_SIZE

        elif self.direction == Direction.LEFT:
            x -= BLOCK_SIZE

        elif self.direction == Direction.DOWN:
            y += BLOCK_SIZE

        elif self.direction == Direction.UP:
            y -= BLOCK_SIZE

        self.head = Point(x, y)