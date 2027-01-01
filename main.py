"""Turtle-based Snake game entry point.

Thin turtle rendering layer over the game logic in game_logic.py. Uses
only turtle from the standard library.
"""

import turtle

from config import (
    ARENA_HEIGHT,
    ARENA_WIDTH,
    CELL_SIZE,
    HEIGHT,
    COLOR_ACCENT,
    COLOR_BG,
    COLOR_BORDER,
    COLOR_FOOD,
    COLOR_HUD,
    COLOR_SNAKE_BODY,
    COLOR_SNAKE_HEAD,
    HUD_HEIGHT,
    SPEED,
    WIDTH,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from game_logic import SnakeGame


# Arena boundary constants
LEFT_X = -ARENA_WIDTH / 2
RIGHT_X = ARENA_WIDTH / 2
TOP_Y = ARENA_HEIGHT / 2
BOTTOM_Y = -ARENA_HEIGHT / 2

# Sanity Check
print(f"Arena: X[{LEFT_X}, {RIGHT_X}], Y[{BOTTOM_Y}, {TOP_Y}]")
print(f"Row 0 Center: {TOP_Y - 0.5 * CELL_SIZE}, Row {HEIGHT-1} Center: {TOP_Y - (HEIGHT - 0.5) * CELL_SIZE}")

def cell_to_turtle(gx, gy):
    """Convert grid cell coordinates to turtle coordinates (cell center)."""
    # Origin (0, 0) in grid is top-left of the arena.
    px = LEFT_X + (gx + 0.5) * CELL_SIZE
    py = TOP_Y - (gy + 0.5) * CELL_SIZE
    return px, py


class SnakeTurtleGame:
    """Turtle rendering and main loop for the Snake game."""

    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.setup(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.screen.bgcolor(COLOR_BG)
        self.screen.title("Snake — Turtle Edition")
        self.screen.tracer(0)

        self.pen = turtle.Turtle()
        self.pen.hideturtle()
        self.pen.speed(0)
        self.pen.penup()

        self.game = SnakeGame()
        self.high_score = 0
        self.paused = False

        self._setup_controls()
        self._tick()

        self.screen.mainloop()

    # ------------------------------------------------------------------ #
    # Input handling
    # ------------------------------------------------------------------ #
    def _setup_controls(self):
        """Bind keyboard and mouse events."""
        directions = {
            "Up": "UP",
            "Down": "DOWN",
            "Left": "LEFT",
            "Right": "RIGHT",
            "w": "UP",
            "s": "DOWN",
            "a": "LEFT",
            "d": "RIGHT",
        }
        for key, direction in directions.items():
            self.screen.onkey(
                lambda d=direction: self.game.change_direction(d), key
            )
        self.screen.onkey(self._toggle_pause, "p")
        self.screen.onkey(self._restart, "r")
        self.screen.onclick(self._on_click)
        self.screen.listen()

    def _toggle_pause(self):
        if not self.game.game_over:
            self.paused = not self.paused

    def _restart(self):
        self.game.reset()
        self.paused = False
        self._redraw()

    def _on_click(self, x, y):
        if self.game.game_over:
            self._restart()

    # ------------------------------------------------------------------ #
    # Drawing helpers
    # ------------------------------------------------------------------ #
    def _draw_square(self, x, y, size, color):
        """Draw a filled square centered at turtle coords (x, y)."""
        # Adjusted: Square drawing was drawing with a shift because
        # it was setting the start position to (x - size / 2, y - size / 2)
        # but the pen was moving to the bottom-left corner of the cell
        # and then drawing. The logic was:
        # self.pen.goto(x - size / 2, y - size / 2)
        # This is correct for centering a square on (x, y).
        
        self.pen.goto(x - size / 2, y - size / 2)
        self.pen.pendown()
        self.pen.fillcolor(color)
        self.pen.begin_fill()
        for _ in range(4):
            self.pen.forward(size)
            self.pen.left(90)
        self.pen.end_fill()
        self.pen.penup()

    def _draw_cell(self, gx, gy, color):
        """Draw a filled square at grid cell (gx, gy)."""
        px, py = cell_to_turtle(gx, gy)
        self._draw_square(px, py, CELL_SIZE, color)

    def _draw_text(self, x, y, text, color, font=("Courier", 14, "bold"), align="center"):
        self.pen.goto(x, y)
        self.pen.color(color)
        self.pen.write(text, align=align, font=font)

    def _draw_border_and_grid(self):
        """Draw the centered arena border and grid."""
        
        # Outer border
        self.pen.penup()
        self.pen.goto(LEFT_X, TOP_Y)
        self.pen.pendown()
        self.pen.pencolor(COLOR_BORDER)
        self.pen.pensize(2)
        for _ in range(4):
            self.pen.forward(ARENA_WIDTH)
            self.pen.right(90)
            self.pen.forward(ARENA_HEIGHT)
            self.pen.right(90)
        self.pen.penup()

        # Subtle grid lines
        self.pen.pencolor(COLOR_BORDER)
        self.pen.pensize(1)
        
        # Vertical
        for i in range(1, WIDTH):
            x = LEFT_X + i * CELL_SIZE
            self.pen.goto(x, TOP_Y)
            self.pen.pendown()
            self.pen.goto(x, BOTTOM_Y)
            self.pen.penup()

        # Horizontal
        for j in range(1, HEIGHT):
            y = TOP_Y - j * CELL_SIZE
            self.pen.goto(LEFT_X, y)
            self.pen.pendown()
            self.pen.goto(RIGHT_X, y)
            self.pen.penup()

    def _draw_hud(self):
        """Draw the top HUD bar: score, high score, controls."""
        hud_y = TOP_Y + (HUD_HEIGHT / 2) - 10

        # Score: Left (aligned to start of arena)
        self._draw_text(
            LEFT_X,
            hud_y,
            f"Score: {self.game.score}",
            COLOR_HUD,
            align="left",
            font=("Courier", 12, "bold"),
        )
        # High Score: Right (aligned to end of arena)
        self._draw_text(
            RIGHT_X,
            hud_y,
            f"High Score: {self.high_score}",
            COLOR_ACCENT,
            align="right",
            font=("Courier", 12, "bold"),
        )
        # Controls: Below the grid
        self._draw_text(
            0,
            BOTTOM_Y - 20,
            "Arrows/WASD · P Pause · R Restart",
            COLOR_HUD,
            align="center",
            font=("Courier", 10, "normal"),
        )


    def _draw_game(self):
        """Draw the snake and food."""
        state = self.game.get_state()
        snake = state["snake"]
        food = state["food"]

        # Food
        if food:
            fx, fy = food
            self._draw_cell(fx, fy, COLOR_FOOD)

        # Snake body
        for index, (x, y) in enumerate(snake):
            color = COLOR_SNAKE_HEAD if index == 0 else COLOR_SNAKE_BODY
            self._draw_cell(x, y, color)

    def _draw_game_over(self):
        """Draw the Game Over overlay."""
        self._draw_text(0, 30, "GAME OVER", COLOR_ACCENT, font=("Courier", 24, "bold"))
        self._draw_text(
            0, -10, f"Final Score: {self.game.score}", COLOR_HUD, font=("Courier", 16, "bold")
        )
        self._draw_text(
            0, -45, "Press R or click to restart", COLOR_ACCENT, font=("Courier", 12, "normal")
        )

    def _draw_pause(self):
        """Draw the pause overlay."""
        self._draw_text(0, 0, "PAUSED", COLOR_ACCENT, font=("Courier", 20, "bold"))

    # ------------------------------------------------------------------ #
    # Main loop
    # ------------------------------------------------------------------ #
    def _redraw(self):
        """Clear and redraw the entire frame."""
        self.pen.clear()
        self._draw_border_and_grid()
        self._draw_hud()
        self._draw_game()
        if self.game.game_over:
            self._draw_game_over()
        elif self.paused:
            self._draw_pause()
        self.screen.update()

    def _tick(self):
        """Fixed-timestep game tick driven by turtle.ontimer."""
        if not self.paused and not self.game.game_over:
            self.game.update()
            if self.game.game_over:
                self.high_score = max(self.high_score, self.game.score)
        self._redraw()
        self.screen.ontimer(self._tick, SPEED)


if __name__ == "__main__":
    SnakeTurtleGame()
