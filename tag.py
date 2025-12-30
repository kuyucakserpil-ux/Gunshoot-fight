import pygame
import sys
import math
import random

pygame.init()

# Screen
WIDTH, HEIGHT = 1280, 720
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Top-Down Shooter")

CLOCK = pygame.time.Clock()
FPS = 60

# Colors
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Images
player_image = pygame.image.load("player.png")
player_image = pygame.transform.scale(player_image, (80, 80))

enemy_image = pygame.image.load("ememy.png")
enemy_image = pygame.transform.scale(enemy_image, (70, 70))

background_image = pygame.image.load("background.png")
background_image = pygame.transform.scale(background_image, (WIDTH, HEIGHT))

# Player
PLAYER_SIZE = 80
PLAYER_SPEED = 5
PLAYER_HEALTH = 150
player_health = PLAYER_HEALTH
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_angle = 0

# Player bullets
BULLET_SPEED = 10
BULLET_SIZE = 4
PLAYER_BULLET_DAMAGE = 8
bullets = []
shoot_cooldown = 300
last_shot_time = 0

# Enemies
ENEMY_SIZE = 70
ENEMY_SPEED = 2
ENEMY_RANGE = 300
ENEMY_STRAFE_SPEED = 1.5
STRAFE_LIMIT = 10
MAX_ENEMIES = 4
ENEMY_HEALTH = 65
ENEMY_BULLET_DAMAGE = 6
ENEMY_BULLET_SPEED = 6
ENEMY_SHOOT_COOLDOWN = 800

enemies = []

# Spawn timing
SPAWN_INTERVAL = 15000
last_spawn_time = 0

# Helper functions
def distance(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)

def can_spawn(x, y):
    for e in enemies:
        if distance(x, y, e["x"], e["y"]) < ENEMY_SIZE:
            return False
    if distance(x, y, player_x, player_y) < 200:
        return False
    return True

def draw_health_bar(x, y, current, maximum, width=50, height=6):
    ratio = current / maximum
    pygame.draw.rect(SCREEN, RED, (x, y, width, height))
    pygame.draw.rect(SCREEN, GREEN, (x, y, width * ratio, height))

# Spawn initial enemy
while len(enemies) < 1:
    x = random.randint(0, WIDTH - ENEMY_SIZE)
    y = random.randint(0, HEIGHT - ENEMY_SIZE)
    if can_spawn(x, y):
        enemies.append({
            "x": x,
            "y": y,
            "center_x": x,
            "strafe_offset": 0,
            "direction": 1,
            "health": ENEMY_HEALTH,
            "bullets": [],
            "last_shot": 0
        })

running = True
game_over = False

