import unittest

from game_engine import (
    Move,
    apply_move,
    coordinate_to_position,
    legal_moves,
    position_to_coordinate,
    state_from_rows,
    terminal_test,
    validate_initial_state,
)


def move(source: str, destination: str) -> Move:
    return Move(coordinate_to_position(source), coordinate_to_position(destination))


class GameEngineTests(unittest.TestCase):
    def test_coordinates_use_bottom_left_as_a1(self):
        self.assertEqual((6, 0), coordinate_to_position("A1"))
        self.assertEqual((0, 6), coordinate_to_position("g7"))
        self.assertEqual("A1", position_to_coordinate((6, 0)))
        self.assertIsNone(coordinate_to_position("H2"))

    def test_moves_are_one_square_and_orthogonal(self):
        state = state_from_rows([
            ".......", ".......", ".......", "..#....", "..X....", "..O....", ".......",
        ])
        coordinates = sorted(
            f"{position_to_coordinate(item.source)}-{position_to_coordinate(item.destination)}"
            for item in legal_moves(state)
        )
        self.assertEqual(["C3-B3", "C3-D3"], coordinates)

    def test_friendly_piece_is_captured(self):
        state = state_from_rows([
            ".......", ".......", ".......", "#......", "XO.....", ".......", "X......",
        ])
        result = apply_move(state, move("A1", "A2"))
        self.assertEqual(".", result.board[4][0])
        self.assertEqual([("A3", "X")], [
            (position_to_coordinate(piece.position), piece.player) for piece in result.last_captured
        ])

    def test_one_move_captures_both_colors_simultaneously(self):
        state = state_from_rows([
            "......O", "..#....", ".#O#...", ".X.....", ".#X#...", "..#....", "......X",
        ])
        result = apply_move(state, move("B4", "C4"))
        self.assertEqual([("C5", "O"), ("C3", "X")], [
            (position_to_coordinate(piece.position), piece.player) for piece in result.last_captured
        ])

    def test_move_limit_uses_piece_count(self):
        state = state_from_rows([
            "X......", ".......", "..X....", ".......", "....O..", ".......", ".......",
        ], current_player="O", move_count=12, max_moves=12)
        result = terminal_test(state)
        self.assertTrue(result.terminal)
        self.assertEqual("X", result.winner)
        self.assertEqual("move-limit", result.reason)

    def test_no_legal_move_loses(self):
        state = state_from_rows([
            "X#....O", "#......", ".......", ".......", ".......", ".......", ".......",
        ])
        result = terminal_test(state)
        self.assertTrue(result.terminal)
        self.assertEqual("O", result.winner)

    def test_manual_setup_rejects_blocked_human_piece(self):
        state = state_from_rows([
            "..XXXOO", "......O", "......O", ".......", ".......", "#......", "X#.....",
        ])
        with self.assertRaisesRegex(ValueError, "bloke"):
            validate_initial_state(state)

    def test_assignment_setup_accepts_four_playable_pieces_per_side(self):
        state = state_from_rows([
            "X.....O", ".......", "..X.O..", "...#...", "..O.X..", ".......", "O.....X",
        ])
        validate_initial_state(state)


if __name__ == "__main__":
    unittest.main()
