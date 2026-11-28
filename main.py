"""Entry point."""

import sys
from pathlib import Path

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from logic import GameState
from ui import MainWindow


def _resource_path(name: str) -> Path:
    """Locate a bundled file both when running from source and from an exe."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / name


ICON_PATH = _resource_path("Icon.png")


def main() -> int:
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(ICON_PATH)))
    window = MainWindow(GameState())
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
