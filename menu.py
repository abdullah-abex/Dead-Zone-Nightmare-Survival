import pygame
import math
import random

from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class GameMenu:

    RED = (190, 35, 40)
    DARK_RED = (95, 15, 20)
    WHITE = (225, 225, 225)
    GREY = (145, 145, 145)
    DARK_GREY = (45, 48, 52)
    GOLD = (205, 180, 95)

    def __init__(self):
        self.title_font = pygame.font.Font(None, 100)
        self.subtitle_font = pygame.font.Font(None, 30)
        self.heading_font = pygame.font.Font(None, 58)
        self.text_font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 21)
        self.tiny_font = pygame.font.Font(None, 17)

        self.particles = []

        for _ in range(65):
            self.particles.append({
                "x": random.randint(0, SCREEN_WIDTH),
                "y": random.randint(0, SCREEN_HEIGHT),
                "speed": random.uniform(0.3, 1.1),
                "size": random.randint(1, 3),
                "alpha": random.randint(70, 160)
            })

        self.pulse_time = 0
        self.glitch_timer = 0

    # BACKGROUND
    def draw_background(self, screen):
        screen.fill((7, 9, 12))

        # Atmospheric red glow
        glow = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        glow_radius = min(
            350,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2
        )

        pygame.draw.circle(
            glow,
            (100, 8, 12, 38),
            (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2),
            glow_radius
        )

        screen.blit(glow, (0, 0))

        # Floating dust particles
        for particle in self.particles:
            particle["y"] -= particle["speed"]

            if particle["y"] < 0:
                particle["y"] = SCREEN_HEIGHT
                particle["x"] = random.randint(0, SCREEN_WIDTH)

            pygame.draw.circle(
                screen,
                (
                    particle["alpha"],
                    particle["alpha"],
                    particle["alpha"]
                ),
                (
                    int(particle["x"]),
                    int(particle["y"])
                ),
                particle["size"]
            )

        # Horizontal atmospheric lines
        for y in range(0, SCREEN_HEIGHT, 5):
            pygame.draw.line(
                screen,
                (12, 14, 17),
                (0, y),
                (SCREEN_WIDTH, y),
                1
            )

        # Dark screen edges
        edge = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            edge,
            (0, 0, 0, 120),
            (0, 0, SCREEN_WIDTH, 25)
        )

        pygame.draw.rect(
            edge,
            (0, 0, 0, 120),
            (
                0,
                SCREEN_HEIGHT - 25,
                SCREEN_WIDTH,
                25
            )
        )

        pygame.draw.rect(
            edge,
            (0, 0, 0, 85),
            (0, 0, 20, SCREEN_HEIGHT)
        )

        pygame.draw.rect(
            edge,
            (0, 0, 0, 85),
            (
                SCREEN_WIDTH - 20,
                0,
                20,
                SCREEN_HEIGHT
            )
        )

        screen.blit(edge, (0, 0))

        self.pulse_time += 0.04

    # CENTERED TEXT
    def centered_text(self, screen, text, font, color, y):
        rendered = font.render(text, True, color)

        rect = rendered.get_rect(
            center=(SCREEN_WIDTH // 2, int(y))
        )

        screen.blit(rendered, rect)

    # PANEL
    def draw_panel(self, screen, rect, border_color=None):
        if border_color is None:
            border_color = (90, 25, 30)

        panel = pygame.Surface(
            rect.size,
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            panel,
            (12, 15, 19, 235),
            panel.get_rect(),
            border_radius=8
        )

        pygame.draw.rect(
            panel,
            (*border_color, 210),
            panel.get_rect(),
            2,
            border_radius=8
        )

        screen.blit(panel, rect.topleft)

    # DECORATIVE DIVIDER
    def draw_divider(self, screen, y):
        center = SCREEN_WIDTH // 2

        pygame.draw.line(
            screen,
            (100, 30, 35),
            (center - 210, y),
            (center + 210, y),
            2
        )

        pygame.draw.circle(
            screen,
            self.RED,
            (center, y),
            4
        )

    # TITLE SCREEN
    def draw_title_screen(self, screen):
        self.draw_background(screen)

        center = SCREEN_WIDTH // 2

        pulse = int(
            175 + 55 * math.sin(self.pulse_time)
        )

        title_color = (pulse, 30, 35)

        # Title shadow
        shadow = self.title_font.render(
            "DEAD ZONE",
            True,
            (45, 5, 8)
        )

        shadow_rect = shadow.get_rect(
            center=(center + 4, 164)
        )

        screen.blit(shadow, shadow_rect)

        # Main title
        self.centered_text(
            screen,
            "DEAD ZONE",
            self.title_font,
            title_color,
            160
        )

        # Small glitch effect
        if random.random() < 0.035:
            glitch = self.subtitle_font.render(
                "DEAD ZONE",
                True,
                (255, 60, 60)
            )

            glitch_rect = glitch.get_rect(
                center=(
                    center + random.randint(-5, 5),
                    160 + random.randint(-3, 3)
                )
            )

            screen.blit(glitch, glitch_rect)

        self.centered_text(
            screen,
            "N I G H T M A R E   S U R V I V A L",
            self.subtitle_font,
            (175, 175, 175),
            215
        )

        self.draw_divider(screen, 255)

        # Story panel
        panel_width = min(580, SCREEN_WIDTH - 40)

        story_panel = pygame.Rect(
            center - panel_width // 2,
            285,
            panel_width,
            115
        )

        self.draw_panel(screen, story_panel)

        self.centered_text(
            screen,
            "THE CITY HAS FALLEN.",
            self.heading_font,
            self.WHITE,
            325
        )

        self.centered_text(
            screen,
            "SURVIVE THE NIGHT.",
            self.heading_font,
            self.RED,
            370
        )

        # Controls panel
        control_width = min(440, SCREEN_WIDTH - 40)

        control_panel = pygame.Rect(
            center - control_width // 2,
            425,
            control_width,
            170
        )

        self.draw_panel(
            screen,
            control_panel,
            (65, 65, 70)
        )

        self.centered_text(
            screen,
            "SURVIVAL CONTROLS",
            self.text_font,
            self.GOLD,
            450
        )

        controls = [
            "W A S D       MOVE",
            "LEFT CLICK    SHOOT",
            "SPACE         AUTO AIM",
            "F             FLASHLIGHT"
        ]

        start_y = 480

        for control in controls:
            self.centered_text(
                screen,
                control,
                self.small_font,
                (190, 190, 190),
                start_y
            )

            start_y += 27

        # Start prompt
        blink = int(
            175 + 75 * math.sin(self.pulse_time * 2)
        )

        self.centered_text(
            screen,
            "PRESS ENTER TO START",
            self.heading_font,
            (blink, blink, blink),
            640
        )

        self.centered_text(
            screen,
            "AI SURVIVAL SYSTEM  |  DFS  |  BFS  |  HILL CLIMBING  |  A*",
            self.tiny_font,
            (100, 105, 110),
            SCREEN_HEIGHT - 25
        )

    # PAUSE SCREEN
    def draw_pause_screen(self, screen):
        overlay = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 205))
        screen.blit(overlay, (0, 0))

        center = SCREEN_WIDTH // 2
        middle = SCREEN_HEIGHT // 2

        panel_width = min(470, SCREEN_WIDTH - 40)

        panel = pygame.Rect(
            center - panel_width // 2,
            middle - 155,
            panel_width,
            310
        )

        self.draw_panel(
            screen,
            panel,
            (120, 35, 40)
        )

        self.centered_text(
            screen,
            "GAME PAUSED",
            self.heading_font,
            self.RED,
            middle - 90
        )

        self.draw_divider(screen, middle - 45)

        self.centered_text(
            screen,
            "YOUR SURVIVAL IS ON HOLD.",
            self.text_font,
            self.WHITE,
            middle - 5
        )

        self.centered_text(
            screen,
            "PRESS P TO RESUME",
            self.text_font,
            (210, 210, 210),
            middle + 55
        )

        self.centered_text(
            screen,
            "PRESS ESC TO EXIT",
            self.small_font,
            self.GREY,
            middle + 105
        )

    # GAME OVER SCREEN
    def draw_game_over(self, screen, score=0):
        self.draw_background(screen)

        center = SCREEN_WIDTH // 2
        middle = SCREEN_HEIGHT // 2

        panel_width = min(560, SCREEN_WIDTH - 40)

        panel = pygame.Rect(
            center - panel_width // 2,
            middle - 205,
            panel_width,
            410
        )

        self.draw_panel(
            screen,
            panel,
            (145, 25, 30)
        )

        pulse = int(
            165 + 50 * math.sin(self.pulse_time * 1.5)
        )

        self.centered_text(
            screen,
            "YOU DIED",
            self.title_font,
            (pulse, 20, 25),
            middle - 135
        )

        self.draw_divider(screen, middle - 75)

        self.centered_text(
            screen,
            "THE CITY CLAIMED ANOTHER SURVIVOR.",
            self.text_font,
            (175, 175, 175),
            middle - 35
        )

        self.centered_text(
            screen,
            "FINAL SCORE",
            self.small_font,
            self.GREY,
            middle + 25
        )

        self.centered_text(
            screen,
            str(score),
            self.heading_font,
            self.WHITE,
            middle + 75
        )

        self.centered_text(
            screen,
            "PRESS R TO TRY AGAIN",
            self.text_font,
            (220, 220, 220),
            middle + 140
        )

        self.centered_text(
            screen,
            "PRESS ESC TO EXIT",
            self.small_font,
            self.GREY,
            middle + 180
        )

    # VICTORY SCREEN
    def draw_victory(self, screen, score=0):
        self.draw_background(screen)

        center = SCREEN_WIDTH // 2
        middle = SCREEN_HEIGHT // 2

        panel_width = min(560, SCREEN_WIDTH - 40)

        panel = pygame.Rect(
            center - panel_width // 2,
            middle - 205,
            panel_width,
            410
        )

        self.draw_panel(
            screen,
            panel,
            (145, 120, 55)
        )

        pulse = int(
            175 + 45 * math.sin(self.pulse_time)
        )

        self.centered_text(
            screen,
            "MISSION COMPLETE",
            self.heading_font,
            (pulse, pulse - 10, 85),
            middle - 135
        )

        self.draw_divider(screen, middle - 75)

        self.centered_text(
            screen,
            "YOU SURVIVED THE NIGHT.",
            self.heading_font,
            self.WHITE,
            middle - 30
        )

        self.centered_text(
            screen,
            "FINAL SCORE",
            self.small_font,
            self.GREY,
            middle + 35
        )

        self.centered_text(
            screen,
            str(score),
            self.heading_font,
            self.GOLD,
            middle + 85
        )

        self.centered_text(
            screen,
            "PRESS R TO PLAY AGAIN",
            self.text_font,
            (220, 220, 220),
            middle + 145
        )

        self.centered_text(
            screen,
            "PRESS ESC TO EXIT",
            self.small_font,
            self.GREY,
            middle + 185
        )