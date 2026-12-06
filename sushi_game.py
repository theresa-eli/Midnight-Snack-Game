import pygame
import random
import math
import array

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

INTERNAL_W, INTERNAL_H = 160, 160
SCALE = 4
WINDOW_W, WINDOW_H = INTERNAL_W * SCALE, INTERNAL_H * SCALE
screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
pygame.display.set_caption("MIDNIGHT MOON YATAI")
canvas = pygame.Surface((INTERNAL_W, INTERNAL_H))
clock = pygame.time.Clock()

# --- 1. SOUNDGENERATOR ---
# --- 1. RAIN & LO-FI CHILL ---
def make_dripping_rain_sound():
    sample_rate = 22050
    duration = 4.0
    n_samples = int(sample_rate * duration)
    buf = array.array("h", [0] * n_samples)

    # Soft rain
    last_val = 0.0
    for i in range(n_samples):
        white = random.uniform(-1.0, 1.0)
        last_val = 0.92 * last_val + 0.08 * white
        buf[i] = int(last_val * 1400)

    # Dripples
    for _ in range(28):
        start = random.randint(0, n_samples - 3000)
        base_freq = random.uniform(650.0, 1450.0)
        drop_len = random.randint(900, 2200)
        vol = random.uniform(1800, 3800)
        for j in range(drop_len):
            t = j / sample_rate
            # Higher notes
            freq = base_freq + (j / drop_len) * 420.0
            env = math.sin((j / drop_len) * math.pi) * math.exp(-t * 14.0)
            val = buf[start + j] + int(math.sin(2 * math.pi * freq * t) * env * vol)
            buf[start + j] = max(-32767, min(32767, val))

    return pygame.mixer.Sound(buffer=buf)

pygame.mixer.music.load("stormyweather.mp3")
pygame.mixer.music.set_volume(0.75)
pygame.mixer.music.play(loops=-1)

 
def make_ding_sound():
    sample_rate = 22050
    duration = 0.35
    n_samples = int(sample_rate * duration)
    buf = array.array("h")
    for i in range(n_samples):
        t = i / sample_rate
        env = math.exp(-t * 10.0)
        wave = math.sin(2 * math.pi * 880 * t) * 0.6 + math.sin(2 * math.pi * 1320 * t) * 0.4
        buf.append(int(wave * env * 8500))
    return pygame.mixer.Sound(buffer=buf)

rain_sound = make_dripping_rain_sound()

ding_sound = make_ding_sound()





# --- 2. COLORS ---
BG_OUTER = (14, 15, 18)
NIGHT_DARK = (16, 22, 36)
NIGHT_MID = (22, 32, 52)
BUILDING_SILHOUETTE = (19, 27, 44)

WOOD_DARKEST = (34, 18, 14)
WOOD_DARK = (66, 36, 24)
WOOD_MID = (114, 62, 38)
WOOD_LIGHT = (168, 96, 54)
WOOD_HIGHLIGHT = (214, 136, 78)

ROOF_DARK = (52, 26, 22)
ROOF_MID = (98, 52, 38)
ROOF_LIGHT = (146, 84, 56)
ROOF_RED = (168, 42, 36)

LANTERN_DARK = (158, 32, 26)
LANTERN_RED = (224, 52, 38)
LANTERN_ORANGE = (248, 132, 48)
LANTERN_YELLOW = (255, 222, 92)

NOREN_WHITE = (242, 242, 244)
NOREN_BLUE = (68, 118, 178)
NOREN_RED = (196, 46, 42)
INK_DARK = (28, 24, 28)

POT_DARK = (58, 76, 98)
POT_MID = (96, 128, 162)
POT_LIGHT = (152, 186, 218)

PUDDLE_DARK = (24, 38, 62)
PUDDLE_LIGHT = (56, 96, 138)
RAIN_COLOR = (145, 185, 235, 115)