while running:
    CLOCK.tick(FPS)
    current_time = pygame.time.get_ticks()

    if game_over:
        SCREEN.blit(background_image, (0, 0))
        font = pygame.font.SysFont(None, 100)
        text = font.render("GAME OVER", True, RED)
        SCREEN.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        continue

    # Spawn enemies
    if current_time - last_spawn_time >= SPAWN_INTERVAL and len(enemies) < MAX_ENEMIES:
        for _ in range(10):
            x = random.randint(0, WIDTH - ENEMY_SIZE)
            y = random.randint(0, HEIGHT - ENEMY_SIZE)
            if can_spawn(x, y):
                enemies.append({
                    "x": x,
                    "y": y,
                    "center_x": x,
                    "strafe_offset": 0,
                    "direction": 1,
                    "health": ENEMY_HEALTH,
                    "bullets": [],
                    "last_shot": 0
                })
                last_spawn_time = current_time
                break

    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if current_time - last_shot_time >= shoot_cooldown:
                angle_rad = math.radians(player_angle + 90)
                dx = math.cos(angle_rad)
                dy = -math.sin(angle_rad)
                bullets.append([
                    player_x + PLAYER_SIZE // 2,
                    player_y + PLAYER_SIZE // 2,
                    dx * BULLET_SPEED,
                    dy * BULLET_SPEED,
                    PLAYER_BULLET_DAMAGE
                ])
                last_shot_time = current_time

    # Player movement
    keys = pygame.key.get_pressed()
    dx = dy = 0
    if keys[pygame.K_UP]: dy -= 1
    if keys[pygame.K_DOWN]: dy += 1
    if keys[pygame.K_LEFT]: dx -= 1
    if keys[pygame.K_RIGHT]: dx += 1

    if dx or dy:
        length = math.hypot(dx, dy)
        dx /= length
        dy /= length
        player_x += dx * PLAYER_SPEED
        player_y += dy * PLAYER_SPEED
        player_angle = math.degrees(math.atan2(-dy, dx)) - 90

    player_x = max(0, min(WIDTH - PLAYER_SIZE, player_x))
    player_y = max(0, min(HEIGHT - PLAYER_SIZE, player_y))

    # Player bullets
    for bullet in bullets[:]:
        bullet[0] += bullet[2]
        bullet[1] += bullet[3]

        for enemy in enemies[:]:
            if enemy["x"] < bullet[0] < enemy["x"] + ENEMY_SIZE and enemy["y"] < bullet[1] < enemy["y"] + ENEMY_SIZE:
                enemy["health"] -= bullet[4]
                bullets.remove(bullet)

                # ✅ ONLY ADDITION: HEAL ON KILL
                if enemy["health"] <= 0:
                    enemies.remove(enemy)
                    player_health = min(PLAYER_HEALTH, player_health + 20)

                break

        if bullet[0] < 0 or bullet[0] > WIDTH or bullet[1] < 0 or bullet[1] > HEIGHT:
            if bullet in bullets:
                bullets.remove(bullet)

    # Enemies
    for enemy in enemies:
        dist = distance(enemy["x"], enemy["y"], player_x, player_y)
        if dist > ENEMY_RANGE:
            dx = player_x - enemy["x"]
            dy = player_y - enemy["y"]
            length = math.hypot(dx, dy)
            if length:
                enemy["x"] += (dx / length) * ENEMY_SPEED
                enemy["y"] += (dy / length) * ENEMY_SPEED
                enemy["center_x"] = enemy["x"]
        else:
            enemy["strafe_offset"] += ENEMY_STRAFE_SPEED * enemy["direction"]
            if abs(enemy["strafe_offset"]) >= STRAFE_LIMIT:
                enemy["direction"] *= -1
            enemy["x"] = enemy["center_x"] + enemy["strafe_offset"]

            if current_time - enemy["last_shot"] >= ENEMY_SHOOT_COOLDOWN:
                dx = player_x - enemy["x"]
                dy = player_y - enemy["y"]
                length = math.hypot(dx, dy)
                if length:
                    enemy["bullets"].append([
                        enemy["x"] + ENEMY_SIZE // 2,
                        enemy["y"] + ENEMY_SIZE // 2,
                        dx / length,
                        dy / length,
                        ENEMY_BULLET_DAMAGE
                    ])
                    enemy["last_shot"] = current_time

        for bullet in enemy["bullets"][:]:
            bullet[0] += bullet[2] * ENEMY_BULLET_SPEED
            bullet[1] += bullet[3] * ENEMY_BULLET_SPEED

            if player_x < bullet[0] < player_x + PLAYER_SIZE and player_y < bullet[1] < player_y + PLAYER_SIZE:
                player_health -= bullet[4]
                enemy["bullets"].remove(bullet)
                if player_health <= 0:
                    game_over = True

    # Draw
    SCREEN.blit(background_image, (0, 0))

    rotated_player = pygame.transform.rotate(player_image, player_angle)
    rect = rotated_player.get_rect(center=(player_x + PLAYER_SIZE // 2, player_y + PLAYER_SIZE // 2))
    SCREEN.blit(rotated_player, rect.topleft)
    draw_health_bar(player_x, player_y - 10, player_health, PLAYER_HEALTH, PLAYER_SIZE)

    for bullet in bullets:
        pygame.draw.circle(SCREEN, BLACK, (int(bullet[0]), int(bullet[1])), BULLET_SIZE)

    for enemy in enemies:
        angle = math.degrees(math.atan2(player_y - enemy["y"], player_x - enemy["x"])) + 90
        rotated_enemy = pygame.transform.rotate(enemy_image, -angle)
        rect = rotated_enemy.get_rect(center=(enemy["x"] + ENEMY_SIZE // 2, enemy["y"] + ENEMY_SIZE // 2))
        SCREEN.blit(rotated_enemy, rect.topleft)
        draw_health_bar(enemy["x"], enemy["y"] - 10, enemy["health"], ENEMY_HEALTH, ENEMY_SIZE)

        for bullet in enemy["bullets"]:
            pygame.draw.circle(SCREEN, RED, (int(bullet[0]), int(bullet[1])), BULLET_SIZE)

    pygame.display.flip()

pygame.quit()
sys.exit()
