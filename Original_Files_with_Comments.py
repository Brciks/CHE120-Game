#Group Member Names: Rick Ye (RY),
""" (RY)
Overview of the Game
- A panda at the top moves left/right with the arrow keys. A preview ball
  hangs below it. Press space to drop that ball into the box.
- Pymunk (a 2D physics engine) handles gravity, bouncing, stacking, and physics of the game.
- When two balls of the same colour/size touch, they are removed and replaced by
  one bigger ball of another colour.
- If a ball ends up completely above the line at the top of the box, the
  box has overflowed, and the game ends.
"""
import pygame
import math
import random
import pymunk
import pymunk.pygame_util

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 500, 720
screen = pygame.display.set_mode([WIDTH, HEIGHT])
pygame.display.set_caption('Suika')

# (RY) Clock for FPS control; it is used to cap the game at 60 FPS, so the game runs the same speed for all computers.
timer = pygame.time.Clock()

# Game Variables
WALL_THICKNESS = 10 # (RY) Thickness of every wall line, in pixels
WALL_THRESHOLD = 110 # (RY) Y position of the danger line
COOLDOWN_TIME = 500  # (RY) Milliseconds the player must wait between shots, it is used to stop the player from spamming

last_shot_time = 0
balls = []

# (RY) Ball Colours in RGB
colors = {
    'yellow': (255, 255, 186),
    'orange': (255, 223, 186),
    'red': (255, 179, 186),
    'blue': (186, 225, 255),
    'green': (186, 255, 201),
    'purple': (195, 177, 225),
    'dark_green': (184, 216, 190),
    'dark_blue': (62, 71, 114),
    'pink': (248, 200, 220),
    'lavender': (230, 230, 250),
    'crimson': (220, 20, 60),
    'gold': (255, 215, 0)
}

# Balls allowed to be dispensed from player
# (RY) Only the three smallest colours can be dropped by the player. The bigger ones can only be made by merging, which is what makes the game a progression.
BALL_COLORS = [colors['yellow'], colors['orange'], colors['red']]

# Order of evolution
# (RY) Gold has no entry, so two gold balls never merge (it's the final stage).
COLOR_TRANSITIONS = {
    colors['yellow']: colors['orange'],
    colors['orange']: colors['red'],
    colors['red']: colors['blue'],
    colors['blue']: colors['purple'],
    colors['purple']: colors['dark_green'],
    colors['dark_green']: colors['dark_blue'],
    colors['dark_blue']: colors['pink'],
    colors['pink']: colors['lavender'],
    colors['lavender']: colors['crimson'],
    colors['crimson']: colors['gold']
}

# Size of each ball
# (RY) Radius in pixels of each ball colour. Bigger evolution = bigger ball; the box fills up as the player progresses, raising the difficulty.
COLOR_RADIUS = {
    colors['yellow']: 10,
    colors['orange']: 20,
    colors['red']: 40,
    colors['blue']: 50,
    colors['purple']: 60,
    colors['green']: 70,
    colors['dark_green']: 80,
    colors['dark_blue']: 100,
    colors['pink']: 120,
    colors['lavender']: 130,
    colors['crimson']: 150,
    colors['gold']: 180
}

# (RY) Points awarded when two balls of that colour merge (higher tiers = more points).
COLOR_SCORES = {
    colors['yellow']: 10,
    colors['orange']: 20,
    colors['red']: 30,
    colors['blue']: 40,
    colors['purple']: 50,
    colors['green']: 60,
    colors['dark_green']: 70,
    colors['dark_blue']: 80,
    colors['pink']: 90,
    colors['lavender']: 100,
    colors['crimson']: 110,
    colors['gold']: 120
}

# Initialize Pymunk Space
space = pymunk.Space()
space.gravity = (0, 400)  # Reduced gravity

# Create walls
static_lines = [
    pymunk.Segment(space.static_body, (0, 0), (0, HEIGHT), WALL_THICKNESS),  # Left wall
    pymunk.Segment(space.static_body, (WIDTH, 0), (WIDTH, HEIGHT), WALL_THICKNESS),  # Right wall
    pymunk.Segment(space.static_body, (0, 0), (WIDTH, 0), WALL_THICKNESS),  # Top wall
    pymunk.Segment(space.static_body, (0, HEIGHT), (WIDTH, HEIGHT), WALL_THICKNESS)  # Bottom wall
]
for line in static_lines:
    line.elasticity = 0.2
    line.friction = 1.0
    space.add(line)

