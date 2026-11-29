''' this is where the player-operated claw is located  '''

import os
import time
import pygame
import data
import helpers

class Claw:
    ''' for the claw that will drop the balls into the box '''

    def __init__(self, x_pos, y_pos, image_path = "images/claw.png"):
        self.x = float(x_pos)
        self.y = float(y_pos)
        self.speed = 320.0 # how many pixels per second the claw will move
        self.open_until = 0.0 # how long claw will stay open after dropping a ball
        self.image = None

        if os.path.exists(image_path):
            raw_image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.smoothscale(raw_image, (90, 75))

    def move(self, direction, dt, held_radius):
        ''' will move left or right based on the direction and time '''
        self.x += direction * self.speed * dt
        min_x = max(self.x, data.BOX_LEFT + (data.WALL_THICKNESS / 2.0) + held_radius + 4) # to make sure the claw does not go past the wall
        max_x = min(self.x, data.BOX_RIGHT - (data.WALL_THICKNESS / 2.0) + held_radius - 4) # to make sure the claw does not go past the wall
        self.x = helpers.clamp(self.x, min_x, max_x)

    def release_animation(self):
        ''' will open the claw  after dropping a ball '''
        self.open_until = time.perf_counter() + 0.25 # will keep the claw open for 0.5 seconds

    def draw(self, surface, held_radius):
        ''' this is where the drawing of the claw is done '''
        cx = int(self.x)
        cy = int(self.y)

        if self.image is not None:
            rect = self.image.get_rect(center=(cx, cy))
            surface.blit(self.image, rect)
            return

        ''' ok i meant like this is claw right here '''
        yellow = (255, 205, 35)
        dark_yellow = (210, 155, 15)
        outline = (61, 45, 20)

        pygame.draw.line(surface, (110, 110, 115), (cx, 0), (cx, cy + 12), 6) # the cable of the claw

        rect_hub = pygame.Rect(cx - 22, cy + 8, 44, 20)
        pygame.draw.rect(surface, yellow, rect_hub, border_radius=6) # the hub of the claw
        pygame.draw.rect(surface, outline, rect_hub, 2, border_radius=6) # the outline of the hub

        when_open = time.perf_counter() < self.open_until
        spread = max(held_radius + 14, 28) if when_open else max(held_radius + 4, 18) # how much the claw will open based on the radius of the ball being held

        left_arm = [(cx - 14, cy + 26), (cx - spread - 6, cy + 48), (cx - spread + 6, cy + 72)]
        right_arm = [(cx + 14, cy + 26), (cx + spread + 6, cy + 48), (cx + spread - 6, cy + 72)] # both at the y-value but opposite x-values

        # drawing the arms of the claw now
        pygame.draw.lines(surface, outline, False, left_arm, 9)
        pygame.draw.lines(surface, yellow, False, left_arm, 5)
        pygame.draw.lines(surface, outline, False, right_arm, 9)
        pygame.draw.lines(surface, yellow, False, right_arm, 5)

        pygame.draw.circle(surface, dark_yellow, (cx - 14, cy + 26), 5)
        pygame.draw.circle(surface, dark_yellow, (cx + 14, cy +26), 5)