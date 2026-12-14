"""Real regression tests for the Quoridor project.

This file used to be a print-only script with no assertions; it is now a
proper unittest suite. If a rule breaks, a test FAILS and names the rule.

Run from the project folder (the one that contains main.py, Game/ and AI/):

    python -m unittest -v                  (recommended: auto-discovery)
    python -m unittest -v test_heuristics
    python test_heuristics.py

Only the Python standard library is needed for the game-logic tests: no
display, no pygame window, no network and no extra files. The start-screen
option tests additionally need pygame (already required by the game) and
are skipped automatically when it is missing. Works on Windows, macOS and
Linux.
"""

import ast
import unittest
from pathlib import Path

from Game.Board import Board
from Game.GameState import GameState
from Game.pathfinding import shortest_path
from AI.minimax import minimax
from AI.alpha_beta import alpha_beta
from AI.AIAgent import AIAgent


# A deliberately small, fully deterministic no-trapping position:
# two walls leave both pawns connected; the third wall is structurally legal
# (no overlap / crossing) but would seal Player 2 away from its goal.
TRAP_WALLS = [((7, 4), 'v'), ((7, 3), 'h')]
TRAP_CANDIDATE = ((7, 2), 'v')


def state_with_walls(walls):
    """Build a state with walls placed directly on the board (test fixture)."""
    state = GameState()
    for position, orientation in walls:
        assert state.board.is_wall_legal(position, orientation)
        state.board.add_wall(position, orientation)
    return state


def restricted_state():
    """A state where nobody has walls left: only pawn moves are generated.

    Keeps the search tests fast while still checking real minimax recursion.
    """
    state = GameState()
    state.player1.number_of_walls = 0
    state.player2.number_of_walls = 0
    return state


class TestBoardWallRules(unittest.TestCase):

    def test_empty_board_and_shortest_paths(self):
        board = Board()
        self.assertEqual(board.total_walls_count(), 0)
        self.assertEqual(shortest_path(board, (0, 4), 8), 8)
        self.assertEqual(shortest_path(board, (8, 4), 0), 8)

    def test_boundaries_and_invalid_orientation(self):
        board = Board()
        for position in [(-1, 0), (0, -1), (8, 0), (0, 8), (8, 8)]:
            self.assertFalse(board.is_wall_legal(position, 'h'), position)
        self.assertTrue(board.is_wall_legal((7, 7), 'h'))
        self.assertFalse(board.is_wall_legal((3, 3), 'x'))
        self.assertFalse(board.is_wall_legal((3, 3), None))
        self.assertFalse(board.is_wall_legal(None, 'h'))

    def test_horizontal_wall_cannot_overlap(self):
        board = Board()
        board.add_wall((3, 3), 'h')
        for col in (2, 3, 4):
            self.assertFalse(board.is_wall_legal((3, col), 'h'), col)
        self.assertTrue(board.is_wall_legal((3, 5), 'h'))
        self.assertTrue(board.is_wall_legal((2, 3), 'h'))

    def test_vertical_wall_cannot_overlap(self):
        board = Board()
        board.add_wall((3, 3), 'v')
        for row in (2, 3, 4):
            self.assertFalse(board.is_wall_legal((row, 3), 'v'), row)
        self.assertTrue(board.is_wall_legal((5, 3), 'v'))
        self.assertTrue(board.is_wall_legal((3, 5), 'v'))

    def test_walls_cannot_cross(self):
        board = Board()
        board.add_wall((3, 3), 'h')
        self.assertFalse(board.is_wall_legal((3, 3), 'v'))

        board2 = Board()
        board2.add_wall((3, 3), 'v')
        self.assertFalse(board2.is_wall_legal((3, 3), 'h'))

    def test_add_and_remove_restores_board(self):
        board = Board()
        board.add_wall((2, 2), 'h')
        board.add_wall((5, 5), 'v')
        self.assertEqual(board.total_walls_count(), 2)
        board.remove_wall((2, 2), 'h')
        board.remove_wall((5, 5), 'v')
        self.assertEqual(board.total_walls_count(), 0)
        self.assertEqual(board.h_walls, set())
        self.assertEqual(board.v_walls, set())


