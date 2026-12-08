import math
import pygame
import pymunk
import data
import physics
import helpers


class Ball:
    def __init__(self, x_pos, y_pos, tier, merged=False):
        self.tier = tier
        tier_info = data.BALL_TIERS[tier]
        radius = tier_info["radius"]
        color = tier_info["color"]
        mass = tier_info.get("mass", 1) 
        # Applied a mass to each ball, so interactions are different between different sized balls

        # Pymunk body & circle hitbox (physics untouched)
        self.body = pymunk.Body(mass, pymunk.moment_for_circle(mass, 0, radius))
        self.body.position = x_pos, y_pos
        self.shape = pymunk.Circle(self.body, radius)
        self.shape.color = color
        self.shape.elasticity = 0.6
        self.shape.friction = 0.35
        physics.space.add(self.body, self.shape)

        # Affects the movement of the ball (stretching and compressing)
        self.squash = 1.22 if merged else 1.0  # Jiggle on merge
        self.squash_vel = 0.0
        self.prev_vy = 0.0

    def draw(self, screen):
        # Original has flat balls,
        # Now strech/compress is rendered and how the ball is rotated
        x, y = self.body.position
        vy = self.body.velocity.y

        # Detect sudden stops (landing on the floor or another ball)
        impact = self.prev_vy - vy
        if impact > 120:
            squash_bump = min(0.18, impact / 1800.0)
            self.squash = min(1.22, self.squash + squash_bump)
        self.prev_vy = vy

        # Damped spring physics to 1.0 for a soft, bouncy settle
        spring_force = (1.0 - self.squash) * 0.25
        self.squash_vel = (self.squash_vel + spring_force) * 0.85
        self.squash = max(0.82, min(1.25, self.squash + self.squash_vel))

        if abs(self.squash - 1.0) < 0.005 and abs(self.squash_vel) < 0.005:
            self.squash = 1.0
            self.squash_vel = 0.0

        # Finds the cached image (PNG) for the tier
        asset = helpers.get_ball_asset(self.tier)

        # Rotate asset to match rolling physics
        angle_deg = -math.degrees(self.body.angle)
        if abs(angle_deg) > 0.5:
            asset = pygame.transform.rotozoom(asset, angle_deg, 1.0)

        # Squash wide and flat, but preserving the volume
        # Width and Height can be compressed inversely
        if self.squash != 1.0:
            w = max(1, int(asset.get_width() * self.squash))
            h = max(1, int(asset.get_height() / self.squash))
            asset = pygame.transform.smoothscale(asset, (w, h))

        rect = asset.get_rect(center=(int(x), int(y + 4)))
        screen.blit(asset, rect)

    def handle_collision(self, other, player):
        # Merge two colliding balls of the same tier and award merge points.
        dx = other.body.position.x - self.body.position.x
        dy = other.body.position.y - self.body.position.y
        distance = math.hypot(dx, dy)

        if distance < self.shape.radius + other.shape.radius:
            if self.tier == other.tier and self.tier < data.MAX_TIER:
                new_ball = self.merge_with(other)
                score_increase = data.BALL_TIERS[new_ball.tier]["merge_points"]
                player.increase_score(score_increase)
                return new_ball
        return None

    def merge_with(self, other):
        # Spawn the next-tier ball at the midpoint with a merge pop animation.
        new_x_pos = (self.body.position.x + other.body.position.x) / 2
        new_y_pos = (self.body.position.y + other.body.position.y) / 2
        new_tier = self.tier + 1
        return Ball(new_x_pos, new_y_pos, new_tier, merged=True)