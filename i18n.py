"""User-facing strings for the UI, in Chinese ("zh") and English ("en").

Keys are plain strings; ``tr()`` picks the text for the current language and
applies ``str.format`` with any keyword arguments.
"""

from typing import Final

LANGUAGES: Final[tuple[str, ...]] = ("zh", "en")

_STRINGS: Final[dict[str, tuple[str, str]]] = {
    "window_title": ("HsrCwPwCalculator", "HsrCwPwCalculator"),
    # status row
    "stage": ("关卡：{stage}", "Stage: {stage}"),
    "bond": ("羁绊人数：{count}", "Bonds: {count}"),
    "goal": ("下一小目标：{goal}", "Next goal: {goal}"),
    "goal_done": ("下一小目标：已完成", "Next goal: done"),
    "feiying": ("绯英加成：Lv.{level}", "Feiying: Lv.{level}"),
    "feiying_with_bonus": ("绯英加成：Lv.{level}（+{bonus}）", "Feiying: Lv.{level} (+{bonus})"),
    "language_button": ("EN", "中"),
    # wish row
    "clear_gain": ("通关 +{value}", "Clear +{value}"),
    "perfect_gain": ("完美通关 +{value}", "Perfect +{value}"),
    # groups and buttons
    "group_stage": ("关卡", "Stage"),
    "group_bond": ("羁绊人数", "Bonds"),
    "group_feiying": ("绯英加成", "Feiying"),
    "btn_back": ("上一关", "Back"),
    "btn_clear": ("通关", "Clear"),
    "btn_perfect": ("完美通关", "Perfect"),
    "btn_suggestions": ("建议", "Tips"),
    "btn_history": ("历史记录", "History"),
    "btn_reset": ("重置", "Reset"),
    "pin_tooltip": ("让窗口保持在前台", "Keep the window in front"),
    "minimize_tooltip": ("最小化", "Minimize"),
    "maximize_tooltip": ("最大化", "Maximize"),
    "restore_tooltip": ("还原", "Restore"),
    "close_tooltip": ("关闭", "Close"),
    # verdicts
    "hope": ("有希望", "On track"),
    "doomed": ("没戏了", "No chance"),
    "deadline_impossible": ("即使满羁绊也达不成", "short at max bonds"),
    "deadline_not_required": ("无需满羁绊", "no max bonds needed"),
    "deadline_required": ("最迟 {stage} 满羁绊", "max bonds by {stage}"),
    "reachable": ("可达成", "reachable"),
    "unreachable": ("不可达成", "unreachable"),
    "lowest_level": ("最低需 Lv.{level}", "needs Lv.{level}"),
    "lowest_none": ("满级也不够", "even Lv.4 is short"),
    "feiying_info": (
        "当前绯英 Lv.{level}：{verdict}，{deadline}　｜　{lowest}",
        "Feiying Lv.{level}: {verdict}, {deadline} | {lowest}",
    ),
    # panels
    "panel_suggestions": ("建议", "Tips"),
    "panel_history": ("历史记录", "History"),
    "history_empty": ("暂无记录", "No records yet"),
}

# English wording of logic.SUGGESTIONS; the Chinese list itself lives in logic.py.
_EN_SUGGESTIONS: Final[tuple[str, ...]] = (
    "A perfect clear is worth twice a normal one; the Feiying bonus is flat and is not doubled.",
    "With few stages left, use 「needs Lv.x」 to decide whether to raise Feiying.",
    "The Protagonist aura [Destined Protagonist] counts as +1 bond. Hard to farm — don't equip it on the wrong character!",
    "Phantasmoon Star Emblem = Red Diamond + [Gun]. Gun, not blade!",
    "Silver Wolf's piggy-bank plugin at 2★ and 3★ may have a surprising effect.",
)

_current: str = "zh"


def get_language() -> str:
    return _current


def set_language(language: str) -> None:
    if language not in LANGUAGES:
        raise ValueError(f"unsupported language: {language}")
    global _current
    _current = language


def toggle_language() -> str:
    set_language("en" if _current == "zh" else "zh")
    return _current


def tr(key: str, **fields: object) -> str:
    chinese, english = _STRINGS[key]
    return (chinese if _current == "zh" else english).format(**fields)


def suggestions(chinese: tuple[str, ...]) -> tuple[str, ...]:
    """Pick the suggestion list that matches the current language."""
    return chinese if _current == "zh" else _EN_SUGGESTIONS
