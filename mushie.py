import pygame
import random

# Initialize Pygame
pygame.init()

# Set up the display
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mushie Adventure")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (135, 206, 235)
GRASS = (80, 170, 60)
BROWN = (139, 69, 19)
GOLD = (255, 215, 0)
RED = (220, 60, 60)
BUTTON = (70, 130, 180)
BUTTON_HOVER = (90, 160, 210)

FONT = pygame.font.SysFont("arial", 24)


class Mushroom:
    def __init__(self):
        self.width = 50
        self.height = 50
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - self.height - 40
        self.x_velocity = 0
        self.y_velocity = 0
        self.speed = 0.8
        self.max_x_speed = 6
        self.jump_speed = -15
        self.gravity = 0.8
        self.on_ground = False
        try:
            self.image = pygame.transform.scale(
                pygame.image.load("mushroom.png").convert_alpha(),
                (self.width, self.height)
            )
        except Exception:
            # Fallback to a simple circle if image is missing
            self.image = None

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x_velocity -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x_velocity += self.speed

    def jump(self):
        if self.on_ground:
            self.y_velocity = self.jump_speed
            self.on_ground = False

    def apply_physics(self):
        # Horizontal friction
        self.x_velocity *= 0.9
        if self.x_velocity > self.max_x_speed:
            self.x_velocity = self.max_x_speed
        if self.x_velocity < -self.max_x_speed:
            self.x_velocity = -self.max_x_speed

        # Gravity
        self.y_velocity += self.gravity

        # Apply velocities
        self.x += self.x_velocity
        self.y += self.y_velocity

        # World bounds horizontally (wrap for fun)
        if self.x < -self.width:
            self.x = WIDTH
        if self.x > WIDTH:
            self.x = -self.width

    def collide_with_platforms(self, platforms):
        self.on_ground = False
        player_rect = self.rect
        for platform in platforms:
            if player_rect.colliderect(platform.rect):
                # Only resolve collision when falling onto the platform
                if self.y_velocity > 0 and player_rect.bottom - platform.rect.top < 25:
                    self.y = platform.rect.top - self.height
                    self.y_velocity = 0
                    self.on_ground = True

    def update(self, platforms):
        self.handle_input()
        self.apply_physics()
        self.collide_with_platforms(platforms)
        # Clamp to floor
        if self.y > HEIGHT - 40 - self.height:
            self.y = HEIGHT - 40 - self.height
            self.y_velocity = 0
            self.on_ground = True

    def draw(self, surface):
        if self.image:
            surface.blit(self.image, (int(self.x), int(self.y)))
        else:
            pygame.draw.ellipse(surface, WHITE, self.rect)


class Button:
    def __init__(self, center_x, center_y, width, height, text):
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = (center_x, center_y)
        self.text = text
        self.text_surface = FONT.render(self.text, True, WHITE)

    def draw(self, surface, hovered=False):
        color = BUTTON_HOVER if hovered else BUTTON
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        # Outline
        pygame.draw.rect(surface, (40, 90, 140), self.rect, width=2, border_radius=8)
        # Center text
        text_pos = (
            self.rect.centerx - self.text_surface.get_width() // 2,
            self.rect.centery - self.text_surface.get_height() // 2,
        )
        surface.blit(self.text_surface, text_pos)

    def is_hovered(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)


class Platform:
    def __init__(self, x, y, width=120, height=16, color=BROWN, speed=0):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.speed = speed  # horizontal movement speed (can be 0)
        self.direction = 1 if speed != 0 else 0

    def update(self):
        if self.speed != 0:
            self.rect.x += self.speed * self.direction
            if self.rect.left < 0 or self.rect.right > WIDTH:
                self.direction *= -1

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=6)
        pygame.draw.rect(surface, (100, 50, 20), self.rect.inflate(-8, -8), border_radius=6)


class Coin:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 16, 16)
        self.collected = False

    def draw(self, surface):
        if not self.collected:
            pygame.draw.circle(surface, GOLD, self.rect.center, 8)


