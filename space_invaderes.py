"""
Space Invaders - Pygame
-----------------------
Controls:
    A / D       : move spaceship
    W or SPACE  : hold to shoot continuously
    ENTER       : start / restart
    ESC         : quit

Features:
    - Spaceship player
    - Multiple enemy types
    - Enemy formations
    - Continuous shooting
    - Explosion particle effects
    - Lives and score
    - High score saved to a file
    - Levels every 100 points
    - More enemy bullets at higher levels
    - Small normal game window
"""

import math
import os
import random
import sys
import pygame

# ----------------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------------

WIDTH, HEIGHT = 700, 600
WINDOW_WIDTH, WINDOW_HEIGHT = 900, 700
FPS = 60

PLAYER_SPEED = 6
PLAYER_BULLET_SPEED = -9
ENEMY_BULLET_SPEED = 2

# Player can have this many bullets on screen at once.
MAX_PLAYER_BULLETS = 3

# Continuous-fire speed.
# Smaller number = faster shooting.
SHOOT_COOLDOWN_FRAMES = 8

# Level system:
# 0-99 points   = Level 1 = 1 enemy bullet
# 100-199       = Level 2 = 2 enemy bullets
# 200-299       = Level 3 = 3 enemy bullets
# etc.
SCORE_PER_LEVEL = 300
MAX_ENEMY_BULLETS_LEVEL = 10

ENEMY_ROWS = 5
ENEMY_COLS = 8
ENEMY_H_SPACING = 70
ENEMY_V_SPACING = 55
ENEMY_START_Y = 60

# Higher value = enemies take longer to make each movement step.
ENEMY_MOVE_INTERVAL = 1200
ENEMY_DROP = 20
ENEMY_SHOOT_CHANCE = 0.003

FAST_ENEMY_SPEED_MULTIPLIER = 1.35
SHOOTER_ENEMY_CHANCE = 0.10
GOLD_ENEMY_CHANCE = 0.10

WHITE = (255, 255, 255)
BLACK = (10, 10, 20)
GREEN = (60, 220, 90)
RED = (230, 60, 60)
YELLOW = (240, 220, 60)
ORANGE = (255, 140, 40)
GRAY = (150, 150, 150)
CYAN = (80, 220, 255)
PURPLE = (190, 100, 255)

HIGH_SCORE_FILE = "high_score.txt"

START = "start"
PLAYING = "playing"
GAME_OVER = "game_over"


# ----------------------------------------------------------------------
# BASE ENTITY
# ----------------------------------------------------------------------

class Entity(pygame.sprite.Sprite):
    """Base class shared by player, enemies and bullets."""

    def __init__(self, x, y, width, height, color):
        super().__init__()

        self.image = pygame.Surface(
            (width, height),
            pygame.SRCALPHA
        )

        self.image.fill(color)

        self.rect = self.image.get_rect(
            center=(x, y)
        )

    def update(self):
        pass


# ----------------------------------------------------------------------
# PLAYER
# ----------------------------------------------------------------------

class Player(Entity):
    """The spaceship controlled by the player."""

    def __init__(self, x, y):
        super().__init__(
            x,
            y,
            48,
            28,
            GREEN
        )

        self.lives = 3
        self._draw_ship()

    def _draw_ship(self):
        self.image.fill((0, 0, 0, 0))

        # Main spaceship body
        pygame.draw.polygon(
            self.image,
            GREEN,
            [
                (24, 1),
                (31, 12),
                (46, 25),
                (33, 25),
                (29, 21),
                (19, 21),
                (15, 25),
                (2, 25),
                (17, 12)
            ]
        )

        # Wings
        pygame.draw.polygon(
            self.image,
            CYAN,
            [
                (17, 12),
                (4, 23),
                (14, 21),
                (20, 15)
            ]
        )

        pygame.draw.polygon(
            self.image,
            CYAN,
            [
                (31, 12),
                (44, 23),
                (34, 21),
                (28, 15)
            ]
        )

        # Cockpit
        pygame.draw.polygon(
            self.image,
            WHITE,
            [
                (24, 5),
                (29, 14),
                (19, 14)
            ]
        )

        pygame.draw.polygon(
            self.image,
            (80, 180, 255),
            [
                (24, 7),
                (27, 13),
                (21, 13)
            ]
        )

        # Engine
        pygame.draw.rect(
            self.image,
            GREEN,
            (19, 19, 10, 6)
        )

        # Engine flame
        pygame.draw.polygon(
            self.image,
            YELLOW,
            [
                (20, 25),
                (28, 25),
                (24, 28)
            ]
        )

    def update(self, keys):
        if keys[pygame.K_a]:
            self.rect.x -= PLAYER_SPEED

        if keys[pygame.K_d]:
            self.rect.x += PLAYER_SPEED

        # Keep spaceship inside the game area.
        self.rect.x = max(
            0,
            min(
                WIDTH - self.rect.width,
                self.rect.x
            )
        )


