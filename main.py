"""
Application entry point.

Creates the overlay window and starts
the detection thread.
"""

import sys
import threading

from PyQt6.QtWidgets import QApplication

from overlay import Overlay
from detector import YOLODetector


def main():
    app = QApplication(sys.argv)

    overlay = Overlay()

    detector = YOLODetector(overlay)

    threading.Thread(
        target=detector.run,
        daemon=True,
    ).start()

    overlay.show()
    overlay.enable_click_through()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()  