"""Tests for the Board class."""

import pytest

from snake_and_ladder.board import Board


class TestBoard:
    """Unit tests for Board."""

    def test_default_board_creation(self):
        board = Board()
        assert board.size == 100
        assert len(board.snakes) == 10
        assert len(board.ladders) == 9

    def test_custom_board(self):
        board = Board(size=50, snakes={30: 10}, ladders={5: 25})
        assert board.size == 50
        assert board.snakes == {30: 10}
        assert board.ladders == {5: 25}

    def test_snake_validation_must_go_down(self):
        with pytest.raises(ValueError, match="must go DOWN"):
            Board(snakes={10: 20}, ladders={})

    def test_ladder_validation_must_go_up(self):
        with pytest.raises(ValueError, match="must go UP"):
            Board(snakes={}, ladders={20: 10})

    def test_overlap_raises_error(self):
        with pytest.raises(ValueError, match="both a snake and a ladder"):
            Board(snakes={50: 10}, ladders={50: 90})

    def test_snake_out_of_bounds(self):
        with pytest.raises(ValueError, match="out of board bounds"):
            Board(size=50, snakes={60: 10}, ladders={})

    def test_ladder_out_of_bounds(self):
        with pytest.raises(ValueError, match="out of board bounds"):
            Board(size=50, snakes={}, ladders={10: 60})

    def test_get_final_position_snake(self):
        board = Board(snakes={16: 6}, ladders={})
        pos, event = board.get_final_position(16)
        assert pos == 6
        assert "snake" in event.lower()

    def test_get_final_position_ladder(self):
        board = Board(snakes={}, ladders={1: 38})
        pos, event = board.get_final_position(1)
        assert pos == 38
        assert "ladder" in event.lower()

    def test_get_final_position_normal(self):
        board = Board(snakes={}, ladders={})
        pos, event = board.get_final_position(25)
        assert pos == 25
        assert event == ""

    def test_roll_dice_range(self):
        results = {Board.roll_dice() for _ in range(200)}
        assert results == {1, 2, 3, 4, 5, 6}

    def test_display(self):
        board = Board(snakes={20: 5}, ladders={3: 15})
        output = board.display()
        assert "20 -> 5" in output
        assert "3 -> 15" in output
