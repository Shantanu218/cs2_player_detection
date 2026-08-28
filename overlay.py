# """
# PyQt overlay used to render detections.

# The overlay is:
# - Borderless
# - Always on top
# - Transparent
# - Click-through

# YOLO detections are passed from the detector thread
# and rendered as bounding boxes.
# """

# import threading

# from PyQt6.QtWidgets import QWidget
# from PyQt6.QtCore import Qt
# from PyQt6.QtGui import QPainter, QColor, QFont

# from config import REGION, BOX_WIDTH, BOX_HEIGHT 


# class Overlay(QWidget):
#     def __init__(self):
#         super().__init__()

#         self.setGeometry(
#             REGION[0],
#             REGION[1],
#             BOX_WIDTH,
#             BOX_HEIGHT,
#         )

#         self.setWindowFlags(
#             Qt.WindowType.FramelessWindowHint
#             | Qt.WindowType.WindowStaysOnTopHint
#             | Qt.WindowType.Tool
#         )

#         # Allow mouse clicks to pass through the overlay
#         self.setAttribute(
#             Qt.WidgetAttribute.WA_TransparentForMouseEvents,
#             True,
#         )

#         # Required for a fully transparent background
#         self.setAttribute(
#             Qt.WidgetAttribute.WA_TranslucentBackground,
#             True,
#         )

#         # Shared detection data updated by another thread
#         self.boxes = []
#         self.lock = threading.Lock()

#     def set_boxes(self, boxes):
#         """
#         Receive latest detections from the detector thread.
#         """

#         with self.lock:
#             self.boxes = list(boxes)

#         self.update()

#     def enable_click_through(self):
#         """
#         Enable native Windows click-through behavior.

#         Without this, the overlay can still intercept
#         mouse events in some situations.
#         """

#         import win32gui
#         import win32con

#         hwnd = int(self.winId())

#         ex_style = win32gui.GetWindowLong(
#             hwnd,
#             win32con.GWL_EXSTYLE,
#         )

#         win32gui.SetWindowLong(
#             hwnd,
#             win32con.GWL_EXSTYLE,
#             ex_style
#             | win32con.WS_EX_LAYERED
#             | win32con.WS_EX_TRANSPARENT
#             | win32con.WS_EX_TOPMOST,
#         )

#     def paintEvent(self, event):
#         """
#         Render the latest set of detections.
#         """

#         painter = QPainter(self)

#         # Clear previous frame
#         painter.setCompositionMode(
#             QPainter.CompositionMode.CompositionMode_Clear
#         )

#         painter.fillRect(
#             self.rect(),
#             QColor(0, 0, 0, 0),
#         )

#         painter.setCompositionMode(
#             QPainter.CompositionMode.CompositionMode_SourceOver
#         )

#         painter.setRenderHint(
#             QPainter.RenderHint.Antialiasing,
#             False,
#         )

#         painter.setPen(QColor(0, 255, 0))
#         painter.setFont(QFont("Arial", 12))

#         with self.lock:
#             boxes = list(self.boxes)

#         for box in boxes:
#             x1, y1, x2, y2, conf, cls, class_name = box

#             painter.drawRect(
#                 x1,
#                 y1,
#                 x2 - x1,
#                 y2 - y1,
#             )

#             painter.drawText(
#                 x1,
#                 y1 - 5,
#                 f"{class_name} {conf:.2f}",
#             )

#         painter.end()

import threading
import time

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QFont

from config import REGION, BOX_WIDTH, BOX_HEIGHT


BOX_PERSISTENCE_MS = 20


class Overlay(QWidget):
    def __init__(self):
        super().__init__()

        self.setGeometry(
            REGION[0],
            REGION[1],
            BOX_WIDTH,
            BOX_HEIGHT,
        )

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents,
            True,
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground,
            True,
        )

        # Each entry is:
        # (box, expiry_time)
        self.boxes = []
        self.lock = threading.Lock()

    def set_boxes(self, boxes):
        """
        Receive latest detections from the detector thread.

        Boxes that disappear are kept visible for at least
        BOX_PERSISTENCE_MS milliseconds.
        """

        now = time.monotonic()
        expiry = now + (BOX_PERSISTENCE_MS / 1000.0)

        with self.lock:
            # Add/update currently detected boxes.
            #
            # Existing boxes are replaced with the newest
            # detection and get another 100ms lifetime.
            new_boxes = []

            for box in boxes:
                new_boxes.append((box, expiry))

            # Keep old boxes that have not expired yet.
            for old_box, old_expiry in self.boxes:
                if old_expiry > now:
                    new_boxes.append((old_box, old_expiry))

            self.boxes = new_boxes

        self.update()

    def enable_click_through(self):
        """
        Enable native Windows click-through behavior.
        """

        import win32gui
        import win32con

        hwnd = int(self.winId())

        ex_style = win32gui.GetWindowLong(
            hwnd,
            win32con.GWL_EXSTYLE,
        )

        win32gui.SetWindowLong(
            hwnd,
            win32con.GWL_EXSTYLE,
            ex_style
            | win32con.WS_EX_LAYERED
            | win32con.WS_EX_TRANSPARENT
            | win32con.WS_EX_TOPMOST,
        )

    def paintEvent(self, event):
        """
        Render the latest set of detections.
        """

        painter = QPainter(self)

        painter.setCompositionMode(
            QPainter.CompositionMode.CompositionMode_Clear
        )

        painter.fillRect(
            self.rect(),
            QColor(0, 0, 0, 0),
        )

        painter.setCompositionMode(
            QPainter.CompositionMode.CompositionMode_SourceOver
        )

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing,
            False,
        )

        painter.setPen(QColor(0, 255, 0))
        painter.setFont(QFont("Arial", 12))

        now = time.monotonic()

        with self.lock:
            boxes = [
                box
                for box, expiry in self.boxes
                if expiry > now
            ]

        for box in boxes:
            x1, y1, x2, y2, conf, cls, class_name = box

            painter.drawRect(
                x1,
                y1,
                x2 - x1,
                y2 - y1,
            )

            painter.drawText(
                x1,
                y1 - 5,
                f"{class_name} {conf:.2f}",
            )

        painter.end()
