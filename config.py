"""Configuration constants for the Snake game (turtle UI)."""

# Grid dimensions (in cells)
WIDTH = 20
HEIGHT = 20

# Grid cell size in pixels
CELL_SIZE = 24
# Spawn padding to prevent instant death
SPAWN_PADDING = 3


# Game speed in milliseconds (for turtle ontimer fixed timestep)
SPEED = 150

# Arena dimensions in pixels
ARENA_WIDTH = WIDTH * CELL_SIZE
ARENA_HEIGHT = HEIGHT * CELL_SIZE

# HUD bar height in pixels
HUD_HEIGHT = 60

# Window padding around content
WINDOW_PADDING = 40

# Window dimensions
WINDOW_WIDTH = ARENA_WIDTH + WINDOW_PADDING
WINDOW_HEIGHT = ARENA_HEIGHT + HUD_HEIGHT + WINDOW_PADDING

# Color palette (hex strings)
COLOR_BG = "#0D1117"        # Background / arena
COLOR_BORDER = "#233044"    # Border / grid lines
COLOR_SNAKE_BODY = "#2EA043"  # Snake body
COLOR_SNAKE_HEAD = "#7EE787"  # Snake head
COLOR_FOOD = "#FF5A5F"      # Food
COLOR_HUD = "#E6EDF3"       # HUD / Game Over text
COLOR_ACCENT = "#F2CC60"    # Accent color

