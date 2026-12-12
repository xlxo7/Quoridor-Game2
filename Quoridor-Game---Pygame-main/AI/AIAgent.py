from AI.alpha_beta import alpha_beta


class AIAgent:
    def __init__(self, state, depth, heuristic="h1"):
        self.state = state
        self.depth = depth
        self.heuristic = heuristic

    def get_best_action(self, is_AI_player1):
        best_action = None
        best_score = float("-inf")
        alpha = float("-inf")

        actions = self.state.get_legal_actions()

        for action in actions:
            cloned_state = self.state.clone()

            if not cloned_state.apply_action(action):
                continue

            score = alpha_beta(
                cloned_state,
                self.depth - 1,
                is_AI_player1,
                False,
                alpha=alpha,
                heuristic=self.heuristic
            )

            if score > best_score:
                best_score = score
                best_action = action

            alpha = max(alpha, best_score)

        return best_action