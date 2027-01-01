"""Modular game logic for a terminal Snake game.

Pure logic layer: no direct terminal rendering. Depends only on the
standard library (random) and project config.
"""

import random

from config import HEIGHT, SPEED, WIDTH


# Movement vectors keyed by direction name: (dx, dy).
DIRECTIONS = {
    "UP": (0, -1),
    "DOWN": (0, 1),
    "LEFT": (-1, 0),
    "RIGHT": (1, 0),
}

# Direction that reverses each direction; used to reject 180-degree turns.
OPPOSITE = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT",
}


class SnakeGame:
    """Encapsulates the state and update rules of a Snake game."""

    def __init__(self, width=WIDTH, height=HEIGHT, speed=SPEED):
        self.width = width
        self.height = height
        self.speed = speed
        self.reset()

    def reset(self):
        """Start a new game centered in the play area."""
        # Use a safe spawn area if possible, though currently grid is small.
        # Ensure we don't start against a wall if dimensions are tiny.
        start_x = self.width // 2
        start_y = self.height // 2
        self.snake = [
            (start_x, start_y),
            (start_x - 1, start_y),
            (start_x - 2, start_y),
        ]
        self.direction = "RIGHT"
        self.next_direction = "RIGHT"
        self.food = None
        self.score = 0
        self.game_over = False
        self.place_food()

    def place_food(self):
        """Drop food at a random cell not occupied by the snake."""
        while True:
            food = (
                random.randint(0, self.width - 1),
                random.randint(0, self.height - 1),
            )
            if food not in self.snake:
                self.food = food
                break

    def change_direction(self, direction):
        """Request a direction change; 180-degree reversals are ignored."""
        if direction in DIRECTIONS and direction != OPPOSITE.get(self.direction):
            self.next_direction = direction

    def update(self):
        """Advance the game by one tick. Returns False when the game ends."""
        if self.game_over:
            return False

        self.direction = self.next_direction
        dx, dy = DIRECTIONS[self.direction]
        head_x, head_y = self.snake[0]
        new_head = (head_x + dx, head_y + dy)

        # Wall collision.
        if (
            new_head[0] < 0
            or new_head[0] >= self.width
            or new_head[1] < 0
            or new_head[1] >= self.height
        ):

            self.game_over = True
            return False

        # Self collision.
        if new_head in self.snake:
            self.game_over = True
            return False

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 1
            self.place_food()
        else:
            self.snake.pop()

        return True

    def get_state(self):
        """Return a snapshot of the current game state for rendering."""
        return {
            "snake": list(self.snake),
            "food": self.food,
            "score": self.score,
            "game_over": self.game_over,
            "speed": self.speed,
        }