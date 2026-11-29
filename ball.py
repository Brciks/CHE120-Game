''' all for the ball, and so the physics does not clip within itself and understanding what happens when dropping '''

import time
import helpers

class Ball:
    ''' for the circular ball '''

    def __init__(self, x, y, tier, vx = 0, vy = 0, entered_cup = False):
        self.x = float(x)
        self.y = float(y)
        self.tier = tier
        self.vx = float(vx)
        self.vy = float(vy)
        self.radius = helpers.get_ball_radius(tier)
        self.asset = helpers.get_ball_asset(tier, int(self.radius))
        self.mass = float(self.radius * self.radius) # based on the size of the ball, weight will correspond
        self.entered_cup = entered_cup # if the ball has entered the cup, it will not be able to be merged or dropped
        self.entered_cup = entered_cup
        self.drop_time = time.perf_counter()

    def draw(self, surface):
        ''' will draw the ball on the surface '''
        asset = helpers.get_ball_asset(self.tier, self.radius)
        rect = asset.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(asset, rect)