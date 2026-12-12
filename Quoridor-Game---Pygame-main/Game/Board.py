from constants import *
from utils_functions import *

class Board:
    
    def __init__(self):
        self.h_walls = set()
        self.v_walls = set()
    
    def total_walls_count(self):
        return len(self.v_walls) + len(self.h_walls)
    
    def add_wall(self, position, orientation):
        if orientation == 'h':
            self.h_walls.add(position)
        elif orientation == 'v':
            self.v_walls.add(position)
            
            
    def is_wall_legal(self, position, orientation):
        # Check count of walls
        if self.total_walls_count() >= TOTAL_WALLS:
            return False
        
        if position == None or orientation not in ('v', 'h'):
            return False
        
        # Check boundaries
        row, col = position
        
        if not (0 <= row < GRID_ROW - 1 and 0 <= col < GRID_COL - 1):
            return False
        
        # Check overlapping = add another wall on a place has already wall
        v_non_allowd_positions = [(row - 1, col), (row, col) ,(row + 1, col)]
        h_non_allowd_positions = [(row, col - 1), (row, col) ,(row, col + 1)]
        
        if orientation == 'h':
            for pos in h_non_allowd_positions:
                if pos in self.h_walls:
                    return False
        elif orientation == 'v':
            for pos in v_non_allowd_positions:
                if pos in self.v_walls:
                    return False
        
        # Check crossing
        if orientation == 'h':
            if position in self.v_walls:
                return False

        elif orientation == 'v':
            if position in self.h_walls:
                return False
            
        return True
    
    def remove_wall(self, position, orientation):
        if orientation == 'h':
            self.h_walls.discard(position)

        elif orientation == 'v':
            self.v_walls.discard(position)
        
        
    def has_wall_in_between(self, current_position, new_position):
        n_row, n_col = new_position
        c_row, c_col = current_position

        if n_row != c_row:
            min_row = min(n_row, c_row)
            return (min_row, n_col) in self.h_walls or (min_row, n_col - 1) in self.h_walls

        if n_col != c_col:
            min_col = min(n_col, c_col)
            return (n_row, min_col) in self.v_walls or (n_row - 1, min_col) in self.v_walls
        return False
    
    def get_legal_moves(self, current_position, opponent_position):
        moves = []
        
        for position in get_orthogonal_positions(current_position):

            if not is_inside_board(position) or self.has_wall_in_between(current_position, position):
                continue
            
            
            if position == opponent_position:
                jumping_position = get_straight_jumping_position(
                    current_position, opponent_position
                )

                if (is_inside_board(jumping_position) and not self.has_wall_in_between(opponent_position, jumping_position)):
                    moves.append(jumping_position)

                else:
                    o_row, o_col = opponent_position

                    if current_position[0] == opponent_position[0]:
                        diagonal_positions = [
                            (o_row + 1, o_col),
                            (o_row - 1, o_col)
                        ]
                    else:
                        diagonal_positions = [
                            (o_row, o_col + 1),
                            (o_row, o_col - 1)
                        ]

                    for diagonal in diagonal_positions:
                        if not is_inside_board(diagonal) or diagonal == current_position or self.has_wall_in_between(opponent_position, diagonal):
                            continue

                        moves.append(diagonal)
                continue
            moves.append(position)
        return moves
        
    def is_move_legal(self, current_position, new_position, opponent_position):
        return new_position in self.get_legal_moves(current_position, opponent_position)
    
    def get_neighbors(self, position):
        neighbors = []
        
        for pos in get_orthogonal_positions(position):
            if not is_inside_board(pos) or self.has_wall_in_between(position, pos):
                continue
            
            neighbors.append(pos)
        return neighbors