import time
import pygame
import data
import physics


class Player:
    # The claw is classified as the Player, now drawn
    def __init__(self, x_pos, y_pos, score):
        self.x_pos = x_pos
        self.y_pos = y_pos
        self.score = score
        self.score_multiplier = 1 # Multiplies points when Double EXP is activated
        self.open_until = 0.0 # A set time for when claw opens
        self.rect = pygame.Rect(x_pos, y_pos, 98, 100)

    def move(self, dx):
        # Move the claw horizontally, keeping it inside the box
        box_left, box_right = physics.get_box_bounds()
        self.x_pos += dx
        self.x_pos = max(
            box_left + 6,
            min(box_right - 6 - self.rect.width, self.x_pos),
        )
        self.rect.topleft = (self.x_pos, self.y_pos)

    # Handles the multiplier for Double EXP
    def increase_score(self, points):
        self.score += int(points * self.score_multiplier)

    # Handles the opening of the claw, keeping it open for 0.25 seconds after dropping
    def trigger_release_animation(self):
        self.open_until = time.perf_counter() + 0.25

    def draw(self, screen, held_radius=24):
        # Keep the claw inside the box even if walls slide inward while idle
        self.move(0)
        box_left, box_right = physics.get_box_bounds()

        cx = self.rect.centerx
        top = self.rect.top

        yellow = (255, 205, 35)
        dark_yellow = (210, 155, 15)
        outline = (60, 45, 20)
        cable_color = (110, 110, 115)

        # Horizontal overhead rail (adjusts automatically when box shrinks)
        pygame.draw.line(screen, cable_color, (box_left, top), (box_right, top), 5)
        pygame.draw.line(screen, cable_color, (cx, top), (cx, top + 28), 6)

        hub_rect = pygame.Rect(cx - 24, top + 24, 48, 22)
        pygame.draw.rect(screen, yellow, hub_rect, border_radius=7)
        pygame.draw.rect(screen, outline, hub_rect, 2, border_radius=7)

        # Opens prongs wider after dropping
        is_open = time.perf_counter() < self.open_until
        spread = max(int(held_radius) + 14, 30) if is_open else max(int(held_radius) + 4, 20)

        left_arm = [(cx - 16, top + 44), (cx - spread - 8, top + 70), (cx - spread + 5, top + 96)]
        right_arm = [(cx + 16, top + 44), (cx + spread + 8, top + 70), (cx + spread - 5, top + 96)]

        # Draws thicker outline of arms
        pygame.draw.lines(screen, outline, False, left_arm, 9)
        pygame.draw.lines(screen, yellow, False, left_arm, 5)
        pygame.draw.lines(screen, outline, False, right_arm, 9)
        pygame.draw.lines(screen, yellow, False, right_arm, 5)

        # Bolts drawn
        pygame.draw.circle(screen, dark_yellow, (cx - 16, top + 44), 5)
        pygame.draw.circle(screen, dark_yellow, (cx + 16, top + 44), 5)