# --- 3. PARTICLES---
class SteamParticle:
    def __init__(self, x, y):
        self.x = x + random.uniform(-1.5, 1.5)
        self.y = y
        self.vy = random.uniform(-0.18, -0.09)
        self.alpha = random.randint(150, 220)
        self.wobble = random.uniform(0, math.pi * 2)

    def update(self):
        self.wobble += 0.06
        self.x += math.sin(self.wobble) * 0.12
        self.y += self.vy
        self.alpha -= 1.3

    def draw(self, surf):
        if self.alpha > 0:
            s = pygame.Surface((1, 2), pygame.SRCALPHA)
            s.fill((245, 248, 255, int(self.alpha)))
            surf.blit(s, (int(self.x), int(self.y)))

class RainDrop:
    def __init__(self):
        self.reset(initial=True)

    def reset(self, initial=False):
        self.x = random.randint(12, INTERNAL_W - 12)
        self.y = random.uniform(-120, 145) if initial else random.uniform(-30, -2)
        self.speed = random.uniform(1.1, 1.7)
        self.length = random.randint(3, 5)
        self.ground_y = random.randint(144, 155)
        self.wait = random.randint(0, 70) if initial else random.randint(15, 100)

    def update(self):
        if self.wait > 0:
            self.wait -= 1
            return
        self.y += self.speed
        if self.y >= self.ground_y:
            self.reset()

    def draw(self, surf):
        if self.wait <= 0 and self.y > 0:
            r = pygame.Surface((1, self.length), pygame.SRCALPHA)
            r.fill(RAIN_COLOR)
            surf.blit(r, (int(self.x), int(self.y)))

particles = []
raindrops = tuple(RainDrop() for _ in range(30))
stars = tuple((random.randint(18, 142), random.randint(10, 38), random.uniform(0, 6.28)) for _ in range(14))

# --- 4. FOOD (RAMEN, SUSHI, GYOZA) ---
def draw_food_item(surf, food_type, cx, cy):
    if food_type == "ramen":
        pygame.draw.polygon(surf, WOOD_DARKEST, ((cx - 9, cy), (cx + 9, cy), (cx + 6, cy + 6), (cx - 6, cy + 6)))
        pygame.draw.polygon(surf, NOREN_WHITE, ((cx - 8, cy + 1), (cx + 8, cy + 1), (cx + 5, cy + 5), (cx - 5, cy + 5)))
        pygame.draw.line(surf, NOREN_RED, (cx - 7, cy + 2), (cx + 7, cy + 2), 1)
        pygame.draw.line(surf, NOREN_BLUE, (cx - 6, cy + 4), (cx + 6, cy + 4), 1)
        pygame.draw.rect(surf, (28, 52, 42), (cx + 2, cy - 3, 3, 3))
        pygame.draw.rect(surf, (245, 195, 65), (cx - 6, cy - 1, 5, 1))
        pygame.draw.rect(surf, NOREN_WHITE, (cx - 1, cy - 2, 3, 2))
        surf.set_at((cx, cy - 1), (245, 155, 45))
    elif food_type == "sushi":
        pygame.draw.rect(surf, WOOD_DARKEST, (cx - 9, cy + 1, 18, 4))
        pygame.draw.rect(surf, WOOD_LIGHT, (cx - 8, cy + 2, 16, 2))
        # Salmon nigiri & tuna nigiri
        pygame.draw.rect(surf, NOREN_WHITE, (cx - 6, cy, 4, 2))
        pygame.draw.rect(surf, (252, 115, 65), (cx - 6, cy - 1, 4, 1))
        pygame.draw.rect(surf, NOREN_WHITE, (cx, cy, 4, 2))
        pygame.draw.rect(surf, (215, 48, 58), (cx, cy - 1, 4, 1))
        surf.set_at((cx + 6, cy), (105, 185, 75))
    elif food_type == "gyoza":
        pygame.draw.ellipse(surf, WOOD_DARKEST, (cx - 8, cy, 16, 6))
        pygame.draw.ellipse(surf, WOOD_MID, (cx - 7, cy + 1, 14, 4))
        for bx in (cx - 4, cx - 1, cx + 2):
            pygame.draw.rect(surf, (252, 232, 185), (bx, cy - 1, 3, 2))
            surf.set_at((bx + 1, cy - 1), WOOD_LIGHT)
    elif food_type == "matcha":
        # Green ceramic cup
        pygame.draw.rect(surf, WOOD_DARKEST, (cx - 4, cy, 8, 6), border_radius=1)
        pygame.draw.rect(surf, (95, 145, 95), (cx - 3, cy + 1, 6, 4))
        pygame.draw.line(surf, (145, 205, 115), (cx - 2, cy + 1), (cx + 2, cy + 1), 1)
    elif food_type == "sake":
        # White sake bottle tokkuri red ribbon
        pygame.draw.rect(surf, WOOD_DARKEST, (cx - 3, cy - 2, 6, 8), border_radius=1)
        pygame.draw.rect(surf, NOREN_WHITE, (cx - 2, cy - 1, 4, 6))
        pygame.draw.line(surf, NOREN_RED, (cx - 2, cy + 1), (cx + 1, cy + 1), 1)


