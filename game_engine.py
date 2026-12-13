"""Blockade oyun kuralları ve durum geçişleri.

Bu modül giriş/çıkış kodu içermez. Terminal uygulaması bu public fonksiyonları
kullandığı için oyunun bütün kuralları tek yerde tanımlıdır.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

BOARD_SIZE = 7
EMPTY = "."
BLOCKED = "#"
PLAYERS = ("X", "O")
DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))

Position = tuple[int, int]


@dataclass(frozen=True)
class Move:
    source: Position
    destination: Position


@dataclass(frozen=True)
class CapturedPiece:
    position: Position
    player: str


@dataclass
class GameState:
    board: list[list[str]]
    current_player: str = "X"
    move_count: int = 0
    max_moves: int = 50
    winner: str | None = None
    reason: str | None = None
    last_move: Move | None = None
    last_captured: list[CapturedPiece] = field(default_factory=list)

    def clone(self) -> "GameState":
        return GameState(
            board=[row.copy() for row in self.board],
            current_player=self.current_player,
            move_count=self.move_count,
            max_moves=self.max_moves,
            winner=self.winner,
            reason=self.reason,
            last_move=self.last_move,
            last_captured=self.last_captured.copy(),
        )


@dataclass(frozen=True)
class TerminalResult:
    terminal: bool
    winner: str | None = None
    reason: str | None = None


def other_player(player: str) -> str:
    return "O" if player == "X" else "X"


def empty_board() -> list[list[str]]:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def is_inside(row: int, col: int) -> bool:
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE


def coordinate_to_position(coordinate: str) -> Position | None:
    text = str(coordinate).strip().upper()
    if len(text) != 2 or text[0] not in "ABCDEFG" or text[1] not in "1234567":
        return None
    return BOARD_SIZE - int(text[1]), ord(text[0]) - ord("A")


def position_to_coordinate(position: Position) -> str | None:
    row, col = position
    if not is_inside(row, col):
        return None
    return f"{chr(ord('A') + col)}{BOARD_SIZE - row}"


def count_pieces(state: GameState, player: str) -> int:
    return sum(cell == player for row in state.board for cell in row)


def legal_moves(state: GameState, player: str | None = None) -> list[Move]:
    """Bir oyuncunun bütün tek-kare yatay/dikey hamlelerini üretir."""
    active_player = player or state.current_player
    moves: list[Move] = []
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if state.board[row][col] != active_player:
                continue
            for row_delta, col_delta in DIRECTIONS:
                target = row + row_delta, col + col_delta
                if is_inside(*target) and state.board[target[0]][target[1]] == EMPTY:
                    moves.append(Move((row, col), target))
    return moves


def captured_pieces(state: GameState) -> list[CapturedPiece]:
    """Bloke olan bütün taşları, henüz hiçbirini silmeden belirler.

    Önce listeleyip sonra topluca silmek capture sonucunun tarama sırasına göre
    değişmesini önler ve friendly fire davranışını doğal olarak kapsar.
    """
    captured: list[CapturedPiece] = []
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            player = state.board[row][col]
            if player not in PLAYERS:
                continue
            can_escape = any(
                is_inside(row + row_delta, col + col_delta)
                and state.board[row + row_delta][col + col_delta] == EMPTY
                for row_delta, col_delta in DIRECTIONS
            )
            if not can_escape:
                captured.append(CapturedPiece((row, col), player))
    return captured


def terminal_test(state: GameState) -> TerminalResult:
    """Alpha-beta ve gerçek oyun tarafından kullanılan terminal-state testi."""
    x_count = count_pieces(state, "X")
    o_count = count_pieces(state, "O")
    if x_count == 0 and o_count == 0:
        return TerminalResult(True, "DRAW", "all-captured")
    if x_count == 0:
        return TerminalResult(True, "O", "all-captured")
    if o_count == 0:
        return TerminalResult(True, "X", "all-captured")

    if state.move_count >= state.max_moves:
        winner = "DRAW" if x_count == o_count else ("X" if x_count > o_count else "O")
        return TerminalResult(True, winner, "move-limit")

    if not legal_moves(state, state.current_player):
        return TerminalResult(True, other_player(state.current_player), "no-legal-moves")
    return TerminalResult(False)


def apply_move(state: GameState, move: Move, *, validate: bool = True) -> GameState:
    """Bir hamleyi uygular; bu fonksiyon aynı zamanda successor fonksiyonudur."""
    if state.winner is not None or state.reason is not None:
        raise ValueError("The game is already over")
    if validate and move not in legal_moves(state):
        raise ValueError("Illegal move")

    next_state = state.clone()
    moving_player = state.current_player
    source_row, source_col = move.source
    target_row, target_col = move.destination
    next_state.board[source_row][source_col] = EMPTY
    next_state.board[target_row][target_col] = moving_player

    next_state.last_captured = captured_pieces(next_state)
    for piece in next_state.last_captured:
        row, col = piece.position
        next_state.board[row][col] = EMPTY

    next_state.last_move = move
    next_state.move_count += 1
    next_state.current_player = other_player(moving_player)
    result = terminal_test(next_state)
    next_state.winner = result.winner
    next_state.reason = result.reason
    return next_state


def successor(state: GameState, move: Move) -> GameState:
    """Arama ağacı için tam kurallı bir çocuk durum üretir."""
    return apply_move(state, move)


def state_from_rows(
    rows: Iterable[str], *, current_player: str = "X", move_count: int = 0, max_moves: int = 50
) -> GameState:
    row_list = list(rows)
    if len(row_list) != BOARD_SIZE or any(len(row) != BOARD_SIZE for row in row_list):
        raise ValueError("Board must contain seven rows of seven cells")
    if any(cell not in (EMPTY, BLOCKED, *PLAYERS) for row in row_list for cell in row):
        raise ValueError("Board contains an unknown cell")
    return GameState([list(row) for row in row_list], current_player, move_count, max_moves)


def validate_initial_state(state: GameState) -> None:
    """PDF uyumlu başlangıcın taş sayılarını ve oynanabilirliğini doğrular."""
    if count_pieces(state, "X") != 4 or count_pieces(state, "O") != 4:
        raise ValueError("başlangıçta her tarafta tam 4 taş olmalı")
    if captured_pieces(state):
        raise ValueError("başlangıçta bloke edilmiş taş olamaz")
    if not legal_moves(state, "X") or not legal_moves(state, "O"):
        raise ValueError("iki tarafın da en az bir yasal hamlesi olmalı")
