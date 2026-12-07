import pygame

from circleshape import CircleShape
from constants import (
    LINE_WIDTH,
    PLAYER_RADIUS,
    PLAYER_SHOOT_COOLDOWN_SECONDS,
    PLAYER_SHOOT_SPEED,
    PLAYER_SPEED,
    PLAYER_TURN_SPEED,
)
from shot import Shot


class Player(CircleShape):
    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, PLAYER_RADIUS)
        self.rotation = 0
        self.shoot_timer = 0

    def triangle(self) -> list[pygame.Vector2]:
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        right = pygame.Vector2(0, 1).rotate(self.rotation + 90) * self.radius

        nose = self.position + forward * self.radius * 1.2  # Punta affusolata
        right_wing = (
            self.position - forward * self.radius * 0.8 + right * 0.9
        )  # Ala destra
        right_engine = (
            self.position - forward * self.radius * 0.5 + right * 0.3
        )  # Rientranza destra
        tail = self.position - forward * self.radius * 0.7  # Centro posteriore
        left_engine = (
            self.position - forward * self.radius * 0.5 - right * 0.3
        )  # Rientranza sinistra
        left_wing = (
            self.position - forward * self.radius * 0.8 - right * 0.9
        )  # Ala sinistra

        return [nose, right_wing, right_engine, tail, left_engine, left_wing]

    def thrust_flame(self) -> list[pygame.Vector2]:
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        right = pygame.Vector2(0, 1).rotate(self.rotation + 90) * self.radius

        # Parte dalla zona dei motori e sporge verso il retro
        flame_left = self.position - forward * self.radius * 0.65 - right * 0.22
        flame_right = self.position - forward * self.radius * 0.65 + right * 0.22
        flame_tip = self.position - forward * self.radius * 1.35

        return [flame_left, flame_tip, flame_right]

    def draw(self, screen):
        pygame.draw.polygon(screen, "white", self.triangle(), LINE_WIDTH)

        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            pygame.draw.polygon(screen, "orange", self.thrust_flame(), LINE_WIDTH)

    def rotate(self, dt):
        self.rotation += PLAYER_TURN_SPEED * dt

    def update(self, dt: float) -> None:
        self.shoot_timer -= dt
        keys = pygame.key.get_pressed()

        if keys[pygame.K_a]:
            self.rotate(-dt)
        if keys[pygame.K_d]:
            self.rotate(dt)
        if keys[pygame.K_w]:
            self.move(dt)
        if keys[pygame.K_s]:
            self.move(-dt)
        if keys[pygame.K_SPACE]:
            self.shoot()

    def move(self, dt: float) -> None:
        unit_vector = pygame.Vector2(0, 1)
        rotated_vector = unit_vector.rotate(self.rotation)
        rotated_with_speed_vector = rotated_vector * PLAYER_SPEED * dt
        self.position += rotated_with_speed_vector

    def shoot(self):

        if self.shoot_timer > 0:
            return
        else:
            self.shoot_timer = PLAYER_SHOOT_COOLDOWN_SECONDS
            shot = Shot(self.position.x, self.position.y)
            shot.velocity = (
                pygame.Vector2(0, 1).rotate(self.rotation) * PLAYER_SHOOT_SPEED
            )
