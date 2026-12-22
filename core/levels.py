from pygame import Rect


# Each obstacle is (left, top, width, height) as a fraction of the arena size.
ARENA_LEVELS = (
    ("Open Arena", ()),
    ("Training Yard", (
        (0.20, 0.22, 0.10, 0.18),
        (0.67, 0.26, 0.15, 0.08),
        (0.34, 0.70, 0.22, 0.08),
    )),
    ("Obstacle Course", (
        (0.12, 0.16, 0.18, 0.07),
        (0.40, 0.13, 0.06, 0.20),
        (0.57, 0.20, 0.10, 0.07),
        (0.76, 0.14, 0.09, 0.21),
        (0.16, 0.37, 0.07, 0.19),
        (0.34, 0.44, 0.05, 0.18),
        (0.62, 0.39, 0.17, 0.06),
        (0.79, 0.54, 0.08, 0.18),
        (0.13, 0.72, 0.14, 0.08),
        (0.42, 0.74, 0.19, 0.07),
        (0.65, 0.56, 0.05, 0.12),
        (0.72, 0.82, 0.14, 0.06),
    )),
)


def build_obstacles(layout, width, height):
    return tuple(Rect(round(x * width), round(y * height), round(w * width), round(h * height))
                 for x, y, w, h in layout)