class TestPawnMovesAndJumps(unittest.TestCase):

    def test_initial_moves_from_top_edge(self):
        moves = Board().get_legal_moves((0, 4), (8, 4))
        self.assertEqual(set(moves), {(1, 4), (0, 3), (0, 5)})

    def test_wall_blocks_a_single_step(self):
        board = Board()
        board.add_wall((4, 4), 'h')  # blocks (4,4)<->(5,4)
        moves = board.get_legal_moves((4, 4), (8, 4))
        self.assertNotIn((5, 4), moves)
        self.assertIn((3, 4), moves)
        self.assertIn((4, 3), moves)
        self.assertIn((4, 5), moves)

    def test_straight_jump_over_opponent(self):
        moves = Board().get_legal_moves((4, 4), (4, 5))
        self.assertIn((4, 6), moves)          # jump lands two squares away
        self.assertNotIn((4, 5), moves)       # cannot land on opponent
        self.assertEqual(set(moves), {(4, 3), (3, 4), (5, 4), (4, 6)})

    def test_blocked_straight_jump_uses_diagonals(self):
        board = Board()
        board.add_wall((4, 5), 'v')           # blocks (4,5)<->(4,6)
        moves = board.get_legal_moves((4, 4), (4, 5))
        self.assertNotIn((4, 6), moves)
        self.assertIn((3, 5), moves)
        self.assertIn((5, 5), moves)

    def test_diagonal_jump_respects_walls(self):
        board = Board()
        board.add_wall((4, 5), 'v')           # blocks straight jump
        board.add_wall((3, 5), 'h')           # blocks upper diagonal
        moves = board.get_legal_moves((4, 4), (4, 5))
        self.assertNotIn((3, 5), moves)
        self.assertIn((5, 5), moves)

    def test_jump_off_the_board_uses_diagonals(self):
        moves = Board().get_legal_moves((4, 7), (4, 8))
        self.assertNotIn((4, 8), moves)
        self.assertIn((3, 8), moves)
        self.assertIn((5, 8), moves)

    def test_is_move_legal_matches_generated_moves(self):
        board = Board()
        self.assertTrue(board.is_move_legal((0, 4), (1, 4), (8, 4)))
        self.assertFalse(board.is_move_legal((0, 4), (5, 5), (8, 4)))


class TestNoTrappingAndWallPlacement(unittest.TestCase):

    def test_trapping_wall_is_refused_by_full_check(self):
        state = state_with_walls(TRAP_WALLS)
        position, orientation = TRAP_CANDIDATE

        # Both players still have a path before the candidate wall.
        self.assertIsNotNone(shortest_path(state.board, (0, 4), 8))
        self.assertIsNotNone(shortest_path(state.board, (8, 4), 0))

        # The OLD preview only asked the board => would have shown "legal".
        self.assertTrue(state.board.is_wall_legal(position, orientation))
        # The unified check (UI preview + engine + AI) must refuse it.
        self.assertFalse(state.is_wall_placement_legal(position, orientation))

        state.board.add_wall(position, orientation)
        try:
            self.assertIsNone(shortest_path(state.board, (8, 4), 0))
        finally:
            state.board.remove_wall(position, orientation)

    def test_rejected_wall_changes_nothing(self):
        state = state_with_walls(TRAP_WALLS)
        position, orientation = TRAP_CANDIDATE
        before = (set(state.board.h_walls), set(state.board.v_walls),
                  state.player1.get_position(), state.current_player,
                  state.player1.current_number_of_walls())

        self.assertFalse(state.place_wall(position, orientation))
        self.assertNotIn(("wall", position, orientation), state.get_legal_actions())

        after = (set(state.board.h_walls), set(state.board.v_walls),
                 state.player1.get_position(), state.current_player,
                 state.player1.current_number_of_walls())
        self.assertEqual(before, after,
                         "a rejected wall must NOT move a pawn or pass the turn")

    def test_legal_wall_is_placed_and_updates_state(self):
        state = GameState()
        self.assertTrue(state.place_wall((0, 4), 'h'))
        self.assertIn((0, 4), state.board.h_walls)
        self.assertEqual(state.player1.current_number_of_walls(), 9)
        self.assertIs(state.current_player, state.player2)
        self.assertIsNotNone(shortest_path(state.board, (0, 4), 8))
        self.assertIsNotNone(shortest_path(state.board, (8, 4), 0))

    def test_wall_budget_is_checked(self):
        state = GameState()
        state.player1.number_of_walls = 0
        self.assertTrue(state.board.is_wall_legal((0, 4), 'h'))
        self.assertFalse(state.is_wall_placement_legal((0, 4), 'h'))
        self.assertFalse(state.place_wall((0, 4), 'h'))
        self.assertEqual(state.board.h_walls, set())
        self.assertTrue(all(a[0] == "move" for a in state.get_legal_actions()))

    def test_overlapping_wall_is_refused_without_moving_pawn(self):
        state = GameState()
        self.assertTrue(state.place_wall((0, 4), 'h'))   # Player 1
        self.assertTrue(state.apply_action(("move", (8, 3))))  # Player 2
        pawn_before = state.player2.get_position()
        self.assertFalse(state.place_wall((0, 4), 'h'))
        self.assertEqual(state.player2.get_position(), pawn_before)
        self.assertIs(state.current_player, state.player1)