class Spiky:
    def __init__(self, x, y, width=26, height=22):
        self.rect = pygame.Rect(x, y, width, height)
        self.direction = random.choice([-1, 1])
        self.speed = random.uniform(2.0, 3.5)

    def update(self):
        self.rect.x += int(self.speed * self.direction)
        if self.rect.left < 0 or self.rect.right > WIDTH:
            self.direction *= -1

    def draw(self, surface):
        # Draw a simple red triangle as a hazard
        points = [
            (self.rect.centerx, self.rect.top),
            (self.rect.left, self.rect.bottom),
            (self.rect.right, self.rect.bottom),
        ]
        pygame.draw.polygon(surface, RED, points)


def create_level():
    platforms = []
    coins = []
    hazards = []

    # Ground as a wide platform (not in platforms list, drawn separately)
    # Static platforms
    for i in range(5):
        x = random.randint(40, WIDTH - 160)
        y = HEIGHT - 100 - i * 90
        move_speed = 0 if i % 2 == 0 else random.choice([1, 2])
        platforms.append(Platform(x, y, width=random.randint(100, 160), speed=move_speed))
        if random.random() < 0.7:
            coins.append(Coin(x + random.randint(16, 80), y - 22))
        if random.random() < 0.4:
            hazards.append(Spiky(x + random.randint(10, 90), y - 20))

    return platforms, coins, hazards


def draw_ground(surface):
    ground_rect = pygame.Rect(0, HEIGHT - 40, WIDTH, 40)
    pygame.draw.rect(surface, GRASS, ground_rect)
    # Decorative blades
    for gx in range(0, WIDTH, 20):
        pygame.draw.line(surface, (60, 150, 50), (gx, HEIGHT - 10), (gx + 5, HEIGHT - 30), 3)


def draw_hud(surface, score, coins, lives):
    text = FONT.render(f"Score: {score}   Coins: {coins}   Lives: {lives}", True, BLACK)
    surface.blit(text, (16, 12))


def main():
    clock = pygame.time.Clock()
    player = Mushroom()
    platforms, coins, hazards = create_level()

    score = 0
    coins_collected = 0
    lives = 3
    game_over = False
    restart_button = Button(WIDTH // 2, HEIGHT // 2 + 50, 220, 50, "Restart")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    player.jump()
                if event.key == pygame.K_r and game_over:
                    # Reset game
                    player = Mushroom()
                    platforms, coins, hazards = create_level()
                    score = 0
                    coins_collected = 0
                    lives = 3
                    game_over = False
            if event.type == pygame.MOUSEBUTTONDOWN and game_over:
                if restart_button.is_hovered(pygame.mouse.get_pos()):
                    # Reset game via button
                    player = Mushroom()
                    platforms, coins, hazards = create_level()
                    score = 0
                    coins_collected = 0
                    lives = 3
                    game_over = False

        if not game_over:
            # Update world
            for p in platforms:
                p.update()
            for h in hazards:
                h.update()
            player.update(platforms)

            # Collect coins
            for coin in coins:
                if not coin.collected and player.rect.colliderect(coin.rect):
                    coin.collected = True
                    coins_collected += 1
                    score += 50

            # Hazard collision
            for h in hazards:
                if player.rect.colliderect(h.rect):
                    lives -= 1
                    # knockback
                    player.y_velocity = -10
                    player.x_velocity = -8 if player.x_velocity >= 0 else 8
                    if lives <= 0:
                        game_over = True

            # Scoring for survival
            score += 1

            # Fail if falling below ground significantly
            if player.y > HEIGHT + 60:
                lives -= 1
                if lives <= 0:
                    game_over = True
                else:
                    # Respawn on the last safe position
                    player = Mushroom()

        # Draw
        screen.fill(SKY_BLUE)

        # Parallax clouds
        for cx in range(0, WIDTH, 160):
            pygame.draw.circle(screen, WHITE, (cx + (score // 5) % 160, 120), 30)
            pygame.draw.circle(screen, WHITE, (cx + 40 + (score // 5) % 160, 130), 20)

        draw_ground(screen)
        for p in platforms:
            p.draw(screen)
        for c in coins:
            c.draw(screen)
        for h in hazards:
            h.draw(screen)
        player.draw(screen)
        draw_hud(screen, score, coins_collected, lives)

        if game_over:
            over_text = FONT.render("Game Over", True, BLACK)
            screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 60))
            hovered = restart_button.is_hovered(pygame.mouse.get_pos())
            restart_button.draw(screen, hovered=hovered)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()