# --- 5. CHEF & GUESTS ---
STOOL_POS = (76, 108)
GUEST_COLORS = (
    ((34, 54, 88), (24, 22, 28)),     # Mörkblå hoodie & svart hår
    ((168, 52, 48), (112, 68, 42)),   # Röd jacka & brunt hår
    ((58, 108, 72), (245, 195, 75)),  # Grön jacka & gul mössa
)

class Customer:
    def __init__(self, seat_idx):
        self.seat_idx = seat_idx
        self.target_x = STOOL_POS[seat_idx]
        self.x = 12.0 if seat_idx == 0 else 148.0
        self.y = 113.0
        self.coat_col, self.hair_col = random.choice(GUEST_COLORS)

        # Food & drinks
        main_dish = random.choice(("ramen", "sushi", "gyoza"))
        if random.random() < 0.5:
            drink = random.choice(("matcha", "sake"))
            self.orders = [main_dish, drink]
            self.is_combo = True
        else:
            self.orders = [main_dish]
            self.is_combo = False

        self.served_items = []
        self.state = "walking_in"
        self.eat_timer = 0

    def update(self):
        if self.state == "walking_in":
            if abs(self.x - self.target_x) < 1.0:
                self.x = float(self.target_x)
                self.state = "ordering"
            else:
                self.x += 0.55 if self.x < self.target_x else -0.55
        elif self.state == "eating":
            self.eat_timer -= 1
            if self.eat_timer <= 0:
                self.state = "leaving"
        elif self.state == "leaving":
            self.x += -0.6 if self.seat_idx == 0 else 0.6

    def draw(self, surf, frame):
        ix = int(self.x)
        bob = int(math.sin(frame * 0.18) * 1) if self.state in ("walking_in", "leaving") else 0
        sit_y = int(self.y) - (3 if self.state in ("ordering", "eating") else 0) + bob

        # Legs & shoes
        pygame.draw.rect(surf, WOOD_DARKEST, (ix - 4, sit_y + 13, 9, 8))
        pygame.draw.rect(surf, (28, 34, 48), (ix - 3, sit_y + 13, 3, 7))
        pygame.draw.rect(surf, (28, 34, 48), (ix + 1, sit_y + 13, 3, 7))

        # Jacket
        pygame.draw.rect(surf, WOOD_DARKEST, (ix - 6, sit_y + 5, 13, 9), border_radius=2)
        pygame.draw.rect(surf, self.coat_col, (ix - 5, sit_y + 6, 11, 7), border_radius=1)

        # Head
        pygame.draw.rect(surf, WOOD_DARKEST, (ix - 4, sit_y - 2, 9, 8), border_radius=2)
        pygame.draw.rect(surf, self.hair_col, (ix - 3, sit_y - 1, 7, 6))
        surf.set_at((ix + 3, sit_y + 2), (235, 185, 145))

        # Dishes being served
        for idx, item in enumerate(self.served_items):
            offset_x = -5 + idx * 11 if len(self.served_items) > 1 else 0
            draw_food_item(surf, item, self.target_x + offset_x, 91)

        # Orders
        if self.state == "ordering" and self.orders:
            by = sit_y - 17 + int(math.sin(frame * 0.08) * 1)
            bubble_w = 21 if len(self.orders) == 1 else 36
            bx = ix - bubble_w // 2

            pygame.draw.rect(surf, WOOD_DARKEST, (bx - 1, by - 1, bubble_w + 2, 14), border_radius=3)
            pygame.draw.rect(surf, NOREN_WHITE, (bx, by, bubble_w, 12), border_radius=2)
            pygame.draw.polygon(surf, NOREN_WHITE, ((ix - 1, by + 12), (ix + 2, by + 12), (ix, by + 14)))

            for idx, item in enumerate(self.orders):
                item_x = ix if len(self.orders) == 1 else bx + 10 + idx * 16
                draw_food_item(surf, item, item_x, by + 4)