class TestGameState(unittest.TestCase):

    def test_initial_legal_actions(self):
        actions = GameState().get_legal_actions()
        self.assertEqual(len(actions), 131)
        self.assertEqual(sum(a[0] == "move" for a in actions), 3)
        self.assertEqual(sum(a[0] == "wall" for a in actions), 128)

    def test_clone_is_independent(self):
        state = GameState()
        clone = state.clone()
        self.assertTrue(clone.apply_action(("move", (1, 4))))
        self.assertEqual(clone.player1.get_position(), (1, 4))
        self.assertEqual(state.player1.get_position(), (0, 4))
        self.assertIs(state.current_player, state.player1)

    def test_illegal_move_does_not_switch_turn(self):
        state = GameState()
        self.assertFalse(state.move_player((5, 5)))
        self.assertIs(state.current_player, state.player1)

    def test_reaching_goal_ends_game(self):
        state = GameState()
        state.player1.position = (7, 4)
        state.player2.position = (8, 0)
        self.assertTrue(state.move_player((8, 4)))
        self.assertTrue(state.player1.has_won)
        self.assertIs(state.winner, state.player1)
        self.assertIs(state.current_player, state.player1)

    def test_unknown_action_is_ignored(self):
        self.assertFalse(GameState().apply_action(("teleport", (3, 3))))


class TestHeuristics(unittest.TestCase):

    def test_empty_board_scores_zero(self):
        state = GameState()
        self.assertAlmostEqual(state.evaluate(True, 'h1'), 0.0)
        self.assertAlmostEqual(state.evaluate(True, 'h2'), 0.0)

    def test_race_and_win_threat(self):
        state = GameState()
        state.player1.position = (7, 4)       # one step from goal
        self.assertAlmostEqual(state.evaluate(True, 'h1'), 10.0)

        state2 = GameState()
        state2.player2.position = (1, 4)      # opponent one step from goal
        self.assertAlmostEqual(state2.evaluate(True, 'h1'), -10.0)

    def test_h2_adds_walls_and_mobility(self):
        state = GameState()
        state.player1.number_of_walls = 7     # asymmetric wall count
        h1 = state.evaluate(True, 'h1')
        h2 = state.evaluate(True, 'h2')
        self.assertNotAlmostEqual(h1, h2)
        # W_WALL = 0.1, three walls missing, mobility is symmetric here.
        self.assertAlmostEqual(h2 - h1, -0.3)

    def test_terminal_states(self):
        state = GameState()
        state.player2.has_won = True
        self.assertEqual(state.evaluate(True, 'h1'), float('-inf'))
        state2 = GameState()
        state2.player1.has_won = True
        self.assertEqual(state2.evaluate(True, 'h1'), float('inf'))

    def test_unknown_heuristic_raises(self):
        with self.assertRaises(ValueError):
            GameState().evaluate(True, 'h3')


