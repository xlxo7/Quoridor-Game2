from AI.alpha_beta import alpha_beta
from AI.minimax import minimax
from Game.pathfinding import shortest_path


class AIAgent:
    """Depth-limited Minimax / Alpha-Beta root search.

    ``algorithm`` picks the search used at every node: ``"alpha_beta"``
    (default) prunes branches with alpha/beta bounds, ``"minimax"`` explores
    the full tree. Both return the same minimax value; alpha-beta is faster.

    ``progress_weight`` is a GUI-only anti-oscillation aid. At depth 2 a
    narrow wall corridor can make two sideways moves look better than the
    forward move, because the single modelled opponent reply may place a
    wall. A small preference for reducing the AI's own BFS distance breaks
    that horizon-effect loop. The default 0.0 keeps experiment.py and every
    reported measurement identical to the unbiased agent.
    """

    def __init__(self, state, depth, heuristic="h1", progress_weight=0.0,
                 algorithm="alpha_beta"):
        if algorithm not in ("alpha_beta", "minimax"):
            raise ValueError(
                f"unknown algorithm {algorithm!r}; "
                "use 'alpha_beta' or 'minimax'"
            )
        self.state = state
        self.depth = depth
        self.heuristic = heuristic
        self.progress_weight = progress_weight
        self.algorithm = algorithm

    def get_best_action(self, is_AI_player1):
        best_action = None
        best_score = float("-inf")
        raw_best_score = float("-inf")
        alpha = float("-inf")

        AI_player = (
            self.state.player1 if is_AI_player1 else self.state.player2
        )
        start_distance = shortest_path(
            self.state.board,
            AI_player.get_position(),
            AI_player.goal_row
        )

        actions = self.state.get_legal_actions()

        for action in actions:
            cloned_state = self.state.clone()

            if not cloned_state.apply_action(action):
                continue

            if self.algorithm == "minimax":
                raw_score = minimax(
                    cloned_state,
                    self.depth - 1,
                    is_AI_player1,
                    False,
                    self.heuristic,
                )
            else:
                raw_score = alpha_beta(
                    cloned_state,
                    self.depth - 1,
                    is_AI_player1,
                    False,
                    alpha=alpha,
                    heuristic=self.heuristic
                )

            score = raw_score
            if self.progress_weight and abs(raw_score) < 1000:
                moved_AI = (
                    cloned_state.player1 if is_AI_player1
                    else cloned_state.player2
                )
                new_distance = shortest_path(
                    cloned_state.board,
                    moved_AI.get_position(),
                    moved_AI.goal_row
                )
                if start_distance is not None and new_distance is not None:
                    progress = max(0, start_distance - new_distance)
                    score += self.progress_weight * progress

            if score > best_score:
                best_score = score
                best_action = action

            # Alpha pruning must use the raw minimax value, not the biased one.
            raw_best_score = max(raw_best_score, raw_score)
            alpha = max(alpha, raw_best_score)

        return best_action
