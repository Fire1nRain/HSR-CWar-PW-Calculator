"""Entry point."""

import sys

from PyQt6.QtWidgets import QApplication

from logic import GameState
from ui import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow(GameState())
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