def draw_chef(surf, cx, cy, frame):
    bob = int(math.sin(frame * 0.06) * 1)
    y = cy + bob
    # Apron
    pygame.draw.rect(surf, WOOD_DARKEST, (cx - 6, y + 6, 13, 8))
    pygame.draw.rect(surf, NOREN_WHITE, (cx - 5, y + 7, 11, 6))
    pygame.draw.rect(surf, (45, 52, 64), (cx - 3, y + 8, 7, 5))
    # Head
    pygame.draw.rect(surf, WOOD_DARKEST, (cx - 4, y - 1, 9, 8))
    pygame.draw.rect(surf, (235, 185, 145), (cx - 3, y + 2, 7, 4))
    pygame.draw.rect(surf, NOREN_WHITE, (cx - 3, y, 7, 2))
    pygame.draw.line(surf, NOREN_RED, (cx - 3, y + 1), (cx + 3, y + 1), 1)
    surf.set_at((cx - 2, y + 3), WOOD_DARKEST)
    surf.set_at((cx + 2, y + 3), WOOD_DARKEST)

# --- 6. ENVIROMENT ---
def draw_backdrop(surf, frame):
    surf.fill(BG_OUTER)
    pygame.draw.rect(surf, NIGHT_DARK, (6, 6, 148, 148), border_radius=24)
    pygame.draw.rect(surf, NIGHT_MID, (10, 14, 140, 136), border_radius=20)

    pygame.draw.rect(surf, BUILDING_SILHOUETTE, (14, 24, 34, 118))
    pygame.draw.rect(surf, BUILDING_SILHOUETTE, (54, 18, 52, 124))
    pygame.draw.rect(surf, BUILDING_SILHOUETTE, (112, 26, 34, 116))

    for sx, sy, phase in stars:
        b = int(110 + math.sin(frame * 0.04 + phase) * 65)
        surf.set_at((sx, sy), (b, b + 15, min(255, b + 40)))

def draw_tiled_roof(surf):
    pygame.draw.rect(surf, WOOD_DARKEST, (72, 29, 16, 6))
    pygame.draw.rect(surf, LANTERN_ORANGE, (73, 30, 14, 4))
    pygame.draw.rect(surf, LANTERN_YELLOW, (78, 31, 4, 2))

    roof_poly = ((26, 34), (134, 34), (146, 51), (14, 51))
    pygame.draw.polygon(surf, ROOF_DARK, roof_poly)

    for row_idx, ry in enumerate(range(35, 50, 3)):
        inset = int((50 - ry) * 0.7)
        x_start = 15 + inset
        x_end = 145 - inset
        pygame.draw.line(surf, ROOF_MID, (x_start, ry), (x_end, ry), 1)
        pygame.draw.line(surf, ROOF_LIGHT, (x_start, ry + 1), (x_end, ry + 1), 1)
        offset = (row_idx % 2) * 3
        for tx in range(x_start + offset, x_end, 6):
            pygame.draw.line(surf, WOOD_DARKEST, (tx, ry), (tx, ry + 2), 1)

    pygame.draw.rect(surf, ROOF_RED, (12, 51, 136, 2))
    pygame.draw.rect(surf, WOOD_DARKEST, (14, 53, 132, 1))

