''' Main file and game loop for the game '''

import time
import pygame
import data
import helpers
import ball
import objects
import physics

def main():
    pygame.init()
    screen = pygame.display.set_mode((data.WIDTH, data.HEIGHT))
    pygame.display.set_caption("Professor (BRICK) Merging")
    clock = pygame.time.Clock()

    big_font = pygame.font.SysFont(None, 68, bold=True)
    med_font = pygame.font.SysFont(None, 32, bold=True)
    small_font = pygame.font.SysFont(None, 24)

    def reset_game():
        claw_obj = objects.Claw(data.WIDTH // 2, 48)
        return (claw_obj, [], 0, 1, helpers.get_next_drop_tier(1), 0.0, "", 0.0, False)

    (
        claw,
        balls,
        score,
        highest_tier,
        preview_tier,
        last_drop_time,
        active_voiceline,
        voiceline_end_time,
        game_over,
    ) = reset_game()

    running = True
    while running:
        dt = min(clock.tick(data.FPS) / 1000.0, 0.03)
        now = time.perf_counter()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if game_over:
                    #if you press 'r' you can restart the game
                    if event.key == pygame.K_r: 
                        (
                            claw,
                            balls,
                            score,
                            highest_tier,
                            preview_tier,
                            last_drop_time,
                            active_voiceline,
                            voiceline_end_time,
                            game_over,
                        ) = reset_game()
                    #if you press 'q' you quit the game
                    elif event.key == pygame.K_q:
                        running = False
                #if you press space bar, it drops the balls
                elif event.key == pygame.K_SPACE and (now - last_drop_time >= data.DROP_DELAY):
                    drop_radius = helpers.get_ball_radius(preview_tier)
                    spawn_y = claw.y + 62 + drop_radius * 0.2
                    balls.append(ball.Ball(claw.x, spawn_y, preview_tier))

                    score += data.BALL_TYPES[preview_tier]["drop_points"]
                    highest_tier = max(highest_tier, preview_tier)

                    claw.release_animation()
                    preview_tier = helpers.get_next_drop_tier(highest_tier)
                    last_drop_time = now

        danger_warning = False
        if not game_over:
            preview_radius = helpers.get_ball_radius(preview_tier)
            keys = pygame.key.get_pressed()
            move_dir = 0
            # make it so the left arrow or 'a' is used to move left
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                move_dir -= 1
            # make it so the right arrow or 'd' is used to move right
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                move_dir += 1
            claw.move(move_dir, dt, preview_radius)

            physics.step_physics(balls, dt)

            balls, merge_pts, highest_tier, new_line = physics.merge_process(balls, highest_tier)
            score += merge_pts
            if new_line is not None:
                active_voiceline = new_line
                voiceline_end_time = now + data.VOICELINE_DURATION

            game_over, danger_warning = physics.check_game_over(balls, dt)

        screen.fill((242, 196, 171))
        helpers.draw_cup(screen, danger_warning)

        for b in balls:
            b.draw(screen)

        if not game_over:
            preview_radius = helpers.get_ball_radius(preview_tier)
            if (now - last_drop_time) >= 0.20:
                preview_asset = helpers.get_ball_asset(preview_tier, preview_radius)
                preview_y = int(claw.y + 62 + preview_radius * 0.2)
                screen.blit(preview_asset, preview_asset.get_rect(center=(int(claw.x), preview_y)))
            claw.draw(screen, preview_radius)

        helpers.draw_hud(screen, score, highest_tier, med_font, small_font)

        if active_voiceline and (now < voiceline_end_time):
            helpers.draw_voiceline(screen, active_voiceline, med_font, small_font)

        if game_over:
            helpers.draw_game_over_overlay(screen, score, big_font, med_font)

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()