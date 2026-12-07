import pygame

from constants import SCREEN_HEIGHT, SCREEN_WIDTH


# Base class for game objects
class CircleShape(pygame.sprite.Sprite):
    containers: tuple[pygame.sprite.Group, ...]

    def __init__(self, x: float, y: float, radius: float) -> None:
        # we will be using this later
        if hasattr(self, "containers"):
            super().__init__(*self.containers)
        else:
            super().__init__()

        self.position: pygame.Vector2 = pygame.Vector2(x, y)
        self.velocity = pygame.Vector2(0, 0)
        self.radius = radius

    def draw(self, screen: pygame.Surface) -> None:
        # must override
        pass

    def update(self, dt: float) -> None:
        # must override
        pass

    def is_off_screen(self, margin: float) -> bool:
        return not (
            -margin <= self.position.x <= SCREEN_WIDTH + margin
            and -margin <= self.position.y <= SCREEN_HEIGHT + margin
        )

    def collides_with(self, other):
        distance = self.position.distance_to(other.position)
        r1 = self.radius
        r2 = other.radius
        return distance <= r1 + r2
