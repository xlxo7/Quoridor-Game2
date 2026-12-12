
def alpha_beta(
    current_state, depth, is_AI_player1, is_AI_turn,
    alpha=float("-inf"), beta=float("inf"),
    heuristic="h1", stats=None
):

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

    for index, action in enumerate(actions):
        cloned_state = current_state.clone()

        if not cloned_state.apply_action(action):
            continue

        valid_action_found = True

        score = alpha_beta(
            cloned_state,
            depth - 1,
            is_AI_player1,
            not is_AI_turn,
            alpha,
            beta,
            heuristic,
            stats
        )

        if is_AI_turn:
            best_score = max(best_score, score)
            alpha = max(alpha, best_score)
        else:
            best_score = min(best_score, score)
            beta = min(beta, best_score)

        if alpha >= beta:
            if stats is not None:
                stats["pruned"] += len(actions) - index - 1
            break

    if not valid_action_found:
        return current_state.evaluate(is_AI_player1, heuristic)

    return best_score
