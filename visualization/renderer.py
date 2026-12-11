
import pygame
from environment.constants import WALL, EXIT

SS = 4

COLORS = {
    "floor_a": (44, 52, 64),
    "floor_b": (49, 58, 71),
    "floor_line": (34, 40, 50),
    "wall_base": (62, 72, 88),
    "wall_brick": (83, 96, 115),
    "wall_light": (112, 126, 145),
    "wall_mortar": (42, 50, 63),
    "exit_dark": (20, 100, 75),
    "exit": (35, 160, 115),
    "exit_light": (100, 230, 175),
    "white": (255, 255, 255),
    "wood_dark": (90, 55, 35),
    "wood": (145, 95, 55),
    "wood_light": (190, 140, 90),
    "pants": (45, 65, 100),
    "person_dark": (35, 45, 65),
    "person": (70, 145, 210),
    "skin": (255, 205, 165),
    "pad": (75, 80, 95),
    "robot": (65, 155, 190),
    "robot_dark": (35, 90, 120),
    "robot_screen": (25, 40, 55),
    "robot_eye": (100, 240, 255),
    "red": (230, 65, 75),
    "text": (235, 240, 250),
    "panel": (25, 34, 48),
    "panel_border": (75, 105, 130)
}


class EnvironmentRenderer:

    def __init__(self, screen, environment, cell_size=40, offset_x=0, offset_y=0, coordinator=None):
        pygame.font.init()
        self.screen = screen
        self.environment = environment
        self.coordinator = coordinator
        self.cell_size = cell_size
        self.offset_x = offset_x
        self.offset_y = offset_y

        self.font_small = pygame.font.SysFont("arial", max(11, cell_size // 3), bold=True)
        self.font_title = pygame.font.SysFont("arial", 18, bold=True)
        self.font_legend = pygame.font.SysFont("arial", 15)

        self.beds = [(15, 2), (16, 2), (2, 2)]

        self.simulation_time = 0.0
        self.total_movement_cost = 0.0

        self.build_sprites()
        self.bed_patient = self.make_bed(with_patient=True)

        self.build_sprites()
        self.bed_patient = self.make_bed(with_patient=True)

    def new_surface(self):
        size = self.cell_size * SS
        return pygame.Surface((size, size), pygame.SRCALPHA), size / 40

    def finish_sprite(self, surface):
        return pygame.transform.smoothscale(
            surface,
            (self.cell_size, self.cell_size)
        )

    def points(self, scale, points):
        return [(x * scale, y * scale) for x, y in points]

    def rect(self, scale, x, y, width, height):
        return pygame.Rect(
            int(x * scale),
            int(y * scale),
            int(width * scale),
            int(height * scale)
        )

    def build_sprites(self):
        self.floor = [
            self.make_floor(COLORS["floor_a"]),
            self.make_floor(COLORS["floor_b"])
        ]

        self.wall = self.make_wall()
        self.exit = self.make_exit()
        self.obstacle = self.make_obstacle()
        self.bed = self.make_bed()
        self.person = self.make_person()
        self.robot = [
            self.make_robot(True),
            self.make_robot(False)
        ]
        self.fire = [self.make_fire(i) for i in range(4)]
        self.smoke = [self.make_smoke(i) for i in range(3)]
        self.glow = self.make_glow()

    def make_floor(self, color):
        surface = pygame.Surface((self.cell_size, self.cell_size))
        surface.fill(color)

        pygame.draw.rect(
            surface,
            COLORS["floor_line"],
            (0, 0, self.cell_size, self.cell_size),
            1
        )

        return surface

    def make_wall(self):
        surface, scale = self.new_surface()

        pygame.draw.rect(
            surface,
            COLORS["wall_base"],
            self.rect(scale, 0, 0, 40, 40)
        )

        for row in range(3):
            y = row * (40 / 3)
            offset = 0 if row % 2 == 0 else 10
            x = -offset

            while x < 40:
                bx = max(x, 0)
                width = min(x + 20, 40) - bx

                if width > 0:
                    pygame.draw.rect(
                        surface,
                        COLORS["wall_brick"],
                        self.rect(scale, bx + 1, y + 1, width - 2, 40 / 3 - 2),
                        border_radius=int(2 * scale)
                    )

                    pygame.draw.line(
                        surface,
                        COLORS["wall_light"],
                        (int((bx + 2) * scale), int((y + 2) * scale)),
                        (int((bx + width - 3) * scale), int((y + 2) * scale)),
                        int(1.5 * scale)
                    )

                x += 20

        pygame.draw.rect(
            surface,
            COLORS["wall_mortar"],
            self.rect(scale, 0, 0, 40, 40),
            int(1.5 * scale)
        )

        return self.finish_sprite(surface)

    def make_exit(self):
        surface, scale = self.new_surface()

        pygame.draw.rect(surface, COLORS["exit_dark"], self.rect(scale, 0, 0, 40, 40))
        pygame.draw.rect(surface, COLORS["exit"], self.rect(scale, 3, 3, 34, 34), border_radius=int(4 * scale))
        pygame.draw.rect(surface, COLORS["exit_light"], self.rect(scale, 3, 3, 34, 34), int(2 * scale), border_radius=int(4 * scale))
        pygame.draw.rect(surface, COLORS["white"], self.rect(scale, 9, 6, 22, 17), border_radius=int(3 * scale))
        pygame.draw.rect(surface, COLORS["exit_dark"], self.rect(scale, 11, 8, 18, 15), border_radius=int(2 * scale))

        pygame.draw.polygon(
            surface,
            COLORS["white"],
            self.points(scale, [
                (12, 15), (22, 15), (22, 11),
                (29, 16), (22, 21), (22, 17), (12, 17)
            ])
        )

        surface = self.finish_sprite(surface)

        label = self.font_small.render("EXIT", True, COLORS["white"])
        surface.blit(
            label,
            label.get_rect(center=(self.cell_size // 2, int(self.cell_size * 0.78)))
        )

        return surface

    def make_obstacle(self):
        surface, scale = self.new_surface()

        pygame.draw.ellipse(surface, (0, 0, 0, 90), self.rect(scale, 5, 31, 30, 7))
        pygame.draw.rect(surface, COLORS["wood_dark"], self.rect(scale, 5, 6, 30, 28), border_radius=int(3 * scale))
        pygame.draw.rect(surface, COLORS["wood"], self.rect(scale, 6, 7, 28, 26), border_radius=int(3 * scale))

        for y in (14, 21, 27):
            pygame.draw.line(
                surface,
                COLORS["wood_dark"],
                (int(7 * scale), int(y * scale)),
                (int(33 * scale), int(y * scale)),
                int(1.2 * scale)
            )

        pygame.draw.line(surface, COLORS["wood_light"], (int(8 * scale), int(9 * scale)), (int(32 * scale), int(31 * scale)), int(2.5 * scale))
        pygame.draw.line(surface, COLORS["wood_light"], (int(32 * scale), int(9 * scale)), (int(8 * scale), int(31 * scale)), int(2.5 * scale))
        pygame.draw.rect(surface, COLORS["wood_dark"], self.rect(scale, 5, 6, 30, 28), int(2 * scale), border_radius=int(3 * scale))

        return self.finish_sprite(surface)

    def make_bed(self, with_patient=False):
        surface, scale = self.new_surface()
        d = pygame.draw
        S = lambda v: int(v * scale)

        d.ellipse(surface, (0, 0, 0, 90), self.rect(scale, 3, 34, 34, 5))

        for wx in (7, 33):
            d.circle(surface, (35, 38, 46), (S(wx), S(36)), S(2.2))
            d.circle(surface, (120, 126, 138), (S(wx), S(36)), S(1))

        d.rect(surface, (150, 158, 172), self.rect(scale, 4, 3, 32, 33), border_radius=S(4))
        d.rect(surface, (95, 104, 120), self.rect(scale, 4, 3, 32, 33), S(1.2), border_radius=S(4))
        d.rect(surface, (88, 98, 115), self.rect(scale, 4, 3, 32, 5), border_radius=S(3))
        d.rect(surface, (238, 242, 247), self.rect(scale, 6, 8, 27, 26.5), border_radius=S(3))
        d.rect(surface, (205, 214, 226), self.rect(scale, 10, 9.5, 20, 9), border_radius=S(4))
        d.rect(surface, (255, 255, 255), self.rect(scale, 10, 9, 20, 8.5), border_radius=S(4))
        d.line(surface, (222, 229, 238), (S(14), S(13.2)), (S(26), S(13.2)), S(1))

        if with_patient:
            d.rect(surface, (120, 175, 225), self.rect(scale, 11.5, 15.5, 17, 6), border_radius=S(3))
            d.rect(surface, (80, 130, 190), self.rect(scale, 11.5, 15.5, 17, 6), S(1), border_radius=S(3))
            d.circle(surface, (255, 210, 165), (S(20), S(12.8)), S(4.6))
            d.arc(surface, (70, 50, 40), pygame.Rect(S(15.4), S(8.2), S(9.2), S(9.2)), 0.5, 2.65, S(2.2))
            d.line(surface, (90, 60, 50), (S(17.3), S(13.2)), (S(19), S(13.2)), S(1))
            d.line(surface, (90, 60, 50), (S(21), S(13.2)), (S(22.7), S(13.2)), S(1))
            d.arc(surface, (200, 120, 110), pygame.Rect(S(18.2), S(13.8), S(3.6), S(2.4)), 3.5, 5.9, S(1))

        d.rect(surface, (70, 165, 175), self.rect(scale, 6.5, 19.5, 27, 15), border_radius=S(3))
        d.rect(surface, (225, 242, 245), self.rect(scale, 6.5, 19.5, 27, 4), border_radius=S(2))
        d.line(surface, (160, 205, 212), (S(7), S(23.5)), (S(33), S(23.5)), S(1))
        d.rect(surface, (45, 125, 138), self.rect(scale, 6.5, 19.5, 27, 15), S(1), border_radius=S(3))
        d.line(surface, (45, 125, 138), (S(20), S(25)), (S(20), S(33)), S(1))

        if with_patient:
            d.line(surface, (45, 125, 138), (S(11), S(25)), (S(11), S(32)), S(1))
            d.line(surface, (45, 125, 138), (S(29), S(25)), (S(29), S(32)), S(1))
            d.ellipse(surface, (95, 190, 200), self.rect(scale, 12, 31, 6, 2.6))
            d.ellipse(surface, (95, 190, 200), self.rect(scale, 22, 31, 6, 2.6))
        else:
            d.rect(surface, (255, 255, 255), self.rect(scale, 18.2, 26, 3.6, 7.6), border_radius=S(1))
            d.rect(surface, (255, 255, 255), self.rect(scale, 16.2, 28, 7.6, 3.6), border_radius=S(1))
            d.rect(surface, (230, 70, 75), self.rect(scale, 18.8, 26.6, 2.4, 6.4))
            d.rect(surface, (230, 70, 75), self.rect(scale, 16.8, 28.6, 6.4, 2.4))

        for rx in (3.2, 35):
            d.rect(surface, (185, 192, 205), self.rect(scale, rx, 12, 1.8, 16), border_radius=S(1))

        return self.finish_sprite(surface)

    def draw_beds(self):
        occupied = set(self.environment.get_people())

        for x, y in self.beds:
            sprite = self.bed_patient if (x, y) in occupied else self.bed
            self.screen.blit(sprite, self.cell_position(x, y))

    def draw_people(self):
        bed_cells = set(self.beds)

        for x, y in self.environment.get_people():
            if (x, y) in bed_cells:
                continue

            self.screen.blit(self.person, self.cell_position(x, y))

    def make_person(self):
        surface, scale = self.new_surface()

        pygame.draw.ellipse(surface, (0, 0, 0, 90), self.rect(scale, 9, 33, 22, 6))
        pygame.draw.rect(surface, COLORS["pants"], self.rect(scale, 13, 25, 6, 9), border_radius=int(2 * scale))
        pygame.draw.rect(surface, COLORS["pants"], self.rect(scale, 21, 25, 6, 9), border_radius=int(2 * scale))

        pygame.draw.line(surface, COLORS["person_dark"], (int(11 * scale), int(18 * scale)), (int(7 * scale), int(10 * scale)), int(4 * scale))
        pygame.draw.line(surface, COLORS["person_dark"], (int(29 * scale), int(18 * scale)), (int(33 * scale), int(10 * scale)), int(4 * scale))

        pygame.draw.circle(surface, COLORS["skin"], (int(7 * scale), int(9 * scale)), int(2.6 * scale))
        pygame.draw.circle(surface, COLORS["skin"], (int(33 * scale), int(9 * scale)), int(2.6 * scale))

        pygame.draw.rect(surface, COLORS["person"], self.rect(scale, 11, 15, 18, 13), border_radius=int(5 * scale))
        pygame.draw.rect(surface, COLORS["person_dark"], self.rect(scale, 11, 15, 18, 13), int(1.5 * scale), border_radius=int(5 * scale))

        pygame.draw.circle(surface, COLORS["skin"], (int(20 * scale), int(9 * scale)), int(6 * scale))
        pygame.draw.circle(surface, COLORS["person_dark"], (int(20 * scale), int(9 * scale)), int(6 * scale), int(1.2 * scale))

        pygame.draw.circle(surface, COLORS["pants"], (int(18 * scale), int(9 * scale)), max(1, int(0.9 * scale)))
        pygame.draw.circle(surface, COLORS["pants"], (int(22 * scale), int(9 * scale)), max(1, int(0.9 * scale)))

        return self.finish_sprite(surface)

    def make_robot(self, beacon_on):
        surface, scale = self.new_surface()

        pygame.draw.ellipse(surface, COLORS["pad"], self.rect(scale, 3, 29, 34, 9))
        pygame.draw.ellipse(surface, (60, 50, 20), self.rect(scale, 3, 29, 34, 9), int(1.5 * scale))

        pygame.draw.rect(surface, (40, 40, 50), self.rect(scale, 7, 28, 8, 7), border_radius=int(3 * scale))
        pygame.draw.rect(surface, (40, 40, 50), self.rect(scale, 25, 28, 8, 7), border_radius=int(3 * scale))

        pygame.draw.rect(surface, COLORS["robot"], self.rect(scale, 8, 13, 24, 18), border_radius=int(5 * scale))
        pygame.draw.rect(surface, COLORS["robot_dark"], self.rect(scale, 8, 13, 24, 18), int(1.5 * scale), border_radius=int(5 * scale))

        pygame.draw.rect(surface, COLORS["robot_screen"], self.rect(scale, 11, 16, 18, 8), border_radius=int(3 * scale))
        pygame.draw.circle(surface, COLORS["robot_eye"], (int(16 * scale), int(20 * scale)), int(2 * scale))
        pygame.draw.circle(surface, COLORS["robot_eye"], (int(24 * scale), int(20 * scale)), int(2 * scale))

        pygame.draw.rect(surface, COLORS["white"], self.rect(scale, 18, 26, 4, 4))
        pygame.draw.rect(surface, COLORS["red"], self.rect(scale, 19, 26.5, 2, 3))
        pygame.draw.rect(surface, COLORS["red"], self.rect(scale, 18.5, 27.5, 3, 1))

        pygame.draw.line(surface, COLORS["robot_dark"], (int(20 * scale), int(13 * scale)), (int(20 * scale), int(7 * scale)), int(2 * scale))

        color = COLORS["red"] if beacon_on else (120, 40, 40)
        pygame.draw.circle(surface, color, (int(20 * scale), int(6 * scale)), int(3 * scale))

        if beacon_on:
            pygame.draw.circle(surface, (255, 150, 150), (int(19 * scale), int(5 * scale)), int(1 * scale))

        return self.finish_sprite(surface)

    def make_fire(self, frame):
        surface, scale = self.new_surface()

        sway = [0, 2, 0, -2][frame]
        tall = [0, 2, 4, 1][frame]

        pygame.draw.ellipse(surface, (110, 35, 10, 200), self.rect(scale, 7, 29, 26, 8))

        pygame.draw.polygon(
            surface,
            (240, 70, 15),
            self.points(scale, [
                (20 + sway, 3 - tall), (28, 16), (33, 26),
                (28, 34), (12, 34), (7, 26), (12, 16)
            ])
        )

        pygame.draw.polygon(
            surface,
            (255, 150, 30),
            self.points(scale, [
                (20 + sway, 11 - tall // 2), (26, 21),
                (28, 30), (24, 34), (16, 34), (12, 30), (15, 21)
            ])
        )

        pygame.draw.polygon(
            surface,
            (255, 230, 90),
            self.points(scale, [
                (20 + sway // 2, 20), (24, 28),
                (22, 33), (18, 33), (16, 28)
            ])
        )

        return self.finish_sprite(surface)

    def make_glow(self):
        size = self.cell_size * 2
        glow = pygame.Surface((size, size), pygame.SRCALPHA)

        for radius in range(size // 2, 0, -2):
            alpha = int(55 * (1 - radius / (size / 2)) ** 1.5)
            pygame.draw.circle(
                glow,
                (255, 120, 30, alpha),
                (size // 2, size // 2),
                radius
            )

        return glow

    def make_smoke(self, frame):
        surface, scale = self.new_surface()

        puffs = [
            [(13, 24, 8), (22, 17, 10), (28, 25, 7), (18, 12, 6)],
            [(12, 22, 8), (21, 19, 10), (29, 23, 7), (22, 10, 6)],
            [(14, 25, 7), (23, 15, 10), (27, 24, 8), (14, 13, 6)]
        ][frame]

        for x, y, radius in puffs:
            pygame.draw.circle(
                surface,
                (135, 142, 155, 150),
                (int(x * scale), int(y * scale)),
                int(radius * scale)
            )

            pygame.draw.circle(
                surface,
                (175, 182, 195, 90),
                (int((x - 2) * scale), int((y - 2) * scale)),
                int(radius * 0.6 * scale)
            )

        return self.finish_sprite(surface)

    def cell_position(self, x, y):
        return (
            x * self.cell_size + self.offset_x,
            y * self.cell_size + self.offset_y
        )

    def draw_hospital_signs(self):
        signs = [
            (1, 0, 5, "EMERGENCY"),
            (7, 0, 6, "ICU"),
            (14, 0, 5, "PATIENT WARD"),
            (1, 11, 9, "RECEPTION"),
            (11, 11, 8, "MEDICAL LAB")
        ]

        height = 24

        for start_x, row, room_width, label in signs:
            x = self.offset_x + start_x * self.cell_size + 3
            y = self.offset_y + row * self.cell_size + (self.cell_size - height) // 2
            width = room_width * self.cell_size - 6

            sign = pygame.Surface((width, height), pygame.SRCALPHA)

            pygame.draw.rect(sign, (20, 35, 48, 240), (0, 0, width, height), border_radius=5)
            pygame.draw.rect(sign, (80, 190, 175), (0, 0, width, height), 1, border_radius=5)
            pygame.draw.rect(sign, (230, 70, 75), (8, 6, 12, 12))
            pygame.draw.rect(sign, (20, 35, 48), (11, 3, 6, 18))

            text = self.font_legend.render(label, True, COLORS["text"])
            sign.blit(text, (27, (height - text.get_height()) // 2))

            self.screen.blit(sign, (x, y))

    def draw_grid(self):
        for y in range(self.environment.height):
            for x in range(self.environment.width):
                cell_type = self.environment.get_cell_type(x, y)
                position = self.cell_position(x, y)

                if cell_type == WALL:
                    self.screen.blit(self.wall, position)

                elif cell_type == EXIT:
                    self.screen.blit(self.exit, position)

                else:
                    self.screen.blit(
                        self.floor[(x + y) % 2],
                        position
                    )

    def draw_obstacles(self):
        for x, y in self.environment.get_obstacles():
            self.screen.blit(
                self.obstacle,
                self.cell_position(x, y)
            )

    def draw_robot_bases(self):
        for x, y in self.environment.get_robot_bases():
            px, py = self.cell_position(x, y)

            center = (
                px + self.cell_size // 2,
                py + self.cell_size // 2
            )

            pygame.draw.circle(
                self.screen,
                (115, 85, 175),
                center,
                self.cell_size // 2 - 3,
                3
            )

            pygame.draw.circle(
                self.screen,
                (175, 145, 235),
                center,
                4
            )

    def draw_robots(self):
        if self.coordinator is None:
            return

        beacon = (pygame.time.get_ticks() // 400) % 2

        for robot in self.coordinator.robots:
            x, y = robot.pos

            self.screen.blit(
                self.robot[beacon],
                self.cell_position(x, y)
            )

    def draw_smoke(self):
        time = pygame.time.get_ticks() // 500

        for x, y in self.environment.get_smoke_zones():
            sprite = self.smoke[(time + x + y) % len(self.smoke)]

            self.screen.blit(
                sprite,
                self.cell_position(x, y)
            )

    def draw_fire(self):
        time = pygame.time.get_ticks() // 120
        size = self.cell_size

        fire_zones = self.environment.get_fire_zones()

        for x, y in fire_zones:
            px, py = self.cell_position(x, y)

            self.screen.blit(
                self.glow,
                (px - size // 2, py - size // 2)
            )

        for x, y in fire_zones:
            sprite = self.fire[(time + x * 3 + y) % len(self.fire)]

            self.screen.blit(
                sprite,
                self.cell_position(x, y)
            )

    def draw_dashboard(self):
        x = self.offset_x - 260
        y = self.offset_y
        width = 240
        height = 225

        panel = pygame.Rect(x, y, width, height)

        pygame.draw.rect(self.screen, COLORS["panel"], panel, border_radius=12)
        pygame.draw.rect(self.screen, COLORS["panel_border"], panel, 2, border_radius=12)

        title = self.font_title.render("HOSPITAL STATUS", True, COLORS["text"])
        self.screen.blit(title, (x + 14, y + 12))

        pygame.draw.line(
            self.screen,
            COLORS["panel_border"],
            (x + 12, y + 43),
            (x + width - 12, y + 43),
            1
        )

        people = self.environment.get_people()
        fire_zones = self.environment.get_fire_zones()
        smoke_zones = self.environment.get_smoke_zones()

        robots = self.coordinator.robots if self.coordinator else []

        rescued = getattr(self.coordinator, "rescued", 0) if self.coordinator else 0
        rescued_count = len(rescued) if isinstance(rescued, (list, tuple, set, dict)) else rescued
        stats = [
            ("People remaining", len(people), (100, 190, 240)),
            ("People rescued", rescued_count, (100, 220, 155)),
            ("Active robots", len(robots), (100, 210, 230)),
            ("Fire zones", len(fire_zones), (245, 110, 80)),
            ("Smoke zones", len(smoke_zones), (180, 180, 195)),
            ("Simulation time", f"{self.simulation_time:.1f}s", (230, 210, 120)),
            ("Movement cost", f"{self.total_movement_cost:.1f}", (220, 170, 240))
        ]

        row_y = y + 55

        for label, value, color in stats:
            label_text = self.font_small.render(label, True, COLORS["text"])
            value_text = self.font_small.render(str(value), True, color)

            self.screen.blit(label_text, (x + 14, row_y))
            self.screen.blit(
                value_text,
                (x + width - value_text.get_width() - 14, row_y)
            )

            row_y += 23

    def draw_robot_status(self):
        x = self.offset_x - 260
        y = self.offset_y + 240
        width = 240

        robots = self.coordinator.robots if self.coordinator else []
        height = max(100, 48 * len(robots) + 45)

        panel = pygame.Rect(x, y, width, height)

        pygame.draw.rect(self.screen, COLORS["panel"], panel, border_radius=12)
        pygame.draw.rect(self.screen, COLORS["panel_border"], panel, 2, border_radius=12)

        title = self.font_title.render("ROBOT STATUS", True, COLORS["text"])
        self.screen.blit(title, (x + 14, y + 12))

        row_y = y + 43

        if not robots:
            empty = self.font_small.render("No robots available", True, COLORS["text"])
            self.screen.blit(empty, (x + 14, row_y))
            return

        for robot in robots:
            robot_name = str(getattr(robot, "robot_id", "Robot"))

            carrying = getattr(robot, "carrying", None)
            task = getattr(robot, "current_task", None)

            status = "Carrying person" if carrying else "Available"

            if task:
                status = "On mission"

            name_text = self.font_small.render(robot_name, True, (100, 210, 235))
            status_text = self.font_small.render(status, True, COLORS["text"])

            self.screen.blit(name_text, (x + 14, row_y))
            self.screen.blit(status_text, (x + 14, row_y + 19))

            row_y += 48

    def draw_legend(self):
        x = self.offset_x + self.environment.width * self.cell_size + 16
        y = self.offset_y
        width = 220
        height = 300

        panel = pygame.Rect(x, y, width, height)

        pygame.draw.rect(self.screen, COLORS["panel"], panel, border_radius=12)
        pygame.draw.rect(self.screen, COLORS["panel_border"], panel, 2, border_radius=12)

        title = self.font_title.render("MAP LEGEND", True, COLORS["text"])
        self.screen.blit(title, (x + 14, y + 12))

        items = [
            ("Floor", COLORS["floor_a"]),
            ("Wall", COLORS["wall_base"]),
            ("Exit", COLORS["exit"]),
            ("Obstacle", (110, 115, 125)),
            ("Robot", COLORS["robot"]),
            ("Robot base", (115, 85, 175)),
            ("Person", COLORS["person"]),
            ("Fire", (245, 95, 45)),
            ("Smoke", (150, 155, 170)),
            ("Hospital bed", (190, 205, 220))
        ]

        row_y = y + 52

        for label, color in items:
            pygame.draw.rect(
                self.screen,
                color,
                (x + 16, row_y, 18, 18),
                border_radius=4
            )

            text = self.font_small.render(label, True, COLORS["text"])
            self.screen.blit(text, (x + 46, row_y))

            row_y += 24

    def render(self, show_legend=True):
        self.screen.fill((18, 25, 37))

        self.draw_grid()
        self.draw_hospital_signs()
        self.draw_beds()
        self.draw_obstacles()
        self.draw_smoke()
        self.draw_fire()
        self.draw_people()
        self.draw_robot_bases()
        self.draw_robots()

        if show_legend:
            self.draw_dashboard()
            self.draw_robot_status()
            self.draw_legend()

        pygame.display.flip()
