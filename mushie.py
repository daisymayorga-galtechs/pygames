import pygame
import random

# Initialize Pygame
pygame.init()

# Set up the display
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mushie Jump")

# Colors
WHITE = (255, 255, 255)
SKY_BLUE = (135, 206, 235)

# Mushroom properties
class Mushroom:
    def __init__(self):
        self.width = 50
        self.height = 50
        self.x = WIDTH // 2
        self.y = HEIGHT - self.height
        self.jump_speed = -15
        self.velocity = 0
        self.gravity = 0.8
        self.image = pygame.transform.scale(
            pygame.image.load("mushroom.png").convert_alpha(),
            (self.width, self.height)
        )

    def jump(self):
        if self.y >= HEIGHT - self.height:
            self.velocity = self.jump_speed

    def update(self):
        self.velocity += self.gravity
        self.y += self.velocity
        
        # Ground collision
        if self.y > HEIGHT - self.height:
            self.y = HEIGHT - self.height
            self.velocity = 0

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))

# Game loop
def main():
    clock = pygame.time.Clock()
    mushroom = Mushroom()
    running = True

    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    mushroom.jump()

        # Update
        mushroom.update()

        # Draw
        screen.fill(SKY_BLUE)
        mushroom.draw(screen)
        pygame.display.flip()

        # Cap the frame rate
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()