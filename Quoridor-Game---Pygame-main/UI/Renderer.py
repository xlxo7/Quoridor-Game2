from constants import *
from utils_functions import *
import pygame

class Renderer:
    
    def __init__(self, window):
        self.window = window
    
    def draw_board(self):
        for row in range(GRID_ROW):
            for col in range(GRID_COL):
                rect = pygame.Rect(
                    OFFSET_X + col * SQUARE_SIZE,
                    OFFSET_Y + row * SQUARE_SIZE,
                    SQUARE_SIZE,
                    SQUARE_SIZE,
                )
                pygame.draw.rect(self.window, GRID_COLOR, rect, BORDER_WIDTH)

    def draw_player(self, player):
        p_center = center(player.position)
        pygame.draw.circle(self.window, player.color, p_center, PLAYER_RADIUS)
    
    def draw_wall(self, position, orientation, color=WALL_COLOR):
    
        if orientation.lower() not in ['h', 'v']:
            return

        row, col = position
        x = OFFSET_X + SQUARE_SIZE * col
        y = OFFSET_Y + SQUARE_SIZE * row
        width, height = 0, 0
        
        if orientation.lower() == 'h':
            width = WALL_LENGTH * SQUARE_SIZE
            height = WALL_THICKNESS
            y += SQUARE_SIZE - WALL_THICKNESS // 2
        else:
            width = WALL_THICKNESS
            height = WALL_LENGTH * SQUARE_SIZE
            x += SQUARE_SIZE - WALL_THICKNESS // 2
            
        rect = pygame.Rect(x, y , width, height)
        pygame.draw.rect(self.window, color, rect)
        
    def draw_walls(self, board):
        for wall in board.v_walls:
            self.draw_wall(wall, 'v')
            
        for wall in board.h_walls:
            self.draw_wall(wall, 'h')
            
    def draw_wall_preview(self, position, orientation, color=LEGAL_WALL_COLOR):
        if position is not None:
            self.draw_wall(position, orientation, color)
            
    def draw_legal_moves(self, legal_moves):
        for position in legal_moves:
            pygame.draw.circle(
                self.window,
                LEGAL_MOVE_COLOR,
                center(position),
                PLAYER_RADIUS
            )
    
    def draw_player_panel(self, player, x, is_current):
        panel_width = PANEL_WIDTH
        panel_height = 220
        y = PANEL_Y

        background_color = (
            ACTIVE_PANEL_COLOR if is_current
            else INACTIVE_PANEL_COLOR
        )

        panel_rect = pygame.Rect(
            x, y, panel_width, panel_height
        )

        pygame.draw.rect(
            self.window,
            background_color,
            panel_rect,
            border_radius=16
        )

        # Player name
        font = pygame.font.SysFont("arial", 24, bold=True)
        name_text = font.render(player.name, True, TEXT_COLOR)

        self.window.blit(name_text, (x + 20, y + 20))

        # Player color
        pygame.draw.circle(
            self.window,
            player.color,
            (x + 30, y + 85),
            12
        )

        # Remaining walls
        small_font = pygame.font.SysFont("arial", 18)
        walls_text = small_font.render(
            f"Walls left: {player.current_number_of_walls()}",
            True,
            TEXT_COLOR
        )

        self.window.blit(walls_text, (x + 20, y + 125))

        # Turn status
        status = "Your Turn" if is_current else "Waiting"

        status_text = small_font.render(
            status,
            True,
            (60, 110, 70) if is_current else (120, 120, 120)
        )

        self.window.blit(
            status_text,
            (x + 20, y + 170)
        )
    
    def draw_top_bar(self, current_player):
        rect = pygame.Rect(
            0,
            0,
            WINDOW_WIDTH,
            TOP_BAR_HEIGHT
        )

        pygame.draw.rect(
            self.window,
            TOP_BAR_COLOR,
            rect
        )

        title_font = pygame.font.SysFont("arial", 28, bold=True)
        title = title_font.render(
            "QUORIDOR",
            True,
            (70, 65, 55)
        )

        self.window.blit(title, (30, 15))

        status_font = pygame.font.SysFont("arial", 20, bold=True)

        status = status_font.render(
            f"{current_player.name.upper()}'s Turn",
            True,
            current_player.color
        )

        status_rect = status.get_rect(
            center=(WINDOW_WIDTH // 2, TOP_BAR_HEIGHT // 2)
        )

        self.window.blit(status, status_rect)
        
    
    def get_wall_control_rects(self):
        horizontal_rect = pygame.Rect(470, 680, 120, 45)
        vertical_rect = pygame.Rect(610, 680, 120, 45)

        return horizontal_rect, vertical_rect


    def draw_wall_controls(self, wall_orientation):
        horizontal_rect, vertical_rect = self.get_wall_control_rects()

        selected_color = WALL_CONTROL_SELECTED_COLOR
        normal_color = WALL_CONTROL_COLOR
        text_color = WALL_CONTROL_TEXT_COLOR

        horizontal_color = (
            selected_color if wall_orientation == 'h' else normal_color
        )

        vertical_color = (
            selected_color if wall_orientation == 'v' else normal_color
        )

        pygame.draw.rect(
            self.window, horizontal_color,
            horizontal_rect, border_radius=10
        )

        pygame.draw.rect(
            self.window, vertical_color,
            vertical_rect, border_radius=10
        )

        font = pygame.font.SysFont("arial", 18, bold=True)

        horizontal_text = font.render("Horizontal", True, (0,0,0))
        vertical_text = font.render("Vertical", True, (0,0,0))

        self.window.blit(
            horizontal_text,
            horizontal_text.get_rect(center=horizontal_rect.center)
        )

        self.window.blit(
            vertical_text,
            vertical_text.get_rect(center=vertical_rect.center)
        )
        
    def draw_winner_screen(self, winner):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))

        overlay.fill(WINNER_BACKGROUND_COLOR)

        self.window.blit(overlay, (0, 0))

        title_font = pygame.font.SysFont("arial", 48, bold=True)

        title = title_font.render( f"{winner.name.upper()} WINS!", True, WINNER_TEXT_COLOR)

        self.window.blit(
            title,
            title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
        )

        self.draw_restart_button()

    def get_restart_button_rect(self):
        return pygame.Rect(
            WINDOW_WIDTH // 2 - 90,
            WINDOW_HEIGHT // 2 + 80,
            180,
            50
        )


    def draw_restart_button(self):
        button_rect = self.get_restart_button_rect()

        pygame.draw.rect(
            self.window,
            WINNER_BUTTON_COLOR,
            button_rect,
            border_radius=12
        )

        font = pygame.font.SysFont("arial", 22, bold=True)
        text = font.render("Play Again", True, (255, 255, 255))

        self.window.blit(
            text,
            text.get_rect(center=button_rect.center)
        )