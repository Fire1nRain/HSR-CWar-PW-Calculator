"""PyQt6 widgets. All Qt imports live in this module."""

import sys
from pathlib import Path

from PyQt6.QtCore import QPointF, QRectF, QSettings, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QIcon, QIntValidator, QPainter, QPen, QPixmap, QPolygonF
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPushButton,
    QSizeGrip,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

import i18n
import logic

PANEL_WIDTH = 240

SETTINGS_FILE = "settings.ini"
LANGUAGE_KEY = "language"


def _settings_path() -> Path:
    """Keep settings next to the app: the exe's folder, or the project root."""
    base = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
    return base / SETTINGS_FILE


TITLE_BAR_HEIGHT = 30
GLYPH_COLOUR = "#3c3c3c"


def _glyph(kind: str, colour: str = GLYPH_COLOUR) -> QIcon:
    """Paint a window-control glyph so we do not depend on font coverage."""
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    if kind == "pin":
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(colour))
        painter.translate(32, 32)
        painter.rotate(45)
        painter.drawEllipse(QRectF(-13, -26, 26, 12))
        painter.drawRoundedRect(QRectF(-6, -14, 12, 16), 2, 2)
        painter.drawPolygon(QPolygonF([QPointF(-5, 2), QPointF(5, 2), QPointF(0, 24)]))
    else:
        pen = QPen(QColor(colour))
        pen.setWidthF(4.0)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if kind == "minimize":
            painter.drawLine(16, 32, 48, 32)
        elif kind == "maximize":
            painter.drawRect(16, 16, 32, 32)
        elif kind == "restore":
            painter.drawRect(24, 14, 26, 26)
            painter.drawRect(14, 24, 26, 26)
        elif kind == "close":
            painter.drawLine(18, 18, 46, 46)
            painter.drawLine(46, 18, 18, 46)

    painter.end()
    return QIcon(pixmap)


class TitleBar(QWidget):
    """Caption bar for the frameless window: title on the left, controls right."""

    def __init__(self, window: "MainWindow") -> None:
        super().__init__(window)
        self._window = window
        self.setObjectName("titleBar")
        self.setFixedHeight(TITLE_BAR_HEIGHT)
        self.setStyleSheet("#titleBar { background-color: #c6c6c6; border-bottom: 1px solid #adadad; }")

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            handle = self._window.windowHandle()
            if handle is not None:
                handle.startSystemMove()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._window.toggle_maximized()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)


