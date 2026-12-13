"""Minimax, alpha-beta pruning ve sezgisel değerlendirme fonksiyonları."""

from __future__ import annotations

from dataclasses import dataclass
from threading import Event
from time import perf_counter

from game_engine import (
    DIRECTIONS,
    EMPTY,
    GameState,
    Move,
    count_pieces,
    is_inside,
    legal_moves,
    other_player,
    successor,
    terminal_test,
)

WIN_SCORE = 1_000_000


class SearchCancelled(Exception):
    """Yeni oyun gibi bir kullanıcı işlemi aramayı durdurduğunda kullanılır."""


@dataclass(frozen=True)
class SearchResult:
    move: Move | None
    depth: int
    nodes: int
    prunes: int
    score: int | None
    time_ms: float


def _blocked_side_count(state: GameState, player: str) -> int:
    total = 0
    for row in range(len(state.board)):
        for col in range(len(state.board[row])):
            if state.board[row][col] != player:
                continue
            for row_delta, col_delta in DIRECTIONS:
                next_row, next_col = row + row_delta, col + col_delta
                if not is_inside(next_row, next_col) or state.board[next_row][next_col] != EMPTY:
                    total += 1
    return total


def evaluate_state(state: GameState, computer_player: str) -> int:
    terminal = terminal_test(state)
    if terminal.terminal:
        if terminal.winner == "DRAW":
            return 0
        return (WIN_SCORE - state.move_count) if terminal.winner == computer_player else (-WIN_SCORE + state.move_count)

    opponent = other_player(computer_player)
    material = count_pieces(state, computer_player) - count_pieces(state, opponent)
    mobility = len(legal_moves(state, computer_player)) - len(legal_moves(state, opponent))
    pressure = _blocked_side_count(state, opponent) - _blocked_side_count(state, computer_player)
    return material * 1000 + mobility * 20 + pressure * 12


def _check_cancel(cancel_event: Event | None, deadline: float | None = None) -> None:
    if cancel_event is not None and cancel_event.is_set():
        raise SearchCancelled
    if deadline is not None and perf_counter() >= deadline:
        raise TimeoutError


def minimax(
    state: GameState, depth: int, computer_player: str, stats: dict[str, int],
    cancel_event: Event | None = None
) -> int:
    _check_cancel(cancel_event)
    stats["nodes"] += 1
    if depth == 0 or terminal_test(state).terminal:
        return evaluate_state(state, computer_player)

    moves = legal_moves(state)
    values = [
        minimax(successor(state, move), depth - 1, computer_player, stats, cancel_event)
        for move in moves
    ]
    return max(values) if state.current_player == computer_player else min(values)


def choose_minimax_move(
    state: GameState, *, computer_player: str | None = None, depth: int = 3,
    cancel_event: Event | None = None
) -> SearchResult:
    started = perf_counter()
    computer_player = computer_player or state.current_player
    moves = legal_moves(state)
    if not moves:
        return SearchResult(None, depth, 0, 0, None, 0.0)

    maximizing = state.current_player == computer_player
    best_move = moves[0]
    best_score = -float("inf") if maximizing else float("inf")
    stats = {"nodes": 0}
    for move in moves:
        _check_cancel(cancel_event)
        score = minimax(successor(state, move), depth - 1, computer_player, stats, cancel_event)
        if (maximizing and score > best_score) or (not maximizing and score < best_score):
            best_move, best_score = move, score
    return SearchResult(best_move, depth, stats["nodes"], 0, int(best_score), (perf_counter() - started) * 1000)


def _ordered_moves(state: GameState, computer_player: str, maximizing: bool) -> list[Move]:
    moves = legal_moves(state)
    return sorted(
        moves,
        key=lambda move: evaluate_state(successor(state, move), computer_player),
        reverse=maximizing,
    )


def alpha_beta(
    state: GameState, depth: int, alpha: float, beta: float, computer_player: str,
    deadline: float, stats: dict[str, int], cancel_event: Event | None = None
) -> int:
    _check_cancel(cancel_event, deadline)
    stats["nodes"] += 1
    if depth == 0 or terminal_test(state).terminal:
        return evaluate_state(state, computer_player)

    maximizing = state.current_player == computer_player
    moves = _ordered_moves(state, computer_player, maximizing)
    if maximizing:
        value = -float("inf")
        for move in moves:
            value = max(value, alpha_beta(successor(state, move), depth - 1, alpha, beta, computer_player, deadline, stats, cancel_event))
            alpha = max(alpha, value)
            if alpha >= beta:
                stats["prunes"] += 1
                break
        return int(value)

    value = float("inf")
    for move in moves:
        value = min(value, alpha_beta(successor(state, move), depth - 1, alpha, beta, computer_player, deadline, stats, cancel_event))
        beta = min(beta, value)
        if alpha >= beta:
            stats["prunes"] += 1
            break
    return int(value)


def choose_computer_move(
    state: GameState, *, computer_player: str | None = None, time_limit_ms: int = 4800,
    max_depth: int = 20, cancel_event: Event | None = None
) -> SearchResult:
    """Iterative deepening ile süre içinde tamamlanan son derinliği döndürür."""
    started = perf_counter()
    computer_player = computer_player or state.current_player
    moves = legal_moves(state)
    if not moves:
        return SearchResult(None, 0, 0, 0, None, 0.0)

    deadline = started + max(1, time_limit_ms) / 1000
    best = SearchResult(moves[0], 0, 0, 0, -WIN_SCORE, 0.0)
    for depth in range(1, max_depth + 1):
        stats = {"nodes": 0, "prunes": 0}
        depth_move = moves[0]
        depth_score = -float("inf")
        try:
            for move in _ordered_moves(state, computer_player, True):
                _check_cancel(cancel_event, deadline)
                score = alpha_beta(
                    successor(state, move), depth - 1, -float("inf"), float("inf"),
                    computer_player, deadline, stats, cancel_event,
                )
                if score > depth_score:
                    depth_move, depth_score = move, score
            best = SearchResult(
                depth_move, depth, stats["nodes"], stats["prunes"], int(depth_score),
                (perf_counter() - started) * 1000,
            )
            if abs(depth_score) >= WIN_SCORE - state.max_moves:
                break
        except TimeoutError:
            break
    return SearchResult(
        best.move, best.depth, best.nodes, best.prunes, best.score,
        (perf_counter() - started) * 1000,
    )
