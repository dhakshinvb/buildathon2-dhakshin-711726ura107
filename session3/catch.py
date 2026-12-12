import random

import pygame

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Catch the Ball")
clock = pygame.time.Clock()

# Pre-build a smooth space gradient background
bg = pygame.Surface((WIDTH, HEIGHT))
for y in range(HEIGHT):
    r = int(10 + 16 * (y / HEIGHT))
    g = int(14 + 24 * (y / HEIGHT))
    b = int(34 + 48 * (y / HEIGHT))
    pygame.draw.line(bg, (r, g, b), (0, y), (WIDTH, y))

# Moving stars: [x, y, speed_and_size]
stars = [[random.randint(0, WIDTH), random.randint(52, HEIGHT), random.randint(1, 3)] for _ in range(65)]

paddle = pygame.Rect(335, 545, 130, 18)
ball = pygame.Rect(random.randint(0, WIDTH - 30), 60, 30, 30)
bonus = pygame.Rect(random.randint(0, WIDTH - 26), -220, 26, 26)
bomb = pygame.Rect(random.randint(0, WIDTH - 28), -140, 28, 28)
heart = pygame.Rect(random.randint(0, WIDTH - 24), -700, 24, 24)

ball_speed = 5
score = 0
best_score = 0
missed = 0
streak = 0
paused = False
state = "start"  # "start", "playing", or "gameover"

particles = []  # [x, y, vx, vy, color, life]
popups = []     # [text, x, y, color, life]

title_font = pygame.font.SysFont(None, 56)
font = pygame.font.SysFont(None, 30)
small_font = pygame.font.SysFont(None, 26)


def spawn_particles(x, y, color, count=14):
    for _ in range(count):
        vx = random.uniform(-4, 4)
        vy = random.uniform(-5, 2)
        particles.append([x, y, vx, vy, color, 24])


def spawn_popup(text, x, y, color):
    popups.append([text, x, y, color, 36])


def reset_game():
    global score, missed, ball_speed, streak, paused, state
    score = 0
    missed = 0
    ball_speed = 5
    streak = 0
    paused = False
    particles.clear()
    popups.clear()
    paddle.x = 335
    ball.topleft = (random.randint(0, WIDTH - 30), 60)
    bonus.topleft = (random.randint(0, WIDTH - 26), -240)
    bomb.topleft = (random.randint(0, WIDTH - 28), -150)
    heart.topleft = (random.randint(0, WIDTH - 24), -750)
    state = "playing"


