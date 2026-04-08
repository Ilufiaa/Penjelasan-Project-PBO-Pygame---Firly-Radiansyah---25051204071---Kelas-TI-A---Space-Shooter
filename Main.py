import pygame
import random
from typing import List


WIDTH, HEIGHT = 800, 600
FPS = 60

WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
PURPLE = (102, 0, 204)
BLUE = (0, 128, 255)


class GameObject:
    def __init__(self, x: int, y: int, w: int, h: int):
        self.rect = pygame.Rect(x, y, w, h)
        self.vel = pygame.Vector2(0, 0)

    def update(self):
        self.rect.x += self.vel.x
        self.rect.y += self.vel.y

    def draw(self, surface):
        raise NotImplementedError

class Spaceship(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 40, 40)
        self.speed = 8  
        self.health = 100
        self.score = 0

    def handle_input(self, keys):
        self.vel.x, self.vel.y = 0, 0

        if keys[pygame.K_LEFT]:
            self.vel.x = -self.speed
        if keys[pygame.K_RIGHT]:
            self.vel.x = self.speed
        if keys[pygame.K_UP]:
            self.vel.y = -self.speed
        if keys[pygame.K_DOWN]:
            self.vel.y = self.speed

    def shoot(self):
        return Projectile(self.rect.centerx, self.rect.top)

    def batasan(self):
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT

    def draw(self, surface):
        pygame.draw.rect(surface, BLUE, self.rect)

class Projectile(GameObject):

    def __init__(self, x, y):
        super().__init__(x, y, 5, 10)
        self.vel.y = -7

    def draw(self, surface):
        pygame.draw.rect(surface, WHITE, self.rect)

class Obstacle(GameObject):
    def __init__(self):
        x = random.randint(0, WIDTH - 30)
        super().__init__(x, -30, 30, 30)
        self.vel.y = random.randint(2, 5)

    def draw(self, surface):
        pygame.draw.rect(surface, RED, self.rect)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Space Shooter OOP")
        self.clock = pygame.time.Clock()
        self.running = True

        self.player = Spaceship(WIDTH // 2, HEIGHT - 60)
        self.projectiles: List[Projectile] = []
        self.obstacles: List[Obstacle] = []

        self.spawn_timer = 0

        self.game_over = False

    def spawn_obstacle(self):
        self.obstacles.append(Obstacle())

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.projectiles.append(self.player.shoot())

    def update(self):
         keys = pygame.key.get_pressed()
         self.player.handle_input(keys)
         self.player.update()
         self.player.batasan() 
         self.spawn_timer += 1
         if self.spawn_timer > 30:
            self.spawn_obstacle()
            self.spawn_timer = 0

         for i in self.projectiles[:]:
            i.update()
            if i.rect.bottom < 0:
                self.projectiles.remove(i)

         for j in self.obstacles[:]:
            j.update()
            if j.rect.top > HEIGHT:
                self.obstacles.remove(j)

         self.handle_collisions()

    def handle_collisions(self):
        for i in self.projectiles[:]:
            for j in self.obstacles[:]:
                if i.rect.colliderect(j.rect):
                    self.projectiles.remove(i)
                    self.obstacles.remove(j)
                    self.player.score += 10
                    break

        for j in self.obstacles[:]:
            if self.player.rect.colliderect(j.rect):
                self.obstacles.remove(j)
                self.player.health -= 10

    def draw_ui(self):
        font = pygame.font.SysFont(None, 30)
        HP = font.render(f"HP: {self.player.health}", True, WHITE)
        score = font.render(f"Score: {self.player.score}", True, WHITE)

        self.screen.blit(HP, (10, 10))
        self.screen.blit(score, (10, 30))

    def draw_game_over(self):
        font = pygame.font.SysFont(None, 80)
        text = font.render("GAME OVER", True, WHITE)
        rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.screen.blit(text, rect)

    def render(self):
        self.screen.fill(PURPLE)

        self.player.draw(self.screen)

        for i in self.projectiles:
            i.draw(self.screen)

        for j in self.obstacles:
            j.draw(self.screen)

        self.draw_ui()

        if self.game_over:
            self.draw_game_over()
            
        pygame.display.flip()

    def run(self):
        while self.running:
            self.clock.tick(FPS)

            self.handle_events()

            if not self.game_over:
                 self.update()

            self.render()

            if self.player.health <= 0:
                self.game_over = True

        pygame.quit()

if __name__ == "__main__":
    Game().run()