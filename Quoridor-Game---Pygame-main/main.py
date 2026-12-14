
import pygame

from UI.Renderer import Renderer
from UI.StartScreen import StartScreen
from constants import *
from utils_functions import *
from AI.AIAgent import AIAgent
from Game.GameState import GameState

def initialize_game(game_config):
    game_state, human_player, ai_player = create_game(game_config)

    ai_agent = (
        AIAgent(
            game_state,
            game_config.get("depth", 2),
            heuristic=game_config.get("heuristic", "h1"),
            progress_weight=1.0,
            algorithm=game_config.get("algorithm", "alpha_beta"),
        )
        if game_config["mode"] == "ai"
        else None
    )

    wall_orientation = 'h'

    return game_state, human_player, ai_player, ai_agent, wall_orientation


def main():
    pygame.init()

    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Quoridor")

    start_screen = StartScreen(window)
    renderer = Renderer(window)

    clock = pygame.time.Clock()

    app_state = "menu"
    game_state = None
    game_config = None

    human_player = None
    ai_player = None
    ai_agent = None

    wall_orientation = 'h'
    running = True

    while running:
        clock.tick(60)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                continue

            if app_state == "menu":
                settings = start_screen.handle_event(event)

                if settings is not None:
                    game_config = settings
                    game_state, human_player, ai_player, ai_agent, wall_orientation = initialize_game(
                        game_config
                    )
                    app_state = "game"

                    continue

            if app_state != "game":
                continue

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_h:
                    wall_orientation = 'h'

                elif event.key == pygame.K_v:
                    wall_orientation = 'v'

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                mouse_position = event.pos

                # RESTART BUTTON
                if game_state.winner is not None:
                    restart_rect = renderer.get_restart_button_rect()
                    
                    if restart_rect.collidepoint(mouse_position):
                        game_state, human_player, ai_player, ai_agent, wall_orientation = initialize_game(
                            game_config
                        )

                    continue

                if game_config["mode"] == "ai":
                    if game_state.current_player != human_player:
                        continue

                horizontal_rect, vertical_rect = renderer.get_wall_control_rects()

                if horizontal_rect.collidepoint(mouse_position):
                    wall_orientation = 'h'
                    continue

                if vertical_rect.collidepoint(mouse_position):
                    wall_orientation = 'v'
                    continue

                wall_position = pixels_to_wall_position(
                    mouse_position,
                    wall_orientation
                )

                # A click near a wall groove is a wall-placement attempt ONLY.
                # If the wall is rejected, do not fall through to a pawn move:
                # the same pixel also maps to a cell, which used to cause an
                # unintended pawn move instead of a rejected wall.
                if wall_position is not None:
                    game_state.place_wall(wall_position, wall_orientation)
                else:
                    new_position = pixels_to_cells(mouse_position)

                    if new_position is not None:
                        game_state.move_player(new_position)

        if not running:
            break

        if app_state == "menu":
            start_screen.draw()
            pygame.display.update()
            continue

        mouse_position = pygame.mouse.get_pos()

        wall_position = (
            pixels_to_wall_position(mouse_position, wall_orientation)
            if game_state.board.total_walls_count() < TOTAL_WALLS
            else None
        )

        legal_moves = game_state.board.get_legal_moves(
            game_state.current_player.get_position(),
            game_state.next_player.get_position()
        )

        is_wall_legal = (
            wall_position is not None
            and game_state.is_wall_placement_legal(wall_position, wall_orientation)
        )

        preview_color = (
            LEGAL_WALL_COLOR if is_wall_legal else ILLEGAL_WALL_COLOR
        )

        window.fill(WINDOW_BACKGROUND)

        renderer.draw_board()
        renderer.draw_walls(game_state.board)
        if game_state.current_player != ai_player:
            renderer.draw_legal_moves(legal_moves)

        renderer.draw_wall_preview(
            wall_position,
            wall_orientation,
            preview_color
        )

        renderer.draw_player(game_state.current_player)
        renderer.draw_player(game_state.next_player)

        renderer.draw_player_panel(
            game_state.player1,
            LEFT_PANEL_X,
            game_state.current_player == game_state.player1
        )

        renderer.draw_player_panel(
            game_state.player2,
            RIGHT_PANEL_X,
            game_state.current_player == game_state.player2
        )

        renderer.draw_wall_controls(wall_orientation)
        renderer.draw_top_bar(game_state.current_player)

        if game_state.winner is not None:
            renderer.draw_winner_screen(game_state.winner)

        pygame.display.update()
    
        # AI turn
        if (game_config["mode"] == "ai" and game_state.winner is None and game_state.current_player == ai_player):
    
            ai_is_player1 = ai_player == game_state.player1

            best_action = ai_agent.get_best_action(ai_is_player1)

            if best_action is not None:
                action_applied = game_state.apply_action(best_action)

                if not action_applied:
                    print("AI failed to apply the selected action")

    pygame.quit()


if __name__ == "__main__":
    main()