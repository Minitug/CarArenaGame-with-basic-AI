from math import exp

def update_car(car, dt):
    can_drift = car.speed > car.DRIFT_START_SPEED and car.steering != 0
    car.drifting = can_drift and (car.drifting or (car.brake and car.throttle > 0))
    apply_acceleration(car, dt)
    apply_friction(car, dt)
    apply_steering(car, dt)
    velocity = car.velocity
    rotate_car(car, dt)
    # Steering rotates the chassis while momentum initially keeps its old direction.
    car.velocity = velocity
    apply_lateral_grip(car, dt)
    car.position += car.velocity * dt


def apply_acceleration(car, dt):
    if car.brake:
        braking = car.BRAKE_FORCE * dt
        if car.speed > 0:
            car.speed = max(0, car.speed - braking)
        else:
            car.speed = min(0, car.speed + braking)
    elif car.throttle > 0:
        acceleration_factor = 1 - (car.speed / car.MAX_SPEED)
        car.speed += car.throttle * car.MAX_ACCELERATION * acceleration_factor * dt
        car.speed = min(car.speed, car.MAX_SPEED)
    elif car.throttle < 0:
        if car.speed > 0:
            car.speed = max(0, car.speed + car.BRAKE_FORCE * car.throttle * dt)
        else:
            reverse_factor = 1 - car.speed / car.MAX_REVERSE_SPEED
            car.speed += car.MAX_REVERSE_ACCELERATION * reverse_factor * (car.throttle) * dt
            if car.speed < car.MAX_REVERSE_SPEED:
                car.speed = max(car.speed, car.MAX_REVERSE_SPEED)


def apply_steering(car, dt):
    target_angle = car.steering * car.MAX_STEERING_ANGLE

    if car.steering != 0:
        rate = car.STEERING_SPEED
    else:
        rate = car.STEERING_RETURN_SPEED
    
    if car.steering_angle < target_angle:
        car.steering_angle = min(car.steering_angle + rate * dt, target_angle)
    elif car.steering_angle > target_angle:
        car.steering_angle = max(car.steering_angle - rate * dt, target_angle)

    steering_ratio = abs(car.steering_angle / car.MAX_STEERING_ANGLE)
    drift = drift_amount(car)
    turning_drag = car.TURNING_DRAG + (car.DRIFT_TURNING_DRAG - car.TURNING_DRAG) * drift
    current_turning_drag = turning_drag * steering_ratio
    car.speed *= (1 - current_turning_drag * dt)

def rotate_car(car, dt):
    if car.speed == 0:
        return
    speed_ratio = min(car.speed / car.MAX_SPEED, 0.75)

    turn_strength = (car.steering_angle / car.MAX_STEERING_ANGLE) * (1 - speed_ratio)
    car.heading += turn_strength * car.TURN_RATE * dt

def drift_amount(car):
    if not car.drifting:
        return 0
    speed_range = car.FULL_DRIFT_SPEED - car.DRIFT_START_SPEED
    drift_speed = (car.speed - car.DRIFT_START_SPEED) / speed_range
    steering_ratio = abs(car.steering_angle) / car.MAX_STEERING_ANGLE
    return max(0, min(drift_speed, 1)) * steering_ratio


def apply_lateral_grip(car, dt):
    drift = drift_amount(car)
    grip = car.LATERAL_GRIP + (car.DRIFT_GRIP - car.LATERAL_GRIP) * drift
    car.lateral_speed *= exp(-grip * dt)
    if abs(car.lateral_speed) < 0.01:
        car.lateral_speed = 0
    if abs(car.speed) < 0.01:
        car.speed = 0

def apply_friction(car, dt):
    this_friction = car.FRICTION
    if car.throttle != 0:
        this_friction = car.FRICTION * 0.05
    if car.speed > 0:
        car.speed = max(car.speed - this_friction * dt, 0)
    elif car.speed < 0:
        car.speed = min(car.speed + this_friction * dt, 0)
