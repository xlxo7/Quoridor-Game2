
from Game.GameState import GameState
from AI.minimax import minimax
from AI.alpha_beta import alpha_beta
from time import perf_counter
from statistics import mean

DEPTH = 2
WARMUP_RUNS = 1
TEST_RUNS = 5

state = GameState()

for heuristic in ["h1", "h2"]:
    print(f"\n========== Testing {heuristic.upper()} ==========")

    minimax_times = []
    alpha_beta_times = []

    minimax_nodes = []
    alpha_beta_nodes = []
    pruned_nodes = []

    minimax_scores = []
    alpha_beta_scores = []

    # Warm-up
    for _ in range(WARMUP_RUNS):
        minimax(state, DEPTH, True, True, heuristic)
        alpha_beta(state, DEPTH, True, True, heuristic=heuristic)

    # Actual experiments
    for run in range(TEST_RUNS):

        # Minimax
        minimax_stats = {"nodes": 0}

        start = perf_counter()

        score1 = minimax(
            state, DEPTH, True, True,
            heuristic, minimax_stats
        )

        minimax_time = perf_counter() - start

        # Alpha-Beta
        alpha_beta_stats = {
            "nodes": 0,
            "pruned": 0
        }

        start = perf_counter()

        score2 = alpha_beta(
            state, DEPTH, True, True,
            heuristic=heuristic,
            stats=alpha_beta_stats
        )

        alpha_beta_time = perf_counter() - start

        minimax_times.append(minimax_time)
        alpha_beta_times.append(alpha_beta_time)

        minimax_nodes.append(minimax_stats["nodes"])
        alpha_beta_nodes.append(alpha_beta_stats["nodes"])
        pruned_nodes.append(alpha_beta_stats["pruned"])

        minimax_scores.append(score1)
        alpha_beta_scores.append(score2)

        print(f"\nRun {run + 1}")
        print("Minimax score:", score1)
        print("Alpha-Beta score:", score2)

    print("\n---------- Averages ----------")

    print("Minimax average time:", mean(minimax_times))
    print("Alpha-Beta average time:", mean(alpha_beta_times))

    print("Minimax average nodes:", mean(minimax_nodes))
    print("Alpha-Beta average nodes:", mean(alpha_beta_nodes))

    print("Average pruned nodes:", mean(pruned_nodes))

    print("Scores match:", minimax_scores == alpha_beta_scores)
