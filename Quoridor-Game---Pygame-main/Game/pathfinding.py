from collections import deque


def shortest_path(board, start, goal_row):
    visited = {start: 0}
    frontier = deque([start])
    
    while frontier:
            current_position = frontier.popleft()
            if current_position[0] == goal_row:
                return visited[current_position]

            neighbors = board.get_neighbors(current_position)
            
            for neighbor in neighbors:
                if neighbor not in visited:
                    visited[neighbor] = visited[current_position] + 1
                    frontier.append(neighbor)
    return None