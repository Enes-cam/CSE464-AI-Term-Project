"""Minimax ile alpha-beta'yı aynı durumda ve derinlikte karşılaştırır."""

import sys

from ai import choose_computer_move, choose_minimax_move
from game_engine import position_to_coordinate, state_from_rows

state = state_from_rows([
    "X.....O", ".......", "..X.O..", "...#...", "..O.X..", ".......", "O.....X",
], current_player="X", max_moves=40)
depth = int(sys.argv[1]) if len(sys.argv) > 1 else 4

minimax = choose_minimax_move(state, computer_player="X", depth=depth)
alpha_beta = choose_computer_move(state, computer_player="X", time_limit_ms=60_000, max_depth=depth)


def move_text(result) -> str:
    return f"{position_to_coordinate(result.move.source)} → {position_to_coordinate(result.move.destination)}"


print(f"\nArama karşılaştırması · derinlik {depth}\n")
print(f"{'Algoritma':<14}{'Hamle':<12}{'Skor':<10}{'Düğüm':<12}{'Budama':<10}{'Süre'}")
print("-" * 70)
print(f"{'Minimax':<14}{move_text(minimax):<12}{minimax.score:<10}{minimax.nodes:<12}{0:<10}{minimax.time_ms:.2f} ms")
print(f"{'Alpha-beta':<14}{move_text(alpha_beta):<12}{alpha_beta.score:<10}{alpha_beta.nodes:<12}{alpha_beta.prunes:<10}{alpha_beta.time_ms:.2f} ms")
print(f"\nDüğüm azalması: {(1 - alpha_beta.nodes / minimax.nodes) * 100:.1f}%")
