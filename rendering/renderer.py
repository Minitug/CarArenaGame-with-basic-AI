from math import atan2, degrees

import pygame
from core.car_env import CarEnv

DRIFT_SLIP_ANGLE = 8


def draw_driving_hud(screen, car, font):
    keys = (
        ("W", 1, 0, car.throttle),
        ("A", 0, 1, -car.steering),
        ("S", 1, 1, 1 if car.brake else -car.throttle),
        ("D", 2, 1, car.steering),
    )
    for label, column, row, action in keys:
        rect = pygame.Rect(20 + 40 * column, screen.get_height() - 98 + 40 * row, 34, 34)
        pygame.draw.rect(screen, (29, 34, 44), rect, border_radius=5)
        if action > 0:
            fill = rect.inflate(-4, -4)
            height = round(fill.height * action)
            fill.top = fill.bottom - height
            fill.height = height
            pygame.draw.rect(screen, (27, 119, 191), fill, border_radius=3)
        pygame.draw.rect(screen, (101, 114, 132), rect, width=1, border_radius=5)
        text = font.render(label, True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=rect.center))

    speed = font.render(f"Speed: {car.velocity.length():.2f} px/s", True, (255, 255, 255))
    speed_rect = speed.get_rect(bottomright=(screen.get_width() - 20, screen.get_height() - 20))
    screen.blit(speed, speed_rect)

    slip = degrees(atan2(abs(car.lateral_speed), abs(car.speed)))
    if car.speed >= car.DRIFT_START_SPEED and slip >= DRIFT_SLIP_ANGLE:
        drift = font.render(f"DRIFT  {slip:.0f}°", True, (255, 178, 78))
        screen.blit(drift, drift.get_rect(bottomright=(speed_rect.right, speed_rect.top - 6)))


def draw(screen, env: CarEnv, font, level_label=""):
    screen.fill((0, 0, 0))
    pygame.draw.rect(screen, (168, 13, 13), (0, 0, env.width, env.height), env.wall_thickness)
    for obstacle in env.obstacles:
        pygame.draw.rect(screen, (111, 63, 42), obstacle)
        pygame.draw.rect(screen, (222, 146, 86), obstacle, 2)

    if level_label:
        text = font.render(level_label, True, (255, 255, 255))
        screen.blit(text, (20, 20))

    for car in env.cars:

        car_surface = pygame.Surface((car.LENGTH, car.WIDTH), pygame.SRCALPHA)

        pygame.draw.rect(
            car_surface,
            (13, 44, 168),
            (0, 0, car.LENGTH, car.WIDTH)
        )

        rotated_surface = pygame.transform.rotate(car_surface, -car.heading)

        rotated_rect = rotated_surface.get_rect(
            center=(car.position.x, car.position.y)
        )

        screen.blit(rotated_surface, rotated_rect.topleft)

    if env.cars:
        draw_driving_hud(screen, env.cars[0], font)
    pygame.display.flip()
