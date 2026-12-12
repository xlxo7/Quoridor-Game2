# Experiment Tables — Quoridor AI (Project 5)

Source: `search_metrics.csv` + `summary.json` supplied by the team. Measured on Windows / Python 3.13, seed = 20261212, depths 1–2, 6 test instances, 48 matches. Times are from the team's machine.

## Table 0 — Experimental setup

| Parameter | Value |
|---|---|
| Random seed | 20261212 |
| Search depths | 1,2 |
| Repetitions per configuration | 1 |
| Games per instance per matchup | 2 |
| AI depth used in matches | 1 |
| Max turns per game | 60 |
| Test instances | 6 |
| Search runs | 48 |
| Matches | 48 |
| Platform | Windows, Python 3.13 |

## Table 1 — Minimax vs Alpha-Beta (all 24 comparisons)

| Instance | Heuristic | Depth | Minimax (ms) | Alpha-Beta (ms) | Speedup | Minimax nodes | AB nodes | Node reduction | Same score | Same move |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | H1 | 1 | 152.70 | 167.88 | 0.91x | 131 | 131 | 0.0% | Yes | Yes |
| I1 | H1 | 2 | 27194.61 | 8603.62 | 3.16x | 16808 | 392 | 97.7% | Yes | Yes |
| I1 | H2 | 1 | 136.39 | 140.30 | 0.97x | 131 | 131 | 0.0% | Yes | Yes |
| I1 | H2 | 2 | 27518.79 | 9063.65 | 3.04x | 16808 | 393 | 97.7% | Yes | Yes |
| I2 | H1 | 1 | 1.88 | 2.24 | 0.84x | 3 | 3 | 0.0% | Yes | Yes |
| I2 | H1 | 2 | 7.41 | 3.88 | 1.91x | 12 | 8 | 33.3% | Yes | Yes |
| I2 | H2 | 1 | 1.98 | 3.04 | 0.65x | 3 | 3 | 0.0% | Yes | Yes |
| I2 | H2 | 2 | 6.81 | 4.87 | 1.4x | 12 | 8 | 33.3% | Yes | Yes |
| I3 | H1 | 1 | 1.80 | 2.07 | 0.87x | 4 | 4 | 0.0% | Yes | Yes |
| I3 | H1 | 2 | 9.25 | 5.01 | 1.85x | 20 | 13 | 35.0% | Yes | Yes |
| I3 | H2 | 1 | 2.19 | 1.77 | 1.24x | 4 | 4 | 0.0% | Yes | Yes |
| I3 | H2 | 2 | 10.94 | 6.86 | 1.59x | 20 | 14 | 30.0% | Yes | Yes |
| I4 | H1 | 1 | 1.82 | 1.36 | 1.34x | 3 | 3 | 0.0% | Yes | Yes |
| I4 | H1 | 2 | 7.62 | 4.81 | 1.59x | 15 | 10 | 33.3% | Yes | Yes |
| I4 | H2 | 1 | 1.84 | 1.35 | 1.36x | 3 | 3 | 0.0% | Yes | Yes |
| I4 | H2 | 2 | 6.53 | 4.71 | 1.39x | 15 | 11 | 26.7% | Yes | Yes |
| I5 | H1 | 1 | 0.65 | 1.02 | 0.64x | 3 | 3 | 0.0% | Yes | Yes |
| I5 | H1 | 2 | 1.74 | 0.95 | 1.83x | 11 | 5 | 54.5% | Yes | Yes |
| I5 | H2 | 1 | 0.75 | 0.53 | 1.42x | 3 | 3 | 0.0% | Yes | Yes |
| I5 | H2 | 2 | 2.31 | 0.95 | 2.43x | 11 | 5 | 54.5% | Yes | Yes |
| I6 | H1 | 1 | 4.36 | 3.77 | 1.16x | 4 | 4 | 0.0% | Yes | Yes |
| I6 | H1 | 2 | 11.78 | 9.05 | 1.3x | 20 | 13 | 35.0% | Yes | Yes |
| I6 | H2 | 1 | 3.85 | 3.65 | 1.05x | 4 | 4 | 0.0% | Yes | Yes |
| I6 | H2 | 2 | 14.01 | 9.33 | 1.5x | 20 | 16 | 20.0% | Yes | Yes |

## Table 2 — Aggregate by search depth

| Depth | Mean Minimax (ms) | Mean Alpha-Beta (ms) | Mean speedup | Mean nodes (MM) | Mean nodes (AB) | Mean node reduction |
|---|---|---|---|---|---|---|
| 1 | 25.85 | 27.41 | 1.04x | 24.7 | 24.7 | 0.0% |
| 2 | 4565.98 | 1476.47 | 1.92x | 2814.3 | 74.0 | 45.9% |

## Table 3 — Heuristics H1 and H2 compared separately

| Heuristic | Search runs | Mean time (ms) | Mean non-terminal score | Win rate vs Greedy | Win rate vs Random | H1-vs-H2 result |
|---|---|---|---|---|---|---|
| H1 | 24 | 1508.39 | 1.10 | 100.0% | 100.0% | 5 W / 6 L / 1 D (41.7%) |
| H2 | 24 | 1539.47 | 1.10 | 100.0% | n/a | 6 W / 5 L / 1 D (50.0%) |

H1 and H2 return different scores in **4 of 12** instance/depth combinations (symmetric positions give identical scores, as expected). The random-opponent baseline was measured against H1 only; both heuristics were evaluated separately against Greedy and against each other.

Note: at depth 1 Alpha-Beta is sometimes slightly slower (speedup < 1) because pruning has no effect at that depth and its bookkeeping adds a small overhead. The benefit appears at depth 2 and grows with the branching factor (3.16x / 3.04x on I1, where 131 actions are legal).

## Table 4 — Match results and win rates

| Matchup | Games | AI wins | Losses | Draws | Win rate | Mean game length (turns) |
|---|---|---|---|---|---|---|
| h1_vs_greedy | 12 | 12 | 0 | 0 | 100.0% | 11.3 |
| h2_vs_greedy | 12 | 12 | 0 | 0 | 100.0% | 11.3 |
| h1_vs_h2 | 12 | 5 | 6 | 1 | 41.7% | 15.4 |
| h1_vs_random | 12 | 12 | 0 | 0 | 100.0% | 11.5 |

## Table 5 — Test instances (varied board states)

| ID | Description | Walls on board | P1 position | P2 position | Walls left (P1/P2) | Legal actions |
|---|---|---|---|---|---|---|
| I1 | Empty board (baseline, wall placements legal) | 0 | (0, 4) | (8, 4) | 10/10 | 131 |
| I2 | Two central barriers, late game | 2 | (0, 4) | (8, 4) | 0/0 | 3 |
| I3 | Side race with scattered walls | 3 | (3, 1) | (7, 7) | 0/0 | 4 |
| I4 | Asymmetric race, player 1 ahead | 2 | (4, 2) | (7, 6) | 0/0 | 3 |
| I5 | Immediate win threat for player 1 | 2 | (7, 4) | (2, 4) | 0/0 | 3 |
| I6 | Dense endgame, five walls on board | 5 | (2, 3) | (6, 5) | 0/0 | 4 |