# Create box (container)
box_left = WALL_THICKNESS + 15
box_right = WIDTH - WALL_THICKNESS - 15
box_top = WALL_THICKNESS + 100
box_bottom = HEIGHT - WALL_THICKNESS - 15

box_lines = [
    pymunk.Segment(space.static_body, (box_left, box_top), (box_left, box_bottom + 5), WALL_THICKNESS),  # Left wall
    pymunk.Segment(space.static_body, (box_right, box_top), (box_right, box_bottom + 5), WALL_THICKNESS),  # Right wall
    pymunk.Segment(space.static_body, (box_left, box_bottom), (box_right, box_bottom), WALL_THICKNESS)  # Bottom floor
]
for line in box_lines:
    line.elasticity = 0.2
    line.friction = 1.0
    space.add(line)

# (RY) Player Class (the panda that moves along the top and aims the drop)
class Player:
    def __init__(self, x_pos, y_pos, score, image_path):
        self.x_pos = x_pos
        self.y_pos = y_pos
        self.score = score
        # (RY) Load the sprite once. Requires the file images/panda.png next to this script.
        self.image = pygame.image.load(image_path)
        # (RY) A rect is Pygame's way of tracking an image's position and size.
        self.rect = self.image.get_rect(topleft=(x_pos, y_pos))

    def draw(self):
        screen.blit(self.image, self.rect)

    def move(self, dx):
        self.x_pos += dx
        self.x_pos = max(WALL_THICKNESS - 10, min(WIDTH - WALL_THICKNESS + 10 - self.rect.width, self.x_pos))
        self.rect.topleft = (self.x_pos, self.y_pos)

    def increase_score(self, points):
        self.score += points

# Instantiate the Player object
player = Player(210, 0, 0, 'images/panda.png')

# Ball Class
class Ball:
    def __init__(self, x_pos, y_pos, radius, color):
        """ (RY) 
        A Pymunk object has two parts:
        - Body, the thing that moves (position, velocity, mass)
        - Shape, the geometry used for collisions (here, a circle)
        """
        self.body = pymunk.Body(1, pymunk.moment_for_circle(1, 0, radius))
        self.body.position = x_pos, y_pos
        self.shape = pymunk.Circle(self.body, radius)
        self.shape.color = color
        self.shape.elasticity = 0.2
        self.shape.friction = 0.5
        space.add(self.body, self.shape)

    def draw(self):
        """ (RY) 
        Pygame needs integer pixel coordinates. The +4 on y nudges the drawing down
        slightly, a visual offset so balls appear to rest on the floor/box lines
        properly instead of sinking into them.
        """
        x, y = self.body.position
        pygame.draw.circle(screen, self.shape.color, (int(x), int(y+4)), int(self.shape.radius))

    def handle_collision(self, other):
        """ (RY)
        Check whether this ball touches `other`; if they match, merge them.
        Returns the new merged Ball, or None if nothing happened.
        """
        dx = other.body.position.x - self.body.position.x
        dy = other.body.position.y - self.body.position.y
        distance = math.hypot(dx, dy)

        if distance < self.shape.radius + other.shape.radius:
            # (RY) Merge only if colours match AND this colour has a next stage
            if self.shape.color == other.shape.color and self.shape.color in COLOR_TRANSITIONS:
                new_ball = self.merge_with(other)
                score_increase = COLOR_SCORES.get(self.shape.color, 0)
                player.increase_score(score_increase)
                return new_ball
        return None

    def merge_with(self, other):
        # (RY) The new ball appears halfway between the two old ones, which makes the merge look natural.
        new_x_pos = (self.body.position.x + other.body.position.x) / 2
        new_y_pos = (self.body.position.y + other.body.position.y) / 2
        # (RY) Look up the next colour in the chain, then its matching radius.
        new_color = COLOR_TRANSITIONS[self.shape.color]
        new_radius = COLOR_RADIUS[new_color]
        return Ball(new_x_pos, new_y_pos, new_radius, new_color)

def create_random_ball():
    """ (RY) 
    Make a new random droppable ball at the panda's position
    """
    x_pos = player.rect.centerx
    y_pos = player.rect.centery
    color = random.choice(BALL_COLORS)
    radius = COLOR_RADIUS[color]
    return Ball(x_pos, y_pos, radius, color)

