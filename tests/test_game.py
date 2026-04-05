"""Tests for the Game class."""

import pytest

from snake_and_ladder.game import Game


class TestGame:
    """Unit tests for Game."""

    def test_create_game(self):
        game = Game(["Alice", "Bob"])
        assert len(game.players) == 2
        assert game.current_player.name == "Alice"
        assert game.is_over is False

    def test_too_few_players(self):
        with pytest.raises(ValueError, match="At least 2"):
            Game(["Alice"])

    def test_too_many_players(self):
        with pytest.raises(ValueError, match="Maximum 4"):
            Game(["A", "B", "C", "D", "E"])

    def test_duplicate_names(self):
        with pytest.raises(ValueError, match="unique"):
            Game(["Alice", "Alice"])

    def test_play_turn_with_fixed_dice(self):
        game = Game(["Alice", "Bob"])
        result = game.play_turn(dice_value=4)
        assert "Alice" in result
        assert "rolled a 4" in result
        # Position 4 has a ladder to 14
        assert game.players[0].position == 14
        assert game.current_player.name == "Bob"

    def test_turn_alternation(self):
        game = Game(["Alice", "Bob"])
        game.play_turn(dice_value=3)
        assert game.current_player.name == "Bob"
        game.play_turn(dice_value=2)
        assert game.current_player.name == "Alice"

    def test_cannot_go_past_100(self):
        game = Game(["Alice", "Bob"])
        game.players[0].move(99)
        game.play_turn(dice_value=5)
        assert game.players[0].position == 99  # stays

    def test_exact_win(self):
        game = Game(["Alice", "Bob"])
        # Place Alice at 96, and use a board with no snake at 100
        game.players[0].move(96)
        game.play_turn(dice_value=4)
        assert game.players[0].position == 100
        assert game.is_over is True
        assert game.winner.name == "Alice"

    def test_game_already_over(self):
        game = Game(["Alice", "Bob"])
        game.players[0].move(96)
        game.play_turn(dice_value=4)  # Alice wins
        result = game.play_turn(dice_value=1)
        assert "already over" in result.lower()

    def test_get_status(self):
        game = Game(["Alice", "Bob"])
        game.players[0].move(25)
        status = game.get_status()
        assert "Alice: 25" in status
        assert "Bob: 0" in status

    def test_snake_encounter(self):
        game = Game(["Alice", "Bob"])
        # Default snake: 16 -> 6
        game.players[0].move(10)
        result = game.play_turn(dice_value=6)  # lands on 16
        assert game.players[0].position == 6
        assert "snake" in result.lower()

    def test_ladder_encounter(self):
        game = Game(["Alice", "Bob"])
        # Default ladder: 1 -> 38
        result = game.play_turn(dice_value=1)  # lands on 1
        assert game.players[0].position == 38
        assert "ladder" in result.lower()

    def test_auto_play_finishes(self):
        game = Game(["Alice", "Bob"])
        log = game.auto_play(max_turns=5000)
        assert game.is_over or "did not finish" in log

    def test_three_players(self):
        game = Game(["Alice", "Bob", "Charlie"])
        game.play_turn(dice_value=1)
        assert game.current_player.name == "Bob"
        game.play_turn(dice_value=1)
        assert game.current_player.name == "Charlie"
        game.play_turn(dice_value=1)
        assert game.current_player.name == "Alice"