class TestSearchAlgorithms(unittest.TestCase):

    def test_alpha_beta_equals_minimax_depth_one(self):
        state = GameState()
        for heuristic in ('h1', 'h2'):
            with self.subTest(heuristic=heuristic):
                plain = minimax(state, 1, True, True, heuristic)
                pruned = alpha_beta(state, 1, True, True, heuristic=heuristic)
                self.assertEqual(plain, pruned)

    def test_alpha_beta_equals_minimax_deeper(self):
        for heuristic in ('h1', 'h2'):
            for depth in (2, 3):
                with self.subTest(heuristic=heuristic, depth=depth):
                    state = restricted_state()
                    plain = minimax(state, depth, True, True, heuristic)
                    pruned = alpha_beta(state, depth, True, True,
                                        heuristic=heuristic)
                    self.assertEqual(plain, pruned)

    def test_pruning_visits_fewer_nodes_but_same_score(self):
        state = restricted_state()
        plain_stats = {"nodes": 0}
        pruned_stats = {"nodes": 0, "pruned": 0}
        plain = minimax(state, 3, True, True, 'h1', plain_stats)
        pruned = alpha_beta(state, 3, True, True,
                            heuristic='h1', stats=pruned_stats)
        self.assertEqual(plain, pruned)
        self.assertLess(pruned_stats["nodes"], plain_stats["nodes"])
        self.assertGreater(pruned_stats["pruned"], 0)

    def test_ai_agent_returns_a_legal_action(self):
        for heuristic in ('h1', 'h2'):
            with self.subTest(heuristic=heuristic):
                state = GameState()
                action = AIAgent(state, 1, heuristic).get_best_action(True)
                self.assertIn(action, state.get_legal_actions())


class TestUIRegressionGuards(unittest.TestCase):
    """Source-level guards for the Step 1/Step 2 fixes.

    The pygame click loop needs a display to run, so these two checks make
    sure main.py still delegates wall legality to the one unified function
    and still has no pawn-move fall-through after a rejected wall.
    """

    def setUp(self):
        self.source = Path(__file__).with_name('main.py').read_text()

    def test_main_parses(self):
        ast.parse(self.source)

    def test_preview_uses_unified_wall_check(self):
        self.assertIn('game_state.is_wall_placement_legal(', self.source)
        self.assertNotIn('game_state.board.is_wall_legal(', self.source)

    def test_no_pawn_move_fall_through_after_rejected_wall(self):
        self.assertNotIn('action_done', self.source)


class TestNarrowCorridorRegression(unittest.TestCase):
    """Live-play regression: depth-2 GUI agent used to shuffle sideways.

    The walls and pawn positions come from the screenshots supplied on
    13 December 2026. Blue is inside a horizontal corridor: only left and
    right are legal from (6, 3), but a four-move route to row 8 is open via
    the right-hand gap. The unbiased depth-2 agent preferred the left move
    because its single modelled opponent reply could place a wall.
    """

    H_WALLS = {
        (0, 0), (0, 2), (0, 5), (0, 7),
        (1, 2), (1, 4), (1, 6),
        (2, 0), (3, 1), (4, 0),
        (5, 3), (6, 1), (6, 3),
    }
    V_WALLS = {(0, 3), (2, 4), (4, 2), (4, 4)}
    RED_POSITION = (4, 5)
    GOAL_PATH = [(6, 4), (6, 5), (7, 5), (8, 5)]

    def corridor_state(self, blue_position=(6, 3), blue_walls=3):
        state = GameState()
        state.board.h_walls = set(self.H_WALLS)
        state.board.v_walls = set(self.V_WALLS)
        state.player1.set_position(blue_position)
        state.player1.goal_row = 8
        state.player2.set_position(self.RED_POSITION)
        state.player2.goal_row = 0
        state.player1.number_of_walls = blue_walls
        state.player2.number_of_walls = 3
        state.current_player = state.player1
        state.next_player = state.player2
        return state

    def test_narrow_corridor_regression(self):
        # Default / experiment behaviour: reproduces the reported sideways
        # oscillation and does not complete the available four-move route.
        state = self.corridor_state()
        default_agent = AIAgent(state, 2, "h1")
        self.assertEqual(default_agent.progress_weight, 0.0)
        first_unbiased = default_agent.get_best_action(True)
        self.assertEqual(first_unbiased, ("move", (6, 2)))

        blue = first_unbiased[1]
        walls = 3
        positions = [blue]
        for _ in range(3):
            state = self.corridor_state(blue, walls)
            action = AIAgent(
                state, 2, "h1", progress_weight=0.0
            ).get_best_action(True)
            self.assertEqual(action[0], "move")
            blue = action[1]
            positions.append(blue)

        self.assertEqual(positions, [(6, 2), (6, 3), (6, 2), (6, 3)])
        self.assertNotEqual(blue[0], 8)

        # GUI behaviour with the root progress preference: reaches the goal.
        state = self.corridor_state()
        first_fixed = AIAgent(
            state, 2, "h1", progress_weight=1.0
        ).get_best_action(True)
        self.assertEqual(first_fixed, ("move", (6, 4)))

        blue = first_fixed[1]
        walls = 3
        path = [blue]
        for _ in range(3):
            state = self.corridor_state(blue, walls)
            action = AIAgent(
                state, 2, "h1", progress_weight=1.0
            ).get_best_action(True)
            self.assertEqual(action[0], "move")
            blue = action[1]
            path.append(blue)
            if blue[0] == 8:
                break

        self.assertEqual(path, self.GOAL_PATH)
        self.assertEqual(blue[0], 8)


