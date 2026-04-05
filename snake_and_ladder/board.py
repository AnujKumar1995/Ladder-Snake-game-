"""Board module — defines the game board with snakes and ladders."""

from __future__ import annotations

import random
from typing import Dict, Optional, Tuple


class Board:
    """Represents the Snake and Ladder game board."""

    DEFAULT_SNAKES: Dict[int, int] = {
        16: 6,
        47: 26,
        49: 11,
        62: 19,
        87: 24,
        93: 73,
        95: 75,
        99: 10,
    }

    DEFAULT_LADDERS: Dict[int, int] = {
        5:27,        
        9: 31,
        21: 42,        
        30:98,
        51: 67,
        61:96,
        71: 91        
    }

    def __init__(
        self,
        size: int = 100,
        snakes: Dict[int, int] | None = None,
        ladders: Dict[int, int] | None = None,
    ) -> None:
        self.size = size
        self.snakes = snakes if snakes is not None else dict(self.DEFAULT_SNAKES)
        self.ladders = ladders if ladders is not None else dict(self.DEFAULT_LADDERS)
        self._validate()

    def _validate(self) -> None:
        """Validate that snakes go down and ladders go up, with no overlaps."""
        for head, tail in self.snakes.items():
            if tail >= head:
                raise ValueError(
                    f"Snake at {head} must go DOWN (tail {tail} >= head {head})"
                )
            if head > self.size or tail < 1:
                raise ValueError(f"Snake {head}->{tail} is out of board bounds")

        for bottom, top in self.ladders.items():
            if top <= bottom:
                raise ValueError(
                    f"Ladder at {bottom} must go UP (top {top} <= bottom {bottom})"
                )
            if top > self.size or bottom < 1:
                raise ValueError(f"Ladder {bottom}->{top} is out of board bounds")

        overlap = set(self.snakes.keys()) & set(self.ladders.keys())
        if overlap:
            raise ValueError(f"Positions {overlap} have both a snake and a ladder")

    def get_final_position(self, position: int) -> Tuple[int, str]:
        """Return (final_position, event_description) after checking snakes/ladders."""
        if position in self.snakes:
            return self.snakes[position], f"Bitten by snake at {position}! Slid down to {self.snakes[position]}"
        if position in self.ladders:
            return self.ladders[position], f"Climbed ladder at {position}! Moved up to {self.ladders[position]}"
        return position, ""

    @staticmethod
    def roll_dice() -> int:
        """Roll a standard six-sided die."""
        return random.randint(1, 6)

    def display(self) -> str:
        """Return a text representation of snakes and ladders on the board."""
        lines = [f"Board Size: {self.size}"]
        lines.append("\nSnakes (head -> tail):")
        for head in sorted(self.snakes):
            lines.append(f"  {head} -> {self.snakes[head]}")
        lines.append("\nLadders (bottom -> top):")
        for bottom in sorted(self.ladders):
            lines.append(f"  {bottom} -> {self.ladders[bottom]}")
        return "\n".join(lines)
