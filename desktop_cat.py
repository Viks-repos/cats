import math
import os
import random
import sys
import time

from PySide6.QtCore import Qt, QTimer, QPoint, QRect
from PySide6.QtGui import QGuiApplication, QPixmap, QPainter, QCursor, QAction
from PySide6.QtWidgets import QApplication, QWidget, QMenu, QSystemTrayIcon

APP_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(APP_DIR, "assets")
ANIMATION_DIR = os.path.join(ASSET_DIR, "animations")

POSE_FILES = {
    "idle": "idle.png", "blink": "blink.png", "yawn": "yawn.png",
    "sleep": "sleep.png", "play": "play_ball.png", "box": "box_peek.png",
    "eat": "eat.png", "butterfly": "watch_butterfly.png",
    "blanket": "under_blanket.png", "books": "nap_on_books.png",
    "laptop": "laptop.png", "window": "window_watch.png",
    "suitcase": "suitcase.png", "belly": "belly_up.png",
    "bed": "cat_bed.png", "cool": "cool_cat.png",
}

class DesktopCat(QWidget):
    def __init__(self):
        super().__init__()
        flags = (Qt.WindowType.FramelessWindowHint |
                 Qt.WindowType.Tool |
                 Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)

        self.pixmaps = {}
        for key, filename in POSE_FILES.items():
            pix = QPixmap(os.path.join(ASSET_DIR, filename))
            if not pix.isNull():
                self.pixmaps[key] = pix

        self.animations = {}
        for name in ("walk", "jump", "tailwag", "meow"):
            loaded = []
            for i in range(8):
                key = f"{name}_{i:02d}"
                pix = QPixmap(os.path.join(ANIMATION_DIR, key + ".png"))
                if not pix.isNull():
                    self.pixmaps[key] = pix
                    loaded.append(key)
            if len(loaded) == 8:
                self.animations[name] = loaded
        # Ping-pong the tail animation so its loop does not snap from frame 8 to 1.
        if "tailwag" in self.animations:
            f = self.animations["tailwag"]
            self.animations["tailwag_loop"] = f + f[-2:0:-1]

        self.scale = 0.70
        self.pose = "idle"
        self.state = "idle"
        self.facing = 1
        self.x = 220.0
        self.y = 220.0
        self.vx = 0.0
        self.vy = 0.0
        self.state_until = time.monotonic() + 3.0
        self.last_cursor_check = 0.0
        self.frame = 0
        self.drag_offset = None
        self.paused = False

        self.current_animation = None
        self.animation_frames = []
        self.animation_index = 0
        self.animation_fps = 12.0
        self.animation_loop = True
        self.animation_last_tick = time.monotonic()
        self.animation_return_pose = "idle"

        self.set_pose("idle")
        self.move_to_initial_position()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)  # ~60 Hz movement / animation scheduler

        self.tray = None
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = QSystemTrayIcon(self)
            self.tray.setToolTip("Desktop Cat — right-click the cat for options")
            menu = QMenu()
            pause_action = QAction("Pause / Resume", menu)
            pause_action.triggered.connect(self.toggle_pause)
            menu.addAction(pause_action)
            quit_action = QAction("Quit Desktop Cat", menu)
            quit_action.triggered.connect(QApplication.quit)
            menu.addAction(quit_action)
            self.tray.setContextMenu(menu)
            self.tray.show()

    def size_for_pose(self, pose):
        pix = self.pixmaps.get(pose) or self.pixmaps.get("idle")
        if pix is None:
            return 150, 130
        return max(1, int(pix.width() * self.scale)), max(1, int(pix.height() * self.scale))

    def set_pose(self, pose, keep_animation=False):
        if pose not in self.pixmaps:
            pose = "idle"
        if not keep_animation:
            self.current_animation = None
            self.animation_frames = []
        self.pose = pose
        w, h = self.size_for_pose(pose)
        if self.size().width() != w or self.size().height() != h:
            self.resize(w, h)

    def play_animation(self, name, fps=12, loop=True, return_pose="idle"):
        frames = self.animations.get(name)
        if not frames:
            self.set_pose(return_pose)
            return
        self.current_animation = name
        self.animation_frames = frames
        self.animation_index = 0
        self.animation_fps = max(1.0, float(fps))
        self.animation_loop = loop
        self.animation_last_tick = time.monotonic()
        self.animation_return_pose = return_pose
        self.set_pose(frames[0], keep_animation=True)

    def advance_animation(self, now):
        if not self.current_animation or not self.animation_frames:
            return
        interval = 1.0 / self.animation_fps
        if now - self.animation_last_tick < interval:
            return
        # Advance by the number of elapsed frames without accumulating timer drift.
        steps = max(1, int((now - self.animation_last_tick) / interval))
        self.animation_last_tick += steps * interval
        next_index = self.animation_index + steps
        if next_index >= len(self.animation_frames):
            if self.animation_loop:
                next_index %= len(self.animation_frames)
            else:
                self.current_animation = None
                self.animation_frames = []
                self.set_pose(self.animation_return_pose)
                if self.state in ("jump", "meow"):
                    self.state = "idle"
                    self.vx = self.vy = 0.0
                    self.state_until = now + 1.5
                return
        self.animation_index = next_index
        self.set_pose(self.animation_frames[self.animation_index], keep_animation=True)

    def move_to_initial_position(self):
        screen = QGuiApplication.primaryScreen()
        g = screen.availableGeometry() if screen else QRect(0, 0, 1200, 800)
        self.x = g.x() + g.width() * 0.58
        self.y = g.y() + g.height() * 0.68
        self.move(round(self.x), round(self.y))
        self.show()

    def screen_rect(self):
        screen = QGuiApplication.screenAt(self.frameGeometry().center()) or QGuiApplication.primaryScreen()
        return screen.geometry() if screen else QRect(0, 0, 1200, 800)

    def choose(self, state, duration=None):
        self.state = state
        now = time.monotonic()
        self.state_until = now + (duration if duration is not None else random.uniform(2.0, 4.5))

        if state == "idle":
            self.vx = self.vy = 0.0
            self.set_pose(random.choice(["idle", "blink", "window"]))
        elif state == "walk":
            self.vx = self.facing * random.uniform(1.3, 2.2)
            self.vy = random.uniform(-0.15, 0.15)
            self.play_animation("walk", fps=12, loop=True)
        elif state == "run":
            self.vx = self.facing * random.uniform(3.0, 4.4)
            self.vy = random.uniform(-0.2, 0.2)
            self.play_animation("walk", fps=19, loop=True)
        elif state == "chase":
            self.play_animation("walk", fps=16, loop=True)
        elif state == "jump":
            self.vx = self.facing * 0.5
            self.vy = 0.0
            self.play_animation("jump", fps=12, loop=False)
        elif state == "tailwag":
            self.vx = self.vy = 0.0
            self.play_animation("tailwag_loop", fps=8, loop=True)
        elif state == "meow":
            self.vx = self.vy = 0.0
            self.play_animation("meow", fps=10, loop=False)
        elif state == "sleep":
            self.vx = self.vy = 0.0
            self.set_pose(random.choice(["sleep", "bed", "books"]))
            # Settle near the bottom edge, where the taskbar usually sits.
            g = self.screen_rect()
            self.y = float(g.bottom() - self.height() - 4)
            self.x = min(max(self.x, g.left()), g.right() - self.width())
        elif state == "stretch":
            self.vx = self.vy = 0.0
            self.set_pose("yawn")
        elif state == "play":
            self.vx = self.vy = 0.0
            self.set_pose(random.choice(["play", "butterfly", "box", "suitcase"]))
        elif state == "react":
            self.vx = self.vy = 0.0
            self.set_pose(random.choice(["blink", "cool", "belly"]))

    def tick(self):
        if self.paused:
            return
        now = time.monotonic()
        self.frame += 1
        self.advance_animation(now)

        cursor = QCursor.pos()
        center = QPoint(int(self.x + self.width() / 2), int(self.y + self.height() / 2))
        distance = math.hypot(cursor.x() - center.x(), cursor.y() - center.y())

        # Only occasionally react to a nearby cursor, so the pet does not constantly distract.
        if now - self.last_cursor_check > 0.9:
            self.last_cursor_check = now
            if distance < 280 and self.state not in ("sleep", "stretch", "meow", "jump") and random.random() < 0.30:
                self.choose("chase", 2.8)

        if self.state == "chase":
            dx = cursor.x() - (self.x + self.width() / 2)
            dy = cursor.y() - (self.y + self.height() / 2)
            d = max(1.0, math.hypot(dx, dy))
            if d > 42:
                speed = 2.6 if d < 180 else 3.5
                self.vx = dx / d * speed
                self.vy = dy / d * speed
                self.facing = 1 if self.vx >= 0 else -1
            else:
                self.vx = self.vy = 0.0
                if now > self.state_until:
                    self.choose("tailwag", 2.2)

        elif self.state in ("walk", "run"):
            self.facing = 1 if self.vx >= 0 else -1
        elif self.state == "jump":
            # The vertical arc is drawn inside the eight-frame jump animation.
            pass
        elif self.state == "play" and self.frame % 110 == 0:
            self.set_pose(random.choice(["play", "butterfly", "box", "suitcase"]))
        elif self.state == "idle" and self.frame % 170 == 0:
            if random.random() < 0.30:
                self.choose("tailwag", 2.0)
            else:
                self.set_pose(random.choice(["idle", "blink", "window", "laptop"]))

        self.x += self.vx
        self.y += self.vy

        g = self.screen_rect()
        max_x = g.right() - self.width()
        max_y = g.bottom() - self.height()
        if self.x < g.left():
            self.x = g.left(); self.vx = abs(self.vx); self.facing = 1
        if self.x > max_x:
            self.x = max_x; self.vx = -abs(self.vx); self.facing = -1
        if self.y < g.top() + 20:
            self.y = g.top() + 20; self.vy = abs(self.vy)
        if self.y > max_y:
            self.y = max_y; self.vy = 0.0

        if now > self.state_until and self.state not in ("chase", "jump", "meow"):
            if self.state == "sleep":
                next_state = random.choice(["idle", "stretch", "play"])
            else:
                next_state = random.choices(
                    ["idle", "walk", "run", "jump", "sleep", "stretch", "play", "tailwag"],
                    weights=[27, 22, 7, 8, 9, 8, 10, 9], k=1)[0]
            if next_state in ("walk", "run", "jump"):
                self.facing = random.choice([-1, 1])
            self.choose(next_state)

        self.move(round(self.x), round(self.y))
        self.update()

    def paintEvent(self, event):
        pix = self.pixmaps.get(self.pose) or self.pixmaps.get("idle")
        if pix is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        bob = 0
        if self.state in ("walk", "run", "chase", "play"):
            bob = int(math.sin(self.frame * 0.32) * 1.5)
        elif self.state == "sleep":
            bob = int(math.sin(self.frame * 0.08) * 1.0)
        target = QRect(0, bob, self.width(), self.height())
        if self.facing < 0:
            painter.translate(self.width(), 0)
            painter.scale(-1, 1)
        painter.drawPixmap(target, pix)
        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.choose("meow", 1.0)
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        elif event.button() == Qt.MouseButton.RightButton:
            menu = QMenu()
            actions = [
                ("Walk around", lambda: self.choose("walk", 4.0)),
                ("Run", lambda: self.choose("run", 2.5)),
                ("Jump", lambda: self.choose("jump", 1.2)),
                ("Meow", lambda: self.choose("meow", 1.0)),
                ("Wag tail", lambda: self.choose("tailwag", 2.5)),
                ("Play", lambda: self.choose("play", 3.0)),
                ("Sleep on taskbar", lambda: self.choose("sleep", 8.0)),
                ("Follow my cursor", lambda: self.choose("chase", 5.0)),
                ("Pause / Resume", self.toggle_pause),
                ("Quit", QApplication.quit),
            ]
            for label, callback in actions:
                action = QAction(label, menu)
                action.triggered.connect(callback)
                menu.addAction(action)
            menu.exec(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            pos = event.globalPosition().toPoint() - self.drag_offset
            self.x, self.y = float(pos.x()), float(pos.y())
            self.move(pos)

    def mouseReleaseEvent(self, event):
        self.drag_offset = None

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.set_pose("sleep")
        else:
            self.choose("idle", 2.0)

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Desktop Cat")
    app.setQuitOnLastWindowClosed(True)
    pet = DesktopCat()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
