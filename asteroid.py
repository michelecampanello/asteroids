import math
import random

import pygame

from circleshape import CircleShape
from constants import (
    ASTEROID_MAX_RADIUS,
    ASTEROID_MIN_RADIUS,
    ASTEROID_SCORES,
    LINE_WIDTH,
)
from logger import log_event
from particle import explode
from sounds import play


class Asteroid(CircleShape):
    def __init__(self, x: float, y: float, radius: float) -> None:
        super().__init__(x, y, radius)
        self.kind = int(radius // ASTEROID_MIN_RADIUS)  # 1 = piccolo, 3 = grande
        self.score = ASTEROID_SCORES[self.kind]
        self.angle = 0.0
        self.rotation_speed = random.uniform(-60, 60)
        self.vertex_offsets = self._generate_vertices()

    def _generate_vertices(self, num_vertices: int = 10) -> list[tuple[float, float]]:
        offsets = []
        for i in range(num_vertices):
            base_angle = (2 * math.pi * i) / num_vertices
            # Variazione casuale del raggio per creare crateri e spigoli
            scale = random.uniform(0.75, 1.15)
            r = self.radius * scale
            offsets.append((math.cos(base_angle) * r, math.sin(base_angle) * r))
        return offsets

    def polygon_points(self) -> list[pygame.Vector2]:
        return [
            self.position + pygame.Vector2(dx, dy).rotate(self.angle)
            for dx, dy in self.vertex_offsets
        ]

    def draw(self, screen):
        pygame.draw.polygon(screen, "white", self.polygon_points(), LINE_WIDTH)

    def update(self, dt):
        self.position += self.velocity * dt
        self.angle = (self.angle + self.rotation_speed * dt) % 360
        # Il margine è più ampio della zona in cui gli asteroidi vengono generati
        if self.is_off_screen(ASTEROID_MAX_RADIUS * 2):
            self.kill()

    def split(self):
        self.kill()
        explode(self.position, int(self.radius / 2))
        play(f"explosion_{self.kind}")
        if self.radius <= ASTEROID_MIN_RADIUS:
            return
        log_event("asteroid_split")
        angle = random.uniform(20, 50)
        a = self.velocity.rotate(angle)
        b = self.velocity.rotate(-angle)
        new_radius = self.radius - ASTEROID_MIN_RADIUS
        asteroid_a = Asteroid(self.position.x, self.position.y, new_radius)
        asteroid_a.velocity = a * 1.2
        asteroid_b = Asteroid(self.position.x, self.position.y, new_radius)
        asteroid_b.velocity = b * 1.2
