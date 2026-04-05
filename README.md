# Snake and Ladder Game

A classic **Snake and Ladder** board game implemented in Python with a full CI/CD pipeline.

---

## Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Game Rules](#game-rules)
- [Setup & Installation](#setup--installation)
- [How to Play](#how-to-play)
  - [Web UI Mode](#web-ui-mode-gui)
  - [Interactive Terminal Mode](#interactive-terminal-mode-default)
  - [Auto-Simulation Mode](#auto-simulation-mode)
- [Running Tests](#running-tests)
- [CI/CD Pipeline](#cicd-pipeline)
- [Architecture](#architecture)
- [License](#license)

---

## Overview

This project implements the traditional Snake and Ladder board game as a Python package. It supports:

- **Web UI mode** — play in your browser with a visual board, animated dice, snakes & ladders graphics, and player tokens
- **2–4 players** on a standard 100-square board
- **10 snakes** and **9 ladders** (customisable)
- **Interactive terminal mode** — players take turns pressing Enter to roll
- **Auto-simulation mode** — watch the game play itself
- **Zero external dependencies** — uses only Python standard library (including the web UI)
- **Comprehensive test suite** with pytest (34 tests)
- **GitHub Actions CI/CD** with linting, testing across Python 3.10–3.12, building, and publishing

---

## Project Structure

```
Lader and Snake game/
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI/CD pipeline
├── snake_and_ladder/
│   ├── __init__.py             # Package init
│   ├── board.py                # Board with snakes & ladders
│   ├── player.py               # Player representation
│   ├── game.py                 # Game engine & turn logic
│   ├── gui.py                  # Web-based UI (browser game)
│   └── cli.py                  # Command-line interface
├── tests/
│   ├── __init__.py
│   ├── test_board.py           # Board unit tests
│   ├── test_player.py          # Player unit tests
│   └── test_game.py            # Game engine tests
├── pyproject.toml              # Project config & dependencies
├── .gitignore
├── LICENSE
└── README.md                   # This file
```

---

## Game Rules

1. Each player starts at position **0** (off the board).
2. Players take turns rolling a **6-sided die**.
3. Move forward by the number rolled.
4. **Ladder**: If you land on the bottom of a ladder, climb to the top.
5. **Snake**: If you land on the head of a snake, slide down to the tail.
6. To win, you must land **exactly** on square 100. If your roll would take you past 100, you stay in place.
7. The first player to reach square 100 wins.

### Default Board Layout

| Snakes (Head → Tail) | Ladders (Bottom → Top) |
|----------------------|----------------------|
| 16 → 6              | 1 → 38              |
| 47 → 26             | 4 → 14              |
| 49 → 11             | 9 → 31              |
| 56 → 53             | 21 → 42             |
| 62 → 19             | 28 → 84             |
| 64 → 60             | 36 → 44             |
| 87 → 24             | 51 → 67             |
| 93 → 73             | 71 → 91             |
| 95 → 75             | 80 → 100            |
| 98 → 78             |                      |

---

## Setup & Installation

### Prerequisites

- Python 3.10 or higher

### Install from source

```bash
# Clone the repository
git clone <your-repo-url>
cd "Lader and Snake game"

# Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate    # Windows

# Install the package with dev dependencies
pip install -e ".[dev]"
```

---

## How to Play

### Web UI Mode (GUI)

```bash
snake-and-ladder --gui
# or
python -m snake_and_ladder.cli --gui
```

Opens a browser-based game at **http://127.0.0.1:8065** with:

- **Visual 10×10 board** with numbered squares
- **Sinusoidal snakes** with head, eyes, forked tongue, and gradient body
- **3D ladders** with two green rails and golden rungs
- **Animated dice** with rolling animation before each turn
- **Colour-coded player tokens** that move across the board
- **Side panel** with turn indicator, event messages, scoreboard, and game log
- **Setup dialog** to choose 2–4 players with custom names
- **New Game** button to restart without refreshing

> No external dependencies required — uses Python's built-in `http.server` and vanilla HTML/CSS/JS.

### Interactive Terminal Mode (default)

```bash
snake-and-ladder
# or
python -m snake_and_ladder.cli
```

You'll be prompted to enter player names, then take turns pressing **Enter** to roll the dice.

### Auto-Simulation Mode

```bash
snake-and-ladder --auto
# or
python -m snake_and_ladder.cli --auto
```

Runs a complete game between "Alice" and "Bob" automatically and prints the full log.

---

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=snake_and_ladder --cov-report=term-missing

# Run a specific test file
pytest tests/test_board.py -v
```

### Test Coverage Areas

| Module   | What's Tested                                                  |
|----------|---------------------------------------------------------------|
| `board`  | Board creation, validation, snake/ladder logic, dice rolling  |
| `player` | Creation, movement, win condition, input validation           |
| `game`   | Turn logic, alternation, win detection, auto-play, edge cases |

---

## CI/CD Pipeline

The project uses **GitHub Actions** defined in [.github/workflows/ci.yml](.github/workflows/ci.yml).

### Pipeline Overview

```
Push / PR to main or develop
       │
       ├──► Lint & Code Quality
       │       • flake8 (style)
       │       • mypy (type checking)
       │
       ├──► Test (matrix: Python 3.10, 3.11, 3.12)
       │       • pytest with coverage
       │       • Upload coverage artifact
       │
       └──► Build Package (after lint + test pass)
               • python -m build
               • Upload dist artifact
               │
               └──► Publish to PyPI (only on version tags v*)
                       • Trusted publishing via OIDC
```

### Pipeline Jobs

| Job       | Trigger                    | What it does                                       |
|-----------|----------------------------|----------------------------------------------------|
| **lint**  | Every push & PR            | Runs `flake8` and `mypy` on the codebase           |
| **test**  | Every push & PR            | Runs `pytest` on Python 3.10, 3.11, 3.12           |
| **build** | After lint + test pass     | Builds sdist and wheel via `python -m build`       |
| **publish** | Only on `v*` tag push   | Publishes to PyPI using trusted OIDC publishing    |

### Running the Pipeline

1. Push code to `main` or `develop` branch → triggers lint + test + build.
2. Create a PR targeting `main` → triggers lint + test + build.
3. Tag a release (`git tag v1.0.0 && git push --tags`) → triggers full pipeline including PyPI publish.

---

## Architecture

### Architecture Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI<br/>(cli.py)"]
        MOD["python -m snake_and_ladder.cli"]
    end

    subgraph "User Interfaces"
        GUI["Web GUI<br/>(gui.py)<br/>─────────<br/>• HTML5 Canvas board<br/>• Animated dice<br/>• Local HTTP server"]
        TERM["Terminal UI<br/>(cli.py)<br/>─────────<br/>• Interactive mode<br/>• Auto-simulation"]
    end

    subgraph "Game Engine"
        GAME["Game<br/>(game.py)<br/>─────────<br/>• play_turn()<br/>• auto_play()<br/>• get_status()"]
    end

    subgraph "Core Models"
        BOARD["Board<br/>(board.py)<br/>─────────<br/>• snakes & ladders<br/>• get_final_position()<br/>• roll_dice()<br/>• validate()"]
        PLAYER["Player<br/>(player.py)<br/>─────────<br/>• name & position<br/>• move()<br/>• has_won"]
    end

    subgraph "Testing"
        TB["test_board.py<br/>12 tests"]
        TP["test_player.py<br/>8 tests"]
        TG["test_game.py<br/>14 tests"]
    end

    subgraph "CI/CD Pipeline (GitHub Actions)"
        LINT["Lint Job<br/>flake8 + mypy"]
        TEST["Test Job<br/>Python 3.10 / 3.11 / 3.12"]
        BUILD["Build Job<br/>sdist + wheel"]
        PUBLISH["Publish Job<br/>PyPI (on v* tag)"]
    end

    MOD --> CLI
    CLI -->|"--gui"| GUI
    CLI -->|"default / --auto"| TERM
    GUI -->|"creates & controls"| GAME
    TERM -->|"creates & controls"| GAME
    GAME -->|"owns"| BOARD
    GAME -->|"owns"| PLAYER
    GAME -->|"calls"| BOARD
    GAME -->|"moves"| PLAYER

    TB -.->|tests| BOARD
    TP -.->|tests| PLAYER
    TG -.->|tests| GAME

    LINT --> TEST
    TEST --> BUILD
    BUILD -->|"on v* tag"| PUBLISH
```

### Component Summary

- **Board** — Holds snakes/ladders positions, validates the board, checks where a player ends up after landing on a square, and rolls the dice.
- **Player** — Tracks name and current position; detects win condition.
- **Game** — Orchestrates turns, enforces rules (exact-100 win, no overshoot), tracks history.
- **GUI** — Web-based UI served via a local HTTP server; renders the board on an HTML5 canvas with animated snakes, ladders, dice, and player tokens.
- **CLI** — Entry point with `--gui`, `--auto`, and default interactive terminal modes.

### Sequence Diagram (Game Turn Flow)

```mermaid
sequenceDiagram
    actor User
    participant CLI as CLI (cli.py)
    participant Game as Game (game.py)
    participant Board as Board (board.py)
    participant Player as Player (player.py)

    User->>CLI: Start game
    CLI->>CLI: get_player_names()
    CLI->>Game: Game(["Alice", "Bob"])
    Game->>Player: Create Player("Alice")
    Game->>Player: Create Player("Bob")
    Game->>Board: Board() with snakes & ladders

    loop Until a player wins
        CLI->>User: "Alice's turn — press Enter"
        User->>CLI: [Enter]
        CLI->>Game: play_turn()
        Game->>Board: roll_dice()
        Board-->>Game: dice_value (1–6)
        Game->>Game: new_pos = position + dice_value

        alt new_pos > 100
            Game-->>CLI: "Stays in place"
        else new_pos <= 100
            Game->>Board: get_final_position(new_pos)

            alt Landed on snake head
                Board-->>Game: (tail_pos, "Bitten by snake!")
            else Landed on ladder bottom
                Board-->>Game: (top_pos, "Climbed ladder!")
            else Normal square
                Board-->>Game: (new_pos, "")
            end

            Game->>Player: move(final_pos)

            alt final_pos == 100
                Game->>Game: winner = current_player
                Game-->>CLI: "Alice wins!"
                CLI-->>User: Display winner
            else
                Game->>Game: next player's turn
            end
        end
    end
```

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
