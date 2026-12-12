# DEPRECATED (Step 6): superseded by ../experiment.py - the unified
# protocol with a fixed seed, 6 test instances and CSV/JSON output.
# From the project root run:  python experiment.py --mode all
# This file is kept only as a legacy demo; do not cite its numbers
# in the report.

import random
from Game.GameState import GameState
from AI.AIAgent import AIAgent

NUM_GAMES = 10
AI_DEPTH = 2
MAX_TURNS = 200

ai_wins = 0
random_wins = 0
draws = 0
game_lengths = []

for game_number in range(NUM_GAMES):

    state = GameState()

    # Alternate AI position
    ai_is_player1 = (game_number % 2 == 0)

    ai_player = state.player1 if ai_is_player1 else state.player2

    turn_count = 0

    while state.winner is None and turn_count < MAX_TURNS:

        if state.current_player == ai_player:

            agent = AIAgent(state, AI_DEPTH)

            action = agent.get_best_action(ai_is_player1)

        else:

            legal_actions = state.get_legal_actions()

            action = random.choice(legal_actions) if legal_actions else None

        if action is None:
            break

        if not state.apply_action(action):
            raise RuntimeError(f"Invalid action: {action}")

        turn_count += 1

    game_lengths.append(turn_count)

    if state.winner == ai_player:
        ai_wins += 1
        result = "AI Won"

    elif state.winner is not None:
        random_wins += 1
        result = "Random Won"

    else:
        draws += 1
        result = "Draw"

    print(f"Game {game_number + 1}: {result} | Turns: {turn_count}")

print("\n========== Final Results ==========")

print("Total Games:", NUM_GAMES)
print("AI Wins:", ai_wins)
print("Random Wins:", random_wins)
print("Draws:", draws)

print("AI Win Rate:", (ai_wins / NUM_GAMES) * 100, "%")
print("Random Win Rate:", (random_wins / NUM_GAMES) * 100, "%")

print("Average Game Length:", sum(game_lengths) / len(game_lengths))