preview_ball = create_random_ball()

# Drawing Functions
def draw_lines(lines):
    """ (RY) 
    Draw Pymunk wall segments in brown. Pymunk doesn't draw anything itself,
    so we convert each segment's endpoints to screen coordinates and draw them.
    """
    for line in lines:
        body = line.body
        pv1 = body.position + line.a.rotated(body.angle)
        pv2 = body.position + line.b.rotated(body.angle)
        pygame.draw.lines(screen, (139, 69, 19), False, [pv1, pv2], WALL_THICKNESS)

def update_preview_ball_position():
    """ (RY)
    Keep the preview ball glued under the panda (50px below its centre).
    Setting position directly overrides what physics would do.
    """
    preview_ball.body.position = player.rect.centerx, player.rect.centery + 50

def draw_preview_ball():
    preview_ball.draw()

def draw_score():
    font = pygame.font.SysFont(None, 36)
    score_text = font.render(f"Score: {player.score}", True, (0, 0, 0))
    screen.blit(score_text, (10, 10))

def draw_dotted_vertical_line(color, x_pos, start_y, end_y, dot_length, gap_length):
    """ (RY) 
    Draw a dashed aiming guide straight down from the panda to the box floor,
    so the player can see where the ball will land.
    """
    current_y = start_y
    while current_y < end_y:
        dot_end_y = min(current_y + dot_length, end_y)
        pygame.draw.line(screen, color, (x_pos, current_y), (x_pos, dot_end_y), 5)
        current_y = dot_end_y + gap_length

# (RY) Game Loop (runs once per frame, 60 times per second)
running = True
while running:
    """ (RY) 
    Clear the screen with the peach background colour. Without this, old frames
    # would smear because Pygame doesn't erase what was drawn previously.
    """
    screen.fill((242, 196, 171))
    draw_lines(static_lines)
    draw_lines(box_lines)
    # Aiming guide; +49 roughly centres it under the panda
    draw_dotted_vertical_line((0, 0, 0), player.rect.x + 49, player.rect.y + 100, box_bottom - 10, 5, 20)

    # Cooldown check: checks if enough time has passed since the last shot
    current_time = pygame.time.get_ticks()
    can_shoot = (current_time - last_shot_time >= COOLDOWN_TIME)

    # Event loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and can_shoot:
                #The preview ball becomes a real ball in play, and a new preview ball is created for next time
                balls.append(preview_ball)
                preview_ball = create_random_ball()
                last_shot_time = current_time
                
    #Movement while a key is HELD down
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        player.move(-3)
    if keys[pygame.K_RIGHT]:
        player.move(3)

    update_preview_ball_position()
    player.draw()
    draw_preview_ball()
    """ (RY)
    Collect merges in lists and apply them AFTER the loop, because changing
    `balls` while looping over it causes skipped items and bugs.
    """
    balls_to_remove = []
    balls_to_add = []

    for i, ball in enumerate(balls):
        ball.draw()
        """ (RY)
        Game-over check: the ball's BOTTOM edge (y + radius) is still above the
        danger line, i.e. the ball is entirely above it, so the stack is too high.
        """
        if ball.body.position.y + ball.shape.radius < WALL_THRESHOLD:
            print("Game Over!")
            running = False
            break

        for j in range(i + 1, len(balls)):
            result = ball.handle_collision(balls[j])
            if result:
                if ball not in balls_to_remove:
                    balls_to_remove.append(ball)
                if balls[j] not in balls_to_remove:
                    balls_to_remove.append(balls[j])
                balls_to_add.append(result)

    # Safely remove balls, they must be removed from BOTH the physics space
    removed_balls = set()
    for ball in balls_to_remove:
        if ball not in removed_balls:
            removed_balls.add(ball)
            if ball.body in space.bodies:
                space.remove(ball.body, ball.shape)
            balls.remove(ball)
    # Add the newly merged balls to the list
    balls.extend(balls_to_add)

    draw_score()
    # Advance the physics by one 60th of a second to match the 60 FPS frame rate.
    space.step(1/60.0)
    # Show everything drawn this frame (Pygame draws to a hidden buffer, then flips it to the screen).
    pygame.display.flip()
    # Sleep as needed so we don't exceed 60 frames per second.
    timer.tick(60)
# Cleanly shut down Pygame when the loop ends (quit or game over). 
pygame.quit()