class MainWindow(QMainWindow):
    def __init__(self, state: logic.GameState) -> None:
        super().__init__()
        self.state = state
        self._syncing = False
        self._settings = QSettings(str(_settings_path()), QSettings.Format.IniFormat)
        self._restore_language()

        self.setWindowTitle(i18n.tr("window_title"))
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.resize(640, 360)
        self._apply_button_style()

        self._build_verdict_labels()

        root = QVBoxLayout()
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(self._build_title_bar())
        root.addWidget(self._build_status_bar())
        root.addSpacing(20)
        root.addLayout(self._build_wish_row())
        root.addSpacing(12)
        root.addLayout(self._build_button_row())
        root.addSpacing(10)
        root.addWidget(self.verdict_bar)
        root.addSpacing(4)
        root.addLayout(self._build_panel_button_row())
        root.addStretch(1)

        self.suggestion_panel = self._build_suggestion_panel()
        self.history_panel = self._build_history_panel()

        container = QWidget(self)
        container.setObjectName("root")
        container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        container.setStyleSheet("#root { border: 1px solid #adadad; }")
        container.setLayout(root)
        self.setCentralWidget(container)

        self.size_grip = QSizeGrip(self)
        self.size_grip.setFixedSize(16, 16)

        self._apply_language()
        self.state.subscribe(self.refresh)

    # -- construction ---------------------------------------------------------

    def _apply_button_style(self) -> None:
        """Give every button a visible border and an unmistakable pressed state."""
        self.setStyleSheet(
            """
            QPushButton {
                border: 1px solid #7f7f7f;
                border-radius: 4px;
                padding: 2px 8px;
                background-color: #fbfbfb;
            }
            QPushButton:hover {
                background-color: #eaeaea;
            }
            QPushButton:pressed {
                background-color: #b9b9b9;
                border-color: #4d4d4d;
                padding-top: 3px;
                padding-left: 9px;
            }
            QPushButton:checked {
                background-color: #cfe3f5;
                border-color: #3c7fb1;
            }
            #titleBar QPushButton {
                border: none;
                border-radius: 0px;
                padding: 0px;
                background-color: transparent;
            }
            #titleBar QPushButton:hover {
                background-color: #dadada;
            }
            #titleBar QPushButton:checked {
                background-color: #b9d4ec;
            }
            #titleBar QPushButton:pressed {
                background-color: #c0c0c0;
                padding: 0px;
            }
            #titleBar QPushButton#closeButton:hover {
                background-color: #e81123;
            }
            QPushButton:disabled {
                color: #9a9a9a;
                border-color: #c8c8c8;
                background-color: #f2f2f2;
            }
            """
        )

    def _scaled_font(self, extra_points: int) -> QFont:
        font = QFont(self.font())
        if font.pointSize() > 0:
            font.setPointSize(font.pointSize() + extra_points)
        else:
            font.setPixelSize(font.pixelSize() + extra_points)
        font.setBold(True)
        return font

    def _build_title_bar(self) -> QWidget:
        bar = TitleBar(self)

        self.title_icon = QLabel()
        app_icon = QApplication.instance().windowIcon() if QApplication.instance() else QIcon()
        if not app_icon.isNull():
            self.title_icon.setPixmap(app_icon.pixmap(16, 16))

        self.title_label = QLabel()
        self.title_label.setStyleSheet("color: #333333;")

        self.pin_button = QPushButton()
        self.pin_button.setFixedSize(30, TITLE_BAR_HEIGHT)
        self.pin_button.setIconSize(QSize(16, 16))
        self.pin_button.setIcon(_glyph("pin"))
        self.pin_button.setCheckable(True)
        self.pin_button.toggled.connect(self._toggle_pin)

        self.minimize_button = QPushButton()
        self.minimize_button.setFixedSize(30, TITLE_BAR_HEIGHT)
        self.minimize_button.setIconSize(QSize(16, 16))
        self.minimize_button.setIcon(_glyph("minimize"))
        self.minimize_button.clicked.connect(lambda: self.showMinimized())

        self.maximize_button = QPushButton()
        self.maximize_button.setFixedSize(30, TITLE_BAR_HEIGHT)
        self.maximize_button.setIconSize(QSize(16, 16))
        self.maximize_button.clicked.connect(self.toggle_maximized)

        self.close_button = QPushButton()
        self.close_button.setObjectName("closeButton")
        self.close_button.setFixedSize(30, TITLE_BAR_HEIGHT)
        self.close_button.setIconSize(QSize(16, 16))
        self.close_button.setIcon(_glyph("close"))
        self.close_button.clicked.connect(lambda: self.close())

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(8, 0, 0, 0)
        layout.setSpacing(4)
        layout.addWidget(self.title_icon)
        layout.addWidget(self.title_label)
        layout.addStretch(1)
        for button in (self.pin_button, self.minimize_button, self.maximize_button, self.close_button):
            layout.addWidget(button)

        self._update_maximize_icon()
        return bar

    def _build_status_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("statusBar")
        bar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        bar.setStyleSheet("#statusBar { background-color: #d0d0d0; border-radius: 4px; }")
        bar.setLayout(self._build_status_row())
        return bar

    def _build_status_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        self.stage_label = QLabel()
        self.bond_label = QLabel()
        self.goal_label = QLabel()
        self.feiying_label = QLabel()
        for label in (self.stage_label, self.bond_label, self.goal_label, self.feiying_label):
            label.setFrameShape(QLabel.Shape.NoFrame)
            row.addWidget(label)
            row.addStretch(1)

        self.reset_button = QPushButton()
        self.reset_button.setFixedHeight(22)
        self.reset_button.setMinimumWidth(56)
        self.reset_button.clicked.connect(lambda: self.state.reset())

        self.language_button = QPushButton()
        self.language_button.setFixedSize(34, 22)
        self.language_button.clicked.connect(self._toggle_language)

        row.addWidget(self.reset_button)
        row.addWidget(self.language_button)
        return row

    def _build_wish_row(self) -> QHBoxLayout:
        self.wish_edit = QLineEdit()
        self.wish_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.wish_edit.setFont(self._scaled_font(10))
        self.wish_edit.setValidator(QIntValidator(0, 10**6, self))
        self.wish_edit.setFixedWidth(200)
        self.wish_edit.setMinimumHeight(56)
        self.wish_edit.textChanged.connect(self._on_wish_edited)

        self.clear_gain_label = QLabel()
        self.perfect_gain_label = QLabel()

        gains = QVBoxLayout()
        gains.addWidget(self.clear_gain_label)
        gains.addWidget(self.perfect_gain_label)

        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(self.wish_edit)
        row.addSpacing(16)
        row.addLayout(gains)
        row.addStretch(1)
        return row

    def _build_button_row(self) -> QHBoxLayout:
        self.stage_box = QGroupBox()
        stage_layout = QHBoxLayout(self.stage_box)
        self.back_button = QPushButton()
        self.clear_button = QPushButton()
        self.perfect_button = QPushButton()
        self.back_button.clicked.connect(lambda: self.state.back_stage())
        self.clear_button.clicked.connect(lambda: self.state.advance_stage(perfect=False))
        self.perfect_button.clicked.connect(lambda: self.state.advance_stage(perfect=True))
        stage_layout.addWidget(self.back_button)
        stage_layout.addWidget(self.clear_button)
        stage_layout.addWidget(self.perfect_button)

        self.bond_box = QGroupBox()
        bond_layout = QHBoxLayout(self.bond_box)
        bond_minus = QPushButton("−")
        bond_plus = QPushButton("+")
        bond_minus.clicked.connect(lambda: self.state.change_bond_count(-1))
        bond_plus.clicked.connect(lambda: self.state.change_bond_count(1))
        bond_layout.addWidget(bond_minus)
        bond_layout.addWidget(bond_plus)

        self.feiying_box = QGroupBox()
        feiying_layout = QHBoxLayout(self.feiying_box)
        feiying_minus = QPushButton("−")
        feiying_plus = QPushButton("+")
        feiying_minus.clicked.connect(lambda: self.state.change_feiying_level(-1))
        feiying_plus.clicked.connect(lambda: self.state.change_feiying_level(1))
        feiying_layout.addWidget(feiying_minus)
        feiying_layout.addWidget(feiying_plus)

        row = QHBoxLayout()
        row.addWidget(self.stage_box)
        row.addWidget(self.bond_box)
        row.addWidget(self.feiying_box)
        return row

    def _build_panel_button_row(self) -> QHBoxLayout:
        self.suggestion_button = QPushButton()
        self.suggestion_button.setFixedHeight(22)
        self.suggestion_button.clicked.connect(
            lambda: self._set_panel_visible(self.suggestion_panel, not self.suggestion_panel.isVisible())
        )

        self.history_button = QPushButton()
        self.history_button.setFixedHeight(22)
        self.history_button.clicked.connect(
            lambda: self._set_panel_visible(self.history_panel, not self.history_panel.isVisible())
        )

        row = QHBoxLayout()
        row.addWidget(self.suggestion_button)
        row.addStretch(1)
        row.addWidget(self.history_button)
        return row

    def _build_suggestion_panel(self) -> QFrame:
        # A frameless tool window: it pops up next to the main window instead of
        # resizing it, so the main UI never repaints or shifts when it toggles.
        panel = QFrame(self, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        panel.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        panel.setFrameShape(QFrame.Shape.StyledPanel)
        panel.setFixedWidth(PANEL_WIDTH)

        self.suggestion_title = QLabel()
        self.suggestion_title.setFont(self._scaled_font(2))
        close_button = QPushButton("×")
        close_button.setFixedSize(22, 22)
        close_button.clicked.connect(lambda: self._set_panel_visible(panel, False))

        header = QHBoxLayout()
        header.addWidget(self.suggestion_title)
        header.addStretch(1)
        header.addWidget(close_button)

        self.suggestion_view = QTextBrowser()
        self.suggestion_view.setFrameShape(QFrame.Shape.NoFrame)
        self.suggestion_view.setOpenLinks(False)
        self.suggestion_view.document().setDocumentMargin(5)

        layout = QVBoxLayout(panel)
        layout.addLayout(header)
        layout.addWidget(self.suggestion_view)
        return panel

    def _build_history_panel(self) -> QFrame:
        # Same floating tool-window treatment as the suggestions panel.
        panel = QFrame(self, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        panel.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        panel.setFrameShape(QFrame.Shape.StyledPanel)
        panel.setFixedWidth(PANEL_WIDTH)

        self.history_title = QLabel()
        self.history_title.setFont(self._scaled_font(2))
        close_button = QPushButton("×")
        close_button.setFixedSize(22, 22)
        close_button.clicked.connect(lambda: self._set_panel_visible(panel, False))

        header = QHBoxLayout()
        header.addWidget(self.history_title)
        header.addStretch(1)
        header.addWidget(close_button)

        self.history_list = QListWidget()

        layout = QVBoxLayout(panel)
        layout.addLayout(header)
        layout.addWidget(self.history_list)
        return panel

    def _build_verdict_labels(self) -> None:
        self.hope_label = QLabel()
        self.hope_label.setFont(self._scaled_font(8))
        self.hope_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.deadline_label = QLabel()
        self.deadline_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.feiying_info_label = QLabel()
        self.feiying_info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        inner = QVBoxLayout()
        inner.setSpacing(2)
        inner.setContentsMargins(8, 3, 8, 3)
        inner.addWidget(self.hope_label, alignment=Qt.AlignmentFlag.AlignHCenter)
        inner.addWidget(self.deadline_label, alignment=Qt.AlignmentFlag.AlignHCenter)
        inner.addWidget(self.feiying_info_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.verdict_bar = QFrame()
        self.verdict_bar.setObjectName("verdictBar")
        self.verdict_bar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.verdict_bar.setStyleSheet(
            "#verdictBar { background-color: #e2e2e2; border-radius: 4px; }"
            "#verdictBar QLabel { color: #555555; }"
        )
        self.verdict_bar.setLayout(inner)

    # -- language -------------------------------------------------------------

    def _toggle_pin(self, pinned: bool) -> None:
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, pinned)
        self.show()

    def toggle_maximized(self) -> None:
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
        self._update_maximize_icon()

    def _update_maximize_icon(self) -> None:
        maximized = self.isMaximized()
        self.maximize_button.setIcon(_glyph("restore" if maximized else "maximize"))
        self.maximize_button.setToolTip(
            i18n.tr("restore_tooltip") if maximized else i18n.tr("maximize_tooltip")
        )

    def _restore_language(self) -> None:
        saved = str(self._settings.value(LANGUAGE_KEY, i18n.get_language()))
        i18n.set_language(saved if saved in i18n.LANGUAGES else "zh")

    def _toggle_language(self) -> None:
        i18n.toggle_language()
        self._settings.setValue(LANGUAGE_KEY, i18n.get_language())
        self._apply_language()

    def _apply_language(self) -> None:
        """Refresh every visible string after a language switch."""
        self.setWindowTitle(i18n.tr("window_title"))
        self.language_button.setText(i18n.tr("language_button"))

        self.stage_box.setTitle(i18n.tr("group_stage"))
        self.bond_box.setTitle(i18n.tr("group_bond"))
        self.feiying_box.setTitle(i18n.tr("group_feiying"))

        self.back_button.setText(i18n.tr("btn_back"))
        self.clear_button.setText(i18n.tr("btn_clear"))
        self.perfect_button.setText(i18n.tr("btn_perfect"))
        self.suggestion_button.setText(i18n.tr("btn_suggestions"))
        self.history_button.setText(i18n.tr("btn_history"))
        self.reset_button.setText(i18n.tr("btn_reset"))
        self.title_label.setText(i18n.tr("window_title"))
        self.pin_button.setToolTip(i18n.tr("pin_tooltip"))
        self.minimize_button.setToolTip(i18n.tr("minimize_tooltip"))
        self.close_button.setToolTip(i18n.tr("close_tooltip"))
        self._update_maximize_icon()

        self.suggestion_title.setText(i18n.tr("panel_suggestions"))
        self.history_title.setText(i18n.tr("panel_history"))

        tips = i18n.suggestions(logic.SUGGESTIONS)
        self.suggestion_view.setPlainText("\n\n".join(f"· {tip}" for tip in tips))

        self.refresh()

    # -- side panels ----------------------------------------------------------

    def _set_panel_visible(self, panel: QWidget, visible: bool) -> None:
        if panel.isVisible() == visible:
            return
        if visible:
            self._place_panel(panel)
            panel.show()
        else:
            panel.hide()

    def _place_panel(self, panel: QWidget) -> None:
        frame = self.frameGeometry()
        client = self.geometry()
        screen = self.screen().availableGeometry()
        on_left = panel is self.suggestion_panel

        x = frame.left() - PANEL_WIDTH + 1 if on_left else frame.right() + 1
        if not (screen.left() <= x and x + PANEL_WIDTH - 1 <= screen.right()):
            # No room on the preferred side: flip to the other one.
            x = frame.right() + 1 if on_left else frame.left() - PANEL_WIDTH + 1
        x = max(screen.left(), min(x, screen.right() - PANEL_WIDTH + 1))

        # Stack instead of overlapping when the other panel took the same slot.
        other = self.history_panel if on_left else self.suggestion_panel
        if other is not None and other.isVisible() and abs(other.x() - x) < PANEL_WIDTH:
            x += -PANEL_WIDTH if x <= frame.left() else PANEL_WIDTH
            x = max(screen.left(), min(x, screen.right() - PANEL_WIDTH + 1))

        panel.setGeometry(x, client.y(), PANEL_WIDTH, client.height())

    # -- window tracking ------------------------------------------------------

    def _relocate_panels(self) -> None:
        for panel in (getattr(self, "suggestion_panel", None), getattr(self, "history_panel", None)):
            if panel is not None and panel.isVisible():
                self._place_panel(panel)

    def moveEvent(self, event) -> None:
        super().moveEvent(event)
        self._relocate_panels()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._relocate_panels()
        grip = getattr(self, "size_grip", None)
        if grip is not None:
            grip.setVisible(not self.isMaximized())
            grip.setGeometry(self.width() - 16, self.height() - 16, 16, 16)
        if getattr(self, "maximize_button", None) is not None:
            self._update_maximize_icon()

    def closeEvent(self, event) -> None:
        # The panels are separate windows and would otherwise outlive this one.
        self.suggestion_panel.hide()
        self.history_panel.hide()
        super().closeEvent(event)

    # -- syncing --------------------------------------------------------------

    def _on_wish_edited(self, text: str) -> None:
        if self._syncing:
            return
        text = text.strip()
        if not text:
            return
        self.state.set_wish(int(text))

    def _style_reset_button(self, hopeful: bool) -> None:
        """Dark red normally; bright red once the target is out of reach."""
        if hopeful:
            colour, border, pressed = "#a03030", "#6d1f1f", "#7d2626"
        else:
            colour, border, pressed = "#e53935", "#9d1f1c", "#b52b28"
        self.reset_button.setStyleSheet(
            "QPushButton {"
            f" background-color: {colour}; color: white;"
            f" border: 1px solid {border}; border-radius: 4px; padding: 1px 6px;"
            "}"
            "QPushButton:hover {"
            f" background-color: {pressed};"
            "}"
            "QPushButton:pressed {"
            f" background-color: {pressed}; border-color: #3d1010;"
            "}"
        )

    def _deadline_text(self, deadline: logic.BondDeadline) -> str:
        if deadline.status == "impossible":
            return i18n.tr("deadline_impossible")
        if deadline.status == "not_required":
            return i18n.tr("deadline_not_required")
        return i18n.tr("deadline_required", stage=deadline.stage)

    def refresh(self) -> None:
        state = self.state

        self._syncing = True
        try:
            if self.wish_edit.text() != str(state.wish):
                self.wish_edit.setText(str(state.wish))
        finally:
            self._syncing = False

        self.stage_label.setText(i18n.tr("stage", stage=state.stage))
        self.bond_label.setText(i18n.tr("bond", count=state.bond_count))

        goal = state.next_small_goal
        self.goal_label.setText(
            i18n.tr("goal", goal=goal) if goal is not None else i18n.tr("goal_done")
        )

        bonus = state.feiying_bonus
        if bonus:
            self.feiying_label.setText(
                i18n.tr("feiying_with_bonus", level=state.feiying_level, bonus=bonus)
            )
        else:
            self.feiying_label.setText(i18n.tr("feiying", level=state.feiying_level))

        self.clear_gain_label.setText(i18n.tr("clear_gain", value=state.wish_per_clear))
        self.perfect_gain_label.setText(
            i18n.tr("perfect_gain", value=state.wish_per_perfect_clear)
        )

        clearable = not state.at_last_stage
        self.clear_button.setEnabled(clearable)
        self.perfect_button.setEnabled(clearable)

        if state.goal_reachable:
            self.hope_label.setText(i18n.tr("hope"))
            self.hope_label.setStyleSheet("color: #2e7d32;")
        else:
            self.hope_label.setText(i18n.tr("doomed"))
            self.hope_label.setStyleSheet("color: #c62828;")
        self._style_reset_button(state.goal_reachable)

        self.deadline_label.setText(self._deadline_text(state.bond_deadline(logic.MAX_FEIYING_LEVEL)))

        level = state.feiying_level
        verdict = i18n.tr("reachable" if state.can_reach_with_feiying(level) else "unreachable")
        lowest = state.min_feiying_level()
        lowest_text = (
            i18n.tr("lowest_level", level=lowest) if lowest is not None else i18n.tr("lowest_none")
        )
        self.feiying_info_label.setText(
            i18n.tr(
                "feiying_info",
                level=level,
                verdict=verdict,
                deadline=self._deadline_text(state.bond_deadline(level)),
                lowest=lowest_text,
            )
        )

        self.history_list.clear()
        if not state.history:
            self.history_list.addItem(i18n.tr("history_empty"))
        else:
            for record in reversed(state.history):
                self.history_list.addItem(f"{record.stage}    +{record.wish_gained}")
