import unittest
from threading import Event

from ai import SearchCancelled, choose_computer_move, choose_minimax_move, evaluate_state
from game_engine import apply_move, coordinate_to_position, state_from_rows


class AiTests(unittest.TestCase):
    def test_ai_selects_immediate_win(self):
        state = state_from_rows([
            ".......", ".......", ".......", ".......", "#O#....", "X......", "#......",
        ], current_player="O", max_moves=30)
        result = choose_computer_move(state, computer_player="O", time_limit_ms=1000, max_depth=4)
        self.assertEqual(coordinate_to_position("B3"), result.move.source)
        self.assertEqual(coordinate_to_position("B2"), result.move.destination)
        self.assertEqual("O", apply_move(state, result.move).winner)

    def test_terminal_evaluation_prefers_win(self):
        state = state_from_rows([
            ".......", ".......", ".......", ".......", ".......", ".......", "O......",
        ], current_player="X")
        self.assertGreater(evaluate_state(state, "O"), 900_000)
        self.assertLess(evaluate_state(state, "X"), -900_000)

    def test_minimax_and_alpha_beta_agree(self):
        state = state_from_rows([
            "X.....O", ".......", "..X.O..", "...#...", "..O.X..", ".......", "O.....X",
        ], current_player="X", max_moves=40)
        minimax = choose_minimax_move(state, computer_player="X", depth=3)
        alpha_beta = choose_computer_move(state, computer_player="X", time_limit_ms=2000, max_depth=3)
        self.assertEqual(3, alpha_beta.depth)
        self.assertEqual(minimax.score, alpha_beta.score)

    def test_search_honors_cancellation(self):
        state = state_from_rows([
            "X.....O", ".......", "..X.O..", "...#...", "..O.X..", ".......", "O.....X",
        ], current_player="X", max_moves=100)
        cancelled = Event()
        cancelled.set()
        with self.assertRaises(SearchCancelled):
            choose_computer_move(state, cancel_event=cancelled)


if __name__ == "__main__":
    unittest.main()
