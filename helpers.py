import math # for powerups
import os
import random
import pygame
import data

# Cache stretched circular ball assets so images are only loaded once and never again, for performance issues.
ASSET_CACHE = {}


def get_next_drop_tier(highest_tier):
    """Return a random drop tier (1-3 normally, or 1-4 once highest_tier > 7)."""
    if highest_tier > data.UNLOCK_TIER_THRESHOLD:
        pool = data.DROP_TIERS[:4]
    else:
        pool = data.DROP_TIERS[:3]
    return random.choice(pool)


def get_ball_asset(tier):
    """Build and cache a circular Surface with the tier's PNG stretched onto it."""
    if tier in ASSET_CACHE:
        return ASSET_CACHE[tier]

    tier_info = data.BALL_TIERS[tier]
    radius = int(tier_info["radius"])
    diameter = radius * 2
    surface = pygame.Surface((diameter, diameter), pygame.SRCALPHA)

    # Base colored circle (exact original color)
    pygame.draw.circle(surface, tier_info["color"], (radius, radius), radius)

    # Stretch custom PNG onto the circular ball if the file exists
    image_path = tier_info["image"]
    if os.path.exists(image_path):
        raw_img = pygame.image.load(image_path).convert_alpha()
        stretched_img = pygame.transform.smoothscale(raw_img, (diameter, diameter))

        mask = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255, 255), (radius, radius), radius)
        mask.blit(stretched_img, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        surface.blit(mask, (0, 0))

    ASSET_CACHE[tier] = surface
    return surface


def draw_lines(screen, lines):
    """Original Pymunk wall drawing function."""
    for line in lines:
        body = line.body
        pv1 = body.position + line.a.rotated(body.angle)
        pv2 = body.position + line.b.rotated(body.angle)
        pygame.draw.lines(screen, (139, 69, 19), False, [pv1, pv2], data.WALL_THICKNESS)


def draw_dotted_vertical_line(screen, color, x_pos, start_y, end_y, dot_length, gap_length):
    """Original dotted aim line function."""
    current_y = start_y
    while current_y < end_y:
        dot_end_y = min(current_y + dot_length, end_y)
        pygame.draw.line(screen, color, (x_pos, current_y), (x_pos, dot_end_y), 5)
        current_y = dot_end_y + gap_length


#This is where all the written code will be on the display.
def draw_score(screen, score, highest_tier, score_font, small_font):
    """Draw the player's score and tier-unlock status."""
    score_text = score_font.render(f"Score: {score}", True, (0, 0, 0))
    screen.blit(score_text, (10, 10))

    if highest_tier > data.UNLOCK_TIER_THRESHOLD:
        unlock_text = small_font.render("Tier 4 Unlocked!", True, (139, 69, 19))
        screen.blit(unlock_text, (data.WIDTH - unlock_text.get_width() - 15, 16))


def draw_voiceline(screen, text, med_font, small_font):
    """Display a temporary voiceline at the bottom of the screen, shrinking long text to fit."""
    rect_banner = pygame.Rect(data.BOX_LEFT, data.HEIGHT - 66, data.BOX_RIGHT - data.BOX_LEFT, 46)
    pygame.draw.rect(screen, (45, 35, 30), rect_banner, border_radius=14)
    pygame.draw.rect(screen, (255, 205, 35), rect_banner, 3, border_radius=14)

    surface_text = (med_font.render(text, True, (255, 250, 240)), small_font.render(text, True, (255, 250, 240)))[len(text) > 30]

    max_width = rect_banner.width - 24
    if surface_text.get_width() > max_width:
        scale = max_width / surface_text.get_width()
        new_w = max(1, int(surface_text.get_width() * scale))
        new_h = max(1, int(surface_text.get_height() * scale))
        surface_text = pygame.transform.smoothscale(surface_text, (new_w, new_h))

    screen.blit(surface_text, surface_text.get_rect(center=rect_banner.center))

#Before the game starts, this is the screen displayed.
def draw_loading_screen(screen, title_font, med_font, small_font):
    """
    Draw the start screen with 'Press any key to start' in the middle and Top Scores below.
    """
    screen.fill((242, 196, 171))

    # Decorative border matching the cup walls
    pygame.draw.rect(screen, (139, 69, 19), (12, 12, data.WIDTH - 24, data.HEIGHT - 24), 6, border_radius=16)

    # Game Title (top section)
    title_surf = title_font.render("NAME REQUIRED", True, (90, 45, 15))
    screen.blit(title_surf, title_surf.get_rect(center=(data.WIDTH // 2, 145)))

    # Centered "Press any key to start" box
    prompt_box = pygame.Rect((data.WIDTH - 380) // 2, data.HEIGHT // 2 - 42, 380, 58)
    pygame.draw.rect(screen, (255, 242, 224), prompt_box, border_radius=14)
    pygame.draw.rect(screen, (139, 69, 19), prompt_box, 3, border_radius=14)

    prompt_surf = med_font.render('Press "any key" to start', True, (45, 30, 20))
    screen.blit(prompt_surf, prompt_surf.get_rect(center=prompt_box.center))

    # Top Scores leaderboard card found in the lower half.
    board_rect = pygame.Rect((data.WIDTH - 420) // 2, data.HEIGHT // 2 + 65, 420, 215)
    pygame.draw.rect(screen, (252, 232, 212), board_rect, border_radius=14)
    pygame.draw.rect(screen, (139, 69, 19), board_rect, 3, border_radius=14)

    header_surf = med_font.render("TOP SCORES", True, (139, 69, 19))
    screen.blit(header_surf, header_surf.get_rect(center=(data.WIDTH // 2, board_rect.top + 30)))
    pygame.draw.line(
        screen,
        (195, 150, 115),
        (board_rect.left + 25, board_rect.top + 52),
        (board_rect.right - 25, board_rect.top + 52),
        2,
    )

    row_y = board_rect.top + 76
    for rank, (name, high_score) in enumerate(data.TOP_SCORES, start=1):
        name_surf = small_font.render(f"{rank}. {name}", True, (45, 30, 20))
        score_surf = small_font.render(str(high_score), True, (90, 45, 15))
        screen.blit(name_surf, (board_rect.left + 28, row_y))
        screen.blit(score_surf, (board_rect.right - score_surf.get_width() - 28, row_y))
        row_y += 34

    # Creates a screen after losing the game
def draw_game_over(screen, score, title_font, med_font, small_font):
    """Draw a dark overlay with a highlighted Final Score box and R / Q prompts."""
    overlay = pygame.Surface((data.WIDTH, data.HEIGHT), pygame.SRCALPHA)
    overlay.fill((25, 18, 15, 175))
    screen.blit(overlay, (0, 0))

    card = pygame.Rect((data.WIDTH - 400) // 2, (data.HEIGHT - 325) // 2, 400, 325)
    pygame.draw.rect(screen, (252, 232, 212), card, border_radius=16)
    pygame.draw.rect(screen, (139, 69, 19), card, 4, border_radius=16)

    # draws the "GAME OVER" text
    title_surf = title_font.render("GAME OVER", True, (185, 40, 35))
    if title_surf.get_width() > card.width - 36:
        scale = (card.width - 36) / title_surf.get_width()
        title_surf = pygame.transform.smoothscale(
            title_surf,
            (int(title_surf.get_width() * scale), int(title_surf.get_height() * scale)),
        )
    screen.blit(title_surf, title_surf.get_rect(center=(data.WIDTH // 2, card.top + 52)))

    # This displays the final score
    score_box = pygame.Rect(card.left + 28, card.top + 98, card.width - 56, 100)
    pygame.draw.rect(screen, (255, 245, 232), score_box, border_radius=12)
    pygame.draw.rect(screen, (195, 150, 115), score_box, 2, border_radius=12)

    label_surf = small_font.render("FINAL SCORE", True, (139, 69, 19))
    screen.blit(label_surf, label_surf.get_rect(center=(data.WIDTH // 2, score_box.top + 24)))

    # Render the achieved score large and bold, shrinking it down if it's too wide
    score_surf = title_font.render(f"{score:,}", True, (45, 30, 20))
    scale = min(0.55, (score_box.width - 24) / score_surf.get_width())
    score_surf = pygame.transform.smoothscale(
        score_surf,
        (max(1, int(score_surf.get_width() * scale)), max(1, int(score_surf.get_height() * scale))),
    )
    screen.blit(score_surf, score_surf.get_rect(center=(data.WIDTH // 2, score_box.top + 66)))

    # Restart and Quit prompts
    restart_surf = small_font.render('Press "R" to Restart', True, (35, 115, 45))
    quit_surf = small_font.render('Press "Q" to Quit', True, (165, 40, 35))
    screen.blit(restart_surf, restart_surf.get_rect(center=(data.WIDTH // 2, card.top + 238)))
    screen.blit(quit_surf, quit_surf.get_rect(center=(data.WIDTH // 2, card.top + 278)))

# This is the warning screen that appears when a new tier is unlocked from ball 9 - 12.
def draw_tier_warning(screen, tier, message, time_left, title_font, med_font, small_font):
    """Draw a flashing warning alert with exclamation marks and a countdown timer."""
    overlay = pygame.Surface((data.WIDTH, data.HEIGHT), pygame.SRCALPHA)
    overlay.fill((35, 8, 8, 175))
    screen.blit(overlay, (0, 0))

    # Alternate red and yellow every 0.25s for an arcade warning flash
    flash_on = (pygame.time.get_ticks() // 250) % 2 == 0
    outer_color = (235, 45, 35) if flash_on else (255, 210, 35)
    inner_color = (255, 210, 35) if flash_on else (235, 45, 35)

    card = pygame.Rect((data.WIDTH - 460) // 2, (data.HEIGHT - 330) // 2, 460, 330)
    pygame.draw.rect(screen, (35, 22, 20), card, border_radius=16)
    pygame.draw.rect(screen, outer_color, card, 6, border_radius=16)
    pygame.draw.rect(screen, inner_color, card.inflate(-14, -14), 3, border_radius=12)

    # Caution top & bottom hazard bars
    bar_top = pygame.Rect(card.left + 16, card.top + 16, card.width - 32, 10)
    bar_bot = pygame.Rect(card.left + 16, card.bottom - 26, card.width - 32, 10)
    pygame.draw.rect(screen, inner_color, bar_top, border_radius=4)
    pygame.draw.rect(screen, inner_color, bar_bot, border_radius=4)

    # Flashing "!!! WARNING !!!" header
    header_surf = med_font.render("!!!  WARNING  !!!", True, outer_color)
    screen.blit(header_surf, header_surf.get_rect(center=(data.WIDTH // 2, card.top + 56)))

    # Big exclamation marks flanking the ball preview
    bang_surf = title_font.render("!", True, inner_color)
    screen.blit(bang_surf, bang_surf.get_rect(center=(card.left + 68, card.top + 135)))
    screen.blit(bang_surf, bang_surf.get_rect(center=(card.right - 68, card.top + 135)))

    # Preview of the newly unlocked ball in the center
    asset = get_ball_asset(tier)
    preview_size = 84
    preview_surf = pygame.transform.smoothscale(asset, (preview_size, preview_size))
    screen.blit(preview_surf, preview_surf.get_rect(center=(data.WIDTH // 2, card.top + 135)))

    # Warning message (auto-shrinks if your custom text is wide)
    msg_surf = med_font.render(message, True, (255, 250, 240))
    max_width = card.width - 44
    if msg_surf.get_width() > max_width:
        scale = max_width / msg_surf.get_width()
        msg_surf = pygame.transform.smoothscale(
            msg_surf,
            (max(1, int(msg_surf.get_width() * scale)), max(1, int(msg_surf.get_height() * scale))),
        )
    screen.blit(msg_surf, msg_surf.get_rect(center=(data.WIDTH // 2, card.top + 220)))

    # Countdown label (4, 3, 2, 1)
    seconds_left = max(1, int(time_left + 0.99))
    timer_surf = small_font.render(f"Resuming in {seconds_left}...", True, (255, 210, 35))
    screen.blit(timer_surf, timer_surf.get_rect(center=(data.WIDTH // 2, card.top + 272)))

    # Involves the power-ups, drawing the orbs as it spawns
def draw_powerup_orb(screen, orb, now, small_font):
    # Draw a bobbing power-up orb inside the box, and blinking when it's about to expire
    time_left = orb["expires_at"] - now
    if time_left < 3.0 and (int(now * 10) % 2 == 0):
        return

    info = data.POWERUPS[orb["key"]]
    is_good = info["is_good"]

    fill_color = (45, 185, 95) if is_good else (215, 50, 50)
    ring_color = (255, 225, 85) if is_good else (255, 145, 50)

    x = int(orb["x"])
    y = int(orb["y"] + math.sin(now * 5.0) * 4)
    r = data.POWERUP_RADIUS

    pygame.draw.circle(screen, ring_color, (x, y), r + 4)
    pygame.draw.circle(screen, fill_color, (x, y), r)
    pygame.draw.circle(screen, (35, 25, 20), (x, y), r + 4, 2)

    label_surf = small_font.render(info["short"], True, (255, 255, 255))
    max_w = (r * 2) - 8
    if label_surf.get_width() > max_w:
        scale = max_w / label_surf.get_width()
        label_surf = pygame.transform.smoothscale(
            label_surf,
            (max(1, int(label_surf.get_width() * scale)), max(1, int(label_surf.get_height() * scale))),
        )
    screen.blit(label_surf, label_surf.get_rect(center=(x, y)))

# When a power-up is active, this draws a status at the top of the screen.
def draw_active_powerup(screen, effect_key, time_left, small_font):
    """Draw an active power-up status pill at the top-center of the screen."""
    info = data.POWERUPS[effect_key]
    bg_color = (35, 130, 65) if info["is_good"] else (185, 40, 40)
    border_color = (255, 225, 85) if info["is_good"] else (255, 145, 50)

    pill = pygame.Rect((data.WIDTH - 250) // 2, 10, 250, 34)
    pygame.draw.rect(screen, bg_color, pill, border_radius=12)
    pygame.draw.rect(screen, border_color, pill, 2, border_radius=12)

    text_surf = small_font.render(f"{info['name']} ({time_left:.1f}s)", True, (255, 255, 255))
    max_w = pill.width - 18
    if text_surf.get_width() > max_w:
        scale = max_w / text_surf.get_width()
        text_surf = pygame.transform.smoothscale(
            text_surf,
            (max(1, int(text_surf.get_width() * scale)), max(1, int(text_surf.get_height() * scale))),
        )
    screen.blit(text_surf, text_surf.get_rect(center=pill.center))