# ----------------------------------------------------------------------
# ENEMY
# ----------------------------------------------------------------------

class Enemy(Entity):
    """A single enemy with a type and score value."""

    def __init__(self, x, y, enemy_type="normal"):

        self.enemy_type = enemy_type

        if enemy_type == "fast":
            color = CYAN
        elif enemy_type == "shooter":
            color = PURPLE
        elif enemy_type == "gold":
            color = YELLOW
        else:
            color = RED

        super().__init__(
            x,
            y,
            38,
            28,
            color
        )

        self.score_value = {
            "normal": 10,
            "fast": 20,
            "shooter": 30,
            "gold": 50
        }[enemy_type]

        self.speed_multiplier = (
            FAST_ENEMY_SPEED_MULTIPLIER
            if enemy_type == "fast"
            else 1.0
        )

        self._draw_enemy()

    def _draw_enemy(self):

        self.image.fill(
            (0, 0, 0, 0)
        )

        if self.enemy_type == "fast":
            color = CYAN
        elif self.enemy_type == "shooter":
            color = PURPLE
        elif self.enemy_type == "gold":
            color = YELLOW
        else:
            color = RED

        pygame.draw.rect(
            self.image,
            color,
            (7, 5, 24, 16),
            border_radius=4
        )

        pygame.draw.rect(
            self.image,
            color,
            (2, 11, 8, 8)
        )

        pygame.draw.rect(
            self.image,
            color,
            (28, 11, 8, 8)
        )

        pygame.draw.rect(
            self.image,
            color,
            (10, 19, 6, 7)
        )

        pygame.draw.rect(
            self.image,
            color,
            (22, 19, 6, 7)
        )

        pygame.draw.rect(
            self.image,
            WHITE,
            (12, 9, 5, 5)
        )

        pygame.draw.rect(
            self.image,
            WHITE,
            (21, 9, 5, 5)
        )

        # Gold enemies have darker pupils.
        if self.enemy_type == "gold":
            pygame.draw.rect(
                self.image,
                BLACK,
                (13, 10, 3, 3)
            )
            pygame.draw.rect(
                self.image,
                BLACK,
                (22, 10, 3, 3)
            )

    def move(self, dx, dy):
        self.rect.x += int(
            dx * self.speed_multiplier
        )
        self.rect.y += dy


# ----------------------------------------------------------------------
# BULLET
# ----------------------------------------------------------------------

class Bullet(Entity):
    """Projectile fired by the player or enemies."""

    def __init__(self, x, y, speed, color):

        super().__init__(
            x,
            y,
            5,
            14,
            color
        )

        self.speed = speed

    def update(self):

        self.rect.y += self.speed

        if (
            self.rect.bottom < 0
            or self.rect.top > HEIGHT
        ):
            self.kill()


# ----------------------------------------------------------------------
# EXPLOSION
# ----------------------------------------------------------------------

class Explosion:
    """Visible arcade-style explosion made from particles."""

    def __init__(self, x, y, size=1.0):

        self.x = float(x)
        self.y = float(y)

        self.age = 0
        self.duration = 32
        self.size = size

        self.particles = []

        for _ in range(22):

            angle = random.uniform(
                0,
                math.tau
            )

            speed = random.uniform(
                1.5,
                5.5
            ) * size

            self.particles.append(
                [
                    self.x,
                    self.y,
                    angle,
                    speed,
                    random.randint(2, 5)
                ]
            )

    def update(self):

        self.age += 1

        for particle in self.particles:

            particle[0] += (
                math.cos(particle[2])
                * particle[3]
            )

            particle[1] += (
                math.sin(particle[2])
                * particle[3]
            )

            particle[3] *= 0.94

    def draw(self, screen):

        progress = (
            self.age
            / self.duration
        )

        fade = max(
            0.0,
            1.0 - progress
        )

        # Bright flash
        if self.age < 7:

            flash_radius = int(
                (10 + self.age * 4)
                * self.size
            )

            pygame.draw.circle(
                screen,
                WHITE,
                (
                    int(self.x),
                    int(self.y)
                ),
                flash_radius
            )

        # Outer explosion ring
        radius = int(
            (5 + self.age * 2.2)
            * self.size
        )

        width = max(
            1,
            int(5 * fade)
        )

        pygame.draw.circle(
            screen,
            ORANGE,
            (
                int(self.x),
                int(self.y)
            ),
            radius,
            width
        )

        # Inner ring
        inner_radius = max(
            1,
            int(radius * 0.55)
        )

        pygame.draw.circle(
            screen,
            YELLOW,
            (
                int(self.x),
                int(self.y)
            ),
            inner_radius,
            max(1, width)
        )

        # Sparks
        for (
            x,
            y,
            angle,
            speed,
            particle_size
        ) in self.particles:

            radius = max(
                1,
                int(
                    particle_size * fade
                )
            )

            pygame.draw.circle(
                screen,
                YELLOW,
                (
                    int(x),
                    int(y)
                ),
                radius
            )

    def finished(self):
        return self.age >= self.duration


