import unittest
from unittest.mock import patch

from cli import assignment_setup
from game_engine import count_pieces


class CliSetupTests(unittest.TestCase):
    def test_assignment_setup_reads_blocked_o_and_x_coordinates(self):
        answers = iter([
            "D4",
            "G7", "E5", "C3", "A1",
            "A7", "C5", "E3", "G1",
        ])
        with patch("builtins.input", side_effect=lambda _prompt: next(answers)):
            state = assignment_setup(blocked_count=1, max_moves=40)

        self.assertEqual("#", state.board[3][3])
        self.assertEqual(4, count_pieces(state, "O"))
        self.assertEqual(4, count_pieces(state, "X"))
        self.assertEqual(40, state.max_moves)


if __name__ == "__main__":
    unittest.main()
