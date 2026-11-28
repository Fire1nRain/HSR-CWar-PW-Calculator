"""Entry point."""

import ctypes
import sys
from pathlib import Path

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from logic import GameState
from ui import MainWindow

APP_ID = "Fire1nRain.HsrCwPwCalculator"


def _resource_path(name: str) -> Path:
    """Locate a bundled file both when running from source and from an exe."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / name


ICON_PATH = _resource_path("Icon.png")


def _use_own_taskbar_icon() -> None:
    """Give the process its own AppUserModelID.

    Without this, Windows groups the window under python.exe and shows the
    Python icon in the taskbar even though the window icon is set.
    """
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except (AttributeError, OSError):
        pass


def main() -> int:
    _use_own_taskbar_icon()
    app = QApplication(sys.argv)
    icon = QIcon(str(ICON_PATH))
    app.setWindowIcon(icon)
    window = MainWindow(GameState())
    window.setWindowIcon(icon)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