# ----------------------------------------------------------------------
# ENEMY FLEET
# ----------------------------------------------------------------------

class EnemyFleet:
    """Controls the entire enemy formation."""

    def __init__(self):

        self.group = pygame.sprite.Group()

        self.direction = 1

        self.last_move_time = (
            pygame.time.get_ticks()
        )

        self._spawn_grid()

    def _spawn_grid(self):

        start_x = (
            WIDTH
            - (ENEMY_COLS - 1)
            * ENEMY_H_SPACING
        ) // 2

        for row in range(ENEMY_ROWS):

            for col in range(ENEMY_COLS):

                x = (
                    start_x
                    + col * ENEMY_H_SPACING
                )

                y = (
                    ENEMY_START_Y
                    + row * ENEMY_V_SPACING
                )

                roll = random.random()

                if roll < GOLD_ENEMY_CHANCE:
                    enemy_type = "gold"

                elif (
                    roll
                    < GOLD_ENEMY_CHANCE
                    + SHOOTER_ENEMY_CHANCE
                ):
                    enemy_type = "shooter"

                elif roll < 0.45:
                    enemy_type = "fast"

                else:
                    enemy_type = "normal"

                self.group.add(
                    Enemy(
                        x,
                        y,
                        enemy_type
                    )
                )

    def update(
        self,
        bullets_group,
        max_enemy_bullets
    ):

        now = pygame.time.get_ticks()

        if (
            now - self.last_move_time
            > self._current_interval()
        ):

            self.last_move_time = now

            self._step()

        # Enemy shooting
        for enemy in self.group:

            shoot_chance = (
                ENEMY_SHOOT_CHANCE
            )

            if enemy.enemy_type == "shooter":
                shoot_chance *= 2

            elif enemy.enemy_type == "gold":
                shoot_chance *= 0.6

            if (
                len(bullets_group)
                < max_enemy_bullets
                and random.random()
                < shoot_chance
            ):

                bullets_group.add(
                    Bullet(
                        enemy.rect.centerx,
                        enemy.rect.bottom,
                        ENEMY_BULLET_SPEED,
                        YELLOW
                    )
                )

    def _current_interval(self):

        remaining = max(
            len(self.group),
            1
        )

        total = (
            ENEMY_ROWS
            * ENEMY_COLS
        )

        speed_factor = (
            remaining / total
        )

        return max(
            80,
            int(
                ENEMY_MOVE_INTERVAL
                * speed_factor
            )
        )

    def _step(self):

        edge_hit = any(
            enemy.rect.right >= WIDTH - 10
            or enemy.rect.left <= 10
            for enemy in self.group
        )

        if edge_hit:

            self.direction *= -1

            for enemy in self.group:

                enemy.move(
                    0,
                    ENEMY_DROP
                )

        else:

            for enemy in self.group:

                enemy.move(
                    10 * self.direction,
                    0
                )

    def reached_bottom(self):

        return any(
            enemy.rect.bottom
            >= HEIGHT - 80
            for enemy in self.group
        )

    def is_empty(self):
        return len(self.group) == 0


# ----------------------------------------------------------------------
# HIGH SCORE
# ----------------------------------------------------------------------

def load_high_score():

    if os.path.exists(
        HIGH_SCORE_FILE
    ):

        try:

            with open(
                HIGH_SCORE_FILE,
                "r"
            ) as file:

                return int(
                    file.read().strip()
                )

        except (
            ValueError,
            OSError
        ):

            return 0

    return 0


