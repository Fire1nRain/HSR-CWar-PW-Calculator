"""Tests for logic.py. Run with: python -m unittest"""

import unittest

from logic import (
    FEIYING_BONUSES,
    MAX_FEIYING_LEVEL,
    STAGES,
    ClearRecord,
    GameState,
    feiying_bonus_for,
    max_wish_per_stage,
)


class ScoringTest(unittest.TestCase):
    def test_bonus_is_not_doubled_by_perfect_clear(self):
        state = GameState(bond_count=9, feiying_level=4)
        self.assertEqual(state.wish_per_clear, 66)
        self.assertEqual(state.wish_per_perfect_clear, 126)

    def test_low_bond_counts_only_gain_the_bonus(self):
        state = GameState(bond_count=1, feiying_level=1)
        self.assertEqual(state.wish_per_clear, 1)
        self.assertEqual(state.wish_per_perfect_clear, 1)

    def test_max_wish_per_stage(self):
        self.assertEqual(max_wish_per_stage(9, 4), 126)
        self.assertEqual(max_wish_per_stage(5, 2), 22)
        self.assertEqual(max_wish_per_stage(3, 0), 6)

    def test_feiying_bonus_ladder(self):
        self.assertEqual(feiying_bonus_for(0), 0)
        self.assertEqual([feiying_bonus_for(i) for i in range(1, 5)], list(FEIYING_BONUSES))


class ClearTest(unittest.TestCase):
    def setUp(self):
        self.state = GameState(bond_count=5, feiying_level=2)

    def test_clear_adds_wish_records_and_advances(self):
        self.state.advance_stage()
        self.assertEqual(self.state.wish, 12)
        self.assertEqual(self.state.stage, "1-2")
        self.assertEqual(self.state.history, (ClearRecord(stage="1-1", wish_gained=12),))

    def test_perfect_clear_gains_double_score(self):
        self.state.advance_stage(perfect=True)
        self.assertEqual(self.state.wish, 22)
        self.assertEqual(self.state.stage, "1-2")

    def test_back_undoes_the_last_clear(self):
        self.state.advance_stage()
        self.state.advance_stage(perfect=True)
        self.state.back_stage()
        self.assertEqual(self.state.stage, "1-2")
        self.assertEqual(self.state.wish, 12)
        self.assertEqual(len(self.state.history), 1)

    def test_back_without_history_does_nothing(self):
        self.state.back_stage()
        self.assertEqual(self.state.stage, "1-1")
        self.assertEqual(self.state.wish, 0)
        self.assertEqual(self.state.history, ())

    def test_last_stage_cannot_be_cleared(self):
        state = GameState(stage_index=len(STAGES) - 1)
        state.advance_stage()
        self.assertTrue(state.at_last_stage)
        self.assertEqual(state.wish, 0)
        self.assertEqual(state.history, ())

    def test_reset_restores_initial_state(self):
        state = GameState(bond_count=9, feiying_level=4)
        state.advance_stage(perfect=True)
        state.advance_stage()
        state.reset()
        self.assertEqual(state.wish, 0)
        self.assertEqual(state.stage, "1-1")
        self.assertEqual(state.bond_count, 1)
        self.assertEqual(state.feiying_level, 0)
        self.assertEqual(state.history, ())

    def test_undo_never_drops_below_zero(self):
        state = GameState(bond_count=9, feiying_level=4)
        state.advance_stage()
        state.set_wish(10)
        state.back_stage()
        self.assertEqual(state.wish, 0)


class LimitsTest(unittest.TestCase):
    def test_bond_count_is_clamped(self):
        state = GameState(bond_count=1)
        for _ in range(20):
            state.change_bond_count(1)
        self.assertEqual(state.bond_count, 9)
        for _ in range(20):
            state.change_bond_count(-1)
        self.assertEqual(state.bond_count, 1)

    def test_feiying_level_is_clamped(self):
        state = GameState()
        for _ in range(20):
            state.change_feiying_level(1)
        self.assertEqual(state.feiying_level, MAX_FEIYING_LEVEL)
        for _ in range(20):
            state.change_feiying_level(-1)
        self.assertEqual(state.feiying_level, 0)


class SmallGoalTest(unittest.TestCase):
    def test_next_goal_skips_reached_ones(self):
        self.assertEqual(GameState(wish=0).next_small_goal, 18)
        self.assertEqual(GameState(wish=17).next_small_goal, 18)
        self.assertEqual(GameState(wish=18).next_small_goal, 36)
        self.assertEqual(GameState(wish=60).next_small_goal, 80)
        self.assertEqual(GameState(wish=80).next_small_goal, 120)
        self.assertEqual(GameState(wish=899).next_small_goal, 900)
        self.assertIsNone(GameState(wish=900).next_small_goal)


class FeasibilityTest(unittest.TestCase):
    def test_fresh_state_is_hopeful(self):
        self.assertTrue(GameState().goal_reachable)

    def test_too_far_behind_with_few_stages_left(self):
        state = GameState(wish=100, stage_index=14)  # 5 stages left, max 630
        self.assertFalse(state.goal_reachable)

    def test_deadline_with_max_bonus(self):
        deadline = GameState().bond_deadline(MAX_FEIYING_LEVEL)
        self.assertEqual(deadline.status, "required")
        self.assertEqual(deadline.stage, "2-6")

    def test_deadline_with_current_bonus(self):
        deadline = GameState().bond_deadline()
        self.assertEqual(deadline.status, "required")
        self.assertEqual(deadline.stage, "2-5")

    def test_deadline_not_required_when_bond_is_max(self):
        self.assertEqual(GameState(bond_count=9).bond_deadline().status, "not_required")

    def test_deadline_impossible(self):
        deadline = GameState(wish=100, stage_index=14).bond_deadline()
        self.assertEqual(deadline.status, "impossible")

    def test_min_feiying_level(self):
        state = GameState(wish=299, stage_index=14)  # needs 601 from 5 stages
        self.assertFalse(state.can_reach_with_feiying(0))
        self.assertEqual(state.min_feiying_level(), 1)
        self.assertTrue(state.goal_reachable)

    def test_min_feiying_level_none_when_hopeless(self):
        self.assertIsNone(GameState(wish=100, stage_index=18).min_feiying_level())


class NotifyTest(unittest.TestCase):
    def test_listeners_run_on_every_change(self):
        state = GameState()
        calls = []
        state.subscribe(lambda: calls.append(state.wish))
        state.advance_stage()
        state.change_bond_count(1)
        state.back_stage()
        self.assertEqual(len(calls), 3)

    def test_no_notification_without_a_change(self):
        state = GameState(bond_count=9)
        calls = []
        state.subscribe(lambda: calls.append(1))
        state.change_bond_count(1)
        state.set_wish(0)
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
