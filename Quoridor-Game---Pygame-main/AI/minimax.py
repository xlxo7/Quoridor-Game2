
def minimax(current_state, depth, is_AI_player1, is_AI_turn,
            heuristic="h1", stats=None):

    if stats is not None:
        stats["nodes"] += 1

    # Terminal state
    if current_state.winner is not None:
        AI_player = (
            current_state.player1 if is_AI_player1
            else current_state.player2
        )

        if current_state.winner == AI_player:
            return 100000 + depth

        return -100000 - depth

    if depth <= 0:
        return current_state.evaluate(is_AI_player1, heuristic)

    best_score = float("-inf") if is_AI_turn else float("inf")

    actions = current_state.get_legal_actions()
    valid_action_found = False

    if not actions:
        return current_state.evaluate(is_AI_player1, heuristic)

    for action in actions:
        cloned_state = current_state.clone()

        if not cloned_state.apply_action(action):
            continue

        valid_action_found = True

        score = minimax(
            cloned_state,
            depth - 1,
            is_AI_player1,
            not is_AI_turn,
            heuristic,
            stats
        )

        if is_AI_turn:
            best_score = max(best_score, score)
        else:
            best_score = min(best_score, score)

    if not valid_action_found:
        return current_state.evaluate(is_AI_player1, heuristic)

    return best_score
