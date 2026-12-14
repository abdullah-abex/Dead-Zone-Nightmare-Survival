import math

import pygame

from settings import *


class Player:
    def __init__(self):
        self.rect = pygame.Rect(
            2 * TILE_SIZE + 7,
            2 * TILE_SIZE + 7,
            PLAYER_SIZE,
            PLAYER_SIZE
        )

        self.health = PLAYER_HEALTH
        self.ammo = STARTING_AMMO
        self.score = 0
        self.speed = PLAYER_SPEED

        self.facing = pygame.Vector2(1, 0)

        # Animation
        self.anim_time = 0
        self.is_moving = False

    # --------------------------------
    # MOVEMENT
    # --------------------------------

    def movement(self, m):
        k = pygame.key.get_pressed()

        dx = (
            int(k[pygame.K_d]) - int(k[pygame.K_a])
        ) * self.speed

        dy = (
            int(k[pygame.K_s]) - int(k[pygame.K_w])
        ) * self.speed

        self.is_moving = bool(dx or dy)

        if self.is_moving:
            self.facing = pygame.Vector2(dx, dy).normalize()
            self.anim_time += 0.22
        else:
            self.anim_time = 0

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

    # --------------------------------
    # COLLISION
    # --------------------------------

    def resolve(self, m, dx, dy):
        for w in m.obstacles:
            if self.rect.colliderect(w):
                if dx > 0:
                    self.rect.right = w.left
                elif dx < 0:
                    self.rect.left = w.right

                if dy > 0:
                    self.rect.bottom = w.top
                elif dy < 0:
                    self.rect.top = w.bottom

    # --------------------------------
    # DRAW HELPERS
    # --------------------------------

    def draw_limb(self, surface, color, start, end, width):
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

    # --------------------------------
    # DRAW PLAYER
    # --------------------------------

    def draw(self, screen):
        # Direction vectors
        forward = self.facing.normalize()

        side = pygame.Vector2(
            -forward.y,
            forward.x
        )

        center = pygame.Vector2(self.rect.center)

        # Walking animation
        swing = 0

        if self.is_moving:
            swing = math.sin(self.anim_time) * 2.5

        # Character proportions
        body_center = center
        head_center = center - forward * 7

        # --------------------------------
        # SHADOW
        # --------------------------------

        shadow_rect = pygame.Rect(
            self.rect.centerx - 17,
            self.rect.centery + 10,
            34,
            13
        )

        pygame.draw.ellipse(
            screen,
            (8, 10, 10),
            shadow_rect
        )

        # --------------------------------
        # BACKPACK
        # --------------------------------

        backpack_center = body_center - forward * 2

        backpack_rect = pygame.Rect(0, 0, 15, 19)

        backpack_rect.center = (
            round(backpack_center.x),
            round(backpack_center.y)
        )

        pygame.draw.rect(
            screen,
            (37, 48, 39),
            backpack_rect,
            border_radius=5
        )

        pygame.draw.rect(
            screen,
            (76, 83, 61),
            backpack_rect,
            1,
            border_radius=5
        )

        # Backpack straps
        for offset in [-5, 5]:
            point = body_center + side * offset

            pygame.draw.circle(
                screen,
                (102, 94, 68),
                (round(point.x), round(point.y)),
                2
            )

        # --------------------------------
        # LEGS
        # --------------------------------

        leg_color = (35, 43, 37)

        for direction in [-1, 1]:
            leg_offset = direction * (5 + swing)

            leg_start = body_center + side * leg_offset

            leg_end = (
                body_center
                + side * (leg_offset * 1.3)
                + forward * 9
            )

            self.draw_limb(
                screen,
                leg_color,
                (round(leg_start.x), round(leg_start.y)),
                (round(leg_end.x), round(leg_end.y)),
                6
            )

            # Boots
            pygame.draw.circle(
                screen,
                (19, 22, 20),
                (round(leg_end.x), round(leg_end.y)),
                4
            )

        # --------------------------------
        # MAIN BODY
        # --------------------------------

        body_points = []

        for f, s in [
            (-6, -7),
            (7, -7),
            (11, 0),
            (7, 7),
            (-6, 7),
            (-9, 0)
        ]:
            point = body_center + forward * f + side * s

            body_points.append(
                (round(point.x), round(point.y))
            )

        pygame.draw.polygon(
            screen,
            (39, 61, 47),
            body_points
        )

        pygame.draw.polygon(
            screen,
            (93, 103, 70),
            body_points,
            1
        )

        # --------------------------------
        # TACTICAL VEST
        # --------------------------------

        vest_center = body_center + forward * 1
        vest_points = []

        for f, s in [
            (-4, -5),
            (5, -5),
            (8, 0),
            (5, 5),
            (-4, 5),
            (-6, 0)
        ]:
            point = vest_center + forward * f + side * s

            vest_points.append(
                (round(point.x), round(point.y))
            )

        pygame.draw.polygon(
            screen,
            (74, 73, 53),
            vest_points
        )

        # Vest equipment pockets
        for offset in [-3, 3]:
            pocket = vest_center + side * offset

            pygame.draw.circle(
                screen,
                (39, 43, 33),
                (round(pocket.x), round(pocket.y)),
                2
            )

        # --------------------------------
        # ARMS
        # --------------------------------

        arm_color = (42, 55, 41)

        left_arm = body_center + side * 9
        right_arm = body_center - side * 9
        weapon_grip = body_center + forward * 11

        self.draw_limb(
            screen,
            arm_color,
            (round(left_arm.x), round(left_arm.y)),
            (round(weapon_grip.x), round(weapon_grip.y)),
            5
        )

        self.draw_limb(
            screen,
            arm_color,
            (round(right_arm.x), round(right_arm.y)),
            (round(weapon_grip.x), round(weapon_grip.y)),
            5
        )

        # --------------------------------
        # HEAD
        # --------------------------------

        pygame.draw.circle(
            screen,
            (167, 126, 96),
            (round(head_center.x), round(head_center.y)),
            6
        )

        # Hair
        pygame.draw.circle(
            screen,
            (36, 32, 27),
            (round(head_center.x), round(head_center.y - 3)),
            6
        )

        # Helmet
        pygame.draw.circle(
            screen,
            (64, 78, 55),
            (round(head_center.x), round(head_center.y - 3)),
            6,
            2
        )

        # --------------------------------
        # FIREARM
        # --------------------------------

        gun_start = body_center + forward * 8
        gun_end = body_center + forward * 21

        pygame.draw.line(
            screen,
            (12, 15, 15),
            (round(gun_start.x), round(gun_start.y)),
            (round(gun_end.x), round(gun_end.y)),
            5
        )

        pygame.draw.line(
            screen,
            (103, 108, 99),
            (round(gun_start.x), round(gun_start.y)),
            (round(gun_end.x), round(gun_end.y)),
            2
        )

        # Gun muzzle
        pygame.draw.circle(
            screen,
            (9, 11, 12),
            (round(gun_end.x), round(gun_end.y)),
            3
        )

        # --------------------------------
        # PLAYER OUTLINE
        # --------------------------------

        pygame.draw.circle(
            screen,
            (112, 119, 87),
            (round(body_center.x), round(body_center.y)),
            13,
            1
        )