def draw_noren_and_menus(surf):
    noren_x = (36, 58, 80, 102)
    for idx, nx in enumerate(noren_x):
        pygame.draw.rect(surf, WOOD_DARKEST, (nx - 1, 54, 22, 18))
        pygame.draw.rect(surf, NOREN_WHITE, (nx, 55, 20, 15))
        pygame.draw.rect(surf, NOREN_BLUE, (nx, 66, 20, 4))
        if idx in (1, 2):
            pygame.draw.rect(surf, NOREN_RED, (nx, 55, 20, 3))
        else:
            pygame.draw.rect(surf, NOREN_BLUE, (nx, 55, 20, 3))

        cx, cy = nx + 10, 61
        if idx == 1:
            pygame.draw.circle(surf, NOREN_RED, (cx, cy), 3)
            surf.set_at((cx, cy), NOREN_WHITE)
        elif idx == 2:
            pygame.draw.line(surf, INK_DARK, (cx - 3, cy - 2), (cx + 3, cy - 2), 1)
            pygame.draw.line(surf, INK_DARK, (cx, cy - 3), (cx, cy + 3), 1)
            pygame.draw.line(surf, INK_DARK, (cx - 4, cy + 2), (cx + 4, cy + 2), 1)
        else:
            pygame.draw.line(surf, INK_DARK, (cx - 3, cy - 1), (cx + 2, cy - 1), 1)
            pygame.draw.line(surf, INK_DARK, (cx - 2, cy + 1), (cx + 3, cy + 1), 1)

    for mx in (53, 64, 75, 86, 97):
        pygame.draw.rect(surf, WOOD_DARKEST, (mx, 73, 7, 11))
        pygame.draw.rect(surf, WOOD_LIGHT, (mx + 1, 74, 5, 9))
        pygame.draw.line(surf, WOOD_DARKEST, (mx + 3, 76), (mx + 3, 81), 1)

def draw_lantern(surf, cx, cy, frame):
    sway = int(math.sin(frame * 0.035) * 1)
    x = cx + sway

    glow = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.circle(glow, (255, 140, 45, 45), (16, 16), 14)
    pygame.draw.circle(glow, (255, 200, 80, 35), (16, 16), 9)
    surf.blit(glow, (x - 16, cy - 8))

    pygame.draw.rect(surf, WOOD_DARKEST, (x - 4, cy - 1, 8, 2))
    pygame.draw.rect(surf, WOOD_DARKEST, (x - 4, cy + 14, 8, 2))
    pygame.draw.line(surf, LANTERN_ORANGE, (x - 3, cy + 16), (x - 3, cy + 19), 1)
    pygame.draw.line(surf, LANTERN_ORANGE, (x + 2, cy + 16), (x + 2, cy + 19), 1)

    pygame.draw.rect(surf, LANTERN_DARK, (x - 7, cy + 1, 14, 13), border_radius=4)
    pygame.draw.rect(surf, LANTERN_RED, (x - 6, cy + 2, 12, 11), border_radius=3)
    pygame.draw.rect(surf, LANTERN_ORANGE, (x - 4, cy + 3, 8, 9), border_radius=2)
    pygame.draw.rect(surf, LANTERN_YELLOW, (x - 2, cy + 5, 4, 5))

