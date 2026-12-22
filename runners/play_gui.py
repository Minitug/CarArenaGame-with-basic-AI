import sys
from pathlib import Path

import pygame

# Running this file directly puts runners/ on the import path.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.car_env import CarEnv
from core.levels import ARENA_LEVELS, build_obstacles
from rendering.renderer import draw

LEVEL_KEYS = (pygame.K_1, pygame.K_2, pygame.K_3)

def get_input():
    selected_level = None
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return "QUIT"
        if event.type == pygame.KEYDOWN and event.key in LEVEL_KEYS:
            selected_level = LEVEL_KEYS.index(event.key)

    if selected_level is not None:
        return selected_level

    keys = pygame.key.get_pressed()
    throttle = 0
    steering = 0

    accelerate = keys[pygame.K_w]
    brake = keys[pygame.K_s]
    if accelerate:
        throttle += 1
    elif brake:
        throttle -= 1
    if keys[pygame.K_a]:
        steering -= 1
    if keys[pygame.K_d]:
        steering += 1
    if keys[pygame.K_BACKSPACE]:
        return "RESET"
    if keys[pygame.K_ESCAPE]:
        return "QUIT"

    return throttle, steering, accelerate and brake

def load_level(index, width, height):
    name, layout = ARENA_LEVELS[index]
    obstacles = build_obstacles(layout, width, height)
    env = CarEnv(width, height, (width // 2, height // 2), max_cars=1, obstacles=obstacles)
    return env, f"{name}  |  1–3 to switch"


def main():
    pygame.init()
    width, height = 1920, 1080
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Car Arena")
    font = pygame.font.SysFont(None, 32)
    clock = pygame.time.Clock()
    env, level_label = load_level(0, width, height)

    while True:
        dt = clock.tick(60) / 1000
        action = get_input()
        if action == "QUIT":
            break
        if action == "RESET":
            env.reset()
        elif isinstance(action, int):
            env, level_label = load_level(action, width, height)
        else:
            env.step(action, dt)

        draw(screen, env, font, level_label)

    pygame.quit()


if __name__ == "__main__":
    main()
