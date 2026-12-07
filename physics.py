import pymunk
import data

space = pymunk.Space()
space.gravity = (0, 600)

# Outer screen walls
static_lines = [
    pymunk.Segment(space.static_body, (0, 0), (0, data.HEIGHT), data.WALL_THICKNESS),
    pymunk.Segment(space.static_body, (data.WIDTH, 0), (data.WIDTH, data.HEIGHT), data.WALL_THICKNESS),
    pymunk.Segment(space.static_body, (0, 0), (data.WIDTH, 0), data.WALL_THICKNESS),
    pymunk.Segment(space.static_body, (0, data.HEIGHT), (data.WIDTH, data.HEIGHT), data.WALL_THICKNESS),
]
for line in static_lines:
    line.elasticity = 0.5
    line.friction = 1.0
    space.add(line)

# Sliding left/right walls (KINEMATIC) + fixed floor (STATIC)
left_wall_body = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
right_wall_body = pymunk.Body(body_type=pymunk.Body.KINEMATIC)

left_wall = pymunk.Segment(
    left_wall_body, (data.BOX_LEFT, data.BOX_TOP), (data.BOX_LEFT, data.BOX_BOTTOM + 5), data.WALL_THICKNESS
)
right_wall = pymunk.Segment(
    right_wall_body, (data.BOX_RIGHT, data.BOX_TOP), (data.BOX_RIGHT, data.BOX_BOTTOM + 5), data.WALL_THICKNESS
)
floor_wall = pymunk.Segment(
    space.static_body, (data.BOX_LEFT, data.BOX_BOTTOM), (data.BOX_RIGHT, data.BOX_BOTTOM), data.WALL_THICKNESS
)

box_lines = [left_wall, right_wall, floor_wall]
for line in box_lines:
    line.elasticity = 0.2
    line.friction = 0.7

space.add(left_wall_body, left_wall)
space.add(right_wall_body, right_wall)
space.add(floor_wall)

box_shrunk = False


def set_box_shrink(active):
    """Toggle the shrinking box debuff on or off."""
    global box_shrunk
    box_shrunk = active


def reset_box():
    """Instantly restore box walls to normal width (used on Restart)."""
    global box_shrunk
    box_shrunk = False
    left_wall_body.position = (0, 0)
    left_wall_body.velocity = (0, 0)
    right_wall_body.position = (0, 0)
    right_wall_body.velocity = (0, 0)


def get_box_bounds():
    """Return the current (left_x, right_x) positions of the box walls."""
    return (
        data.BOX_LEFT + left_wall_body.position.x,
        data.BOX_RIGHT + right_wall_body.position.x,
    )


def step():
    """Advance physics and smoothly slide walls when Shrink is active."""
    dt = 1 / 60.0
    target_offset = data.BOX_SHRINK_AMOUNT if box_shrunk else 0.0
    diff = target_offset - left_wall_body.position.x
    slide_speed = 90.0
    max_step = slide_speed * dt

    if abs(diff) <= max_step:
        left_wall_body.velocity = (diff / dt, 0)
        right_wall_body.velocity = (-diff / dt, 0)
    elif diff > 0:
        left_wall_body.velocity = (slide_speed, 0)
        right_wall_body.velocity = (-slide_speed, 0)
    else:
        left_wall_body.velocity = (-slide_speed, 0)
        right_wall_body.velocity = (slide_speed, 0)

    # Applying the ball fluidity damping.
    for body in space.bodies:
        if body.body_type != pymunk.Body.DYNAMIC:
            continue

        vx, vy = body.velocity
        vx *= 0.985
        if abs(vx) < 1.5:
            vx = 0.0
        body.velocity = (vx, vy)
        body.angular_velocity *= 0.95

    space.step(dt)

    if abs(target_offset - left_wall_body.position.x) < 0.5:
        left_wall_body.position = (target_offset, 0)
        left_wall_body.velocity = (0, 0)
        right_wall_body.position = (-target_offset, 0)
        right_wall_body.velocity = (0, 0)
