"""Application logic. No Qt imports here so it stays testable on its own."""

from dataclasses import dataclass
from typing import Callable, Final, Literal

# --- Suggestions -------------------------------------------------------------

# Shown in the 建议 panel on the left side of the window.
SUGGESTIONS: Final[tuple[str, ...]] = (
    "完美通关收益是通关的两倍；绯英加成是固定值，不随之翻倍。",
    "剩余关卡不多时，看「最低需 Lv.x」决定是否升绯英。",
    "主角光环【命定主角】相当于+1羁绊。有点难刷，别装错人！！",
    "幻月星徽 = 红钻 + 【枪】。枪！不是刀！",
    "二星和三星银狼的扑满插件可能有奇效",
)

# --- Goals -------------------------------------------------------------------

TARGET_WISH: Final[int] = 900

# Sub-goals of the wish target.
SMALL_GOALS: Final[tuple[int, ...]] = (18, 36, 80, 120, 160, 210, 270, 420, 660, 900)

# --- Stages ------------------------------------------------------------------

# 1-1..1-9 without 1-5, 2-1..2-7 without 2-3, 3-1..3-6 without 3-3.
STAGES: Final[tuple[str, ...]] = (
    "1-1", "1-2", "1-3", "1-4", "1-6", "1-7", "1-8", "1-9",
    "2-1", "2-2", "2-4", "2-5", "2-6", "2-7",
    "3-1", "3-2", "3-4", "3-5", "3-6",
)

# --- Bond count (羁绊人数) -----------------------------------------------------

MIN_BOND_COUNT: Final[int] = 1
MAX_BOND_COUNT: Final[int] = 9

# Wish gained per clear, keyed by bond count. Counts 1-2 award nothing.
BOND_SCORES: Final[dict[int, int]] = {
    1: 0,
    2: 0,
    3: 3,
    4: 3,
    5: 10,
    6: 10,
    7: 20,
    8: 20,
    9: 60,
}

# --- Feiying bonus (绯英加成) -------------------------------------------------

# Four tiers; level 0 means no bonus. Each level adds a flat amount of wish.
MIN_FEIYING_LEVEL: Final[int] = 0
MAX_FEIYING_LEVEL: Final[int] = 4
FEIYING_BONUSES: Final[tuple[int, ...]] = (1, 2, 4, 6)


@dataclass(frozen=True)
class ClearRecord:
    """One finished stage, kept so 上一关 can undo it."""

    stage: str
    wish_gained: int


@dataclass(frozen=True)
class BondDeadline:
    """Where the bond count has to reach its maximum to still hit the target.

    status is "required" (raise it by ``stage``), "not_required" (the current
    bond count already suffices) or "impossible" (even maxing it now is short).
    """

    status: Literal["required", "not_required", "impossible"]
    stage: str | None = None


def feiying_bonus_for(level: int) -> int:
    """Flat wish the given bonus level adds, 0 at level 0."""
    return 0 if level < 1 else FEIYING_BONUSES[level - 1]


def max_wish_per_stage(bond_count: int, feiying_level: int) -> int:
    """Best case for one stage: a perfect clear at the given bond/bonus.

    The 绯英 bonus is flat, so a perfect clear only doubles the bond score.
    """
    return BOND_SCORES[bond_count] * 2 + feiying_bonus_for(feiying_level)


