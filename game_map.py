import random

import pygame

from settings import *


class GameMap:

    def __init__(self):
        self.cols = SCREEN_WIDTH // TILE_SIZE
        self.rows = SCREEN_HEIGHT // TILE_SIZE

        # 0 = Walkable
        # 1 = Obstacle
        self.grid = [
            [0 for _ in range(self.cols)]
            for _ in range(self.rows)
        ]

        self.obstacles = []

        # Important gameplay locations
        self.important_cells = [
            (2, 2),
            (7, 5),
            (12, 8),
            (18, 8),
            (23, 15),
            (4, 9),
            (9, 5),
            (16, 12),
            (21, 9),
            (22, 2),
            (22, 12),
            (22, 7),
            (16, 12)
        ]

        self.create_boundaries()
        self.create_roads()
        self.create_buildings()
        self.create_guaranteed_routes()
        self.clear_important_locations()
        self.update_obstacles()

        # Create visual background once.
        self.background = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        self.create_environment()

    # ==============================================
    # MAP STRUCTURE
    # ==============================================

    def create_boundaries(self):
        for x in range(self.cols):
            self.grid[0][x] = 1
            self.grid[self.rows - 1][x] = 1

        for y in range(self.rows):
            self.grid[y][0] = 1
            self.grid[y][self.cols - 1] = 1

    def create_roads(self):
        for y in [2, 8, 15]:
            for x in range(1, self.cols - 1):
                self.grid[y][x] = 0

        for x in [2, 12, 23]:
            for y in range(1, self.rows - 1):
                self.grid[y][x] = 0

    def create_buildings(self):
        # TOP LEFT BUILDINGS
        self.horizontal_wall(4, 8, 4, gaps=[6])
        self.vertical_wall(4, 5, 7, gaps=[6])
        self.vertical_wall(9, 3, 7, gaps=[5])
        self.horizontal_wall(5, 8, 7, gaps=[7])

        # TOP CENTER BUILDINGS
        self.horizontal_wall(14, 18, 4, gaps=[16])
        self.vertical_wall(14, 5, 7, gaps=[6])
        self.vertical_wall(19, 3, 7, gaps=[5])
        self.horizontal_wall(15, 18, 7, gaps=[17])

        # TOP RIGHT BUILDINGS
        self.horizontal_wall(19, 22, 5, gaps=[21])
        self.vertical_wall(21, 3, 7, gaps=[4, 6])

        # MIDDLE LEFT BUILDINGS
        self.horizontal_wall(3, 8, 10, gaps=[5, 7])
        self.vertical_wall(6, 9, 13, gaps=[11])
        self.vertical_wall(9, 9, 13, gaps=[12])

        # MIDDLE CENTER BUILDINGS
        self.horizontal_wall(13, 19, 10, gaps=[15, 18])
        self.vertical_wall(15, 9, 13, gaps=[11])
        self.vertical_wall(19, 9, 13, gaps=[12])

        # BOTTOM LEFT BUILDINGS
        self.horizontal_wall(3, 9, 13, gaps=[5, 8])
        self.vertical_wall(4, 12, 14, gaps=[13])
        self.vertical_wall(8, 12, 14, gaps=[13])

        # BOTTOM RIGHT BUILDINGS
        self.horizontal_wall(17, 22, 14, gaps=[19, 21])
        self.vertical_wall(18, 12, 14, gaps=[13])
        self.vertical_wall(21, 12, 14, gaps=[13])

        # SMALL BARRICADES AND DEBRIS BLOCKS
        small_obstacles = [
            (3, 5),
            (7, 3),
            (11, 3),
            (17, 3),
            (20, 7),
            (3, 11),
            (10, 9),
            (17, 9),
            (22, 10),
            (5, 14),
            (10, 14),
            (14, 14),
            (20, 12)
        ]

        for x, y in small_obstacles:
            self.wall(x, y)

    # ==============================================
    # WALL HELPERS
    # ==============================================

    def wall(self, x, y):
        if 0 < x < self.cols - 1 and 0 < y < self.rows - 1:
            self.grid[y][x] = 1

    def horizontal_wall(self, start, end, y, gaps=None):
        if gaps is None:
            gaps = []

        for x in range(start, end + 1):
            if x not in gaps:
                self.wall(x, y)

    def vertical_wall(self, x, start, end, gaps=None):
        if gaps is None:
            gaps = []

        for y in range(start, end + 1):
            if y not in gaps:
                self.wall(x, y)

    # ==============================================
    # GUARANTEED ROUTES
    # ==============================================

    def carve_path(self, start, end):
        x, y = start
        target_x, target_y = end

        while x != target_x:
            self.grid[y][x] = 0

            if x < target_x:
                x += 1
            else:
                x -= 1

        while y != target_y:
            self.grid[y][x] = 0

            if y < target_y:
                y += 1
            else:
                y -= 1

        self.grid[target_y][target_x] = 0

    def create_guaranteed_routes(self):
        for x, y in self.important_cells:
            if y < 8:
                road_y = 2
            elif y < 15:
                road_y = 8
            else:
                road_y = 15

            self.carve_path((x, y), (x, road_y))

    def clear_important_locations(self):
        for x, y in self.important_cells:
            if 0 <= x < self.cols and 0 <= y < self.rows:
                self.grid[y][x] = 0

    # ==============================================
    # COLLISION AND PATHFINDING SUPPORT
    # ==============================================

    def update_obstacles(self):
        self.obstacles = []

        for y in range(self.rows):
            for x in range(self.cols):
                if self.grid[y][x] == 1:
                    rect = pygame.Rect(
                        x * TILE_SIZE,
                        y * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )

                    self.obstacles.append(rect)

    def is_walkable(self, cell):
        x, y = cell

        return (
            0 <= x < self.cols
            and 0 <= y < self.rows
            and self.grid[y][x] == 0
        )

    def cell_center(self, cell):
        x, y = cell

        return (
            x * TILE_SIZE + TILE_SIZE // 2,
            y * TILE_SIZE + TILE_SIZE // 2
        )

    # ==============================================
    # VISUAL ENVIRONMENT
    # ==============================================

    def create_environment(self):
        randomizer = random.Random(10)

        self.background.fill((19, 24, 23))

        self.draw_ground()
        self.draw_sidewalks()
        self.draw_road_markings()
        self.draw_buildings()
        self.draw_roadblocks()
        self.draw_debris(randomizer)

        # Abandoned city props
        self.draw_abandoned_vehicles()
        self.draw_fences()
        self.draw_streetlights()
        self.draw_roadside_props(randomizer)

        self.draw_map_edges()

    # ==============================================
    # GROUND
    # ==============================================

    def draw_ground(self):
        randomizer = random.Random(20)

        for y in range(self.rows):
            for x in range(self.cols):
                rect = pygame.Rect(
                    x * TILE_SIZE,
                    y * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE
                )

                if self.grid[y][x] == 1:
                    continue

                is_road = (
                    y in [2, 8, 15]
                    or x in [2, 12, 23]
                )

                if is_road:
                    base = (
                        randomizer.randint(39, 47),
                        randomizer.randint(42, 49),
                        randomizer.randint(42, 47)
                    )
                else:
                    base = (
                        randomizer.randint(28, 35),
                        randomizer.randint(34, 40),
                        randomizer.randint(31, 37)
                    )

                pygame.draw.rect(
                    self.background,
                    base,
                    rect
                )

                # Surface texture
                for _ in range(3):
                    px = rect.x + randomizer.randint(3, 36)
                    py = rect.y + randomizer.randint(3, 36)

                    pygame.draw.circle(
                        self.background,
                        (22, 27, 26),
                        (px, py),
                        randomizer.randint(1, 2)
                    )

    # ==============================================
    # SIDEWALKS
    # ==============================================

    def draw_sidewalks(self):
        for y in [2, 8, 15]:
            for x in range(1, self.cols - 1):
                px = x * TILE_SIZE
                py = y * TILE_SIZE

                pygame.draw.line(
                    self.background,
                    (75, 76, 68),
                    (px, py - 12),
                    (px + TILE_SIZE, py - 12),
                    2
                )

                pygame.draw.line(
                    self.background,
                    (24, 29, 28),
                    (px, py + 12),
                    (px + TILE_SIZE, py + 12),
                    2
                )

        for x in [2, 12, 23]:
            for y in range(1, self.rows - 1):
                px = x * TILE_SIZE
                py = y * TILE_SIZE

                pygame.draw.line(
                    self.background,
                    (75, 76, 68),
                    (px - 12, py),
                    (px - 12, py + TILE_SIZE),
                    2
                )

                pygame.draw.line(
                    self.background,
                    (24, 29, 28),
                    (px + 12, py),
                    (px + 12, py + TILE_SIZE),
                    2
                )

    # ==============================================
    # ROAD MARKINGS
    # ==============================================

    def draw_road_markings(self):
        # Horizontal road markings
        for x in range(1, self.cols - 1):
            for y in [2, 8, 15]:
                px = x * TILE_SIZE + TILE_SIZE // 2
                py = y * TILE_SIZE + TILE_SIZE // 2

                if x % 2 == 0:
                    pygame.draw.line(
                        self.background,
                        (111, 104, 77),
                        (px - 8, py),
                        (px + 8, py),
                        2
                    )

        # Vertical road markings
        for y in range(1, self.rows - 1):
            for x in [2, 12, 23]:
                px = x * TILE_SIZE + TILE_SIZE // 2
                py = y * TILE_SIZE + TILE_SIZE // 2

                if y % 2 == 0:
                    pygame.draw.line(
                        self.background,
                        (111, 104, 77),
                        (px, py - 8),
                        (px, py + 8),
                        2
                    )

        # Faded road lines
        pygame.draw.line(
            self.background,
            (67, 67, 59),
            (0, 80),
            (SCREEN_WIDTH, 80),
            1
        )

        pygame.draw.line(
            self.background,
            (67, 67, 59),
            (0, 320),
            (SCREEN_WIDTH, 320),
            1
        )

    # ==============================================
    # BUILDING VISUALS
    # ==============================================

    def draw_buildings(self):
        for wall in self.obstacles:
            # Main building shadow
            shadow = wall.move(4, 5)

            pygame.draw.rect(
                self.background,
                (9, 13, 13),
                shadow
            )

            # Building exterior
            pygame.draw.rect(
                self.background,
                (30, 36, 35),
                wall
            )

            # Inner roof surface
            inner = wall.inflate(-6, -6)

            pygame.draw.rect(
                self.background,
                (66, 69, 63),
                inner
            )

            # Concrete texture
            pygame.draw.line(
                self.background,
                (91, 91, 80),
                (wall.left + 5, wall.top + 6),
                (wall.right - 5, wall.top + 6),
                2
            )

            # Dark lower edge
            pygame.draw.line(
                self.background,
                (20, 25, 24),
                (wall.left + 4, wall.bottom - 4),
                (wall.right - 4, wall.bottom - 4),
                3
            )

            # Broken concrete details
            pygame.draw.line(
                self.background,
                (42, 47, 43),
                (wall.left + 10, wall.top + 12),
                (wall.left + 17, wall.top + 18),
                1
            )

            pygame.draw.line(
                self.background,
                (43, 47, 43),
                (wall.right - 12, wall.bottom - 14),
                (wall.right - 6, wall.bottom - 8),
                1
            )

            # Small rooftop details
            pygame.draw.rect(
                self.background,
                (43, 48, 45),
                (
                    wall.centerx - 5,
                    wall.centery - 4,
                    10,
                    8
                )
            )

            # Damaged rooftop highlight
            pygame.draw.line(
                self.background,
                (104, 103, 88),
                (wall.left + 8, wall.top + 24),
                (wall.left + 17, wall.top + 19),
                1
            )

    # ==============================================
    # DEBRIS AND CRACKS
    # ==============================================

    def draw_debris(self, randomizer):
        for y in range(1, self.rows - 1):
            for x in range(1, self.cols - 1):
                if self.grid[y][x] != 0:
                    continue

                px = x * TILE_SIZE
                py = y * TILE_SIZE

                # Random concrete debris
                if randomizer.random() < 0.18:
                    for _ in range(randomizer.randint(1, 3)):
                        dx = randomizer.randint(5, 34)
                        dy = randomizer.randint(5, 34)

                        pygame.draw.circle(
                            self.background,
                            (73, 70, 61),
                            (px + dx, py + dy),
                            randomizer.randint(1, 3)
                        )

                # Cracks in the ground
                if randomizer.random() < 0.08:
                    cx = px + randomizer.randint(8, 25)
                    cy = py + randomizer.randint(8, 25)

                    pygame.draw.line(
                        self.background,
                        (18, 24, 23),
                        (cx, cy),
                        (cx + 8, cy + 5),
                        2
                    )

                    pygame.draw.line(
                        self.background,
                        (18, 24, 23),
                        (cx + 8, cy + 5),
                        (cx + 12, cy - 3),
                        1
                    )

                # Occasional dirt patches
                if randomizer.random() < 0.04:
                    pygame.draw.ellipse(
                        self.background,
                        (27, 29, 25),
                        (
                            px + 7,
                            py + 10,
                            15,
                            8
                        )
                    )

    # ==============================================
    # DARK MAP EDGES
    # ==============================================

    def draw_map_edges(self):
        edge_color = (10, 14, 14)

        pygame.draw.rect(
            self.background,
            edge_color,
            (0, 0, SCREEN_WIDTH, 4)
        )

        pygame.draw.rect(
            self.background,
            edge_color,
            (0, SCREEN_HEIGHT - 4, SCREEN_WIDTH, 4)
        )

        pygame.draw.rect(
            self.background,
            edge_color,
            (0, 0, 4, SCREEN_HEIGHT)
        )

        pygame.draw.rect(
            self.background,
            edge_color,
            (SCREEN_WIDTH - 4, 0, 4, SCREEN_HEIGHT)
        )

    # ==============================================
    # MAIN DRAW FUNCTION
    # ==============================================

    def draw(self, screen):
        screen.blit(
            self.background,
            (0, 0)
        )

    # ==============================================
    # ABANDONED VEHICLES
    # ==============================================

    def draw_car(self, x, y, angle=0, damaged=False):
        car = pygame.Surface((42, 25), pygame.SRCALPHA)

        # Ground shadow
        pygame.draw.ellipse(
            car,
            (5, 8, 8, 150),
            (3, 5, 38, 19)
        )

        # Main chassis
        body_color = (
            (48, 51, 46)
            if damaged
            else (57, 62, 57)
        )

        pygame.draw.rect(
            car,
            body_color,
            (4, 3, 34, 19),
            border_radius=6
        )

        # Hood and trunk
        pygame.draw.rect(
            car,
            (34, 39, 37),
            (7, 4, 28, 4),
            border_radius=2
        )

        pygame.draw.rect(
            car,
            (32, 37, 35),
            (7, 17, 28, 3),
            border_radius=2
        )

        # Windshields
        pygame.draw.rect(
            car,
            (19, 29, 31),
            (12, 7, 18, 4),
            border_radius=2
        )

        pygame.draw.rect(
            car,
            (17, 25, 27),
            (12, 13, 18, 3),
            border_radius=2
        )

        # Side windows
        pygame.draw.line(
            car,
            (89, 99, 94),
            (11, 6),
            (11, 18),
            1
        )

        pygame.draw.line(
            car,
            (89, 99, 94),
            (31, 6),
            (31, 18),
            1
        )

        # Wheels
        for wheel_rect in [
            (5, 2, 7, 4),
            (30, 2, 7, 4),
            (5, 19, 7, 4),
            (30, 19, 7, 4)
        ]:
            pygame.draw.rect(
                car,
                (8, 10, 10),
                wheel_rect,
                border_radius=2
            )

        # Headlights / broken rear lights
        pygame.draw.circle(
            car,
            (130, 116, 75),
            (7, 5),
            2
        )

        pygame.draw.circle(
            car,
            (110, 48, 39),
            (35, 19),
            2
        )

        if damaged:
            pygame.draw.line(
                car,
                (20, 24, 23),
                (14, 5),
                (25, 18),
                2
            )

            pygame.draw.circle(
                car,
                (12, 16, 16),
                (27, 10),
                3
            )

        rotated = pygame.transform.rotate(car, angle)
        destination = rotated.get_rect(center=(x, y))

        self.background.blit(
            rotated,
            destination
        )

    def draw_abandoned_vehicles(self):
        vehicle_cells = [
            (6, 5, 90, True),
            (16, 5, 0, False),
            (6, 11, 90, True),
            (20, 11, 0, True),
            (11, 16, 90, False)
        ]

        for cell_x, cell_y, angle, damaged in vehicle_cells:
            if not self.is_walkable((cell_x, cell_y)):
                continue

            if (cell_x, cell_y) in self.important_cells:
                continue

            center = self.cell_center((cell_x, cell_y))

            self.draw_car(
                center[0],
                center[1],
                angle,
                damaged
            )

    # ==============================================
    # BROKEN FENCES AND ROAD BARRIERS
    # ==============================================

    def draw_fences(self):
        fence_segments = [
            ((430, 205), (500, 205)),
            ((700, 445), (770, 445)),
            ((110, 525), (175, 525)),
            ((820, 245), (880, 245))
        ]

        for start, end in fence_segments:
            pygame.draw.line(
                self.background,
                (12, 16, 16),
                (start[0] + 2, start[1] + 3),
                (end[0] + 2, end[1] + 3),
                5
            )

            pygame.draw.line(
                self.background,
                (68, 73, 67),
                start,
                end,
                3
            )

            pygame.draw.line(
                self.background,
                (45, 51, 47),
                (start[0], start[1] - 7),
                (end[0], end[1] - 7),
                2
            )

            segment_length = max(
                1,
                int(
                    pygame.Vector2(
                        end[0] - start[0],
                        end[1] - start[1]
                    ).length()
                )
            )

            for offset in range(0, segment_length + 1, 14):
                direction = pygame.Vector2(
                    end[0] - start[0],
                    end[1] - start[1]
                ).normalize()

                point = (
                    int(start[0] + direction.x * offset),
                    int(start[1] + direction.y * offset)
                )

                pygame.draw.line(
                    self.background,
                    (86, 88, 78),
                    (point[0], point[1] - 8),
                    (point[0], point[1] + 4),
                    2
                )

        # A fallen section of fence
        pygame.draw.line(
            self.background,
            (56, 61, 55),
            (535, 520),
            (590, 535),
            3
        )

        pygame.draw.line(
            self.background,
            (44, 49, 45),
            (548, 516),
            (575, 540),
            2
        )

    # ==============================================
    # BROKEN STREETLIGHTS
    # ==============================================

    def draw_streetlights(self):
        lamp_positions = [
            (145, 105),
            (485, 105),
            (865, 105),
            (145, 345),
            (625, 345),
            (865, 585)
        ]

        for x, y in lamp_positions:
            # Pole shadow
            pygame.draw.line(
                self.background,
                (8, 11, 11),
                (x + 3, y + 3),
                (x + 3, y + 23),
                5
            )

            # Pole
            pygame.draw.line(
                self.background,
                (65, 68, 61),
                (x, y),
                (x, y + 22),
                3
            )

            # Bent arm
            pygame.draw.line(
                self.background,
                (65, 68, 61),
                (x, y),
                (x + 9, y - 5),
                2
            )

            # Dim lamp casing
            pygame.draw.circle(
                self.background,
                (77, 72, 52),
                (x + 10, y - 6),
                5
            )

            pygame.draw.circle(
                self.background,
                (132, 112, 65),
                (x + 10, y - 6),
                2
            )

            # Small static pool of dirty light
            glow = pygame.Surface(
                (42, 42),
                pygame.SRCALPHA
            )

            pygame.draw.circle(
                glow,
                (150, 125, 65, 13),
                (21, 21),
                20
            )

            self.background.blit(
                glow,
                (x - 11, y - 27)
            )

    # ==============================================
    # ROADSIDE OBJECTS
    # ==============================================

    def draw_roadside_props(self, randomizer):
        # Dumpsters and rubbish bins
        bin_cells = [
            (10, 5),
            (20, 9),
            (5, 12),
            (14, 12)
        ]

        for cell in bin_cells:
            if not self.is_walkable(cell):
                continue

            if cell in self.important_cells:
                continue

            x, y = self.cell_center(cell)

            pygame.draw.rect(
                self.background,
                (8, 12, 12),
                (x - 11, y - 7, 25, 17),
                border_radius=2
            )

            pygame.draw.rect(
                self.background,
                (43, 53, 48),
                (x - 13, y - 9, 25, 17),
                border_radius=2
            )

            pygame.draw.line(
                self.background,
                (83, 88, 76),
                (x - 11, y - 7),
                (x + 10, y - 7),
                2
            )

            pygame.draw.line(
                self.background,
                (24, 31, 28),
                (x - 8, y - 3),
                (x - 8, y + 5),
                1
            )

        # Scattered larger rubble piles
        rubble_cells = [
            (5, 6),
            (11, 6),
            (17, 6),
            (7, 12),
            (13, 11),
            (22, 13),
            (10, 16)
        ]

        for cell in rubble_cells:
            if not self.is_walkable(cell):
                continue

            if cell in self.important_cells:
                continue

            x, y = self.cell_center(cell)

            for _ in range(5):
                dx = randomizer.randint(-12, 12)
                dy = randomizer.randint(-8, 8)
                radius = randomizer.randint(2, 5)

                pygame.draw.polygon(
                    self.background,
                    randomizer.choice([
                        (65, 65, 57),
                        (82, 77, 65),
                        (49, 55, 50),
                        (91, 83, 68)
                    ]),
                    [
                        (x + dx - radius, y + dy),
                        (x + dx, y + dy - radius),
                        (x + dx + radius, y + dy + 1),
                        (x + dx + 1, y + dy + radius)
                    ]
                )

        # A few abandoned traffic cones
        cone_cells = [
            (8, 3),
            (14, 9),
            (19, 16)
        ]

        for cell in cone_cells:
            if not self.is_walkable(cell):
                continue

            if cell in self.important_cells:
                continue

            x, y = self.cell_center(cell)

            pygame.draw.ellipse(
                self.background,
                (12, 14, 13),
                (x - 6, y + 4, 13, 5)
            )

            pygame.draw.polygon(
                self.background,
                (119, 61, 34),
                [
                    (x, y - 7),
                    (x - 5, y + 5),
                    (x + 5, y + 5)
                ]
            )

            pygame.draw.line(
                self.background,
                (170, 119, 65),
                (x - 3, y + 1),
                (x + 3, y + 1),
                2
            )

    # ==============================================
    # DAMAGED ROADBLOCKS AND CONCRETE HURDLES
    # ==============================================

    def draw_roadblocks(self):
        roadblock_cells = [
            (3, 5),
            (7, 3),
            (11, 3),
            (17, 3),
            (20, 7),
            (3, 11),
            (10, 9),
            (17, 9),
            (22, 10),
            (5, 14),
            (10, 14),
            (14, 14),
            (20, 12)
        ]

        for cell in roadblock_cells:
            if self.is_walkable(cell):
                continue

            center_x, center_y = self.cell_center(cell)

            # Ground shadow
            pygame.draw.ellipse(
                self.background,
                (7, 9, 9),
                (center_x - 19, center_y + 9, 39, 8)
            )

            # Concrete barrier
            barrier_rect = pygame.Rect(
                center_x - 18,
                center_y - 9,
                36,
                19
            )

            pygame.draw.rect(
                self.background,
                (25, 30, 29),
                barrier_rect.move(2, 3),
                border_radius=3
            )

            pygame.draw.rect(
                self.background,
                (76, 78, 70),
                barrier_rect,
                border_radius=3
            )

            # Upper highlight
            pygame.draw.line(
                self.background,
                (119, 116, 99),
                (barrier_rect.left + 4, barrier_rect.top + 3),
                (barrier_rect.right - 4, barrier_rect.top + 3),
                2
            )

            # Dark lower edge
            pygame.draw.line(
                self.background,
                (35, 40, 37),
                (barrier_rect.left + 3, barrier_rect.bottom - 4),
                (barrier_rect.right - 3, barrier_rect.bottom - 4),
                3
            )

            # Faded hazard stripes
            for stripe_x in range(
                barrier_rect.left + 7,
                barrier_rect.right - 4,
                12
            ):
                pygame.draw.line(
                    self.background,
                    (143, 105, 55),
                    (stripe_x, barrier_rect.top + 7),
                    (stripe_x - 4, barrier_rect.bottom - 6),
                    3
                )

            # Concrete damage
            pygame.draw.circle(
                self.background,
                (39, 43, 39),
                (center_x - 10, center_y - 2),
                2
            )

            pygame.draw.line(
                self.background,
                (48, 50, 44),
                (center_x + 5, center_y - 3),
                (center_x + 10, center_y + 2),
                1
            )

            # Broken exposed rebar
            if (cell[0] + cell[1]) % 3 == 0:
                pygame.draw.line(
                    self.background,
                    (91, 75, 58),
                    (center_x - 13, center_y - 8),
                    (center_x - 18, center_y - 15),
                    2
                )

                pygame.draw.line(
                    self.background,
                    (91, 75, 58),
                    (center_x - 18, center_y - 15),
                    (center_x - 14, center_y - 17),
                    2
                )

            # Rubble beside barrier
            pygame.draw.polygon(
                self.background,
                (83, 78, 65),
                [
                    (center_x + 13, center_y + 8),
                    (center_x + 19, center_y + 5),
                    (center_x + 21, center_y + 10),
                    (center_x + 15, center_y + 12)
                ]
            )

        # Damaged metal barricades
        metal_cells = [
            (7, 3),
            (17, 3),
            (10, 9),
            (22, 10)
        ]

        for cell in metal_cells:
            if self.is_walkable(cell):
                continue

            x, y = self.cell_center(cell)

            # Shadow
            pygame.draw.line(
                self.background,
                (13, 16, 16),
                (x - 16, y - 12),
                (x + 16, y - 12),
                5
            )

            # Top metal bar
            pygame.draw.line(
                self.background,
                (91, 83, 66),
                (x - 16, y - 13),
                (x + 16, y - 13),
                2
            )

            # Supports
            pygame.draw.line(
                self.background,
                (69, 72, 64),
                (x - 13, y - 10),
                (x - 13, y + 11),
                3
            )

            pygame.draw.line(
                self.background,
                (69, 72, 64),
                (x + 13, y - 10),
                (x + 13, y + 11),
                3
            )

            # Diagonal warning stripe
            pygame.draw.line(
                self.background,
                (122, 91, 51),
                (x - 12, y - 5),
                (x + 12, y + 5),
                2
            )