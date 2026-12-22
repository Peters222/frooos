import subprocess
import sys
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QGridLayout, QLabel, QPushButton, QVBoxLayout, QWidget

try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    HAS_PYGAME = False

GAMES = [
    ("Scrap Mechanic", "387990"),
    ("Sons of The Forest", "1326470"),
    ("Derail Valley", "588030"),
]

TURQUOISE = "#00d4c8"
TURQUOISE_DIM = "#0b6b66"
BG_DARK = "#090d10"
CARD_BG = "#11181d"


class FrooLauncher(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Froo Launcher")
        self.setStyleSheet(f"background-color: {BG_DARK}; color: #e8f8f7; font-family: sans-serif;")
        self.showFullScreen()

        self.buttons: list[QPushButton] = []
        self.focus_index = 0
        self.cols = 3
        self._cooldown = 0

        layout = QVBoxLayout(self)
        header = QLabel("FROO OS  •  FROO LAUNCHER")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet(f"font-size: 34px; font-weight: 800; letter-spacing: 3px; color: {TURQUOISE}; margin: 22px;")
        layout.addWidget(header)

        grid = QGridLayout()
        grid.setSpacing(22)
        for i, (name, app_id) in enumerate(GAMES):
            btn = QPushButton(f"{name}\nID: {app_id}")
            btn.setMinimumSize(310, 150)
            btn.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            btn.setStyleSheet(
                f"QPushButton {{ background-color: {CARD_BG}; color: #e8f8f7; border: 2px solid {TURQUOISE_DIM}; border-radius: 14px; font-size: 22px; font-weight: 600; }}"
                f"QPushButton:focus, QPushButton:hover {{ background-color: #0d2626; border: 3px solid {TURQUOISE}; color: #ffffff; }}"
            )
            btn.clicked.connect(lambda checked, aid=app_id: self.launch_game(aid))
            grid.addWidget(btn, i // self.cols, i % self.cols)
            self.buttons.append(btn)
        layout.addLayout(grid)

        power_btn = QPushButton("Wyłącz Froo OS")
        power_btn.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        power_btn.setStyleSheet(
            f"QPushButton {{ background-color: #14191d; color: {TURQUOISE}; border: 2px solid {TURQUOISE_DIM}; padding: 14px 28px; font-size: 18px; border-radius: 10px; }}"
            f"QPushButton:focus, QPushButton:hover {{ background-color: {TURQUOISE}; color: {BG_DARK}; font-weight: 700; }}"
        )
        power_btn.clicked.connect(lambda: subprocess.run(["systemctl", "poweroff"]))
        layout.addWidget(power_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        self.buttons.append(power_btn)

        if self.buttons:
            self.buttons[0].setFocus()

        self.joystick = None
        if HAS_PYGAME:
            pygame.init()
            pygame.joystick.init()
            self._init_gamepad()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._poll_gamepad)
        self.timer.start(50)

    def _init_gamepad(self):
        if pygame.joystick.get_count() > 0:
            self.joystick = pygame.joystick.Joystick(0)
            self.joystick.init()

    def _move(self, delta: int):
        self.focus_index = (self.focus_index + delta) % len(self.buttons)
        self.buttons[self.focus_index].setFocus()

    def _poll_gamepad(self):
        if not HAS_PYGAME:
            return
        pygame.event.pump()
        if self.joystick is None or not self.joystick.get_init():
            self._init_gamepad()
            return
        if self._cooldown > 0:
            self._cooldown -= 1
            return

        if self.joystick.get_numhats() > 0:
            hx, hy = self.joystick.get_hat(0)
            if hx != 0:
                self._move(1 if hx > 0 else -1); self._cooldown = 3; return
            if hy != 0:
                self._move(-self.cols if hy > 0 else self.cols); self._cooldown = 3; return

        if self.joystick.get_numaxes() >= 2:
            ax, ay = self.joystick.get_axis(0), self.joystick.get_axis(1)
            if abs(ax) > 0.65:
                self._move(1 if ax > 0 else -1); self._cooldown = 4; return
            if abs(ay) > 0.65:
                self._move(self.cols if ay > 0 else -self.cols); self._cooldown = 4; return

        if self.joystick.get_numbuttons() > 0 and self.joystick.get_button(0):
            self.buttons[self.focus_index].click()
            self._cooldown = 6

    def launch_game(self, app_id: str):
        subprocess.Popen(["xdg-open", f"steam://rungameid/{app_id}"])


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = FrooLauncher()
    win.show()
    sys.exit(app.exec())
