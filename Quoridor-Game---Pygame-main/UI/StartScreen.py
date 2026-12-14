
import pygame

from constants import *


class StartScreen:

    def __init__(self, window):
        self.window = window

        self.title_font = pygame.font.Font(None, 76)
        self.subtitle_font = pygame.font.Font(None, 30)
        self.button_font = pygame.font.Font(None, 36)
        self.label_font = pygame.font.Font(None, 26)
        self.input_font = pygame.font.Font(None, 30)
        self.option_font = pygame.font.Font(None, 28)

        self.mode = "ai"

        self.player1_name = ""
        self.player2_name = ""

        self.selected_input = None

        self.selected_color = "blue"

        # AI search options (shown in "ai" mode only).
        self.algorithm = "alpha_beta"
        self.heuristic = "h1"
        self.depth = 2

        self.ai_button = pygame.Rect(250, 220, 300, 65)
        self.two_players_button = pygame.Rect(650, 220, 300, 65)

        self.start_button = pygame.Rect(400, 645, 400, 70)

        self.player1_input = pygame.Rect(300, 355, 600, 48)
        self.player2_input = pygame.Rect(300, 468, 600, 48)

        self.blue_button = pygame.Rect(350, 468, 200, 48)
        self.red_button = pygame.Rect(650, 468, 200, 48)

        self.algorithm_buttons = (
            pygame.Rect(77, 558, 170, 46),
            pygame.Rect(253, 558, 170, 46),
        )
        self.heuristic_buttons = (
            pygame.Rect(427, 558, 170, 46),
            pygame.Rect(603, 558, 170, 46),
        )
        self.depth_buttons = (
            pygame.Rect(777, 558, 170, 46),
            pygame.Rect(953, 558, 170, 46),
        )

    def draw_text(self, text, font, color, center):
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=center)
        self.window.blit(surface, rect)

    def draw(self):

        self.window.fill(WINDOW_BACKGROUND)

        self.draw_text(
            "QUORIDOR",
            self.title_font,
            WALL_TEXT_COLOR,
            (600, 100)
        )

        self.draw_text(
            "Choose your game mode",
            self.subtitle_font,
            WALL_TEXT_COLOR,
            (600, 165)
        )

        # Game modes
        self.draw_mode_button(
            self.ai_button,
            "VS Computer",
            self.mode == "ai"
        )

        self.draw_mode_button(
            self.two_players_button,
            "2 Players",
            self.mode == "two_players"
        )

        if self.mode == "ai":

            self.draw_text(
                "Enter your name",
                self.label_font,
                WALL_TEXT_COLOR,
                (600, 335)
            )

            self.draw_input(
                self.player1_input,
                self.player1_name,
                self.selected_input == "player1"
            )

            self.draw_text(
                "Choose your pawn",
                self.label_font,
                WALL_TEXT_COLOR,
                (600, 448)
            )

            self.draw_color_button(
                self.blue_button,
                "Blue",
                self.selected_color == "blue",
                PLAYER1_COLOR
            )

            self.draw_color_button(
                self.red_button,
                "Rose",
                self.selected_color == "red",
                PLAYER2_COLOR
            )

            self.draw_text(
                "Algorithm",
                self.label_font,
                WALL_TEXT_COLOR,
                (250, 540)
            )
            self.draw_mode_button(
                self.algorithm_buttons[0], "Alpha-Beta",
                self.algorithm == "alpha_beta", self.option_font
            )
            self.draw_mode_button(
                self.algorithm_buttons[1], "Minimax",
                self.algorithm == "minimax", self.option_font
            )

            self.draw_text(
                "Heuristic",
                self.label_font,
                WALL_TEXT_COLOR,
                (600, 540)
            )
            self.draw_mode_button(
                self.heuristic_buttons[0], "H1",
                self.heuristic == "h1", self.option_font
            )
            self.draw_mode_button(
                self.heuristic_buttons[1], "H2",
                self.heuristic == "h2", self.option_font
            )

            self.draw_text(
                "Depth",
                self.label_font,
                WALL_TEXT_COLOR,
                (950, 540)
            )
            self.draw_mode_button(
                self.depth_buttons[0], "1",
                self.depth == 1, self.option_font
            )
            self.draw_mode_button(
                self.depth_buttons[1], "2",
                self.depth == 2, self.option_font
            )

        else:

            self.draw_text(
                "Player 1 Name",
                self.label_font,
                WALL_TEXT_COLOR,
                (600, 335)
            )

            self.draw_input(
                self.player1_input,
                self.player1_name,
                self.selected_input == "player1"
            )

            self.draw_text(
                "Player 2 Name",
                self.label_font,
                WALL_TEXT_COLOR,
                (600, 448)
            )

            self.draw_input(
                self.player2_input,
                self.player2_name,
                self.selected_input == "player2"
            )

        self.draw_mode_button(
            self.start_button,
            "START GAME",
            True
        )

    def draw_mode_button(self, rect, text, selected, font=None):

        color = WALL_TEXT_COLOR if selected else GRID_COLOR

        pygame.draw.rect(
            self.window,
            color,
            rect,
            border_radius=12
        )

        text_color = WINDOW_BACKGROUND if selected else WALL_TEXT_COLOR

        self.draw_text(
            text,
            font if font is not None else self.button_font,
            text_color,
            rect.center
        )

    def draw_input(self, rect, text, selected):

        border_color = PLAYER1_COLOR if selected else GRID_COLOR

        pygame.draw.rect(
            self.window,
            WINDOW_BACKGROUND,
            rect,
            border_radius=8
        )

        pygame.draw.rect(
            self.window,
            border_color,
            rect,
            width=3,
            border_radius=8
        )

        displayed_text = text if text else "Enter name..."

        color = WALL_TEXT_COLOR if text else GRID_COLOR

        self.draw_text(
            displayed_text,
            self.input_font,
            color,
            rect.center
        )

    def draw_color_button(self, rect, text, selected, color):

        pygame.draw.rect(
            self.window,
            color,
            rect,
            border_radius=10
        )

        if selected:
            pygame.draw.rect(
                self.window,
                WALL_TEXT_COLOR,
                rect,
                width=4,
                border_radius=10
            )

        self.draw_text(
            text,
            self.button_font,
            WINDOW_BACKGROUND,
            rect.center
        )
    
    def handle_event(self, event):

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            mouse_pos = event.pos
            
            # Select game mode
            if self.ai_button.collidepoint(mouse_pos):
                self.mode = "ai"
                self.selected_input = None

            elif self.two_players_button.collidepoint(mouse_pos):
                self.mode = "two_players"
                self.selected_input = None

            # Select name input
            elif self.player1_input.collidepoint(mouse_pos):
                self.selected_input = "player1"

            elif self.mode == "two_players" and self.player2_input.collidepoint(mouse_pos):
                self.selected_input = "player2"

            # Select player color
            elif self.mode == "ai":

                if self.blue_button.collidepoint(mouse_pos):
                    self.selected_color = "blue"

                elif self.red_button.collidepoint(mouse_pos):
                    self.selected_color = "red"

                elif self.algorithm_buttons[0].collidepoint(mouse_pos):
                    self.algorithm = "alpha_beta"

                elif self.algorithm_buttons[1].collidepoint(mouse_pos):
                    self.algorithm = "minimax"

                elif self.heuristic_buttons[0].collidepoint(mouse_pos):
                    self.heuristic = "h1"

                elif self.heuristic_buttons[1].collidepoint(mouse_pos):
                    self.heuristic = "h2"

                elif self.depth_buttons[0].collidepoint(mouse_pos):
                    self.depth = 1

                elif self.depth_buttons[1].collidepoint(mouse_pos):
                    self.depth = 2

            if self.start_button.collidepoint(mouse_pos):
                player1_name = self.player1_name.strip() or "Player 1"

                if self.mode == "ai":
                    player2_name = "Computer"
                else:
                    player2_name = self.player2_name.strip() or "Player 2"

                return {
                    "mode": self.mode,
                    "player1_name": player1_name,
                    "player2_name": player2_name,
                    "selected_color": self.selected_color,
                    "algorithm": self.algorithm,
                    "heuristic": self.heuristic,
                    "depth": self.depth
                }
                
        elif event.type == pygame.TEXTINPUT:

            if self.selected_input == "player1":
                self.player1_name += event.text

            elif self.selected_input == "player2":
                self.player2_name += event.text

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_BACKSPACE:

                if self.selected_input == "player1":
                    self.player1_name = self.player1_name[:-1]

                elif self.selected_input == "player2":
                    self.player2_name = self.player2_name[:-1]