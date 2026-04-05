"""Tests for the Player class."""

import pytest

from snake_and_ladder.player import Player


class TestPlayer:
    """Unit tests for Player."""

    def test_create_player(self):
        p = Player("Alice")
        assert p.name == "Alice"
        assert p.position == 0

    def test_empty_name_raises(self):
        with pytest.raises(ValueError, match="cannot be empty"):
            Player("")

    def test_whitespace_name_raises(self):
        with pytest.raises(ValueError, match="cannot be empty"):
            Player("   ")

    def test_name_stripped(self):
        p = Player("  Bob  ")
        assert p.name == "Bob"

    def test_move(self):
        p = Player("Alice")
        p.move(42)
        assert p.position == 42

    def test_has_won_false(self):
        p = Player("Alice")
        p.move(99)
        assert p.has_won is False

    def test_has_won_true(self):
        p = Player("Alice")
        p.move(100)
        assert p.has_won is True

    def test_repr(self):
        p = Player("Alice")
        assert "Alice" in repr(p)
        assert "0" in repr(p)
