from pygame.math import Vector2

class Car:

    MAX_SPEED = 400
    MAX_REVERSE_SPEED = -80
    MAX_ACCELERATION = 240
    MAX_REVERSE_ACCELERATION = MAX_ACCELERATION / 3
    BRAKE_FORCE = MAX_ACCELERATION / 2
    WIDTH = 19
    LENGTH = 34
    MAX_STEERING_ANGLE = 35
    STEERING_SPEED = 120
    STEERING_RETURN_SPEED = STEERING_SPEED * 1.5
    TURN_RATE = 110 
    FRICTION = 80
    TURNING_DRAG = 0.5
    DRIFT_TURNING_DRAG = 0.18
    LATERAL_GRIP = 12
    DRIFT_GRIP = 1.05
    DRIFT_START_SPEED = 110
    FULL_DRIFT_SPEED = 190



    def __init__(self, position):
        self.reset(position)

    def set_controls(self, throttle, steering, brake=False):
        self.throttle = max(-1, min(1, throttle))
        self.steering = max(-1, min(1, steering))
        self.brake = brake

    @property
    def velocity(self):
        return Vector2(self.speed, self.lateral_speed).rotate(self.heading)

    @velocity.setter
    def velocity(self, velocity):
        self.speed, self.lateral_speed = velocity.rotate(-self.heading)

    def reset(self, position):
        self.position = Vector2(position)
        self.speed = 0
        self.lateral_speed = 0
        self.heading = 0
        self.throttle = 0
        self.steering = 0
        self.steering_angle = 0
        self.brake = False
        self.drifting = False