class GameState:
    """Mutable game state.

    Every mutation notifies subscribers, so any view connected via
    ``subscribe()`` repaints itself after each button press or edit.
    """

    def __init__(
        self,
        *,
        wish: int = 0,
        stage_index: int = 0,
        bond_count: int = MIN_BOND_COUNT,
        feiying_level: int = MIN_FEIYING_LEVEL,
    ) -> None:
        self._wish = max(0, wish)
        self._stage_index = min(max(0, stage_index), len(STAGES) - 1)
        self._bond_count = min(max(MIN_BOND_COUNT, bond_count), MAX_BOND_COUNT)
        self._feiying_level = min(max(MIN_FEIYING_LEVEL, feiying_level), MAX_FEIYING_LEVEL)
        self._listeners: list[Callable[[], None]] = []
        self._history: list[ClearRecord] = []

    # -- subscriptions --------------------------------------------------------

    def subscribe(self, listener: Callable[[], None]) -> None:
        self._listeners.append(listener)

    def _notify(self) -> None:
        for listener in tuple(self._listeners):
            listener()

    # -- read-only state ------------------------------------------------------

    @property
    def wish(self) -> int:
        return self._wish

    @property
    def stage(self) -> str:
        return STAGES[self._stage_index]

    @property
    def stage_index(self) -> int:
        return self._stage_index

    @property
    def bond_count(self) -> int:
        return self._bond_count

    @property
    def feiying_level(self) -> int:
        return self._feiying_level

    @property
    def history(self) -> tuple[ClearRecord, ...]:
        """Cleared stages in chronological order, oldest first."""
        return tuple(self._history)

    # -- derived values -------------------------------------------------------

    @property
    def feiying_bonus(self) -> int:
        """Flat wish added by the current bonus level (0 when there is none)."""
        if self._feiying_level < 1:
            return 0
        return FEIYING_BONUSES[self._feiying_level - 1]

    @property
    def wish_per_clear(self) -> int:
        return BOND_SCORES[self._bond_count] + self.feiying_bonus

    @property
    def wish_per_perfect_clear(self) -> int:
        return BOND_SCORES[self._bond_count] * 2 + self.feiying_bonus

    @property
    def next_small_goal(self) -> int | None:
        """Lowest small goal above the current wish, or None when all are met."""
        for goal in SMALL_GOALS:
            if goal > self._wish:
                return goal
        return None

    @property
    def remaining_stages(self) -> int:
        """Stages from the current one to the end, current included."""
        return len(STAGES) - self._stage_index

    @property
    def at_last_stage(self) -> bool:
        return self._stage_index >= len(STAGES) - 1

    def can_reach_with_feiying(self, level: int) -> bool:
        """Target still reachable if every remaining stage is best case at
        max bond count and the given bonus level."""
        best = self.remaining_stages * max_wish_per_stage(MAX_BOND_COUNT, level)
        return self._wish + best >= TARGET_WISH

    @property
    def goal_reachable(self) -> bool:
        """Target reachable when everything is maxed out from here on."""
        return self.can_reach_with_feiying(MAX_FEIYING_LEVEL)

    def bond_deadline(self, feiying_level: int | None = None) -> BondDeadline:
        """Latest stage where the bond count must already be max."""
        level = self._feiying_level if feiying_level is None else feiying_level
        needed = TARGET_WISH - self._wish
        if needed <= 0:
            return BondDeadline("not_required")

        current_gain = max_wish_per_stage(self._bond_count, level)
        max_gain = max_wish_per_stage(MAX_BOND_COUNT, level)
        end = len(STAGES)
        for k in range(end, self._stage_index - 1, -1):
            gained = (k - self._stage_index) * current_gain + (end - k) * max_gain
            if gained >= needed:
                return BondDeadline("not_required") if k == end else BondDeadline("required", STAGES[k])
        return BondDeadline("impossible")

    def min_feiying_level(self) -> int | None:
        """Lowest bonus level that still reaches the target, None if none does."""
        for level in range(MIN_FEIYING_LEVEL, MAX_FEIYING_LEVEL + 1):
            if self.can_reach_with_feiying(level):
                return level
        return None

    # -- mutations ------------------------------------------------------------

    def set_wish(self, value: int) -> None:
        value = max(0, value)
        if value == self._wish:
            return
        self._wish = value
        self._notify()

    def advance_stage(self, *, perfect: bool = False) -> None:
        """Clear the current stage: record the gain, add it, move on."""
        if self._stage_index >= len(STAGES) - 1:
            return
        gained = self.wish_per_perfect_clear if perfect else self.wish_per_clear
        self._history.append(ClearRecord(stage=self.stage, wish_gained=gained))
        self._wish += gained
        self._stage_index += 1
        self._notify()

    def back_stage(self) -> None:
        """Undo the most recent clear: drop its record and take back its wish."""
        if not self._history:
            return
        record = self._history.pop()
        self._wish = max(0, self._wish - record.wish_gained)
        self._stage_index -= 1
        self._notify()

    def change_bond_count(self, delta: int) -> None:
        value = min(max(MIN_BOND_COUNT, self._bond_count + delta), MAX_BOND_COUNT)
        if value == self._bond_count:
            return
        self._bond_count = value
        self._notify()

    def change_feiying_level(self, delta: int) -> None:
        value = min(max(MIN_FEIYING_LEVEL, self._feiying_level + delta), MAX_FEIYING_LEVEL)
        if value == self._feiying_level:
            return
        self._feiying_level = value
        self._notify()

    def reset(self) -> None:
        """Back to a fresh run: no wish, first stage, no history."""
        self._wish = 0
        self._stage_index = 0
        self._bond_count = MIN_BOND_COUNT
        self._feiying_level = MIN_FEIYING_LEVEL
        self._history.clear()
        self._notify()