class TestAIAgentAlgorithmChoice(unittest.TestCase):
    """AIAgent runs plain Minimax or Alpha-Beta (start-screen option)."""

    def test_minimax_matches_alpha_beta(self):
        state = GameState()
        action_mm = AIAgent(
            state, 1, "h1", 0.0, algorithm="minimax"
        ).get_best_action(True)
        action_ab = AIAgent(
            state, 1, "h1", 0.0, algorithm="alpha_beta"
        ).get_best_action(True)
        self.assertIsNotNone(action_mm)
        self.assertEqual(action_mm, action_ab)

    def test_default_algorithm_is_alpha_beta(self):
        agent = AIAgent(GameState(), 1)
        self.assertEqual(agent.algorithm, "alpha_beta")
        self.assertEqual(agent.heuristic, "h1")

    def test_unknown_algorithm_is_rejected(self):
        with self.assertRaises(ValueError):
            AIAgent(GameState(), 1, algorithm="mcts")

    def test_agent_records_its_options(self):
        agent = AIAgent(GameState(), 2, "h2", 0.0, algorithm="minimax")
        self.assertEqual(agent.algorithm, "minimax")
        self.assertEqual(agent.heuristic, "h2")
        self.assertEqual(agent.depth, 2)


class TestStartScreenSearchOptions(unittest.TestCase):
    """Start-screen options (algorithm / heuristic / depth) reach the AI."""

    @classmethod
    def setUpClass(cls):
        import os
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        try:
            import pygame
            pygame.font.init()
        except Exception:
            raise unittest.SkipTest("pygame not installed")
        from UI.StartScreen import StartScreen
        cls.pygame = pygame
        cls.StartScreen = StartScreen

    def make_screen(self):
        window = self.pygame.Surface((1200, 760))
        return self.StartScreen(window)

    def click(self, screen, rect):
        event = self.pygame.event.Event(
            self.pygame.MOUSEBUTTONDOWN, {"pos": rect.center, "button": 1}
        )
        return screen.handle_event(event)

    def test_option_clicks_reach_settings_dict(self):
        screen = self.make_screen()
        self.click(screen, screen.algorithm_buttons[1])   # Minimax
        self.click(screen, screen.heuristic_buttons[1])   # H2
        self.click(screen, screen.depth_buttons[0])       # depth 1
        settings = self.click(screen, screen.start_button)
        self.assertEqual(settings["mode"], "ai")
        self.assertEqual(settings["algorithm"], "minimax")
        self.assertEqual(settings["heuristic"], "h2")
        self.assertEqual(settings["depth"], 1)

    def test_defaults_match_original_behaviour(self):
        screen = self.make_screen()
        self.assertEqual(
            (screen.algorithm, screen.heuristic, screen.depth),
            ("alpha_beta", "h1", 2)
        )
        settings = self.click(screen, screen.start_button)
        self.assertEqual(settings["algorithm"], "alpha_beta")
        self.assertEqual(settings["heuristic"], "h1")
        self.assertEqual(settings["depth"], 2)

    def test_settings_reach_ai_agent(self):
        screen = self.make_screen()
        self.click(screen, screen.algorithm_buttons[1])
        self.click(screen, screen.heuristic_buttons[1])
        self.click(screen, screen.depth_buttons[0])
        settings = self.click(screen, screen.start_button)
        import main
        _, _, _, agent, _ = main.initialize_game(settings)
        self.assertEqual(
            (agent.algorithm, agent.heuristic, agent.depth),
            ("minimax", "h2", 1)
        )


if __name__ == '__main__':
    unittest.main(verbosity=2)
