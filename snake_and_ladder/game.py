"""Game engine — orchestrates a Snake and Ladder game session."""

from typing import List, Optional, Tuple

from .board import Board
from .player import Player


class Game:
    """Manages the game loop and turn logic."""

    def __init__(self, player_names: List[str]) -> None:
        if len(player_names) < 2:
            raise ValueError("At least 2 players are required")
        if len(player_names) > 4:
            raise ValueError("Maximum 4 players allowed")
        if len(player_names) != len(set(player_names)):
            raise ValueError("Player names must be unique")

        self.board = Board()
        self.players = [Player(name) for name in player_names]
        self.current_player_index = 0
        self.winner: Optional[Player] = None
        self.turn_count = 0
        self.history: List[str] = []

    @property
    def current_player(self) -> Player:
        return self.players[self.current_player_index]

    @property
    def is_over(self) -> bool:
        return self.winner is not None

    def play_turn(self, dice_value: Optional[int] = None) -> str:
        """Play one turn for the current player. Returns a description of what happened."""
        if self.is_over:
            return f"Game already over! {self.winner.name} won."

        player = self.current_player
        roll = dice_value if dice_value is not None else Board.roll_dice()
        self.turn_count += 1

        log_parts = [f"Turn {self.turn_count}: {player.name} rolled a {roll}"]

        new_pos = player.position + roll

        if new_pos > self.board.size:
            log_parts.append(
                f"  {player.name} stays at {player.position} (needs exact roll to reach {self.board.size})"
            )
        else:
            log_parts.append(f"  Moved from {player.position} to {new_pos}")
            final_pos, event = self.board.get_final_position(new_pos)
            if event:
                log_parts.append(f"  {event}")
            player.move(final_pos)

            if player.has_won:
                self.winner = player
                log_parts.append(f"  {player.name} wins the game!")

        log = "\n".join(log_parts)
        self.history.append(log)

        # Advance to next player
        self.current_player_index = (self.current_player_index + 1) % len(self.players)

        return log

    def get_status(self) -> str:
        """Return a status string showing all player positions."""
        lines = ["--- Player Positions ---"]
        for p in self.players:
            marker = " (WINNER!)" if p == self.winner else ""
            lines.append(f"  {p.name}: {p.position}{marker}")
        return "\n".join(lines)

    def auto_play(self, max_turns: int = 1000) -> str:
        """Simulate the full game automatically. Returns the game log."""
        while not self.is_over and self.turn_count < max_turns:
            self.play_turn()

        if not self.is_over:
            return "Game did not finish within the turn limit."

        summary = [
            "=" * 40,
            "GAME OVER",
            f"Winner: {self.winner.name} in {self.turn_count} turns",
            "=" * 40,
        ]
        return "\n".join(self.history) + "\n" + "\n".join(summary)
