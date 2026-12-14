import math

import pygame

from settings import *
from pathfinding import bfs, dfs, astar, hill_climbing


# ==========================================
# ZOMBIE CONFIGURATION
# ==========================================

DATA = {
    "Abdullah": (
        "DFS",
        130,
        1.4,
        290,
        (190, 65, 65)
    ),
    "Salim": (
        "BFS",
        170,
        1.6,
        320,
        (210, 125, 55)
    ),
    "Hashim": (
        "HILL CLIMBING",
        220,
        1.8,
        350,
        (160, 80, 190)
    ),
    "Zeeshan": (
        "A*",
        BOSS_HEALTH,
        2.2,
        450,
        (205, 35, 45)
    )
}


# ==========================================
# ZOMBIE CLASS
# ==========================================

class Zombie:

    def __init__(
        self,
        x,
        y,
        zombie_type="Abdullah",
        difficulty_level=1
    ):
        self.name = zombie_type

        (
            self.algorithm,
            base_health,
            base_speed,
            base_detection,
            self.color
        ) = DATA.get(
            zombie_type,
            DATA["Abdullah"]
        )

        # Progressive difficulty scaling
        health_multiplier = 1 + (
            difficulty_level - 1
        ) * 0.08

        speed_multiplier = 1 + (
            difficulty_level - 1
        ) * 0.04

        self.max_health = int(
            base_health * health_multiplier
        )

        self.health = self.max_health
        self.speed = base_speed * speed_multiplier

        self.detection_radius = (
            base_detection
            + (difficulty_level - 1) * 30
        )

        self.rect = pygame.Rect(
            x,
            y,
            ZOMBIE_SIZE,
            ZOMBIE_SIZE
        )

        # Pathfinding variables
        self.path = []
        self.path_index = 0
        self.repath_timer = 0

        # Combat variables
        self.last_attack = 0

        # AI state
        self.state = "PATROL"
        self.investigate_position = None
        self.last_known_position = None

        # Animation variables
        self.facing = pygame.Vector2(0, 1)
        self.anim_time = 0
        self.is_moving = False

        # Damage feedback
        self.last_draw_health = self.health
        self.hit_flash_until = 0

    # ======================================
    # SOUND DETECTION
    # ======================================

    def hear_noise(self, pos):
        self.investigate_position = pos
        self.path = []
        self.repath_timer = 0

    # ======================================
    # GRID POSITION
    # ======================================

    def cell(self, p):
        return (
            int(p[0] // TILE_SIZE),
            int(p[1] // TILE_SIZE)
        )

    # ======================================
    # AI PATHFINDING
    # ======================================

    def find_path(self, g, s, t):

        if self.algorithm == "DFS":
            return dfs(g, s, t)

        elif self.algorithm == "BFS":
            return bfs(g, s, t)

        elif self.algorithm == "HILL CLIMBING":
            path = hill_climbing(g, s, t)

            if path:
                return path

            # BFS fallback prevents Hashim from getting stuck.
            return bfs(g, s, t)

        else:
            return astar(g, s, t)

    # ======================================
    # ZOMBIE UPDATE
    # ======================================

    def update(self, player, m):
        now = pygame.time.get_ticks()

        dist = math.dist(
            self.rect.center,
            player.rect.center
        )

        self.is_moving = False

        # Detect player
        if dist <= self.detection_radius:
            self.state = "CHASE"

            self.last_known_position = (
                player.rect.center
            )

            target = player.rect.center

        elif self.investigate_position:
            self.state = "INVESTIGATE"
            target = self.investigate_position

            if math.dist(
                self.rect.center,
                target
            ) < 18:
                self.investigate_position = None
                self.path = []
                return

        elif self.last_known_position:
            self.state = "SEARCH"
            target = self.last_known_position

            if math.dist(
                self.rect.center,
                target
            ) < 22:
                self.last_known_position = None
                self.path = []
                return

        else:
            self.state = "PATROL"
            return

        # Attack player
        if dist <= ATTACK_RADIUS:

            if (
                now - self.last_attack
                >= ATTACK_COOLDOWN
            ):
                player.health -= PLAYER_DAMAGE
                self.last_attack = now

            return

        # Calculate path
        if now >= self.repath_timer:
            self.path = self.find_path(
                m.grid,
                self.cell(self.rect.center),
                self.cell(target)
            )

            self.path_index = (
                1 if len(self.path) > 1 else 0
            )

            self.repath_timer = now + 250

        if (
            not self.path
            or self.path_index >= len(self.path)
        ):
            return

        tx, ty = m.cell_center(
            self.path[self.path_index]
        )

        direction = pygame.Vector2(
            tx - self.rect.centerx,
            ty - self.rect.centery
        )

        if direction.length() < 5:
            self.path_index += 1
            return

        direction = direction.normalize()

        # Update visual direction
        self.facing = direction

        self.is_moving = True
        self.anim_time += 0.20

        dx = round(direction.x * self.speed)
        dy = round(direction.y * self.speed)

        self.rect.x += dx
        self.resolve(m, dx, 0)

        self.rect.y += dy
        self.resolve(m, 0, dy)

        self.rect.clamp_ip(
            pygame.Rect(
                0,
                0,
                SCREEN_WIDTH,
                SCREEN_HEIGHT
            )
        )

    # ======================================
    # WALL COLLISION
    # ======================================

    def resolve(self, m, dx, dy):

        for wall in m.obstacles:

            if self.rect.colliderect(wall):

                if dx > 0:
                    self.rect.right = wall.left

                elif dx < 0:
                    self.rect.left = wall.right

                if dy > 0:
                    self.rect.bottom = wall.top

                elif dy < 0:
                    self.rect.top = wall.bottom

    # ======================================
    # DRAW LIMBS
    # ======================================

    def draw_limb(
        self,
        surface,
        color,
        start,
        end,
        width
    ):
        pygame.draw.line(
            surface,
            color,
            start,
            end,
            width
        )

        pygame.draw.circle(
            surface,
            color,
            start,
            width // 2
        )

        pygame.draw.circle(
            surface,
            color,
            end,
            width // 2
        )

    # ======================================
    # DRAW ZOMBIE
    # ======================================

    def draw(self, s, font):
        boss = self.name == "Zeeshan"

        center = pygame.Vector2(self.rect.center)
        forward = self.facing.normalize()

        side = pygame.Vector2(
            -forward.y,
            forward.x
        )

        # Different zombie sizes
        if boss:
            scale = 1.65

        elif self.name == "Hashim":
            scale = 1.15

        else:
            scale = 1.0

        # Walking animation
        swing = 0

        if self.is_moving:
            swing = math.sin(self.anim_time) * 3

        # ----------------------------------
        # BOSS AURA
        # ----------------------------------

        if boss:
            pulse = math.sin(
                pygame.time.get_ticks() * 0.006
            ) * 4

            pygame.draw.circle(
                s,
                (85, 10, 18),
                self.rect.center,
                int(34 + pulse),
                4
            )

            pygame.draw.circle(
                s,
                (145, 20, 30),
                self.rect.center,
                int(27 + pulse * 0.5),
                2
            )

            pygame.draw.ellipse(
                s,
                (105, 12, 22),
                (
                    self.rect.centerx - 24,
                    self.rect.bottom - 1,
                    48,
                    12
                ),
                2
            )

        # ----------------------------------
        # SHADOW
        # ----------------------------------

        shadow = pygame.Rect(
            0,
            0,
            int(34 * scale),
            int(12 * scale)
        )

        shadow.center = (
            self.rect.centerx,
            self.rect.centery + 11
        )

        pygame.draw.ellipse(
            s,
            (8, 10, 10),
            shadow
        )

        # ----------------------------------
        # ZOMBIE LEGS
        # ----------------------------------

        leg_color = (43, 39, 34)

        for direction in [-1, 1]:
            offset = (
                direction * (5 + swing)
            ) * scale

            start = center + side * offset

            end = (
                center
                + side * (offset * 1.25)
                + forward * (10 * scale)
            )

            self.draw_limb(
                s,
                leg_color,
                (
                    round(start.x),
                    round(start.y)
                ),
                (
                    round(end.x),
                    round(end.y)
                ),
                int(5 * scale)
            )

        # ----------------------------------
        # BODY COLOURS
        # ----------------------------------

        if self.name == "Abdullah":
            body_color = (91, 48, 43)
            clothing = (53, 42, 39)
            skin = (120, 77, 63)

        elif self.name == "Salim":
            body_color = (111, 79, 49)
            clothing = (72, 58, 39)
            skin = (139, 103, 72)

        elif self.name == "Hashim":
            body_color = (94, 56, 111)
            clothing = (57, 42, 68)
            skin = (126, 83, 120)

        else:
            body_color = (116, 31, 39)
            clothing = (64, 28, 32)
            skin = (142, 66, 66)

        # ----------------------------------
        # MAIN BODY
        # ----------------------------------

        body_points = []

        for f, offset in [
            (-7, -7),
            (7, -7),
            (11, 0),
            (7, 7),
            (-7, 7),
            (-10, 0)
        ]:
            point = (
                center
                + forward * (f * scale)
                + side * (offset * scale)
            )

            body_points.append(
                (
                    round(point.x),
                    round(point.y)
                )
            )

        pygame.draw.polygon(
            s,
            body_color,
            body_points
        )

        pygame.draw.polygon(
            s,
            clothing,
            body_points,
            2
        )

        # ----------------------------------
        # TORN CLOTHING DETAILS
        # ----------------------------------

        for offset in [-4, 4]:
            point = center + side * (offset * scale)

            pygame.draw.circle(
                s,
                (35, 30, 29),
                (
                    round(point.x),
                    round(point.y)
                ),
                max(1, int(2 * scale))
            )

        # ----------------------------------
        # ARMS
        # ----------------------------------

        arm_color = clothing

        for direction in [-1, 1]:
            start = (
                center
                + side * (direction * 9 * scale)
            )

            end = (
                center
                + side * (direction * 13 * scale)
                + forward * (4 * scale)
            )

            self.draw_limb(
                s,
                arm_color,
                (
                    round(start.x),
                    round(start.y)
                ),
                (
                    round(end.x),
                    round(end.y)
                ),
                int(5 * scale)
            )

        # ----------------------------------
        # HEAD
        # ----------------------------------

        head = center - forward * (8 * scale)

        pygame.draw.circle(
            s,
            skin,
            (
                round(head.x),
                round(head.y)
            ),
            int(6 * scale)
        )

        pygame.draw.arc(
            s,
            (39, 31, 30),
            (
                round(head.x - 6 * scale),
                round(head.y - 6 * scale),
                int(12 * scale),
                int(12 * scale)
            ),
            0,
            math.pi,
            2
        )

        # ----------------------------------
        # EYES
        # ----------------------------------

        eye_offset = 3.0 * scale

        for direction in [-1, 1]:
            eye = (
                head
                + side * (direction * eye_offset)
                - forward * (1.5 * scale)
            )

            eye_color = (
                (255, 35, 20)
                if boss
                else (225, 45, 35)
            )

            pygame.draw.circle(
                s,
                eye_color,
                (
                    round(eye.x),
                    round(eye.y)
                ),
                max(2, int(2.2 * scale))
            )

        # ----------------------------------
        # BLOOD MARKS
        # ----------------------------------

        pygame.draw.circle(
            s,
            (100, 12, 14),
            (
                round(head.x + side.x * 3),
                round(head.y + side.y * 3)
            ),
            max(1, int(2 * scale))
        )

        # ----------------------------------
        # BOSS DETAILS
        # ----------------------------------

        if boss:

            pygame.draw.circle(
                s,
                (65, 15, 20),
                (
                    round(center.x),
                    round(center.y)
                ),
                18,
                2
            )

            pygame.draw.line(
                s,
                (180, 45, 45),
                (
                    round(center.x - 10),
                    round(center.y + 5)
                ),
                (
                    round(center.x + 10),
                    round(center.y + 5)
                ),
                2
            )

            # Heavy shoulder plates
            for direction in [-1, 1]:
                shoulder = (
                    center + side * (12 * scale)
                    + forward * (2 * scale)
                )

                shoulder = (
                    round(shoulder.x),
                    round(shoulder.y)
                )

                pygame.draw.circle(
                    s,
                    (45, 22, 26),
                    shoulder,
                    int(5 * scale)
                )

                pygame.draw.circle(
                    s,
                    (155, 35, 42),
                    shoulder,
                    int(5 * scale),
                    2
                )

            # Jagged boss spikes
            for direction in [-1, 1]:
                spike_base = (
                    head + side * (direction * 5 * scale)
                )

                spike_tip = (
                    spike_base - forward * (10 * scale)
                    + side * (direction * 3 * scale)
                )

                pygame.draw.line(
                    s,
                    (65, 25, 29),
                    (
                        round(spike_base.x),
                        round(spike_base.y)
                    ),
                    (
                        round(spike_tip.x),
                        round(spike_tip.y)
                    ),
                    max(2, int(4 * scale))
                )

        # ----------------------------------
        # BOSS DAMAGE FLASH
        # ----------------------------------

        if self.health < self.last_draw_health:
            self.hit_flash_until = (
                pygame.time.get_ticks() + 130
            )

        if (
            boss
            and pygame.time.get_ticks() < self.hit_flash_until
        ):
            pygame.draw.circle(
                s,
                (255, 95, 75),
                self.rect.center,
                int(29 * scale / 1.65),
                3
            )

        self.last_draw_health = self.health

        # ----------------------------------
        # STATE INDICATOR
        # ----------------------------------

        if self.state == "CHASE":
            state_color = (255, 45, 35)

        elif self.state == "INVESTIGATE":
            state_color = (255, 175, 45)

        elif self.state == "SEARCH":
            state_color = (220, 210, 75)

        else:
            state_color = (130, 130, 130)

        pygame.draw.circle(
            s,
            state_color,
            (
                self.rect.centerx,
                self.rect.top - 5
            ),
            3
        )

        # ----------------------------------
        # NAME AND ALGORITHM
        # ----------------------------------

        label = font.render(
            f"{self.name} [{self.algorithm}]",
            True,
            WHITE
        )

        s.blit(
            label,
            label.get_rect(
                center=(
                    self.rect.centerx,
                    self.rect.top - 17
                )
            )
        )

        # ----------------------------------
        # HEALTH BAR
        # ----------------------------------

        ratio = max(
            0,
            min(1, self.health / self.max_health)
        )

        width = 42 if not boss else 55
        bar_x = self.rect.centerx - width // 2
        bar_y = self.rect.bottom + 5

        pygame.draw.rect(
            s,
            (30, 12, 12),
            (
                bar_x - 1,
                bar_y - 1,
                width + 2,
                8
            )
        )

        pygame.draw.rect(
            s,
            (65, 18, 18),
            (
                bar_x,
                bar_y,
                width,
                6
            )
        )

        health_color = (
            GREEN if ratio > 0.35 else RED
        )

        pygame.draw.rect(
            s,
            health_color,
            (
                bar_x,
                bar_y,
                int(width * ratio),
                6
            )
        )

        if boss:
            pygame.draw.rect(
                s,
                (220, 65, 65),
                (
                    bar_x - 1,
                    bar_y - 1,
                    width + 2,
                    8
                ),
                1
            )

        # ----------------------------------
        # FINAL BOSS SCREEN HEALTH BAR
        # ----------------------------------

        if boss:
            bar_width = min(430, SCREEN_WIDTH - 80)
            bar_height = 16

            bar_x = (SCREEN_WIDTH - bar_width) // 2
            bar_y = 82

            ratio = max(
                0,
                min(1, self.health / self.max_health)
            )

            title_font = pygame.font.Font(None, 27)

            title = title_font.render(
                "ZEESHAN  |  FINAL HUNTER",
                True,
                (235, 75, 75)
            )

            s.blit(
                title,
                title.get_rect(
                    center=(
                        SCREEN_WIDTH // 2,
                        bar_y - 13
                    )
                )
            )

            pygame.draw.rect(
                s,
                (12, 8, 10),
                (
                    bar_x - 4,
                    bar_y - 4,
                    bar_width + 8,
                    bar_height + 8
                )
            )

            pygame.draw.rect(
                s,
                (85, 15, 22),
                (
                    bar_x,
                    bar_y,
                    bar_width,
                    bar_height
                )
            )

            fill_width = int(bar_width * ratio)

            if fill_width > 0:
                pygame.draw.rect(
                    s,
                    (190, 28, 38),
                    (
                        bar_x,
                        bar_y,
                        fill_width,
                        bar_height
                    )
                )

                pygame.draw.line(
                    s,
                    (255, 105, 95),
                    (bar_x, bar_y + 2),
                    (bar_x + fill_width, bar_y + 2),
                    2
                )

            pygame.draw.rect(
                s,
                (225, 90, 90),
                (
                    bar_x - 1,
                    bar_y - 1,
                    bar_width + 2,
                    bar_height + 2
                ),
                2
            )

            health_label = font.render(
                f"{max(0, self.health)} / {self.max_health}",
                True,
                WHITE
            )

            s.blit(
                health_label,
                health_label.get_rect(
                    center=(
                        SCREEN_WIDTH // 2,
                        bar_y + bar_height + 13
                    )
                )
            )

            # Warning flashes while the boss is chasing
            if self.state == "CHASE":
                now = pygame.time.get_ticks()

                if (now // 350) % 2 == 0:
                    warning_font = pygame.font.Font(None, 25)

                    warning = warning_font.render(
                        "WARNING: FINAL HUNTER IS PURSUING YOU",
                        True,
                        (255, 55, 45)
                    )

                    s.blit(
                        warning,
                        warning.get_rect(
                            center=(
                                SCREEN_WIDTH // 2,
                                bar_y + 48
                            )
                        )
                    )