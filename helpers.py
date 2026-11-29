'''
This is where all the math, ball assets, drawings take place
'''

import math
import os
import random
import pygame
import data

ASSET_CACHE = {} # cache so assets are only loaded once and not every time

def get_ball_radius(tier):
    ''' will return the radius of the ball based on the tier '''
    return data.BALL_TYPES[tier]["radius"] * data.SIZE_MULTIPLIER

def get_next_drop_tier(highest_tier):
    ''' will return a random ball tier to drop based on the highest tier of the ball in the box '''
    if highest_tier >= 7:
        available_tiers = data.DROP_TIERS[:4]
    else:
        available_tiers = data.DROP_TIERS[:3]
    return random.choice(available_tiers)

def get_ball_asset(tier, radius):
    ''' will build a circle for the ball based on the tier and radius '''
    cache_key = (tier, radius)
    if cache_key in ASSET_CACHE:
        return ASSET_CACHE[cache_key]

    diameter = radius * 2
    surface = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
    tier_info = data.BALL_TYPES[tier]

    # First step is to draw the circle
    pygame.draw.circle(surface, tier_info["colour"], (radius, radius), radius)

    # Second step is to load the image and scale it to the center
    image_path = tier_info["image"]
    if os.path.exists(image_path):
        raw_image = pygame.image.load(image_path).convert_alpha()
        scaled_image = pygame.transform.smoothscale(raw_image, (diameter, diameter))

        overlay = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        pygame.draw.circle(overlay, (255, 255, 255, 255), (radius, radius), radius - 2)
        overlay.blit(scaled_image, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        surface.blit(overlay, (0, 0))
    else:
        print(f"Warning: Image file '{image_path}' not found. Using colored circle instead.")
        scaled_image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)

    pygame.draw.circle(surface, (60, 45, 35), (radius, radius), radius, 2) #  outline around each ball

    ASSET_CACHE[cache_key] = surface
    return surface

def clamp(value, min_value, max_value):
    ''' will restrict the value to be between the min and max values '''
    return max(min_value, min(value, max_value))

def draw_cup(surface, danger_warning):
    ''' will create the box boundaries '''
    rect_box = pygame.Rect(
        data.BOX_LEFT, 
        data.BOX_TOP, 
        data.BOX_RIGHT - data.BOX_LEFT, 
        data.BOX_BOTTOM - data.BOX_TOP
    )
    pygame.draw.rect(surface, (252, 232, 212), rect_box) # will draw the background of the box

    wall_colour = (60, 69, 19)
    pygame.draw.rect(surface, wall_colour, (data.BOX_LEFT - data.WALL_THICKNESS, data.BOX_TOP, data.WALL_THICKNESS, rect_box.height)) # left wall
    pygame.draw.rect(surface, wall_colour, (data.BOX_RIGHT, data.BOX_TOP, data.WALL_THICKNESS, rect_box.height)) # right wall
    pygame.draw.rect(surface, wall_colour, (data.BOX_LEFT, data.BOX_BOTTOM, rect_box.width, data.WALL_THICKNESS)) # bottom wall

def draw_hud(surface, score, highest_tier, med_font, small_font):
    ''' will draw the heads-up display with the score and status at the top of the screen '''
    score_text = med_font.render("score: {}".format(score), True, (45, 30, 20))
    surface.blit(score_text, (20, 14))

    Available_label = "Tier 1-4 (Unlocked!)" if highest_tier > 7 else "Tier 1-3"
    Available_text = small_font.render(Available_label, True, (90, 60, 40))
    surface.blit(Available_text, (data.WIDTH - Available_text.get_width() - 20, 20))

def draw_voiceline(surface, text, med_font, small_font):
    ''' will write a voiceline on the screen '''
    rect_banner = pygame.Rect(40, data.HEIGHT - 67, data.WIDTH - 80, 48)
    pygame.draw.rect(surface, (45, 35, 30), rect_banner, border_radius = 14) # will draw the background of the voiceline
    pygame.draw.rect(surface, (255, 205, 35), rect_banner, 3, border_radius = 14) # will draw the outline of the voiceline

    if text == "Whatchu' know 'bout rolling down in the deep?":
        surface_text = small_font.render(text, True, (255, 250, 240))
    else:
        surface_text = med_font.render(text, True, (255, 250, 240))
    
    surface.blit(surface_text, surface_text.get_rect(center = rect_banner.center))

def draw_game_over_overlay(surface, score, big_font, med_font):
    ''' will display the game over overley with the final score and a restart message '''
    overlay = pygame.Surface((data.WIDTH, data.HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 165)) # semi-transparent black overlay
    surface.blit(overlay, (0, 0))

    title = big_font.render("Game Over", True, (255, 95, 95))
    final_score = med_font.render("Final Score: {}".format(score), True, (255, 255, 255))
    restart_message = med_font.render("Press R to Restart", True, (255, 220, 120))

    surface.blit(title, title.get_rect(center = (data.WIDTH // 2, data.HEIGHT // 2 - 50)))
    surface.blit(final_score, final_score.get_rect(center = (data.WIDTH // 2, data.HEIGHT // 2 + 10)))
    surface.blit(restart_message, restart_message.get_rect(center = (data.WIDTH // 2, data.HEIGHT // 2 + 65)))

