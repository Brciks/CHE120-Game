import math
import random
import time
import pygame
import data
import physics
import objects
import ball
import helpers


def main():
    pygame.init()
    screen = pygame.display.set_mode([data.WIDTH, data.HEIGHT])
    pygame.display.set_caption("MILAD MERGER") # New name
    timer = pygame.time.Clock()

    title_font = pygame.font.SysFont(None, 86, bold=True)
    score_font = pygame.font.SysFont(None, 36)
    med_font = pygame.font.SysFont(None, 30, bold=True)
    small_font = pygame.font.SysFont(None, 26, bold=True)

    # Core player and game state (when game is started)
    player = objects.Player((data.WIDTH - 98) // 2, 98, 0)
    balls = []
    last_shot_time = 0
    highest_tier = 1

    # Affects voicelines, start screen, and game over
    active_voiceline = ""
    voiceline_end_time = 0.0
    in_loading_screen = True
    game_over = False

    # Tier 9-12 warning state
    seen_warning_tiers = set()
    warning_tier = None
    warning_message = ""
    warning_end_time = 0.0

    # Power-up / debuff state
    active_orb = None
    active_effect = None
    effect_end_time = 0.0
    next_powerup_spawn = 0.0

    def create_random_ball():
        x_pos = player.rect.centerx
        y_pos = player.rect.centery + 52
        # Now with the powerup, tier 5 can be locked for a certain amount of time
        tier = 5 if active_effect == "tier_5_only" else helpers.get_next_drop_tier(highest_tier)
        return ball.Ball(x_pos, y_pos, tier)

    preview_ball = create_random_ball()

    # Keep the ball in claw
    def update_preview_ball_position():
        preview_ball.body.position = (player.rect.centerx, player.rect.centery + 52)
        preview_ball.body.velocity = (0, 0)

    # Spawns an orb inside the box's walls
    def spawn_powerup_orb(now):
        box_left, box_right = physics.get_box_bounds()
        key = random.choice(list(data.POWERUPS.keys()))
        return {
            "key": key,
            "x": random.randint(int(box_left) + 70, int(box_right) - 70),
            "y": random.randint(data.BOX_TOP + 65, data.BOX_BOTTOM - 160),
            "expires_at": now + data.POWERUP_LIFETIME,
        }

    # Reset all temporary orbs back to default when not active
    def clear_active_effect():
        nonlocal active_effect
        active_effect = None
        player.score_multiplier = 1
        physics.set_box_shrink(False)

    running = True
    while running:
        # 1. Loading Screen
        if in_loading_screen:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    in_loading_screen = False
                    last_shot_time = pygame.time.get_ticks()
                    next_powerup_spawn = time.perf_counter() + data.POWERUP_SPAWN_INTERVAL

            helpers.draw_loading_screen(screen, title_font, med_font, small_font)
            pygame.display.flip()
            timer.tick(60)
            continue

        # 2. Game Over Screen: R to restart, Q to quit
        if game_over:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        running = False
                    elif event.key == pygame.K_r:
                        for b in balls:
                            if b.body in physics.space.bodies:
                                physics.space.remove(b.body, b.shape)
                        if preview_ball.body in physics.space.bodies:
                            physics.space.remove(preview_ball.body, preview_ball.shape)

                        # Reset walls, score, warning, timers.
                        balls.clear()
                        physics.reset_box()
                        player = objects.Player((data.WIDTH - 98) // 2, 98, 0)
                        highest_tier = 1
                        active_voiceline = ""
                        voiceline_end_time = 0.0
                        seen_warning_tiers.clear()
                        warning_tier = None
                        warning_message = ""
                        warning_end_time = 0.0
                        active_orb = None
                        active_effect = None
                        effect_end_time = 0.0
                        next_powerup_spawn = time.perf_counter() + data.POWERUP_SPAWN_INTERVAL
                        last_shot_time = pygame.time.get_ticks()
                        preview_ball = create_random_ball()
                        game_over = False

            # Displays the final frozen board when Game Over is achieved
            screen.fill((242, 196, 171))
            helpers.draw_lines(screen, physics.static_lines)
            helpers.draw_lines(screen, physics.box_lines)
            player.draw(screen, preview_ball.shape.radius)
            for b in balls:
                b.draw(screen)
            helpers.draw_score(screen, player.score, highest_tier, score_font, small_font)
            helpers.draw_game_over(screen, player.score, title_font, med_font, small_font)
            pygame.display.flip()
            timer.tick(60)
            continue

        # 3. Tier 9-12 Warning Pause Screen
        if warning_tier is not None:
            now = time.perf_counter()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            screen.fill((242, 196, 171))
            helpers.draw_lines(screen, physics.static_lines)
            helpers.draw_lines(screen, physics.box_lines)
            player.draw(screen, preview_ball.shape.radius)
            for b in balls:
                b.draw(screen)
            helpers.draw_score(screen, player.score, highest_tier, score_font, small_font)

            time_left = warning_end_time - now
            helpers.draw_tier_warning(
                screen, warning_tier, warning_message, time_left, title_font, med_font, small_font
            )

            if time_left <= 0.0:
                warning_tier = None
                last_shot_time = pygame.time.get_ticks()
                next_powerup_spawn += data.WARNING_DURATION
                if active_effect:
                    effect_end_time += data.WARNING_DURATION
                if active_orb:
                    active_orb["expires_at"] += data.WARNING_DURATION
                for b in balls:
                    b.drop_time = getattr(b, "drop_time", 0.0) + data.WARNING_DURATION

            pygame.display.flip()
            timer.tick(60)
            continue

        # 4. Main Game Loop
        current_time = pygame.time.get_ticks()
        now = time.perf_counter()

        # Expire active power-up when its timer runs out
        if active_effect and now >= effect_end_time:
            clear_active_effect()

        # Spawn a new floating power-up orb every 12 seconds when none is on screen
        if active_orb is None and active_effect is None and now >= next_powerup_spawn:
            active_orb = spawn_powerup_orb(now)
        elif active_orb is not None and now >= active_orb["expires_at"]:
            active_orb = None
            next_powerup_spawn = now + data.POWERUP_SPAWN_INTERVAL

        # Draws background, walls
        screen.fill((242, 196, 171))
        helpers.draw_lines(screen, physics.static_lines)
        helpers.draw_lines(screen, physics.box_lines)
        helpers.draw_dotted_vertical_line(
            screen,
            (0, 0, 0),
            player.rect.centerx,
            player.rect.y + 100,
            data.BOX_BOTTOM - 10,
            5,
            20,
        )

        # When there is no cooldown, timer set to 0
        effective_cooldown = 0 if active_effect == "no_cooldown" else data.COOLDOWN_TIME
        can_shoot = (current_time - last_shot_time >= effective_cooldown)

        # Handles the quit and spacebar events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and can_shoot:
                    preview_ball.drop_time = now
                    balls.append(preview_ball)

                    # Tracks highest tier, opened claw, and drop points
                    player.increase_score(data.BALL_TIERS[preview_ball.tier]["drop_points"])
                    highest_tier = max(highest_tier, preview_ball.tier)
                    player.trigger_release_animation()

                    # Is triggered when tier 9-12 appear for the first time
                    if preview_ball.tier in data.TIER_WARNINGS and preview_ball.tier not in seen_warning_tiers:
                        seen_warning_tiers.add(preview_ball.tier)
                        warning_tier = preview_ball.tier
                        warning_message = data.TIER_WARNINGS[preview_ball.tier]
                        warning_end_time = now + data.WARNING_DURATION

                    preview_ball = create_random_ball()
                    last_shot_time = current_time

        # Apply Slow Claw and Flipped Controls debuffs to movement
        move_speed = 2 if active_effect == "slow_claw" else 5
        if active_effect == "reverse_controls":
            move_speed = -move_speed

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            player.move(-move_speed)
        if keys[pygame.K_RIGHT]:
            player.move(move_speed)

        update_preview_ball_position()
        player.draw(screen, preview_ball.shape.radius)
        preview_ball.draw(screen)

        balls_to_remove = []
        balls_to_add = []

        # Everything about orbs as it is picked up, dropped balls, checking if games over, same-tier merges
        for i, current_ball in enumerate(balls):
            current_ball.draw(screen)

            # Check if a dropped ball touched the floating power-up orb
            if active_orb is not None:
                dist = math.hypot(
                    current_ball.body.position.x - active_orb["x"],
                    current_ball.body.position.y - active_orb["y"],
                )
                if dist < current_ball.shape.radius + data.POWERUP_RADIUS:
                    clear_active_effect()
                    active_effect = active_orb["key"]
                    effect_end_time = now + data.POWERUPS[active_effect]["duration"]
                    active_orb = None
                    next_powerup_spawn = effect_end_time + data.POWERUP_SPAWN_INTERVAL

                    if active_effect == "double_exp":
                        player.score_multiplier = 2
                    elif active_effect == "shrink_box":
                        physics.set_box_shrink(True)
                    elif active_effect == "tier_5_only":
                        # Immediately swap the ball held in the claw to Tier 5
                        if preview_ball.body in physics.space.bodies:
                            physics.space.remove(preview_ball.body, preview_ball.shape)
                        preview_ball = create_random_ball()

            # Grace period of 1 second so passing the threshold does not end the game
            if now - getattr(current_ball, "drop_time", 0.0) > 1.0:
                if current_ball.body.position.y + current_ball.shape.radius < data.WALL_THRESHOLD:
                    game_over = True
                    break

            # Skips over the balls to be removed
            if current_ball in balls_to_remove:
                continue

            for j in range(i + 1, len(balls)):
                if balls[j] in balls_to_remove:
                    continue

                result = current_ball.handle_collision(balls[j], player)
                if result:
                    balls_to_remove.append(current_ball)
                    balls_to_remove.append(balls[j])
                    balls_to_add.append(result)

                    highest_tier = max(highest_tier, result.tier)

                    # Trigger 4s warning for first-time Tier 9-12 merge
                    if result.tier in data.TIER_WARNINGS and result.tier not in seen_warning_tiers:
                        seen_warning_tiers.add(result.tier)
                        warning_tier = result.tier
                        warning_message = data.TIER_WARNINGS[result.tier]
                        warning_end_time = now + data.WARNING_DURATION

                    # Random chance to show a voiceline banner on merge
                    if random.random() < data.VOICELINE_CHANCE:
                        active_voiceline = random.choice(data.VOICELINES)
                        voiceline_end_time = now + data.VOICELINE_DURATION
                    break

        # Will remove the merged balls from lists (Pymunk and Python)
        removed_balls = set()
        for b in balls_to_remove:
            if b not in removed_balls:
                removed_balls.add(b)
                if b.body in physics.space.bodies:
                    physics.space.remove(b.body, b.shape)
                balls.remove(b)

        balls.extend(balls_to_add)

        if active_orb is not None:
            helpers.draw_powerup_orb(screen, active_orb, now, small_font)

        helpers.draw_score(screen, player.score, highest_tier, score_font, small_font)

        # Draw HUD overlays during game
        if active_effect is not None:
            helpers.draw_active_powerup(screen, active_effect, max(0.0, effect_end_time - now), small_font)

        if active_voiceline and now < voiceline_end_time:
            helpers.draw_voiceline(screen, active_voiceline, med_font, small_font)

        physics.step()
        pygame.display.flip()
        timer.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()