"""
Grid model for the AI Pathfinder application.
Manages cell states, neighbors (8-directional), and dynamic obstacles.
"""

import random
import math

# Cell states
EMPTY = 0
WALL = 1
START = 2
TARGET = 3
EXPLORED = 4
FRONTIER = 5
PATH = 6
DYNAMIC_WALL = 7

# Movement directions: clockwise including all diagonals
# Up, Up-Right, Right, Down-Right, Down, Down-Left, Left, Up-Left
DIRECTIONS = [
    (-1, 0),   # Up
    (-1, 1),   # Up-Right
    (0, 1),    # Right
    (1, 1),    # Down-Right
    (1, 0),    # Down
    (1, -1),   # Down-Left
    (0, -1),   # Left
    (-1, -1),  # Up-Left
]

# Cost: cardinal = 1, diagonal = sqrt(2)
DIRECTION_COSTS = [
    1.0,            # Up
    math.sqrt(2),   # Up-Right
    1.0,            # Right
    math.sqrt(2),   # Down-Right
    1.0,            # Down
    math.sqrt(2),   # Down-Left
    1.0,            # Left
    math.sqrt(2),   # Up-Left
]


class Grid:
    """Represents the pathfinding grid world."""

    def __init__(self, rows=20, cols=20):
        self.rows = rows
        self.cols = cols
        self.cells = [[EMPTY for _ in range(cols)] for _ in range(rows)]
        self.start = None
        self.target = None
        self.dynamic_obstacles = set()

    def in_bounds(self, row, col):
        return 0 <= row < self.rows and 0 <= col < self.cols

    def is_walkable(self, row, col):
        return (self.in_bounds(row, col) and
                self.cells[row][col] not in (WALL, DYNAMIC_WALL))

    def set_start(self, row, col):
        if self.start:
            old_r, old_c = self.start
            if self.cells[old_r][old_c] == START:
                self.cells[old_r][old_c] = EMPTY
        self.start = (row, col)
        self.cells[row][col] = START

    def set_target(self, row, col):
        if self.target:
            old_r, old_c = self.target
            if self.cells[old_r][old_c] == TARGET:
                self.cells[old_r][old_c] = EMPTY
        self.target = (row, col)
        self.cells[row][col] = TARGET

    def set_wall(self, row, col):
        if (row, col) != self.start and (row, col) != self.target:
            self.cells[row][col] = WALL

    def erase_wall(self, row, col):
        if self.cells[row][col] in (WALL, DYNAMIC_WALL):
            if (row, col) in self.dynamic_obstacles:
                self.dynamic_obstacles.discard((row, col))
            self.cells[row][col] = EMPTY

    def get_neighbors(self, row, col):
        """Return walkable neighbors in clockwise order with costs."""
        neighbors = []
        for (dr, dc), cost in zip(DIRECTIONS, DIRECTION_COSTS):
            nr, nc = row + dr, col + dc
            if self.is_walkable(nr, nc):
                # For diagonal moves, check that we can slide through
                # (both adjacent cardinal cells must be walkable)
                if dr != 0 and dc != 0:
                    if (not self.is_walkable(row + dr, col) or
                            not self.is_walkable(row, col + dc)):
                        continue
                neighbors.append(((nr, nc), cost))
        return neighbors

    def reset_search(self):
        """Clear explored/frontier/path markers, keep walls and start/target."""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.cells[r][c] in (EXPLORED, FRONTIER, PATH):
                    self.cells[r][c] = EMPTY

    def clear_dynamic_obstacles(self):
        for r, c in list(self.dynamic_obstacles):
            self.cells[r][c] = EMPTY
        self.dynamic_obstacles.clear()

    def clear_all(self):
        """Reset entire grid."""
        self.cells = [[EMPTY for _ in range(self.cols)] for _ in range(self.rows)]
        self.start = None
        self.target = None
        self.dynamic_obstacles.clear()

    def spawn_dynamic_obstacle(self, probability=0.02):
        """Randomly spawn a dynamic obstacle on an empty cell."""
        if random.random() > probability:
            return None
        empty_cells = []
        for r in range(self.rows):
            for c in range(self.cols):
                if self.cells[r][c] == EMPTY:
                    empty_cells.append((r, c))
        if not empty_cells:
            return None
        r, c = random.choice(empty_cells)
        self.cells[r][c] = DYNAMIC_WALL
        self.dynamic_obstacles.add((r, c))
        return (r, c)

    def resize(self, rows, cols):
        """Resize the grid, clearing everything."""
        self.rows = rows
        self.cols = cols
        self.clear_all()
