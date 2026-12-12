from Game.GameState import GameState
from AI.minimax import minimax
from AI.alpha_beta import alpha_beta
from time import perf_counter

state = GameState()

for heuristic in ["h1", "h2"]:
    print(f"\nTesting {heuristic}")

    start = perf_counter()
    minimax_score = minimax(
        state, 1, True, True, heuristic
    )
    minimax_time = perf_counter() - start

    start = perf_counter()
    alpha_beta_score = alpha_beta(
        state, 1, True, True, heuristic=heuristic
    )
    alpha_beta_time = perf_counter() - start

    print("Minimax score:", minimax_score)
    print("Alpha-Beta score:", alpha_beta_score)
    print("Minimax time:", minimax_time)
    print("Alpha-Beta time:", alpha_beta_time)