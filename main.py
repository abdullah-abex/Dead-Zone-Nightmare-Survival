import pygame
import sys
import math

from settings import *
from game_map import GameMap
from player import Player
from zombies import Zombie
from audio import AudioManager
from menu import GameMenu


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT))

    pygame.display.set_caption(
        "DEAD ZONE: NIGHTMARE SURVIVAL")

    clock = pygame.time.Clock()

    font = pygame.font.Font(None, 22)
    small = pygame.font.Font(None, 18)
    big = pygame.font.Font(None, 52)

    # Menu system
    menu = GameMenu()
    started = False
    paused = False

    # Audio system
    audio = AudioManager()
    audio.start_ambience()

    m = GameMap()
    p = Player()

    battery = m.cell_center((7, 5))
    radio = m.cell_center((12, 8))
    keycard = m.cell_center((18, 8))
    exit_pos = m.cell_center((23, 15))

    got_battery = False
    radio_on = False
    got_key = False

    pickups= [
        { "pos": m.cell_center((4, 9)),
            "type": "ammo"},
        {"pos": m.cell_center((9, 5)),
            "type": "health"},
        {"pos": m.cell_center((16, 12)),
            "type": "ammo"},
        {"pos": m.cell_center((21, 9)),
            "type": "health"}
]

    names=[
        "Abdullah",
        "Salim",
        "Hashim",
        "Zeeshan"]

    spawns=[
        (22, 2),
        (22, 12),
        (16, 12),
        (22, 7)]

    zombies = []
    bullets = []

    # Combat visual effects
    particles = []
    muzzle_flash_until = 0
    muzzle_flash_pos = pygame.Vector2(0, 0)

    wave = 0
    delay = 0
    waiting = False

    flashlight = True
    ai_info = True

    over = False
    win = False
    running = True

    last_shot = 0

    # Player damage feedback
    damage_flash_until = 0
    screen_shake_until = 0
    screen_shake_strength = 0
    damage_indicator_until = 0

    # --------------------------------
    # SPAWN ZOMBIE
    # --------------------------------

    def spawn(i):
        cell = spawns[i]

        if not m.is_walkable(cell):
            free = [
                (x, y)
                for y in range(1, m.rows - 1)
                for x in range(1, m.cols - 1)
                if m.is_walkable((x, y))
            ]

            cell = max(
                free,
                key=lambda c: math.dist(
                    m.cell_center(c),
                    p.rect.center
                )
            )

        cx, cy = m.cell_center(cell)

        z = Zombie(
            cx - ZOMBIE_SIZE // 2,
            cy - ZOMBIE_SIZE // 2,
            names[i],
            difficulty_level=i + 1
        )

        print(
            "Spawned:",
            z.name,
            "| Algorithm:",
            z.algorithm,
            "| Health:",
            z.health,
            "| Speed:",
            z.speed
        )

        # Different sound for final boss
        if z.name == "Zeeshan":
            audio.play_boss_growl()
        else:
            audio.play_growl()

        return z

    # --------------------------------
    # COMBAT VISUAL EFFECT HELPERS
    # --------------------------------

    def add_burst(
        position,
        color,
        count=8,
        speed=3.0,
        size=3
    ):
        for i in range(count):
            direction = pygame.Vector2(1, 0).rotate(
                pygame.time.get_ticks() % 360
                + len(particles) * 47
                + i * (360 / max(1, count))
            )

            velocity = direction * (
                speed * (0.45 + (i % 4) * 0.18)
            )

            particles.append({
                "pos": pygame.Vector2(position),
                "vel": velocity,
                "life": 22 + (i % 9),
                "max_life": 22 + (i % 9),
                "color": color,
                "size": max(1, size - (i % 2))
            })

    def update_particles():
        for particle in particles[:]:
            particle["pos"] += particle["vel"]
            particle["vel"] *= 0.91
            particle["life"] -= 1

            if particle["life"] <= 0:
                particles.remove(particle)

    def draw_particles():
        for particle in particles:
            fade = max(
                0.15,
                particle["life"] / particle["max_life"]
            )

            color = tuple(
                max(
                    0,
                    min(255, int(channel * fade))
                )
                for channel in particle["color"]
            )

            pygame.draw.circle(
                screen,
                color,
                (
                    int(particle["pos"].x),
                    int(particle["pos"].y)
                ),
                particle["size"]
            )

    # --------------------------------
    # ADVANCED HORROR LIGHTING
    # --------------------------------

    def draw_horror_lighting():
        if not flashlight:
            return

        now_ms = pygame.time.get_ticks()

        # Slight irregular flickering
        flicker = (
            math.sin(now_ms * 0.009) * 5
            + math.sin(now_ms * 0.027) * 3
        )

        darkness_alpha = max(
            175,
            min(205, int(192 + flicker))
        )

        player_center = pygame.Vector2(p.rect.center)
        facing = pygame.Vector2(p.facing)

        if facing.length_squared() == 0:
            facing = pygame.Vector2(1, 0)
        else:
            facing = facing.normalize()

        # Drifting atmospheric fog
        fog = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        for i in range(5):
            fog_x = (
                (i * 245 + now_ms * (0.012 + i * 0.002))
                % (SCREEN_WIDTH + 260)
            ) - 130

            fog_y = (
                SCREEN_HEIGHT * (0.22 + (i % 3) * 0.25)
                + math.sin(now_ms * 0.0007 + i) * 28
            )

            fog_width = 170 + (i % 3) * 55
            fog_height = 28 + (i % 2) * 18

            pygame.draw.ellipse(
                fog,
                (145, 155, 160, 13 + (i % 3) * 4),
                (
                    int(fog_x),
                    int(fog_y),
                    fog_width,
                    fog_height
                )
            )

        screen.blit(fog, (0, 0))

        # Darkness overlay
        dark = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        dark.fill((2, 4, 8, darkness_alpha))

        # Clear area around player
        pygame.draw.circle(
            dark,
            (0, 0, 0, 0),
            (
                int(player_center.x),
                int(player_center.y)
            ),
            72
        )

        # Directional flashlight cone
        facing_angle = math.atan2(
            facing.y,
            facing.x
        )

        cone_length = 335
        cone_half_angle = math.radians(34)

        cone_points = [
            (
                int(player_center.x),
                int(player_center.y)
            )
        ]

        steps = 28

        for step in range(steps + 1):
            angle = (
                facing_angle
                - cone_half_angle
                + (2 * cone_half_angle * step / steps)
            )

            point = (
                player_center.x + math.cos(angle) * cone_length,
                player_center.y + math.sin(angle) * cone_length
            )

            cone_points.append(
                (
                    int(point[0]),
                    int(point[1])
                )
            )

        pygame.draw.polygon(
            dark,
            (0, 0, 0, 0),
            cone_points
        )

        # Brighter centre of flashlight
        beam = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        beam_points = [
            (
                int(player_center.x),
                int(player_center.y)
            )
        ]

        narrow_angle = math.radians(13)
        beam_length = 260

        for step in range(21):
            angle = (
                facing_angle
                - narrow_angle
                + (2 * narrow_angle * step / 20)
            )

            beam_points.append((
                int(
                    player_center.x
                    + math.cos(angle) * beam_length
                ),
                int(
                    player_center.y
                    + math.sin(angle) * beam_length
                )
            ))

        pygame.draw.polygon(
            beam,
            (255, 220, 155, 13),
            beam_points
        )

        screen.blit(dark, (0, 0))
        screen.blit(beam, (0, 0))

        # Screen vignette
        vignette = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        edge_size = 34

        pygame.draw.rect(
            vignette,
            (0, 0, 0, 65),
            (0, 0, SCREEN_WIDTH, edge_size)
        )

        pygame.draw.rect(
            vignette,
            (0, 0, 0, 65),
            (
                0,
                SCREEN_HEIGHT - edge_size,
                SCREEN_WIDTH,
                edge_size
            )
        )

        pygame.draw.rect(
            vignette,
            (0, 0, 0, 45),
            (0, 0, edge_size, SCREEN_HEIGHT)
        )

        pygame.draw.rect(
            vignette,
            (0, 0, 0, 45),
            (
                SCREEN_WIDTH - edge_size,
                0,
                edge_size,
                SCREEN_HEIGHT
            )
        )

        screen.blit(vignette, (0, 0))

    # --------------------------------
    # SHOOTING SYSTEM
    # --------------------------------

    def fire(auto_aim=False):
        nonlocal last_shot
        nonlocal muzzle_flash_until
        nonlocal muzzle_flash_pos

        now = pygame.time.get_ticks()

        if now - last_shot < SHOOT_COOLDOWN:
            return

        if p.ammo <= 0:
            return

        player_position = pygame.Vector2(p.rect.center)

        # SPACE: AUTO AIM
        if auto_aim:
            living_zombies = [
                z for z in zombies
                if z.health > 0
            ]

            if not living_zombies:
                return

            target = min(
                living_zombies,
                key=lambda z: math.dist(
                    player_position,
                    z.rect.center
                )
            )

            target_position = pygame.Vector2(
                target.rect.center
            )

        # LEFT CLICK: MOUSE AIM
        else:
            target_position = pygame.Vector2(
                pygame.mouse.get_pos()
            )

        direction = target_position - player_position

        if direction.length_squared() == 0:
            return

        direction = direction.normalize()
        p.facing = direction

        bullet_start = player_position + direction * 18

        bullets.append([
            bullet_start.copy(),
            direction * BULLET_SPEED
        ])

        # Muzzle flash
        muzzle_flash_pos = bullet_start + direction * 5
        muzzle_flash_until = now + 75

        add_burst(
            muzzle_flash_pos,
            (255, 185, 65),
            count=5,
            speed=2.5,
            size=3
        )

        p.ammo -= 1
        last_shot = now

        # Gunshot sound
        audio.play_gunshot()

        # Shooting creates noise
        for z in zombies:
            if z.health > 0:
                z.hear_noise(p.rect.center)


     # MAIN GAME LOOP
    while running:
        clock.tick(FPS)

        now = pygame.time.get_ticks()
        health_at_frame_start = p.health

        for e in pygame.event.get():

            if e.type == pygame.QUIT:
                running = False

            elif e.type == pygame.KEYDOWN:

                if not started:

                    if e.key == pygame.K_RETURN:
                        started = True

                    elif e.key == pygame.K_ESCAPE:
                        running = False

                elif e.key == pygame.K_ESCAPE:
                    running = False

                elif e.key == pygame.K_p and not over and not win:
                    paused = not paused

                elif (
                    e.key == pygame.K_f
                    and not paused
                    and not over
                    and not win
                ):
                    flashlight = not flashlight

                elif (
                    e.key == pygame.K_TAB
                    and not paused
                    and not over
                    and not win
                ):
                    ai_info = not ai_info

                elif (
                    e.key == pygame.K_SPACE
                    and started
                    and not paused
                    and not over
                    and not win
                ):
                    fire(auto_aim=True)

                elif e.key == pygame.K_r and (over or win):
                    audio.shutdown()
                    return main()

            # LEFT CLICK
            elif (
                e.type == pygame.MOUSEBUTTONDOWN
                and e.button == 1
                and started
                and not paused
                and not over
                and not win
            ):
                fire(auto_aim=False)

        # GAME UPDATES
        if started and not paused and not over and not win:

            # Random distant horror sounds during exploration
            audio.update()

            update_particles()
            p.movement(m)

            # PICKUPS
            for item in pickups[:]:

                if math.dist(p.rect.center, item["pos"]) < 25:

                    if item["type"] == "ammo":
                        p.ammo += 8

                    else:
                        p.health = min(
                            PLAYER_HEALTH,
                            p.health + 25
                        )

                    pickups.remove(item)
                    audio.play_pickup()

            # MISSIONS
            if (
                not got_battery
                and math.dist(p.rect.center, battery) < 28
            ):
                got_battery = True

            if (
                got_battery
                and not radio_on
                and math.dist(p.rect.center, radio) < 35
            ):
                radio_on = True
                audio.play_radio()
                delay = now + 1500

            if radio_on and wave == 0 and now >= delay:
                wave = 1
                zombies = [spawn(0)]

            # ZOMBIE AI
            for z in zombies:
                if z.health > 0:
                    z.update(p, m)

            # BULLETS
            for b in bullets[:]:
                b[0] += b[1]

                bx = int(b[0].x)
                by = int(b[0].y)

                # BULLET TRAIL
                particles.append({
                    "pos": pygame.Vector2(b[0]),
                    "vel": pygame.Vector2(0, 0),
                    "life": 7,
                    "max_life": 7,
                    "color": (190, 145, 65),
                    "size": 2
                })

                if not screen.get_rect().collidepoint(bx, by):
                    bullets.remove(b)
                    continue

                cell = (bx // TILE_SIZE, by // TILE_SIZE)

                if not m.is_walkable(cell):
                    add_burst(
                        (bx, by),
                        (170, 155, 115),
                        count=4,
                        speed=1.8,
                        size=2
                    )

                    bullets.remove(b)
                    continue

                hit = False

                for z in zombies:

                    if (
                        z.health > 0
                        and z.rect.collidepoint(bx, by)
                    ):
                        z.health -= BULLET_DAMAGE
                        hit = True

                        # BLOOD IMPACT
                        add_burst(
                            (bx, by),
                            (145, 24, 28),
                            count=9,
                            speed=2.8,
                            size=3
                        )

                        if z.health <= 0:
                            audio.play_death()

                            p.score += (
                                500 if z.name == "Zeeshan"
                                else 100
                            )

                            # ZOMBIE DEATH EFFECT
                            add_burst(
                                z.rect.center,
                                (105, 18, 22),
                                count=18 if z.name == "Zeeshan" else 12,
                                speed=4.0 if z.name == "Zeeshan" else 3.0,
                                size=4
                            )

                        break

                if hit:
                    bullets.remove(b)

            # NEXT ENCOUNTER
            if (
                wave
                and zombies
                and all(z.health <= 0 for z in zombies)
                and not waiting
            ):
                waiting = True
                delay = now + 2200

            if waiting and now >= delay:
                waiting = False

                if wave < 4:
                    wave += 1
                    zombies = [spawn(wave - 1)]

                else:
                    zombies = []

            # KEYCARD
            if (
                wave == 4
                and not zombies
                and not got_key
                and math.dist(p.rect.center, keycard) < 30
            ):
                got_key = True

            # EXTRACTION
            if (
                got_key
                and math.dist(p.rect.center, exit_pos) < 32
            ):
                if not win:
                    win = True
                    audio.play_victory()

            if p.health <= 0:
                over = True

        # PLAYER DAMAGE FEEDBACK
        if (
            started
            and not paused
            and p.health < health_at_frame_start
        ):
            damage_flash_until = now + 260
            screen_shake_until = now + 190
            screen_shake_strength = 7
            damage_indicator_until = now + 650
            audio.play_damage()

        # DRAW MAP
        m.draw(screen)

        # MISSION OBJECTS
        if not got_battery:
            pygame.draw.circle(screen, YELLOW, battery, 9)

        if got_battery and not radio_on:
            pygame.draw.circle(screen, GREEN, radio, 11)

        if wave == 4 and not zombies and not got_key:
            pygame.draw.rect(
                screen,
                YELLOW,
                (
                    keycard[0] - 9,
                    keycard[1] - 9,
                    18,
                    18
                )
            )

        pygame.draw.rect(
            screen,
            GREEN if got_key else RED,
            (
                exit_pos[0] - 16,
                exit_pos[1] - 16,
                32,
                32
            ),
            3
        )

        # PICKUPS
        for item in pickups:
            color = (
                YELLOW
                if item["type"] == "ammo"
                else GREEN
            )

            pygame.draw.circle(
                screen,
                color,
                item["pos"],
                7
            )

        # PLAYER
        p.draw(screen)

        # ZOMBIES
        for z in zombies:
            if z.health > 0:
                z.draw(screen, font)

        # BULLETS
        for b in bullets:
            pygame.draw.circle(
                screen,
                YELLOW,
                (int(b[0].x), int(b[0].y)),
                4
            )

        # ADVANCED FLASHLIGHT AND HORROR LIGHTING
        draw_horror_lighting()

        # COMBAT EFFECTS
        draw_particles()

        if pygame.time.get_ticks() < muzzle_flash_until:
            flash_direction = p.facing.normalize()
            flash_tip = muzzle_flash_pos + flash_direction * 7

            pygame.draw.line(
                screen,
                (255, 205, 95),
                (int(muzzle_flash_pos.x), int(muzzle_flash_pos.y)),
                (int(flash_tip.x), int(flash_tip.y)),
                5
            )

            pygame.draw.circle(
                screen,
                (255, 235, 160),
                (int(muzzle_flash_pos.x), int(muzzle_flash_pos.y)),
                4
            )               

        # PROFESSIONAL SURVIVAL HUD
        pygame.draw.rect(
            screen,
            (10, 14, 18),
            (0, 0, SCREEN_WIDTH, 82)
        )

        pygame.draw.line(
            screen,
            (105, 35, 35),
            (0, 81),
            (SCREEN_WIDTH, 81),
            2
        )

        # HEALTH PANEL
        health_x = 18
        health_y = 10
        health_width = 175
        health_height = 16

        health_max = max(1, PLAYER_HEALTH)

        health_percent = max(
            0,
            min(1, p.health / health_max)
        )

        if health_percent > 0.5:
            health_color = (55, 190, 85)
        elif health_percent > 0.25:
            health_color = (225, 155, 40)
        else:
            health_color = (220, 45, 45)

        screen.blit(
            small.render(
                "PLAYER HEALTH",
                True,
                (210, 210, 210)
            ),
            (health_x, health_y)
        )

        pygame.draw.rect(
            screen,
            (45, 45, 45),
            (
                health_x,
                health_y + 20,
                health_width,
                health_height
            ),
            border_radius=5
        )

        pygame.draw.rect(
            screen,
            health_color,
            (
                health_x,
                health_y + 20,
                int(health_width * health_percent),
                health_height
            ),
            border_radius=5
        )

        screen.blit(
            small.render(
                f"{max(0, p.health)}/{health_max}",
                True,
                WHITE
            ),
            (health_x + health_width + 8, health_y + 19)
        )

        # AMMO PANEL
        ammo_x = 285

        screen.blit(
            small.render(
                "AMMUNITION",
                True,
                (170, 170, 170)
            ),
            (ammo_x, 9)
        )

        screen.blit(
            font.render(
                str(p.ammo),
                True,
                (235, 190, 75)
            ),
            (ammo_x, 30)
        )

        # SCORE PANEL
        score_x = 405

        screen.blit(
            small.render(
                "SCORE",
                True,
                (170, 170, 170)
            ),
            (score_x, 9)
        )

        screen.blit(
            font.render(
                str(p.score),
                True,
                (230, 230, 230)
            ),
            (score_x, 30)
        )

        # HUNTER ENCOUNTER PROGRESS
        wave_x = 510

        screen.blit(
            small.render(
                "HUNTER ENCOUNTER",
                True,
                (170, 170, 170)
            ),
            (wave_x, 9)
        )

        for i in range(4):
            color = (
                (190, 45, 45)
                if i < wave
                else (55, 55, 55)
            )

            pygame.draw.rect(
                screen,
                color,
                (wave_x + i * 23, 35, 17, 12),
                border_radius=3
            )

        screen.blit(
            small.render(
                f"{min(wave, 4)}/4",
                True,
                WHITE
            ),
            (wave_x + 100, 31)
        )

        # CURRENT OBJECTIVE
        if not got_battery:
            objective = "Find the radio battery"
        elif not radio_on:
            objective = "Activate the emergency radio"
        elif wave < 4 or zombies:
            objective = "Defeat the four named hunters"
        elif not got_key:
            objective = "Collect the military keycard"
        else:
            objective = "Reach the extraction point"

        objective_y = 87

        pygame.draw.rect(
            screen,
            (13, 18, 22),
            (12, objective_y, SCREEN_WIDTH - 24, 36),
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            (160, 115, 35),
            (12, objective_y, 4, 36)
        )

        screen.blit(
            small.render(
                "CURRENT OBJECTIVE",
                True,
                (190, 155, 75)
            ),
            (25, objective_y + 3)
        )

        screen.blit(
            font.render(
                objective,
                True,
                (235, 235, 235)
            ),
            (190, objective_y + 7)
        )

        # AI INFORMATION PANEL
        if ai_info:
            z = next(
                (z for z in zombies if z.health > 0),
                None
            )

            if z:
                msg = (
                    f"AI HUNTER: {z.name} | "
                    f"ALGORITHM: {z.algorithm} | "
                    f"STATE: {z.state}"
                )
            else:
                msg = "AI SYSTEM: Waiting for next hunter"

            ai_text = small.render(
                msg,
                True,
                (235, 170, 75)
            )

            panel_width = min(
                ai_text.get_width() + 24,
                SCREEN_WIDTH - 30
            )

            panel_x = SCREEN_WIDTH - panel_width - 15

            pygame.draw.rect(
                screen,
                (12, 17, 22),
                (panel_x, 132, panel_width, 30),
                border_radius=5
            )

            pygame.draw.rect(
                screen,
                (190, 115, 35),
                (panel_x, 132, 4, 30)
            )

            screen.blit(
                ai_text,
                (panel_x + 12, 139)
            )

        # CONTROLS BAR
        pygame.draw.rect(
            screen,
            (8, 11, 14),
            (0, SCREEN_HEIGHT - 29, SCREEN_WIDTH, 29)
        )

        pygame.draw.line(
            screen,
            (65, 65, 65),
            (0, SCREEN_HEIGHT - 29),
            (SCREEN_WIDTH, SCREEN_HEIGHT - 29),
            1
        )

        controls_text = (
            "WASD: Move | SPACE: Auto Aim | LEFT CLICK: Shoot | "
            "F: Flashlight | TAB: AI Info | P: Pause | ESC: Quit"
        )

        screen.blit(
            small.render(
                controls_text,
                True,
                (165, 165, 165)
            ),
            (12, SCREEN_HEIGHT - 21)
        )

        # PLAYER DAMAGE SCREEN EFFECTS
        if now < damage_flash_until:
            remaining = damage_flash_until - now
            alpha = int(105 * remaining / 260)

            damage_overlay = pygame.Surface(
                (SCREEN_WIDTH, SCREEN_HEIGHT),
                pygame.SRCALPHA
            )

            border_color = (190, 15, 20, alpha)

            pygame.draw.rect(
                damage_overlay,
                border_color,
                (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
                18
            )

            pygame.draw.rect(
                damage_overlay,
                (190, 15, 20, alpha // 2),
                (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
                38
            )

            screen.blit(damage_overlay, (0, 0))

        if now < damage_indicator_until and not over:
            damage_text = small.render(
                "DAMAGE TAKEN!",
                True,
                (255, 85, 85)
            )

            screen.blit(
                damage_text,
                (
                    SCREEN_WIDTH - damage_text.get_width() - 18,
                    42
                )
            )

        # MENU SCREENS
        if not started:
            menu.draw_title_screen(screen)

        elif paused and not over and not win:
            menu.draw_pause_screen(screen)

        elif over:
            menu.draw_game_over(screen, p.score)

        elif win:
            menu.draw_victory(screen, p.score)

        # SCREEN SHAKE
        if (
            started
            and not paused
            and not over
            and not win
            and now < screen_shake_until
        ):
            remaining_ratio = (
                screen_shake_until - now
            ) / 190

            shake = screen_shake_strength * remaining_ratio

            offset_x = int(math.sin(now * 0.12) * shake)
            offset_y = int(math.cos(now * 0.15) * shake)

            frame_copy = screen.copy()
            screen.fill((0, 0, 0))

            screen.blit(
                frame_copy,
                (offset_x, offset_y)
            )

        pygame.display.flip()

    # CLEANUP
    audio.shutdown()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()