def draw_cart_and_wheel(surf):
    pygame.draw.rect(surf, WOOD_DARKEST, (19, 98, 122, 7))
    pygame.draw.rect(surf, WOOD_HIGHLIGHT, (20, 99, 120, 1))
    pygame.draw.rect(surf, WOOD_LIGHT, (20, 100, 120, 3))
    pygame.draw.rect(surf, WOOD_MID, (20, 103, 120, 1))

    pygame.draw.rect(surf, WOOD_DARKEST, (24, 105, 112, 22))
    pygame.draw.rect(surf, WOOD_MID, (25, 106, 110, 20))
    pygame.draw.rect(surf, WOOD_DARK, (25, 106, 110, 3))
    for px in range(33, 134, 8):
        pygame.draw.line(surf, WOOD_DARKEST, (px, 106), (px, 125), 1)
        pygame.draw.line(surf, WOOD_LIGHT, (px + 1, 109), (px + 1, 124), 1)
        surf.set_at((px + 3, 110), WOOD_DARKEST)

    pygame.draw.rect(surf, WOOD_DARKEST, (8, 115, 17, 4))
    pygame.draw.rect(surf, WOOD_LIGHT, (9, 116, 15, 2))

    wx, wy, wr = 24, 128, 13
    pygame.draw.circle(surf, WOOD_DARKEST, (wx, wy), wr)
    pygame.draw.circle(surf, WOOD_LIGHT, (wx, wy), wr - 1, 2)
    pygame.draw.circle(surf, WOOD_MID, (wx, wy), wr - 3, 1)
    pygame.draw.line(surf, WOOD_LIGHT, (wx - 10, wy), (wx + 10, wy), 1)
    pygame.draw.line(surf, WOOD_LIGHT, (wx, wy - 10), (wx, wy + 10), 1)
    pygame.draw.line(surf, WOOD_MID, (wx - 7, wy - 7), (wx + 7, wy + 7), 1)
    pygame.draw.line(surf, WOOD_MID, (wx - 7, wy + 7), (wx + 7, wy - 7), 1)
    pygame.draw.circle(surf, WOOD_DARKEST, (wx, wy), 3)
    pygame.draw.circle(surf, WOOD_HIGHLIGHT, (wx, wy), 1)

    pygame.draw.rect(surf, WOOD_DARKEST, (26, 129, 14, 6), border_radius=2)
    pygame.draw.rect(surf, NOREN_WHITE, (27, 130, 12, 4))
    pygame.draw.rect(surf, LANTERN_ORANGE, (29, 130, 3, 2))
    pygame.draw.rect(surf, WOOD_DARKEST, (34, 130, 3, 2))
    pygame.draw.rect(surf, NOREN_WHITE, (38, 131, 3, 2))

    for sx in STOOL_POS:
        pygame.draw.rect(surf, WOOD_DARKEST, (sx - 7, 123, 15, 5))
        pygame.draw.rect(surf, WOOD_HIGHLIGHT, (sx - 6, 124, 13, 1))
        pygame.draw.rect(surf, WOOD_LIGHT, (sx - 6, 125, 13, 2))
        pygame.draw.rect(surf, WOOD_DARKEST, (sx - 6, 128, 3, 14))
        pygame.draw.rect(surf, WOOD_MID, (sx - 5, 128, 1, 13))
        pygame.draw.rect(surf, WOOD_DARKEST, (sx + 4, 128, 3, 14))
        pygame.draw.rect(surf, WOOD_MID, (sx + 5, 128, 1, 13))
        pygame.draw.rect(surf, WOOD_DARKEST, (sx - 5, 135, 11, 3))
        pygame.draw.rect(surf, WOOD_LIGHT, (sx - 4, 136, 9, 1))

