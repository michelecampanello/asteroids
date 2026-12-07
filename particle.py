import random

import pygame

from circleshape import CircleShape


class Particle(CircleShape):
    def __init__(self, x: float, y: float, color: str) -> None:
        super().__init__(x, y, random.uniform(1.5, 3.5))
        self.color = color
        self.velocity = pygame.Vector2(random.uniform(30, 180), 0).rotate(
            random.uniform(0, 360)
        )
        self.lifetime = random.uniform(0.3, 0.8)
        self.time_left = self.lifetime

    def draw(self, screen: pygame.Surface) -> None:
        # Si rimpicciolisce fino a sparire
        radius = self.radius * self.time_left / self.lifetime
        pygame.draw.circle(screen, self.color, self.position, max(1, radius))

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt
        self.time_left -= dt
        if self.time_left <= 0:
            self.kill()


def explode(position: pygame.Vector2, count: int, color: str = "white") -> None:
    for _ in range(count):
        Particle(position.x, position.y, color)
