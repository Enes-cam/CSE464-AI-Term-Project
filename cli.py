"""Blockade terminal arayüzü."""

from __future__ import annotations

from ai import choose_computer_move
from game_engine import (
    BLOCKED,
    EMPTY,
    GameState,
    Move,
    apply_move,
    coordinate_to_position,
    count_pieces,
    empty_board,
    legal_moves,
    other_player,
    position_to_coordinate,
    validate_initial_state,
)


def ask_integer(question: str, minimum: int, maximum: int, default: int) -> int:
    while True:
        text = input(f"{question} [{default}]: ").strip()
        try:
            value = default if not text else int(text)
            if minimum <= value <= maximum:
                return value
        except ValueError:
            pass
        print(f"{minimum} ile {maximum} arasında bir tam sayı gir.")


def ask_choice(question: str, choices: tuple[str, ...]) -> str:
    lookup = {choice.upper(): choice for choice in choices}
    while True:
        answer = input(f"{question} ({'/'.join(choices)}): ").strip().upper()
        if answer in lookup:
            return lookup[answer]
        print("Geçerli seçenekler:", ", ".join(choices))


def print_board(state: GameState) -> None:
    print("\n    A   B   C   D   E   F   G")
    print("  +---+---+---+---+---+---+---+")
    for index, row in enumerate(state.board):
        print(f"{7-index} | {' | '.join(row)} | {7-index}")
        print("  +---+---+---+---+---+---+---+")
    print("    A   B   C   D   E   F   G")
    print(f"Hamle {state.move_count}/{state.max_moves} · X: {count_pieces(state, 'X')} · O: {count_pieces(state, 'O')}")


def assignment_setup(blocked_count: int, max_moves: int) -> GameState:
    """PDF'deki sırayla kapalı kareleri, 4 O'yu ve 4 X'i kullanıcıdan alır."""
    while True:
        state = GameState(empty_board(), max_moves=max_moves)
        groups = (
            (BLOCKED, blocked_count, "kapalı kare"),
            ("O", 4, "O taşı"),
            ("X", 4, "X taşı"),
        )
        for value, count, label in groups:
            for index in range(1, count + 1):
                while True:
                    position = coordinate_to_position(input(f"{label} {index}/{count}: "))
                    if position is None:
                        print("A1 ile G7 arasında koordinat gir.")
                    elif state.board[position[0]][position[1]] != EMPTY:
                        print("Bu hücre dolu.")
                    else:
                        state.board[position[0]][position[1]] = value
                        break
        try:
            validate_initial_state(state)
            return state
        except ValueError as error:
            print(f"Bu başlangıç geçersiz: {error}. Kurulumu yeniden gir.\n")


def main() -> None:
    print("\nBLOCKADE · PYTHON SÜRÜMÜ\n")
    max_moves = ask_integer("Maksimum hamle", 1, 1000, 50)
    blocked_count = ask_integer("Kapalı kare sayısı", 0, 20, 4)
    state = assignment_setup(blocked_count, max_moves)

    starting_side = ask_choice("Kim başlayacak", ("Player", "Computer"))
    computer_symbol = ask_choice("Bilgisayar hangi taşı kullanacak", ("O", "X"))
    human_symbol = other_player(computer_symbol)
    state.current_player = human_symbol if starting_side == "Player" else computer_symbol
    print(
        f"Oyuncu: {human_symbol} · Bilgisayar: {computer_symbol} · "
        f"İlk sıra: {starting_side}"
    )

    while not state.winner:
        print_board(state)
        if state.current_player == computer_symbol:
            print("Bilgisayar düşünüyor…")
            result = choose_computer_move(state, computer_player=computer_symbol)
            state = apply_move(state, result.move)
            print(
                f"{position_to_coordinate(result.move.source)} → {position_to_coordinate(result.move.destination)} "
                f"· d{result.depth} · {result.nodes} düğüm · {result.prunes} budama"
            )
            continue

        while True:
            parts = input(f"{human_symbol} hamlesi (C4 C5): ").upper().split()
            if len(parts) == 2:
                source, destination = map(coordinate_to_position, parts)
                candidate = Move(source, destination) if source and destination else None
                if candidate in legal_moves(state):
                    state = apply_move(state, candidate)
                    break
            print("Geçersiz hamle.")

    print_board(state)
    print("Berabere." if state.winner == "DRAW" else f"Kazanan: {state.winner}")


if __name__ == "__main__":
    main()
