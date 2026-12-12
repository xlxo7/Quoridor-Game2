# DEPRECATED (Step 6): superseded by ../experiment.py - the unified
# protocol with a fixed seed, 6 test instances and CSV/JSON output.
# From the project root run:  python experiment.py --mode all
# This file is kept only as a legacy demo; do not cite its numbers
# in the report.

from Game.GameState import GameState
from AI.AIAgent import AIAgent

AI_DEPTH = 2
MAX_TURNS = 200

h1_wins = 0
h2_wins = 0
draws = 0
game_lengths = []


NUM_GAMES = 20

for game_number in range(NUM_GAMES):

    state = GameState()

    # Four balanced combinations
    scenario = game_number % 4

    if scenario == 0:
        h1_player = state.player1
        starting_player = state.player1

    elif scenario == 1:
        h1_player = state.player1
        starting_player = state.player2

    elif scenario == 2:
        h1_player = state.player2
        starting_player = state.player1

    else:
        h1_player = state.player2
        starting_player = state.player2

    h2_player = (
        state.player2 if h1_player == state.player1
        else state.player1
    )

    state.current_player = starting_player
    state.next_player = (
        state.player2 if starting_player == state.player1
        else state.player1
    )

    # Remaining game loop stays unchanged

    turn_count = 0

    while state.winner is None and turn_count < MAX_TURNS:

        if state.current_player == h1_player:
            agent = AIAgent(state, AI_DEPTH, "h1")
            is_player1 = state.current_player == state.player1
        else:
            agent = AIAgent(state, AI_DEPTH, "h2")
            is_player1 = state.current_player == state.player1

        action = agent.get_best_action(is_player1)

        if action is None:
            break

        if not state.apply_action(action):
            raise RuntimeError(f"Invalid action: {action}")

        turn_count += 1

    game_lengths.append(turn_count)

    if state.winner == h1_player:
        h1_wins += 1
        result = "H1 Won"

    elif state.winner == h2_player:
        h2_wins += 1
        result = "H2 Won"

    else:
        draws += 1
        result = "Draw"

    print(f"Game {game_number + 1}: {result} | Turns: {turn_count}")


print("\n========== H1 vs H2 Results ==========")
print("Total Games:", NUM_GAMES)
print("H1 Wins:", h1_wins)
print("H2 Wins:", h2_wins)
print("Draws:", draws)
print("H1 Win Rate:", h1_wins / NUM_GAMES * 100, "%")
print("H2 Win Rate:", h2_wins / NUM_GAMES * 100, "%")
print("Average Game Length:", sum(game_lengths) / len(game_lengths))
