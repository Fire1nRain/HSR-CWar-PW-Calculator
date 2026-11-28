"""PyQt6 widgets. All Qt imports live in this module."""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIntValidator
from PyQt6.QtWidgets import (
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

import logic

PANEL_WIDTH = 240


class MainWindow(QMainWindow):
    def __init__(self, state: logic.GameState) -> None:
        super().__init__()
        self.state = state
        self._syncing = False

        self.setWindowTitle("HsrCwPwCalculator")
        self.resize(620, 300)

        self._build_verdict_labels()

        root = QVBoxLayout()
        root.addLayout(self._build_status_row())
        root.addStretch(14)
        root.addLayout(self._build_wish_row())
        root.addSpacing(22)
        root.addLayout(self._build_button_row())
        root.addSpacing(4)
        root.addLayout(self._build_panel_button_row())
        root.addSpacing(6)
        root.addWidget(self.hope_label, alignment=Qt.AlignmentFlag.AlignHCenter)
        root.addSpacing(2)
        root.addWidget(self.deadline_label, alignment=Qt.AlignmentFlag.AlignHCenter)
        root.addSpacing(2)
        root.addWidget(self.feiying_info_label, alignment=Qt.AlignmentFlag.AlignHCenter)
        root.addSpacing(8)
        root.addStretch(1)

        self.suggestion_panel = self._build_suggestion_panel()
        self.history_panel = self._build_history_panel()

        container = QWidget(self)
        container.setLayout(root)
        self.setCentralWidget(container)

        self.state.subscribe(self.refresh)
        self.refresh()

    # -- construction ---------------------------------------------------------

    def _scaled_font(self, extra_points: int) -> QFont:
        font = QFont(self.font())
        if font.pointSize() > 0:
            font.setPointSize(font.pointSize() + extra_points)
        else:
            font.setPixelSize(font.pixelSize() + extra_points)
        font.setBold(True)
        return font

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
        stage_box = QGroupBox("关卡")
        stage_layout = QHBoxLayout(stage_box)
        back_button = QPushButton("上一关")
        self.clear_button = QPushButton("通关")
        self.perfect_button = QPushButton("完美通关")
        back_button.clicked.connect(lambda: self.state.back_stage())
        self.clear_button.clicked.connect(lambda: self.state.advance_stage(perfect=False))
        self.perfect_button.clicked.connect(lambda: self.state.advance_stage(perfect=True))
        stage_layout.addWidget(back_button)
        stage_layout.addWidget(self.clear_button)
        stage_layout.addWidget(self.perfect_button)

        bond_box = QGroupBox("羁绊人数")
        bond_layout = QHBoxLayout(bond_box)
        bond_minus = QPushButton("−")
        bond_plus = QPushButton("+")
        bond_minus.clicked.connect(lambda: self.state.change_bond_count(-1))
        bond_plus.clicked.connect(lambda: self.state.change_bond_count(1))
        bond_layout.addWidget(bond_minus)
        bond_layout.addWidget(bond_plus)

        feiying_box = QGroupBox("绯英加成")
        feiying_layout = QHBoxLayout(feiying_box)
        feiying_minus = QPushButton("−")
        feiying_plus = QPushButton("+")
        feiying_minus.clicked.connect(lambda: self.state.change_feiying_level(-1))
        feiying_plus.clicked.connect(lambda: self.state.change_feiying_level(1))
        feiying_layout.addWidget(feiying_minus)
        feiying_layout.addWidget(feiying_plus)

        row = QHBoxLayout()
        row.addWidget(stage_box)
        row.addWidget(bond_box)
        row.addWidget(feiying_box)
        return row

    def _build_panel_button_row(self) -> QHBoxLayout:
        self.suggestion_button = QPushButton("建议")
        self.suggestion_button.setFixedHeight(22)
        self.suggestion_button.clicked.connect(
            lambda: self._set_panel_visible(self.suggestion_panel, not self.suggestion_panel.isVisible())
        )

        self.history_button = QPushButton("历史记录")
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

        title = QLabel("建议")
        title.setFont(self._scaled_font(2))
        close_button = QPushButton("×")
        close_button.setFixedSize(22, 22)
        close_button.clicked.connect(lambda: self._set_panel_visible(panel, False))

        header = QHBoxLayout()
        header.addWidget(title)
        header.addStretch(1)
        header.addWidget(close_button)

        self.suggestion_view = QTextBrowser()
        self.suggestion_view.setFrameShape(QFrame.Shape.NoFrame)
        self.suggestion_view.setOpenLinks(False)
        self.suggestion_view.document().setDocumentMargin(5)
        self.suggestion_view.setPlainText("\n\n".join(f"· {tip}" for tip in logic.SUGGESTIONS))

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

        title = QLabel("历史记录")
        title.setFont(self._scaled_font(2))
        close_button = QPushButton("×")
        close_button.setFixedSize(22, 22)
        close_button.clicked.connect(lambda: self._set_panel_visible(panel, False))

        header = QHBoxLayout()
        header.addWidget(title)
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
        self.feiying_info_label.setStyleSheet("color: #555555;")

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

    def _deadline_text(self, deadline: logic.BondDeadline) -> str:
        if deadline.status == "impossible":
            return "即使满羁绊也达不成"
        if deadline.status == "not_required":
            return "无需满羁绊"
        return f"最迟 {deadline.stage} 满羁绊"

    def refresh(self) -> None:
        state = self.state

        self._syncing = True
        try:
            if self.wish_edit.text() != str(state.wish):
                self.wish_edit.setText(str(state.wish))
        finally:
            self._syncing = False

        self.stage_label.setText(f"关卡：{state.stage}")
        self.bond_label.setText(f"羁绊人数：{state.bond_count}")

        goal = state.next_small_goal
        self.goal_label.setText(f"下一小目标：{goal}" if goal is not None else "下一小目标：已完成")

        bonus = state.feiying_bonus
        if bonus:
            self.feiying_label.setText(f"绯英加成：Lv.{state.feiying_level}（+{bonus}）")
        else:
            self.feiying_label.setText(f"绯英加成：Lv.{state.feiying_level}")

        self.clear_gain_label.setText(f"通关 +{state.wish_per_clear}")
        self.perfect_gain_label.setText(f"完美通关 +{state.wish_per_perfect_clear}")

        clearable = not state.at_last_stage
        self.clear_button.setEnabled(clearable)
        self.perfect_button.setEnabled(clearable)

        if state.goal_reachable:
            self.hope_label.setText("有希望")
            self.hope_label.setStyleSheet("color: #2e7d32;")
        else:
            self.hope_label.setText("没戏了")
            self.hope_label.setStyleSheet("color: #c62828;")

        deadline = state.bond_deadline(logic.MAX_FEIYING_LEVEL)
        self.deadline_label.setText(self._deadline_text(deadline))

        level = state.feiying_level
        verdict = "可达成" if state.can_reach_with_feiying(level) else "不可达成"
        lowest = state.min_feiying_level()
        lowest_text = f"最低需 Lv.{lowest}" if lowest is not None else "满级也不够"
        own_deadline = self._deadline_text(state.bond_deadline(level))
        self.feiying_info_label.setText(
            f"当前绯英 Lv.{level}：{verdict}，{own_deadline}　｜　{lowest_text}"
        )

        self.history_list.clear()
        if not state.history:
            self.history_list.addItem("暂无记录")
        else:
            for record in reversed(state.history):
                self.history_list.addItem(f"{record.stage}    +{record.wish_gained}")