running = True
while running:
    # EVENTS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if state == "start" and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                reset_game()
            elif state == "gameover" and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                reset_game()
            elif state == "playing" and event.key == pygame.K_p:
                paused = not paused

    # UPDATE STARS (always gently moving)
    for s in stars:
        s[1] += s[2] * 0.4
        if s[1] > HEIGHT:
            s[0] = random.randint(0, WIDTH)
            s[1] = 52

    # UPDATE GAMEPLAY
    if state == "playing" and not paused:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            paddle.x -= 9
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            paddle.x += 9
        paddle.clamp_ip(screen.get_rect())

        ball.y += ball_speed
        bonus.y += ball_speed + 2
        bomb.y += ball_speed + 1
        heart.y += ball_speed

        # Gold ball
        if paddle.colliderect(ball):
            streak += 1
            pts = 2 if streak >= 5 else 1
            score += pts
            ball_speed = 5 + score // 5
            spawn_particles(ball.centerx, ball.centery, (255, 210, 40))
            label = f"+{pts} STREAK!" if pts > 1 else "+1"
            spawn_popup(label, ball.centerx, ball.top, (255, 225, 80))
            ball.topleft = (random.randint(0, WIDTH - 30), 60)
        elif ball.top > HEIGHT:
            missed += 1
            streak = 0
            spawn_popup("MISSED!", ball.centerx, HEIGHT - 40, (255, 110, 110))
            ball.topleft = (random.randint(0, WIDTH - 30), 60)

        # Purple diamond gem
        if paddle.colliderect(bonus):
            score += 3
            ball_speed = 5 + score // 5
            spawn_particles(bonus.centerx, bonus.centery, (210, 110, 255), 18)
            spawn_popup("+3 GEM!", bonus.centerx, bonus.top, (230, 150, 255))
            bonus.topleft = (random.randint(0, WIDTH - 26), -320)
        elif bonus.top > HEIGHT:
            bonus.topleft = (random.randint(0, WIDTH - 26), -320)

        # Red bomb
        if paddle.colliderect(bomb):
            missed += 1
            streak = 0
            spawn_particles(bomb.centerx, bomb.centery, (255, 70, 70), 20)
            spawn_popup("BOOM! -1", bomb.centerx, bomb.top, (255, 90, 90))
            bomb.topleft = (random.randint(0, WIDTH - 28), -200)
        elif bomb.top > HEIGHT:
            bomb.topleft = (random.randint(0, WIDTH - 28), -160)

        # Green extra-life orb
        if paddle.colliderect(heart):
            if missed > 0:
                missed -= 1
                spawn_popup("+1 LIFE!", heart.centerx, heart.top, (100, 255, 170))
            else:
                score += 2
                spawn_popup("+2 BONUS!", heart.centerx, heart.top, (100, 255, 170))
            spawn_particles(heart.centerx, heart.centery, (100, 255, 170), 16)
            heart.topleft = (random.randint(0, WIDTH - 24), -800)
        elif heart.top > HEIGHT:
            heart.topleft = (random.randint(0, WIDTH - 24), -800)

        if score > best_score:
            best_score = score
        if missed >= 3:
            state = "gameover"

    # UPDATE PARTICLES & POPUPS
    if not paused:
        for p in particles[:]:
            p[0] += p[2]
            p[1] += p[3]
            p[5] -= 1
            if p[5] <= 0:
                particles.remove(p)

        for pop in popups[:]:
            pop[2] -= 1.2
            pop[4] -= 1
            if pop[4] <= 0:
                popups.remove(pop)

    # DRAW BACKGROUND & MOVING STARS
    screen.blit(bg, (0, 0))
    for x, y, s in stars:
        brightness = 80 + s * 40
        pygame.draw.circle(screen, (brightness, brightness + 15, 220), (int(x), int(y)), s)

    # DRAW PADDLE WITH GLOW & HIGHLIGHT
    glow = paddle.inflate(10, 8)
    pygame.draw.rect(screen, (0, 110, 160), glow, border_radius=12)
    pygame.draw.rect(screen, (0, 210, 255), paddle, border_radius=9)
    pygame.draw.rect(screen, (200, 250, 255), (paddle.x + 12, paddle.y + 3, paddle.width - 24, 4), border_radius=2)

    # DRAW FALLING OBJECTS
    if state == "playing":
        # Gold ball with shine
        pygame.draw.ellipse(screen, (255, 195, 0), ball)
        pygame.draw.ellipse(screen, (255, 240, 160), ball, width=2)
        pygame.draw.circle(screen, (255, 255, 220), (ball.x + 9, ball.y + 9), 4)

        # Purple diamond gem
        diamond = [
            (bonus.centerx, bonus.top),
            (bonus.right, bonus.centery),
            (bonus.centerx, bonus.bottom),
            (bonus.left, bonus.centery),
        ]
        pygame.draw.polygon(screen, (200, 80, 255), diamond)
        pygame.draw.polygon(screen, (255, 220, 255), diamond, width=2)

        # Extra-life orb with '+'
        pygame.draw.ellipse(screen, (60, 220, 140), heart)
        pygame.draw.line(screen, (255, 255, 255), (heart.centerx - 5, heart.centery), (heart.centerx + 5, heart.centery), 3)
        pygame.draw.line(screen, (255, 255, 255), (heart.centerx, heart.centery - 5), (heart.centerx, heart.centery + 5), 3)

        # Spiky bomb with fuse
        pygame.draw.line(screen, (180, 50, 50), (bomb.left - 3, bomb.centery), (bomb.right + 3, bomb.centery), 3)
        pygame.draw.line(screen, (180, 50, 50), (bomb.centerx, bomb.top - 3), (bomb.centerx, bomb.bottom + 3), 3)
        pygame.draw.ellipse(screen, (240, 55, 55), bomb)
        pygame.draw.circle(screen, (255, 220, 90), (bomb.centerx + 7, bomb.top - 5), 4)

    # DRAW PARTICLES & POPUPS
    for p in particles:
        pygame.draw.circle(screen, p[4], (int(p[0]), int(p[1])), max(1, p[5] // 5))
    for pop in popups:
        txt = small_font.render(pop[0], True, pop[3])
        screen.blit(txt, txt.get_rect(center=(int(pop[1]), int(pop[2]))))

    # TOP HUD BAR
    pygame.draw.rect(screen, (18, 24, 50), (0, 0, WIDTH, 52))
    pygame.draw.line(screen, (70, 100, 170), (0, 52), (WIDTH, 52), 2)

    level = 1 + score // 5
    lives_left = max(0, 3 - missed)
    lives_color = (100, 240, 160) if lives_left > 1 else (255, 100, 100)

    screen.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (18, 15))
    screen.blit(font.render(f"Best: {best_score}", True, (255, 220, 100)), (165, 15))
    screen.blit(font.render(f"Level: {level}", True, (130, 210, 255)), (325, 15))
    if streak >= 5:
        screen.blit(font.render("Streak x2!", True, (255, 170, 60)), (475, 15))
    screen.blit(font.render(f"Lives: {lives_left}", True, lives_color), (WIDTH - 115, 15))

    # START INSTRUCTIONS CARD
    if state == "start":
        card = pygame.Rect(130, 95, 540, 415)
        pygame.draw.rect(screen, (20, 26, 56), card, border_radius=18)
        pygame.draw.rect(screen, (80, 180, 255), card, width=2, border_radius=18)

        title = title_font.render("CATCH THE BALL", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 145)))
        pygame.draw.line(screen, (60, 85, 140), (170, 180), (630, 180), 2)

        pygame.draw.rect(screen, (0, 210, 255), (175, 210, 28, 12), border_radius=5)
        screen.blit(small_font.render("Move with LEFT/RIGHT arrows or A/D  (P to Pause)", True, (220, 230, 250)), (220, 206))

        pygame.draw.circle(screen, (255, 195, 0), (189, 258), 11)
        screen.blit(small_font.render("Gold Ball: +1 pt  (5 in a row = x2 Streak!)", True, (220, 230, 250)), (220, 249))

        pygame.draw.polygon(screen, (200, 80, 255), [(189, 290), (200, 301), (189, 312), (178, 301)])
        screen.blit(small_font.render("Purple Gem: +3 bonus points", True, (220, 230, 250)), (220, 292))

        pygame.draw.circle(screen, (60, 220, 140), (189, 344), 11)
        screen.blit(small_font.render("Green + Orb: restores +1 Life", True, (220, 230, 250)), (220, 335))

        pygame.draw.circle(screen, (240, 55, 55), (189, 387), 11)
        screen.blit(small_font.render("Red Bomb: dodge it! (catching costs 1 life)", True, (220, 230, 250)), (220, 378))

        start_msg = font.render("Press ENTER to Start", True, (100, 245, 175))
        screen.blit(start_msg, start_msg.get_rect(center=(WIDTH // 2, 455)))

    # PAUSE OVERLAY
    elif state == "playing" and paused:
        card = pygame.Rect(220, 235, 360, 120)
        pygame.draw.rect(screen, (20, 26, 56), card, border_radius=16)
        pygame.draw.rect(screen, (130, 210, 255), card, width=2, border_radius=16)
        p_text = title_font.render("PAUSED", True, (130, 210, 255))
        r_text = small_font.render("Press P to Resume", True, (220, 230, 250))
        screen.blit(p_text, p_text.get_rect(center=(WIDTH // 2, 278)))
        screen.blit(r_text, r_text.get_rect(center=(WIDTH // 2, 325)))

    # GAME OVER CARD
    elif state == "gameover":
        card = pygame.Rect(180, 175, 440, 235)
        pygame.draw.rect(screen, (20, 26, 56), card, border_radius=18)
        pygame.draw.rect(screen, (255, 90, 90), card, width=2, border_radius=18)

        over_text = title_font.render("GAME OVER", True, (255, 90, 90))
        final_text = font.render(f"Score: {score}   |   Best: {best_score}", True, (255, 255, 255))
        level_text = small_font.render(f"Level Reached: {level}", True, (130, 210, 255))
        retry_text = font.render("Press ENTER to Play Again", True, (100, 245, 175))

        screen.blit(over_text, over_text.get_rect(center=(WIDTH // 2, 225)))
        screen.blit(final_text, final_text.get_rect(center=(WIDTH // 2, 285)))
        screen.blit(level_text, level_text.get_rect(center=(WIDTH // 2, 325)))
        screen.blit(retry_text, retry_text.get_rect(center=(WIDTH // 2, 370)))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()