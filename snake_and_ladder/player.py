"""Player module — represents a player in the game."""


class Player:
    """Represents a player on the board."""

    def __init__(self, name: str) -> None:
        if not name or not name.strip():
            raise ValueError("Player name cannot be empty")
        self.name = name.strip()
        self.position = 0  # 0 means not yet on the board

    def move(self, new_position: int) -> None:
        """Update the player's position."""
        self.position = new_position

    @property
    def has_won(self) -> bool:
        """Check if the player reached exactly position 100."""
        return self.position == 100

    def __repr__(self) -> str:
        return f"Player(name={self.name!r}, position={self.position})"