def save_high_score(score):

    try:

        with open(
            HIGH_SCORE_FILE,
            "w"
        ) as file:

            file.write(
                str(score)
            )

    except OSError:
        pass


# ----------------------------------------------------------------------
# TEXT
# ----------------------------------------------------------------------

def draw_text(
    surface,
    text,
    size,
    color,
    x,
    y,
    center=True
):

    font = pygame.font.SysFont(
        "consolas",
        size
    )

    rendered = font.render(
        text,
        True,
        color
    )

    rect = rendered.get_rect()

    if center:
        rect.center = (
            x,
            y
        )
    else:
        rect.topleft = (
            x,
            y
        )

    surface.blit(
        rendered,
        rect
    )


# ----------------------------------------------------------------------
# GAME
# ----------------------------------------------------------------------

class Game:

    def __init__(self):

        pygame.init()

        # Small normal window.
        self.screen = pygame.display.set_mode(
            (
                WINDOW_WIDTH,
                WINDOW_HEIGHT
            )
        )

        pygame.display.set_caption(
            "Space Invaders"
        )

        self.screen_width = (
            WINDOW_WIDTH
        )

        self.screen_height = (
            WINDOW_HEIGHT
        )

        # The game itself is still 700 x 600.
        self.game_surface = pygame.Surface(
            (
                WIDTH,
                HEIGHT
            )
        )

        self.clock = pygame.time.Clock()

        self.high_score = (
            load_high_score()
        )

        self.stars = [
            (
                random.randrange(WIDTH),
                random.randrange(HEIGHT),
                random.choice(
                    (1, 1, 1, 2)
                )
            )
            for _ in range(90)
        ]

        self.reset()

        self.state = START

    def reset(self):

        self.player = Player(
            WIDTH // 2,
            HEIGHT - 40
        )

        self.player_bullets = (
            pygame.sprite.Group()
        )

        self.enemy_bullets = (
            pygame.sprite.Group()
        )

        self.fleet = EnemyFleet()

        self.score = 0

        self.explosions = []

        self.level = 1

        # Counter used for continuous shooting.
        self.shoot_timer = (
            SHOOT_COOLDOWN_FRAMES
        )

    def _update_level(self):

        self.level = min(
            self.score
            // SCORE_PER_LEVEL
            + 1,
            MAX_ENEMY_BULLETS_LEVEL
        )

    def _max_enemy_bullets(self):

        return self.level

    def _shoot(self):

        # Don't allow an unlimited number
        # of bullets to fill the screen.
        if (
            len(self.player_bullets)
            >= MAX_PLAYER_BULLETS
        ):
            return

        self.player_bullets.add(
            Bullet(
                self.player.rect.centerx,
                self.player.rect.top,
                PLAYER_BULLET_SPEED,
                WHITE
            )
        )

    def run(self):

        while True:

            self.clock.tick(FPS)

            self._handle_events()

            if self.state == PLAYING:
                self._update()

            self._draw()

            pygame.display.flip()

    def _handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    pygame.quit()
                    sys.exit()

                if (
                    event.key == pygame.K_RETURN
                    and self.state
                    in (START, GAME_OVER)
                ):

                    self.reset()
                    self.state = PLAYING

    def _update(self):

        keys = pygame.key.get_pressed()

        # Player movement
        self.player.update(keys)

        # Continuous shooting.
        # This checks the key every frame instead of
        # waiting for a KEYDOWN event.
        if (
            keys[pygame.K_w]
            or keys[pygame.K_SPACE]
        ):

            self.shoot_timer += 1

            if (
                self.shoot_timer
                >= SHOOT_COOLDOWN_FRAMES
            ):

                self._shoot()

                self.shoot_timer = 0

        else:

            # Reset the timer when the player
            # releases the shooting key.
            self.shoot_timer = (
                SHOOT_COOLDOWN_FRAMES
            )

        # Update bullets.
        self.player_bullets.update()
        self.enemy_bullets.update()

        # Update enemies.
        self.fleet.update(
            self.enemy_bullets,
            self._max_enemy_bullets()
        )

        # Update explosions.
        for explosion in self.explosions[:]:

            explosion.update()

            if explosion.finished():

                self.explosions.remove(
                    explosion
                )

        # --------------------------------------------------------------
        # PLAYER BULLETS VS ENEMIES
        # --------------------------------------------------------------

        for bullet in list(
            self.player_bullets
        ):

            hit_enemies = (
                pygame.sprite.spritecollide(
                    bullet,
                    self.fleet.group,
                    dokill=True
                )
            )

            if hit_enemies:

                bullet.kill()

                for enemy in hit_enemies:

                    self.score += (
                        enemy.score_value
                    )

                    self._update_level()

                    explosion_size = (
                        1.5
                        if enemy.enemy_type
                        == "gold"
                        else 1.0
                    )

                    self.explosions.append(
                        Explosion(
                            enemy.rect.centerx,
                            enemy.rect.centery,
                            explosion_size
                        )
                    )

        # --------------------------------------------------------------
        # ENEMY BULLETS VS PLAYER
        # --------------------------------------------------------------

        if pygame.sprite.spritecollide(
            self.player,
            self.enemy_bullets,
            dokill=True
        ):

            self._lose_life()

        # --------------------------------------------------------------
        # ENEMIES VS PLAYER
        # --------------------------------------------------------------

        enemies_hit_player = (
            pygame.sprite.spritecollide(
                self.player,
                self.fleet.group,
                dokill=True
            )
        )

        if (
            enemies_hit_player
            or self.fleet.reached_bottom()
        ):

            self._lose_life()

        # New enemy wave.
        if self.fleet.is_empty():

            self.fleet = EnemyFleet()

        if self.player.lives <= 0:

            self._end_game()

    def _lose_life(self):

        self.player.lives -= 1

        if self.player.lives <= 0:

            self._end_game()

    def _end_game(self):

        self.state = GAME_OVER

        if self.score > self.high_score:

            self.high_score = self.score

            save_high_score(
                self.high_score
            )

    def _draw(self):

        # Draw on the 700 x 600 game surface.
        self.game_surface.fill(
            BLACK
        )

        # Stars
        for x, y, size in self.stars:

            pygame.draw.circle(
                self.game_surface,
                GRAY,
                (x, y),
                size
            )

        if self.state == START:

            draw_text(
                self.game_surface,
                " SPACE INVADERS ",
                48,
                GREEN,
                WIDTH // 2,
                HEIGHT // 2 - 60
            )

            draw_text(
                self.game_surface,
                "Press ENTER to start",
                26,
                WHITE,
                WIDTH // 2,
                HEIGHT // 2
            )

            draw_text(
                self.game_surface,
                "A / D = Move     W = Hold to Shoot",
                20,
                GRAY,
                WIDTH // 2,
                HEIGHT // 2 + 40
            )

            draw_text(
                self.game_surface,
                f"High Score: {self.high_score}",
                20,
                YELLOW,
                WIDTH // 2,
                HEIGHT // 2 + 80
            )

        elif self.state == PLAYING:

            # Enemies
            self.fleet.group.draw(
                self.game_surface
            )

            # Explosions
            for explosion in self.explosions:

                explosion.draw(
                    self.game_surface
                )

            # Bullets
            self.player_bullets.draw(
                self.game_surface
            )

            self.enemy_bullets.draw(
                self.game_surface
            )

            # Player
            self.game_surface.blit(
                self.player.image,
                self.player.rect
            )

            # HUD
            draw_text(
                self.game_surface,
                f"SCORE  {self.score}",
                22,
                CYAN,
                15,
                12,
                center=False
            )

            draw_text(
                self.game_surface,
                f"LEVEL  {self.level}",
                22,
                YELLOW,
                WIDTH // 2,
                12
            )

            draw_text(
                self.game_surface,
                f"LIVES  {self.player.lives}",
                22,
                GREEN,
                WIDTH - 125,
                12,
                center=False
            )

        elif self.state == GAME_OVER:

            draw_text(
                self.game_surface,
                "GAME OVER",
                52,
                RED,
                WIDTH // 2,
                HEIGHT // 2 - 60
            )

            draw_text(
                self.game_surface,
                f"Score: {self.score}",
                28,
                WHITE,
                WIDTH // 2,
                HEIGHT // 2 - 10
            )

            draw_text(
                self.game_surface,
                f"High Score: {self.high_score}",
                24,
                YELLOW,
                WIDTH // 2,
                HEIGHT // 2 + 25
            )

            draw_text(
                self.game_surface,
                "Press ENTER to play again",
                22,
                GRAY,
                WIDTH // 2,
                HEIGHT // 2 + 65
            )

        # Scale the 700 x 600 game to the smaller window.
        scaled_surface = pygame.transform.smoothscale(
            self.game_surface,
            (
                self.screen_width,
                self.screen_height
            )
        )

        self.screen.blit(
            scaled_surface,
            (0, 0)
        )


if __name__ == "__main__":
    Game().run()
