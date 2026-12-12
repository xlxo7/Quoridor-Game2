# Quoridor Game

A Python-based implementation of the classic **Quoridor board game**, developed using Pygame. The project supports both Human vs Human and Human vs AI gameplay.

## Project Overview

Quoridor is a strategy board game played on a 9×9 grid. Each player attempts to reach the opposite side of the board while using walls to block or delay the opponent.

Players can either move their pawn or place a wall during their turn. A wall cannot completely block the opponent from reaching their goal.

## Features

- Human vs Human gameplay.
- Human vs AI gameplay.
- AI opponent using Minimax with Alpha-Beta Pruning.
- Legal movement validation.
- Straight and diagonal jump mechanics.
- Wall placement validation, including overlap and crossing restrictions.
- BFS-based shortest-path checking to ensure both players retain a path to their goal.
- Interactive Pygame interface.
- Player information panels and turn indicators.
- Winner detection and game restart.
- AI difficulty controlled through search depth.

## Technologies Used

- **Python** — Main programming language.
- **Pygame** — Graphical user interface and game rendering.
- **Minimax** — AI decision-making algorithm.
- **Alpha-Beta Pruning** — Reduces the search space.
- **Breadth-First Search (BFS)** — Calculates shortest paths and validates wall placement.

## Project Structure

```text
Quoridor/
│
├── AI/
│   ├── AIAgent.py
│   ├── minimax.py
│   └── alpha_beta.py
│
├── Experiments/
│   ├── minimax_vs_alpha_beta.py
│   ├── experiment_vs_random.py
│   ├── experiment_vs_greedy.py
│   └── h1_vs_h2.py
│
├── Game/
│   ├── Board.py
│   ├── GameState.py
│   ├── Player.py
│   └── pathfinding.py
│
├── UI/
│   ├── Renderer.py
│   └── StartScreen.py
│
├── constants.py
├── utils_functions.py
├── main.py
├── testReport.md
└── .gitignore
```

## Installation and Execution

### Requirements

- Python 3
- Pygame

### Install Dependencies

```bash
pip install pygame
```

### Run the Game

From the project directory, execute:

```bash
python main.py
```

## How to Play

1. Launch the game.
2. Select the desired game mode.
3. Enter player names and configure the available settings.
4. Move your pawn toward the opposite side of the board.
5. Place walls strategically to slow down your opponent.
6. The first player to reach the opposite side wins.

### Controls

| Input | Action |
|---|---|
| Mouse Click | Select a move or place a wall |
| H | Select horizontal wall orientation |
| V | Select vertical wall orientation |

## AI Implementation

The AI uses the Minimax algorithm with Alpha-Beta Pruning to select actions.

The AI evaluates possible moves and wall placements by considering:
- The shortest path distance to each player's goal.
- The remaining number of walls for both players.
- Terminal game states, including winning and losing positions.

The search depth controls how many future moves the AI considers.

## Development Status

The core game mechanics, graphical interface, and AI integration have been implemented. Final testing, code review fixes, and performance evaluation are still in progress.

## Team Members

| Name | ID | Contribution |
|---|---|---|
| [Member 1] | [ID] | [Contribution] |