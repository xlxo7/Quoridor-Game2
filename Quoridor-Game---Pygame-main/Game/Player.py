class Player:
    def __init__(self, name : str, position, color, goal_row, allowed_number_of_walls = 10):
        self.name = name
        self.color = color
        self.initial_position = position
        self.position = position
        self.goal_row = goal_row
        self.has_won = False
        self.number_of_walls = allowed_number_of_walls

    def set_position(self, position):
        if self.goal_row == position[0]:
            self.has_won = True
        self.position = position


    def get_position(self):
        return self.position
        
    def add_wall(self):
        if self.number_of_walls > 0:
            self.number_of_walls -= 1

    def current_number_of_walls(self):
        return self.number_of_walls