''' this will take care of the physics of the balls, as well as the detection of Game Over '''

import math
import random
import time
import data
import helpers
import ball

def ball_side_wall_collision(b, x1, y1, x2, y2):
    ''' will help with the ball bouncing off the wall'''
    side_dx = x2 - x1
    side_dy = y2 - y1
    side_ln_sq = side_dx * side_dx + side_dy * side_dy #represents the rectangular box
    if side_ln_sq == 0.0:
        return

    t = ((b.x - x1) * side_dx + (b.y - y1) * side_dy) / side_ln_sq
    t = helpers.clamp(t, 0.0, 1.0)
    closest_x = x1 + t * side_dx
    closest_y = y1 + t * side_dy

    dx = b.x - closest_x
    dy = b.y - closest_y
    dist = math.hypot(dx, dy)
    min_dist = b.radius + (data.WALL_THICKNESS / 2.0)

    if dist < min_dist:
        if dist == 0.0:
            nx, ny = 0.0, -1.0
            dist = 0.001
        else:
            nx = dx / dist
            ny = dy / dist

        overlap = min_dist - dist
        b.x += nx * overlap
        b.y += ny * overlap

        vn = b.vx * nx + b.vy * ny
        if vn < 0.0:
            tx, ty = -ny, nx
            vt = b.vx * tx + b.vy * ty
            new_vn = 0.0 if abs(vn) < 25.0 else -vn * data.BOUNCE
            new_vt = vt * 0.96
            b.vx = new_vn * nx + new_vt * tx
            b.vy = new_vn * ny + new_vt * ty

def step_physics(balls, dt):
    ''' this will take care of the collisions between balls or with the wall'''
    sub_dt = dt / data.PHYSICS_SUBSTEPS
    cup_sides = [
        (data.BOX_LEFT, data.BOX_TOP, data.BOX_LEFT, data.BOX_BOTTOM),
        (data.BOX_RIGHT, data.BOX_TOP, data.BOX_RIGHT, data.BOX_BOTTOM),
        (data.BOX_LEFT, data.BOX_BOTTOM, data.BOX_RIGHT, data.BOX_BOTTOM),
    ]

    for _ in range(data.PHYSICS_SUBSTEPS):
        # now the gravity and air resistance get involved
        for b in balls: 
            b.vy += data.GRAVITY * sub_dt
            b.vx *= data.AIR_DAMPING
            b.vy *= data.AIR_DAMPING
            b.x += b.vx * sub_dt
            b.y += b.vy * sub_dt

        # This is collision between the circles
        count = len(balls)
        for i in range(count):
            b1 = balls[i]
            for j in range( i +1, count):
                b2 = balls[j]
                dx = b2.x - b1.x
                dy = b2.y - b1.y
                min_dist = b1.radius + b2.radius
                dist_sq = (dx * dx) + (dy * dy)

                if dist_sq < (min_dist * min_dist):
                    dist = math.sqrt(dist_sq)
                    if dist == 0.0:
                        nx, ny = 1.0, 0.0
                        dist = 0.001
                    else:
                        nx = dx / dist
                        ny = dy / dist

                    overlap = min_dist - dist
                    inv_m1 = 1.0 / b1.mass
                    inv_m2 = 1.0 / b2.mass
                    inv_total = inv_m1 + inv_m2

                    b1.x -= nx * overlap * (inv_m1 / inv_total)
                    b1.y -= ny * overlap * (inv_m1 / inv_total)
                    b2.x += nx * overlap * (inv_m2 / inv_total)
                    b2.y += ny * overlap * (inv_m2 / inv_total)

                    rvx = b2.vx - b1.vx
                    rvy = b2.vy - b1.vy
                    vel_for_normal = rvx * nx + rvy * ny

                    if vel_for_normal < 0.0:
                        impulse = -(1.0 + data.BOUNCE) * vel_for_normal / inv_total
                        ix = impulse * nx
                        iy = impulse * ny
                        b1.vx -= ix * inv_m1
                        b1.vy -= iy * inv_m1
                        b2.vx += ix * inv_m2
                        b2.vy += iy * inv_m2

                        tx, ty = -ny, nx
                        vel_tangent = rvx * tx + rvy * ty
                        friction_imp = -vel_tangent * 0.08 / inv_total
                        b1.vx -= friction_imp * tx * inv_m1
                        b1.vy -= friction_imp * ty * inv_m1
                        b2.vx += friction_imp * tx * inv_m2
                        b2.vy += friction_imp * ty * inv_m2

        for b in balls:
            for(x1, y1, x2, y2) in cup_sides:
                ball_side_wall_collision(b, x1, y1, x2, y2)

def merge_process(balls, highest_tier):
    ''' will do merging of same-tier balls turning into the next tier, and VOICELINES'''
    merged_indics = set()
    created_balls = []
    points_earned = 0
    voiceline = None

    for i in range(len(balls)):
        if i in merged_indics:
            continue
        b1 = balls[i]
        if b1.tier >= data.MAX_TIER:
            continue

        for j in range(i + 1, len(balls)):
            if j in merged_indics:
                continue
            b2 = balls[j]
            if b1.tier != b2.tier:
                continue

            dist = math.hypot(b2.x - b1.x, b2.y - b1.y)
            if dist <= (b1.radius + b2.radius + 2.0):
                merged_indics.add(i)
                merged_indics.add(j)

                new_tier = b1.tier + 1
                new_radius = helpers.get_ball_radius(new_tier)

                mid_x = helpers.clamp(
                    (b1.x + b2.x) / 2.0,
                    data.BOX_LEFT + data.WALL_THICKNESS / 2.0 + new_radius,
                    data.BOX_RIGHT - data.WALL_THICKNESS / 2.0 - new_radius,
                )
                mid_y = min(
                    (b1.y + b2.y) / 2.0,
                    data.BOX_BOTTOM - data.WALL_THICKNESS / 2.0 - new_radius,
                )

                avg_vx = (b1.vx + b2.vx) * 0.25
                avg_vy = (b1.vy + b2.vy) * 0.25

                created_balls.append(
                    ball.Ball(mid_x, mid_y, new_tier, avg_vx, avg_vy, entered_cup=True)
                )
                points_earned += data.BALL_TYPES[new_tier]["merge_points"]
                highest_tier = max(highest_tier, new_tier)

                if random.random() < data.VOICELINE_CHANCE:
                    voiceline = random.choice(data.VOICELINES)
                break
    remaining_balls = []
    for index, b in enumerate(balls):
        if index not in merged_indics:
            remaining_balls.append(b)

    remaining_balls.extend(created_balls)
    return (remaining_balls, points_earned, highest_tier, voiceline)

def check_game_over(balls, dt):
    ''' this will indicate if the balls are close to overflowing '''
    now = time.perf_counter()
    danger_warning = False

    for b in balls:
        if (not b.entered_cup) and (b.y - b.radius > data.BOX_TOP):
            b.entered_cup = True

        warning_active = b.entered_cup or ((now - b.drop_time) > 1.2)
        if not warning_active:
            continue

        spilled_side = (b.x < data.BOX_LEFT or b.x > data.BOX_RIGHT) and (b.y > data.BOX_TOP - b.radius)
        if spilled_side or b.y > data.HEIGHT:
            return (True, True)

    return (False, danger_warning)