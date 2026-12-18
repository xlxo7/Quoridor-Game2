# Quoridor Game

A Python-based implementation of the classic **Quoridor board game**, developed using Pygame. The project supports both Human vs Human and Human vs AI gameplay.

## Project Overview

Quoridor is a strategy board game played on a 9×9 grid. Each player attempts to reach the opposite side of the board while using walls to block or delay the opponent.

Players can either move their pawn or place a wall during their turn. A wall cannot completely block the opponent from reaching their goal.

## Features

- Human vs Human gameplay.
- Human vs AI gameplay.
- AI opponent using Minimax with Alpha-Beta Pruning (the search algorithm, evaluation heuristic and search depth are selectable on the start screen).
- Legal movement validation.
- Straight and diagonal jump mechanics.
- Wall placement validation, including overlap and crossing restrictions.
- BFS-based shortest-path checking to ensure both players retain a path to their goal.
- Interactive Pygame interface.
- Player information panels and turn indicators.
- Winner detection and game restart.
- AI difficulty controlled through search depth (1 or 2, chosen on the start screen).

## Technologies Used

- **Python** — Main programming language.
- **Pygame** — Graphical user interface and game rendering.
- **Minimax** — AI decision-making algorithm.
- **Alpha-Beta Pruning** — Reduces the search space.
- **Breadth-First Search (BFS)** — Calculates shortest paths and validates wall placement.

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

The AI uses depth-limited Minimax search to select actions, with Alpha-Beta pruning by default. The start screen lets the player choose the search algorithm (Minimax or Alpha-Beta), the evaluation heuristic (H1 or H2) and the search depth (1 or 2).

The AI evaluates possible moves and wall placements by considering:
- The shortest path distance to each player's goal.
- The remaining number of walls for both players.
- Terminal game states, including winning and losing positions.

The search depth controls how many future moves the AI considers.

## Development Status

The core game mechanics, graphical interface, AI integration, experiments and documentation are complete. All 43 unit tests pass.

## Team Members

Team Number: 134 — Discussion with TA Amr Gamal

| Name | ID | Contribution |
|---|---|---|
| سلمى سيد محمود احمد | 212231310 | Shared contribution — code, experiments, documentation |
| محمد خالد محمد مصطفى | 212401050 | Shared contribution — code, experiments, documentation |
| منار شمس الدين محمد احمد | 212401108 | Shared contribution — code, experiments, documentation |
| عمر محمد هاشم عثمان | 212401196 | Shared contribution — code, experiments, documentation |
| محمد احمد محمد محمد | 212401255 | Shared contribution — code, experiments, documentation |
| حسام ابراهيم امين ابراهيم | 212401422 | Shared contribution — code, experiments, documentation |