def draw_street_and_reflections(surf, frame):
    pygame.draw.rect(surf, (18, 22, 34), (6, 141, 148, 14))
    pygame.draw.line(surf, (38, 48, 72), (10, 141), (150, 141), 1)
    for gx in range(14, 146, 8):
        surf.set_at((gx, 143), (42, 54, 82))

    puddles = ((16, 145, 42, 7, LANTERN_RED), (64, 146, 32, 6, NOREN_BLUE), (104, 145, 40, 7, LANTERN_RED))
    for px, py, pw, ph, ref_col in puddles:
        pygame.draw.ellipse(surf, PUDDLE_DARK, (px, py, pw, ph))
        pygame.draw.ellipse(surf, PUDDLE_LIGHT, (px + 2, py + 1, pw - 4, ph - 2))
        shimmer = int(math.sin(frame * 0.06 + px) * 1)
        pygame.draw.ellipse(surf, ref_col, (px + 6 + shimmer, py + 2, pw // 3, ph - 4))
        pygame.draw.line(surf, LANTERN_YELLOW, (px + 9 + shimmer, py + 3), (px + 13 + shimmer, py + 3), 1)
def draw_hud(surf, score, font):
    s_txt = font.render(f"{score}p", True, LANTERN_YELLOW)
    surf.blit(s_txt, (130, 8))

    menu_items = (("1", "ramen", 24), ("2", "sushi", 60), ("3", "gyoza", 96))
    for key_str, f_type, mx in menu_items:
        k_txt = font.render(key_str, True, NOREN_WHITE)
        surf.blit(k_txt, (mx, 8))
        draw_food_item(surf, f_type, mx + 14, 10)

def draw_scene(surf, frame, customers, score, font, display_dish):
    draw_backdrop(surf, frame)

    pygame.draw.rect(surf, WOOD_DARKEST, (25, 53, 110, 48))
    pygame.draw.rect(surf, (26, 14, 16), (28, 55, 104, 44))
    for wx in range(32, 128, 4):
        for wy in range(74, 96, 4):
            surf.set_at((wx, wy), (72, 24, 26))

    pygame.draw.rect(surf, WOOD_DARK, (26, 53, 3, 46))
    pygame.draw.rect(surf, WOOD_DARK, (131, 53, 3, 46))

    draw_chef(surf, 60, 84, frame)

    pygame.draw.rect(surf, WOOD_DARKEST, (34, 84, 18, 15))
    pygame.draw.rect(surf, POT_MID, (35, 85, 16, 13))
    pygame.draw.rect(surf, POT_LIGHT, (37, 85, 4, 13))
    pygame.draw.rect(surf, POT_DARK, (47, 85, 4, 13))
    pygame.draw.line(surf, WOOD_HIGHLIGHT, (45, 84), (49, 78), 1)

    draw_food_item(surf, display_dish, 92, 91)

    pygame.draw.rect(surf, WOOD_DARKEST, (116, 91, 5, 7))
    pygame.draw.rect(surf, NOREN_RED, (117, 92, 3, 2))
    pygame.draw.rect(surf, WOOD_DARKEST, (123, 88, 6, 10))
    pygame.draw.rect(surf, WOOD_MID, (124, 89, 4, 8))
    pygame.draw.line(surf, WOOD_HIGHLIGHT, (125, 85), (124, 88), 1)
    pygame.draw.line(surf, WOOD_HIGHLIGHT, (127, 85), (127, 88), 1)

    draw_noren_and_menus(surf)
    draw_tiled_roof(surf)
    draw_lantern(surf, 27, 57, frame)
    draw_lantern(surf, 133, 57, frame)
    draw_cart_and_wheel(surf)
    draw_street_and_reflections(surf, frame)

    for c in customers:
        c.draw(surf, frame)

    def draw_hud(surf, score, font):
    # Scores
        s_txt = font.render(f"{score}p", True, LANTERN_YELLOW)
    surf.blit(s_txt, (134, 8))

    # Five menu: 1:Ramen 2:Sushi 3:Gyoza 4:Matcha 5:Sake
    menu_items = (
        ("1", "ramen", 12),
        ("2", "sushi", 38),
        ("3", "gyoza", 64),
        ("4", "matcha", 90),
        ("5", "sake", 112),
    )
    for key_str, f_type, mx in menu_items:
        k_txt = font.render(key_str, True, NOREN_WHITE)
        surf.blit(k_txt, (mx, 8))
        draw_food_item(surf, f_type, mx + 12, 10)

def draw_scene(surf, frame, customers, score, font, cooking_item, cook_progress):
    draw_backdrop(surf, frame)

    pygame.draw.rect(surf, WOOD_DARKEST, (25, 53, 110, 48))
    pygame.draw.rect(surf, (26, 14, 16), (28, 55, 104, 44))
    for wx in range(32, 128, 4):
        for wy in range(74, 96, 4):
            surf.set_at((wx, wy), (72, 24, 26))

    pygame.draw.rect(surf, WOOD_DARK, (26, 53, 3, 46))
    pygame.draw.rect(surf, WOOD_DARK, (131, 53, 3, 46))

    # Chef prep & cook
    chef_speed = 0.22 if cooking_item else 0.06
    bob = int(math.sin(frame * chef_speed) * 1)
    draw_chef(surf, 60, 84 + bob, frame)

    # Metal pot to the left
    pygame.draw.rect(surf, WOOD_DARKEST, (34, 84, 18, 15))
    pygame.draw.rect(surf, POT_MID, (35, 85, 16, 13))
    pygame.draw.rect(surf, POT_LIGHT, (37, 85, 4, 13))
    pygame.draw.rect(surf, POT_DARK, (47, 85, 4, 13))
    pygame.draw.line(surf, WOOD_HIGHLIGHT, (45, 84), (49, 78), 1)

    # Cooking time measure
    if cooking_item:
        bar_x, bar_y = 51, 75
        pygame.draw.rect(surf, WOOD_DARKEST, (bar_x - 1, bar_y - 1, 20, 5))
        fill_w = int(18 * cook_progress)
        pygame.draw.rect(surf, (105, 205, 95), (bar_x, bar_y, fill_w, 3))

    # Soy bottle & chopsticks
    pygame.draw.rect(surf, WOOD_DARKEST, (116, 91, 5, 7))
    pygame.draw.rect(surf, NOREN_RED, (117, 92, 3, 2))
    pygame.draw.rect(surf, WOOD_DARKEST, (123, 88, 6, 10))
    pygame.draw.rect(surf, WOOD_MID, (124, 89, 4, 8))
    pygame.draw.line(surf, WOOD_HIGHLIGHT, (125, 85), (124, 88), 1)
    pygame.draw.line(surf, WOOD_HIGHLIGHT, (127, 85), (127, 88), 1)

    draw_noren_and_menus(surf)
    draw_tiled_roof(surf)
    draw_lantern(surf, 27, 57, frame)
    draw_lantern(surf, 133, 57, frame)
    draw_cart_and_wheel(surf)
    draw_street_and_reflections(surf, frame)

    for c in customers:
        c.draw(surf, frame)

    draw_hud(surf, score, font)

def serve_item_to_customer(item_name, customers, score):
    """Försöker ge en färdig rätt eller dryck till en väntande gäst."""
    for c in customers:
        if c.state == "ordering" and item_name in c.orders:
            c.orders.remove(item_name)
            c.served_items.append(item_name)
            ding_sound.play()
            if not c.orders:
                c.state = "eating"
                c.eat_timer = 190
                return score + (3 if c.is_combo else 1)
            return score
    return score

def main():
    font = pygame.font.SysFont("monospace", 8, bold=True)
    frame = 0
    score = 0
    muted = False
    customers = [Customer(0)]
    spawn_timer = 140

    # Cooking status
    cooking_item = None
    cook_timer = 0
    cook_duration = 75  # ~1.25 sec cooking

    running = True
    while running:
        frame += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    muted = not muted
                    pygame.mixer.music.set_volume(0.0 if muted else 0.75)
                    ding_sound.set_volume(0.0 if muted else 1.0)

                # Maincourses(1-3) 
                if cooking_item is None:
                    if event.key == pygame.K_1:
                        cooking_item = "ramen"
                        cook_timer = 0
                    elif event.key == pygame.K_2:
                        cooking_item = "sushi"
                        cook_timer = 0
                    elif event.key == pygame.K_3:
                        cooking_item = "gyoza"
                        cook_timer = 0

                # Drinks (4-5) poured & serves
                if event.key == pygame.K_4:
                    score = serve_item_to_customer("matcha", customers, score)
                elif event.key == pygame.K_5:
                    score = serve_item_to_customer("sake", customers, score)

        # Update chef cooking
        if cooking_item:
            cook_timer += 1
            if cook_timer >= cook_duration:
                score = serve_item_to_customer(cooking_item, customers, score)
                cooking_item = None
                cook_timer = 0

        # Welcome new guests
        spawn_timer -= 1
        if spawn_timer <= 0:
            occupied = {c.seat_idx for c in customers}
            free = [i for i in range(2) if i not in occupied]
            if free:
                customers.append(Customer(random.choice(free)))
            spawn_timer = random.randint(180, 320)

        for c in customers[:]:
            c.update()
            if c.state == "leaving" and (c.x < -15 or c.x > INTERNAL_W + 15):
                customers.remove(c)

        # Steam
        if frame % 8 == 0:
            particles.append(SteamParticle(42, 83))
        if cooking_item in ("ramen", "gyoza") and frame % 6 == 0:
            particles.append(SteamParticle(60, 82))
        for c in customers:
            if c.state == "eating" and frame % 12 == 0:
                particles.append(SteamParticle(c.target_x, 88))

        for p in particles[:]:
            p.update()
            if p.alpha <= 0:
                particles.remove(p)

        for drop in raindrops:
            drop.update()

        progress = cook_timer / cook_duration if cooking_item else 0.0
        draw_scene(canvas, frame, customers, score, font, cooking_item, progress)

        for p in particles:
            p.draw(canvas)
        for drop in raindrops:
            drop.draw(canvas)

        scaled_surf = pygame.transform.scale(canvas, (WINDOW_W, WINDOW_H))
        screen.blit(scaled_surf, (0, 0))
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()
