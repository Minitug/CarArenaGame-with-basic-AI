from math import copysign

from pygame.math import Vector2
from core.car import Car
from core.physics import update_car

class CarEnv:
    WALL_TANGENTIAL_SPEED_RETENTION = 0.8
    WALL_BUMP_DISTANCE_PER_SPEED = 0.07
    WALL_MAX_BUMP_DISTANCE = 15
    WALL_HEADING_KICK = 100

    def __init__(self, width, height, spawn, verbose=True, players=1, max_cars=4,
                 wall_thickness=4, obstacles=()):
        self.width = width
        self.height = height
        self.spawn = Vector2(spawn)
        self.verbose = verbose
        self.players = players
        self.max_cars = max_cars
        self.wall_thickness = wall_thickness
        self.obstacles = tuple(obstacles)
        self.cars = self.create_cars()


    def create_cars(self):
        cars = []
        for i in range(self.max_cars):
            cars.append(Car(position=self.spawn))
        return cars

    def reset(self):
        for car in self.cars:
            car.reset(position=self.spawn)

    def step(self, action, dt):
        for car in self.cars:
            car.set_controls(*action)
            update_car(car, dt)
        self.collision_check()
        for car in self.cars:
            for obstacle in self.obstacles:
                self._resolve_obstacle(car, obstacle)

    def _resolve_obstacle(self, car, obstacle):
        contact = self._obstacle_contact(car, obstacle)
        if contact is None:
            return

        forward, normal, depth = contact
        car.position += normal * depth
        velocity = forward * car.speed
        inward_speed = velocity.dot(normal)
        if inward_speed >= 0:
            return

        impulse = -inward_speed * normal
        car.position += self._collision_bump(car, forward, impulse)
        # A heading change can swing a corner back inside the obstacle.
        contact = self._obstacle_contact(car, obstacle)
        if contact is not None:
            _, normal, depth = contact
            car.position += normal * depth
        self._retain_tangent_speed(car, velocity + impulse)

    @staticmethod
    def _obstacle_contact(car, obstacle):
        forward = Vector2(1, 0).rotate(car.heading)
        right = Vector2(-forward.y, forward.x)
        offset = car.position - Vector2(obstacle.left + obstacle.width / 2,
                                        obstacle.top + obstacle.height / 2)
        depth = float("inf")
        # The rectangles overlap only if their projections overlap on all four axes.
        for axis in (Vector2(1, 0), Vector2(0, 1), forward, right):
            car_radius = abs(forward.dot(axis)) * car.LENGTH / 2 + abs(right.dot(axis)) * car.WIDTH / 2
            obstacle_radius = (abs(axis.x) * obstacle.width + abs(axis.y) * obstacle.height) / 2
            distance = offset.dot(axis)
            overlap = car_radius + obstacle_radius - abs(distance)
            if overlap <= 1e-8:
                return None
            if overlap < depth:
                depth = overlap
                normal = axis * copysign(1, distance)
        return forward, normal, depth

    def collision_check(self):
        for car in self.cars:
            forward = Vector2(1, 0).rotate(car.heading)
            margin_x, margin_y = self._wall_margins(car, forward)

            position = car.position
            clamped_x = max(margin_x, min(position.x, self.width - margin_x))
            clamped_y = max(margin_y, min(position.y, self.height - margin_y))
            correction_x = clamped_x - position.x
            correction_y = clamped_y - position.y
            if correction_x == 0 and correction_y == 0:
                continue

            position.update(clamped_x, clamped_y)
            velocity = forward * car.speed
            hit_x = velocity.x * correction_x < 0
            hit_y = velocity.y * correction_y < 0
            if not (hit_x or hit_y):
                continue

            tangent = velocity.copy()
            if hit_x:
                tangent.x = 0
            if hit_y:
                tangent.y = 0

            impulse = tangent - velocity
            bump = self._collision_bump(car, forward, Vector2(impulse.x, 0), Vector2(0, impulse.y))
            margin_x, margin_y = self._wall_margins(car, Vector2(1, 0).rotate(car.heading))

            # Keep the new footprint inside the arena after applying the bump.
            position.x = max(margin_x, min(position.x + bump.x, self.width - margin_x))
            position.y = max(margin_y, min(position.y + bump.y, self.height - margin_y))
            self._retain_tangent_speed(car, tangent)

    def _collision_bump(self, car, forward, *impulses):
        right = Vector2(-forward.y, forward.x)
        turn = sum(self._wall_turn(car, forward, right, impulse) for impulse in impulses)
        car.heading += self.WALL_HEADING_KICK * turn
        bump = sum(impulses, Vector2()) * self.WALL_BUMP_DISTANCE_PER_SPEED
        if bump.length_squared() > self.WALL_MAX_BUMP_DISTANCE ** 2:
            bump.scale_to_length(self.WALL_MAX_BUMP_DISTANCE)
        return bump

    def _retain_tangent_speed(self, car, tangent):
        retained_speed = tangent.length() * self.WALL_TANGENTIAL_SPEED_RETENTION
        car.speed = retained_speed if car.speed > 0 else -retained_speed

    def _wall_margins(self, car, forward):
        half_length = car.LENGTH / 2
        half_width = car.WIDTH / 2
        # Project the rotated rectangle onto each arena axis.
        half_extent_x = abs(forward.x) * half_length + abs(forward.y) * half_width
        half_extent_y = abs(forward.y) * half_length + abs(forward.x) * half_width
        return self.wall_thickness + half_extent_x, self.wall_thickness + half_extent_y

    @staticmethod
    def _wall_turn(car, forward, right, impulse):
        if impulse.length_squared() == 0:
            return 0

        outward = -impulse.normalize()
        along = forward.dot(outward)
        across = right.dot(outward)
        # Use the contacting corner, or the edge midpoint when the car is flush.
        contact = Vector2()
        if abs(along) > 1e-8:
            contact += forward * copysign(car.LENGTH / 2, along)
        if abs(across) > 1e-8:
            contact += right * copysign(car.WIDTH / 2, across)
        return contact.cross(impulse) / ((car.LENGTH + car.WIDTH) / 2 * car.MAX_SPEED)
