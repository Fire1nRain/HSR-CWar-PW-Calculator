"""Entry point."""

import sys
from pathlib import Path

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from logic import GameState
from ui import MainWindow

ICON_PATH = Path(__file__).with_name("Icon.png")


def main() -> int:
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(ICON_PATH)))
    window = MainWindow(GameState())
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
