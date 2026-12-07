import random

import pygame

from asteroid import Asteroid
from asteroidfield import AsteroidField
from constants import (
    FPS,
    MAX_FRAME_SECONDS,
    PLAYER_LIVES,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    STAR_COUNT,
)
from highscore import load_high_score, save_high_score
from logger import log_event, log_state
from particle import Particle, explode
from player import Player
from shot import Shot
from sounds import (
    is_muted,
    load_sounds,
    play,
    pre_init_sounds,
    set_thrust,
    toggle_mute,
)


def create_background() -> pygame.Surface:
    background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    for _ in range(STAR_COUNT):
        brightness = random.randint(50, 150)
        position = (random.randrange(SCREEN_WIDTH), random.randrange(SCREEN_HEIGHT))
        pygame.draw.circle(
            background, (brightness,) * 3, position, random.choice((1, 1, 2))
        )
    return background


def draw_centered(
    screen: pygame.Surface, font: pygame.font.Font, text: str, y: float
) -> None:
    image = font.render(text, True, "white")
    screen.blit(image, image.get_rect(center=(SCREEN_WIDTH / 2, y)))


def new_game(updatable: pygame.sprite.Group) -> Player:
    for sprite in updatable:
        sprite.kill()
    AsteroidField()
    return Player(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)


def main():
    pre_init_sounds()
    pygame.init()
    load_sounds()
    pygame.display.set_caption("Asteroids")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)
    big_font = pygame.font.Font(None, 96)
    background = create_background()

    asteroids = pygame.sprite.Group()
    updatable = pygame.sprite.Group()
    drawable = pygame.sprite.Group()
    shots = pygame.sprite.Group()

    Asteroid.containers = (asteroids, updatable, drawable)
    AsteroidField.containers = updatable
    Player.containers = (updatable, drawable)
    Shot.containers = (shots, updatable, drawable)
    Particle.containers = (updatable, drawable)

    player = new_game(updatable)
    score = 0
    lives = PLAYER_LIVES
    high_score = load_high_score()
    paused = False
    dt = 0.0

    running = True
    while running:
        log_state()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.WINDOWFOCUSLOST and lives > 0:
                paused = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_m:
                    toggle_mute()
                if event.key == pygame.K_p and lives > 0:
                    paused = not paused
                if event.key == pygame.K_RETURN and lives == 0:
                    player = new_game(updatable)
                    score = 0
                    lives = PLAYER_LIVES

        if not paused:
            updatable.update(dt)

            for asteroid in asteroids:
                for shot in shots:
                    if asteroid.collides_with(shot):
                        log_event("asteroid_shot")
                        score += asteroid.score
                        shot.kill()
                        asteroid.split()
                        break  # un asteroide può essere colpito una volta sola

                if (
                    asteroid.alive()
                    and player.alive()
                    and not player.is_invulnerable()
                    and asteroid.collides_with(player)
                ):
                    log_event("player_hit")
                    lives -= 1
                    play("player_hit")
                    explode(player.position, 40, "orange")
                    asteroid.split()
                    if lives > 0:
                        player.respawn()
                    else:
                        player.kill()
                        play("game_over")

            if lives == 0 and score > high_score:
                high_score = score
                save_high_score(high_score)

        set_thrust(player.alive() and player.thrusting and not paused)

        screen.blit(background, (0, 0))
        for obj in drawable:
            obj.draw(screen)

        screen.blit(font.render(f"Punti: {score}", True, "white"), (20, 20))
        screen.blit(font.render(f"Vite: {lives}", True, "white"), (20, 52))
        record = font.render(f"Record: {max(score, high_score)}", True, "white")
        screen.blit(record, record.get_rect(topright=(SCREEN_WIDTH - 20, 20)))

        if is_muted():
            muted = font.render("Audio off (M)", True, "gray")
            screen.blit(muted, muted.get_rect(topright=(SCREEN_WIDTH - 20, 52)))

        if lives == 0:
            draw_centered(screen, big_font, "GAME OVER", SCREEN_HEIGHT / 2 - 40)
            draw_centered(
                screen,
                font,
                "INVIO per rigiocare, ESC per uscire",
                SCREEN_HEIGHT / 2 + 30,
            )
        elif paused:
            draw_centered(screen, big_font, "PAUSA", SCREEN_HEIGHT / 2 - 40)
            draw_centered(screen, font, "P per continuare", SCREEN_HEIGHT / 2 + 30)
        pygame.display.flip()

        # Limita dt: dopo un blocco della finestra gli oggetti non devono "saltare"
        dt = min(clock.tick(FPS) / 1000, MAX_FRAME_SECONDS)

    # Uscendo a metà partita il record non deve andare perso
    if score > high_score:
        save_high_score(score)


if __name__ == "__main__":
    try:
        main()
    finally:
        pygame.quit()
