import pygame

from circleshape import CircleShape
from constants import (
    LINE_WIDTH,
    PLAYER_ACCELERATION,
    PLAYER_DRAG,
    PLAYER_INVULNERABLE_SECONDS,
    PLAYER_MAX_SPEED,
    PLAYER_RADIUS,
    PLAYER_SHOOT_COOLDOWN_SECONDS,
    PLAYER_SHOOT_SPEED,
    PLAYER_TURN_SPEED,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)
from shot import Shot
from sounds import play


class Player(CircleShape):
    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, PLAYER_RADIUS)
        self.spawn_point = pygame.Vector2(x, y)
        self.shoot_timer = 0.0
        self.respawn()

    def respawn(self) -> None:
        self.position = self.spawn_point.copy()
        self.velocity = pygame.Vector2(0, 0)
        self.rotation = 180.0  # punta verso l'alto
        self.thrusting = False
        self.invulnerable_timer = PLAYER_INVULNERABLE_SECONDS

    def is_invulnerable(self) -> bool:
        return self.invulnerable_timer > 0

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
        # Lampeggia finché è invulnerabile
        if self.is_invulnerable() and int(self.invulnerable_timer * 10) % 2:
            return

        pygame.draw.polygon(screen, "white", self.triangle(), LINE_WIDTH)

        if self.thrusting:
            pygame.draw.polygon(screen, "orange", self.thrust_flame(), LINE_WIDTH)

    def rotate(self, dt):
        self.rotation += PLAYER_TURN_SPEED * dt

    def update(self, dt: float) -> None:
        self.shoot_timer -= dt
        self.invulnerable_timer -= dt
        keys = pygame.key.get_pressed()

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.rotate(-dt)
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.rotate(dt)
        self.thrusting = keys[pygame.K_w] or keys[pygame.K_UP]
        if self.thrusting:
            self.accelerate(dt)
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.accelerate(-dt)
        self.move(dt)
        if keys[pygame.K_SPACE]:
            self.shoot()

    def accelerate(self, dt: float) -> None:
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        self.velocity += forward * PLAYER_ACCELERATION * dt
        if self.velocity.length() > PLAYER_MAX_SPEED:
            self.velocity.scale_to_length(PLAYER_MAX_SPEED)

    def move(self, dt: float) -> None:
        self.velocity *= 1 - PLAYER_DRAG * dt
        self.position += self.velocity * dt
        self.wrap()

    def wrap(self) -> None:
        # Uscendo da un bordo si rientra da quello opposto
        if self.position.x < -self.radius:
            self.position.x = SCREEN_WIDTH + self.radius
        elif self.position.x > SCREEN_WIDTH + self.radius:
            self.position.x = -self.radius
        if self.position.y < -self.radius:
            self.position.y = SCREEN_HEIGHT + self.radius
        elif self.position.y > SCREEN_HEIGHT + self.radius:
            self.position.y = -self.radius

    def shoot(self) -> None:
        if self.shoot_timer > 0:
            return
        self.shoot_timer = PLAYER_SHOOT_COOLDOWN_SECONDS
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        nose = self.position + forward * self.radius
        shot = Shot(nose.x, nose.y)
        shot.velocity = forward * PLAYER_SHOOT_SPEED
        play("shoot")
