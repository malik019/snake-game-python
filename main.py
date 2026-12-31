"""Terminal Snake game entry point.

Thin curses rendering layer over the game logic in game_logic.py. Uses
only curses, random (via game_logic), and time from the standard library.
"""

import curses
import time

from config import HEIGHT, WIDTH
from game_logic import SnakeGame


def draw(stdscr, game):
    """Render the current game state to the terminal."""
    max_y, max_x = stdscr.getmaxyx()

    # Bail out early on terminals too small to fit the play area, score,
    # and hint lines instead of crashing with curses.ERR.
    if max_y < HEIGHT + 3 or max_x < WIDTH + 3:
        stdscr.erase()
        try:
            stdscr.addstr(0, 0, "Terminal too small")
        except curses.error:
            pass
        stdscr.refresh()
        return

    stdscr.erase()
    state = game.get_state()
    snake = state["snake"]
    food = state["food"]
    score = state["score"]

    def safe_addstr(y, x, text):
        """Add text, skipping out-of-bounds writes and the bottom-right
        corner cell, both of which curses rejects with ERR."""
        if y < 0 or y >= max_y or x < 0 or x >= max_x:
            return
        # Curses cannot write to the last cell of the screen: doing so
        # would scroll the terminal and raises ERR.
        room = max_x - x
        if y == max_y - 1:
            room -= 1
        if room <= 0:
            return
        try:
            stdscr.addstr(y, x, text[:room])
        except curses.error:
            return

    # Border around the play area.
    safe_addstr(0, 0, "+" + "-" * WIDTH + "+")
    for y in range(HEIGHT):
        safe_addstr(y + 1, 0, "|")
        safe_addstr(y + 1, WIDTH + 1, "|")
    safe_addstr(HEIGHT + 1, 0, "+" + "-" * WIDTH + "+")

    # Food.
    fx, fy = food
    safe_addstr(fy + 1, fx + 1, "*")

    # Snake (head marked differently).
    for index, (x, y) in enumerate(snake):
        char = "@" if index == 0 else "o"
        safe_addstr(y + 1, x + 1, char)

    # Score / hints.
    safe_addstr(HEIGHT + 2, 0, f"Score: {score}")
    safe_addstr(
        HEIGHT + 3, 0, "Arrows to move | Q to quit"
    )
    stdscr.refresh()


def run(stdscr):
    """Run the main game loop inside curses."""
    curses.curs_set(0)
    stdscr.nodelay(1)

    game = SnakeGame()
    last_update = time.monotonic()

    while not game.game_over:
        now = time.monotonic()
        if now - last_update >= game.speed:
            game.update()
            last_update = now

        # Non-blocking input.
        key = stdscr.getch()
        if key == curses.KEY_UP:
            game.change_direction("UP")
        elif key == curses.KEY_DOWN:
            game.change_direction("DOWN")
        elif key == curses.KEY_LEFT:
            game.change_direction("LEFT")
        elif key == curses.KEY_RIGHT:
            game.change_direction("RIGHT")
        elif key in (ord("q"), ord("Q"), 27):  # Q or ESC
            return

        draw(stdscr, game)

    # Game over screen.
    draw(stdscr, game)
    stdscr.nodelay(0)
    stdscr.addstr(HEIGHT // 2, WIDTH // 2 - 5, "GAME OVER")
    stdscr.addstr(HEIGHT // 2 + 1, WIDTH // 2 - 7, f"Final score: {game.score}")
    stdscr.addstr(HEIGHT // 2 + 2, WIDTH // 2 - 6, "Press any key to exit")
    stdscr.refresh()
    stdscr.getch()


if __name__ == "__main__":
    curses.wrapper(run)