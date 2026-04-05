"""Command-line interface for Snake and Ladder game."""

import sys

from .game import Game


def get_player_names() -> list:
    """Prompt the user for player names."""
    while True:
        try:
            count = int(input("\nHow many players? (2-4): "))
            if 2 <= count <= 4:
                break
            print("Please enter a number between 2 and 4.")
        except ValueError:
            print("Invalid input. Please enter a number.")

    names = []
    for i in range(count):
        while True:
            name = input(f"Enter name for Player {i + 1}: ").strip()
            if name and name not in names:
                names.append(name)
                break
            if not name:
                print("Name cannot be empty.")
            else:
                print("Name already taken. Choose a different name.")
    return names


def interactive_mode() -> None:
    """Run the game in interactive mode where players press Enter to roll."""
    print("=" * 50)
    print("   WELCOME TO SNAKE AND LADDER GAME!")
    print("=" * 50)

    names = get_player_names()
    game = Game(names)

    print(f"\n{game.board.display()}\n")
    print("Let the game begin!\n")

    while not game.is_over:
        player = game.current_player
        input(f"{player.name}'s turn — press Enter to roll the dice...")
        result = game.play_turn()
        print(result)
        print(game.get_status())
        print()

    print("\nThanks for playing!")


def auto_mode() -> None:
    """Run a fully automated simulation."""
    print("=" * 50)
    print("   SNAKE AND LADDER — AUTO SIMULATION")
    print("=" * 50)

    names = ["Alice", "Bob"]
    game = Game(names)
    print(f"\n{game.board.display()}\n")

    log = game.auto_play()
    print(log)
    print(game.get_status())


def main() -> None:
    """Entry point for the CLI."""
    if "--gui" in sys.argv:
        from .gui import launch_gui
        launch_gui()
    elif "--auto" in sys.argv:
        auto_mode()
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
