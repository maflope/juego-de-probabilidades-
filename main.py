import pygame
import random
import math
import numpy as np

pygame.init()

# --------------- Ventana / fuentes / colores ---------------
W, H = 960, 640
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("puertas mountruosas")
clock = pygame.time.Clock()

FONT_HUGE = pygame.font.Font(None, 96)
FONT_BIG = pygame.font.Font(None, 72)
FONT = pygame.font.Font(None, 36)
FONT_SM = pygame.font.Font(None, 28)

# Paleta estilo fábrica Monsters
INK_BLUE = (30, 70, 130)
TEAL = (30, 150, 160)
MINT = (140, 230, 220)
STEEL = (40, 50, 70)
LILAC = (170, 140, 230)
LIME = (120, 230, 120)
CORAL = (255, 120, 100)
GOLD = (255, 220, 90)
WHITE = (250, 250, 255)
BLACK = (25, 25, 30)
GREEN = (46, 204, 113)
RED = (231, 76, 60)
YELLOW = (241, 196, 15)
PURPLE = (155, 89, 182)

# --------------- Utilidades visuales ---------------
def draw_background(t=0):
    screen.fill(INK_BLUE)
    for y in range(H):
        c = max(0, min(255, INK_BLUE[1] + int(30*math.sin((y+t)*0.004))))
        pygame.draw.line(screen, (INK_BLUE[0], c, INK_BLUE[2]), (0, y), (W, y), 1)
    pygame.draw.rect(screen, STEEL, (0, int(H*0.72), W, int(H*0.28)))
    pygame.draw.rect(screen, (50, 120, 170), (0, 100, W, 14))
    for x in range(0, W, 60):
        pygame.draw.rect(screen, (80, 150, 200), (x+10, 100, 24, 14))
    for x in range(80, W, 160):
        pygame.draw.circle(screen, (230, 240, 255), (x, 98), 7)

def draw_text_shadow(txt, font, color, pos, shadow=(4, 4), shadow_color=(0,0,0)):
    s = font.render(txt, True, shadow_color)
    screen.blit(s, (pos[0]+shadow[0], pos[1]+shadow[1]))
    r = font.render(txt, True, color)
    screen.blit(r, pos)

def draw_button(label, rect, hover=False):
    base = (70, 150, 230)
    col = tuple(min(255, c + (30 if hover else 0)) for c in base)
    pygame.draw.rect(screen, col, rect, border_radius=12)
    pygame.draw.rect(screen, (20, 40, 80), rect, 4, border_radius=12)
    text = FONT_BIG.render(label, True, WHITE)
    screen.blit(text, (rect.centerx - text.get_width()//2, rect.centery - text.get_height()//2))

# --------------- Clases y partículas ---------------
class Door:
    def __init__(self, cx, cy, color):
        self.cx, self.cy = cx, cy
        self.w, self.h = 140, 220
        self.color = color
        self.bob = random.uniform(0.4, 0.75)
        self.target = (cx, cy)
        self.vel = random.choice([-1, 1]) * random.uniform(0.5, 1.3)
        self.offset = 0

    @property
    def rect(self):
        return pygame.Rect(self.cx - self.w//2, self.cy - self.h//2, self.w, self.h)

    def set_target(self, cx, cy):
        self.target = (cx, cy)

    def update(self, t, mixing=False):
        if not mixing:
            self.cy += math.sin(t*0.03 + self.bob)*0.2
        else:
            tx, ty = self.target
            self.cx += (tx - self.cx)*0.18
            self.cy += (ty - self.cy)*0.18
        # movimiento lateral suave
        self.offset += self.vel
        if abs(self.offset) > 30:
            self.vel *= -1
        self.cx = int(self.target[0] + self.offset)

    def draw(self, surface, quake_offset=(0,0), highlight=False):
        xoff, yoff = quake_offset
        r = self.rect.move(int(xoff), int(yoff))
        pygame.draw.ellipse(surface, (0,0,0), (r.x-10, r.bottom-12, r.w+20, 24), 0)
        pygame.draw.rect(surface, self.color, r, border_radius=12)
        pygame.draw.rect(surface, BLACK, r, 3, border_radius=12)
        panel_margin = 14
        panel = r.inflate(-panel_margin*2, -panel_margin*2)
        pygame.draw.rect(surface, (245, 245, 255), panel, 0, border_radius=8)
        pygame.draw.rect(surface, (90, 90, 130), panel, 2, border_radius=8)
        # pomo
        pygame.draw.circle(surface, GOLD, (r.right - 22, r.centery), 7)
        pygame.draw.circle(surface, (200,160,50), (r.right - 22, r.centery), 7, 2)
        # highlight sutil
        if highlight:
            glow = pygame.Surface((r.w+20, r.h+20), pygame.SRCALPHA)
            pygame.draw.rect(glow, (255,255,255,70), glow.get_rect(), border_radius=16)
            surface.blit(glow, (r.x-10, r.y-10), special_flags=pygame.BLEND_PREMULTIPLIED)

class Star:
    def __init__(self, x, y):
        ang = random.uniform(0, 2*math.pi)
        spd = random.uniform(3.0, 7.5)
        self.vx = math.cos(ang)*spd
        self.vy = math.sin(ang)*spd - 1.5
        self.x, self.y = x, y
        self.life = random.randint(28, 46)
        self.size = random.randint(3,6)
        self.color = random.choice([GOLD, LIME, (255,255,255)])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.12
        self.life -= 1

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)

class Shrapnel:
    def __init__(self, x, y):
        ang = random.uniform(0, 2*math.pi)
        spd = random.uniform(4.0, 9.0)
        self.vx = math.cos(ang)*spd
        self.vy = math.sin(ang)*spd
        self.x, self.y = x, y
        self.life = random.randint(22, 36)
        self.color = random.choice([CORAL, GOLD, (255,180,60)])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.18
        self.vx *= 0.985
        self.life -= 1

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 4)

def draw_bomb(surface, x, y, size=26, fuse=True):
    pygame.draw.circle(surface, BLACK, (x, y), size)
    pygame.draw.rect(surface, BLACK, (x-4, y-size-10, 8, 14))
    if fuse and random.random()>0.5:
        pygame.draw.circle(surface, GOLD, (x, y-size-18), 6)

def draw_monster_overlay(surface, t):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    cx, cy = W//2, H//2 + 30
    base = 210 + int(8*math.sin(t*0.25))
    pygame.draw.circle(overlay, (80, 200, 170, 240), (cx, cy), base)
    pygame.draw.circle(overlay, (255,255,255,255), (cx, cy-40), 70)
    pygame.draw.circle(overlay, (60,120,200,255), (cx, cy-40), 36)
    pygame.draw.circle(overlay, (0,0,0,255), (cx, cy-40), 16)
    pygame.draw.polygon(overlay, (240,230,200,255), [(cx-130, cy-120),(cx-90, cy-220),(cx-50, cy-120)])
    pygame.draw.polygon(overlay, (240,230,200,255), [(cx+130, cy-120),(cx+90, cy-220),(cx+50, cy-120)])
    pygame.draw.ellipse(overlay, (10,10,10,230), (cx-110, cy+30, 220, 80))
    for i in range(-4,5):
        x = cx + i*22
        pygame.draw.polygon(overlay, (240,240,240,255), [(x-8, cy+30), (x+8, cy+30), (x, cy+55)])
    surface.blit(overlay, (0,0))

# Garrita verde (pista)
def draw_claw(surface, door_rect):
    # asoma por el lateral izquierdo de la puerta
    x = door_rect.left - 12
    y = door_rect.centery - 10
    pygame.draw.circle(surface, LIME, (x, y), 10)
    pygame.draw.circle(surface, LIME, (x-12, y-10), 8)
    pygame.draw.circle(surface, LIME, (x-12, y+10), 8)
    # uñas
    pygame.draw.polygon(surface, (230, 255, 230), [(x+3, y-8), (x+12, y-12), (x+6, y-2)])
    pygame.draw.polygon(surface, (230, 255, 230), [(x-8, y-18), (x, y-22), (x-2, y-10)])
    pygame.draw.polygon(surface, (230, 255, 230), [(x-8, y+18), (x, y+22), (x-2, y+10)])

# --------------- Estado de juego ---------------
rng = random.Random()
doors_colors = [LILAC, TEAL, MINT]
doors = [
    Door(int(W*0.23), int(H*0.58), doors_colors[0]),
    Door(int(W*0.50), int(H*0.58), doors_colors[1]),
    Door(int(W*0.77), int(H*0.58), doors_colors[2]),
]

winning_prob = np.array([1/3,1/3,1/3], dtype=float)
observed = np.zeros(3, dtype=float)

mode = "menu"  # menu -> quake -> playing -> success/explosion
frame = 0
quake_time = 75
stars = []
boom = []
score = 0
rounds = 1
reveal_idx = None
monster_time = 0
hint_index = 0  # puerta con pista (garrita)

# --------------- Bayes simple para mantener el espíritu probabilístico ---------------
def bayes_update(prior, obs):
    total = obs.sum() + len(obs)
    return (obs + 1) / total

def start_quake():
    global mode, frame, reveal_idx, stars, boom, monster_time, hint_index
    mode = "quake"
    frame = 0
    reveal_idx = None
    stars.clear()
    boom.clear()
    monster_time = 0
    # mezclar posiciones objetivo
    targets = [(int(W*0.23), int(H*0.58)),
               (int(W*0.50), int(H*0.58)),
               (int(W*0.77), int(H*0.58))]
    rng.shuffle(targets)
    for d, (tx, ty) in zip(doors, targets):
        d.set_target(tx, ty)
    # nueva pista
    hint_index = rng.randrange(0, 3)

def start_play():
    global mode, frame
    mode = "playing"
    frame = 0

def choose_winner():
    return np.random.choice([0,1,2], p=winning_prob)

# --------------- Bucle principal ---------------
running = True
while running:
    dt = clock.tick(60)
    t = pygame.time.get_ticks()/1000.0
    frame += 1

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

        # Pantalla de inicio con botón JUGAR
        if mode == "menu":
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if play_btn.collidepoint(e.pos):
                    start_quake()
        elif mode == "playing":
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                mx, my = e.pos
                for i, d in enumerate(doors):
                    if d.rect.collidepoint(mx, my):
                        reveal_idx = choose_winner()
                        if i == reveal_idx:
                            # acierto
                            cx, cy = d.rect.center
                            for _ in range(140):
                                stars.append(Star(cx, cy-40))
                            observed[i] += 1
                            mode = "success"
                            frame = 0
                            score += 10
                        else:
                            # error
                            mode = "explosion"
                            frame = 0
                        winning_prob = bayes_update(winning_prob, observed)
                        rounds += 1
                        break

    # Fondo
    draw_background(frame)

    # Menú
    if mode == "menu":
        title = "puertas mountruosas"
        draw_text_shadow(title, FONT_HUGE, (90, 180, 255), (W//2 - FONT_HUGE.size(title)[0]//2, 60))
        subtitle = "Elegí la puerta correcta o el monstruo te encontrará"
        draw_text_shadow(subtitle, FONT, WHITE, (W//2 - FONT.size(subtitle)[0]//2, 150))
        # puertas en el menú (decorativas)
        for d in doors:
            d.update(frame, mixing=False)
            d.draw(screen, highlight=False)
        # botón jugar
        play_btn = pygame.Rect(W//2 - 140, H - 160, 280, 80)
        hover = play_btn.collidepoint(pygame.mouse.get_pos())
        draw_button("JUGAR", play_btn, hover)
        # HUD
        hud = FONT_SM.render("Usá el mouse para elegir puertas durante el juego", True, WHITE)
        screen.blit(hud, (W//2 - hud.get_width()//2, H - 60))
        pygame.display.flip()
        continue

    # Terremoto y mezcla
    quake_offset = (0, 0)
    if mode == "quake":
        k = 1 - min(1, frame/quake_time)
        amp = 12*k + 2
        quake_offset = (random.randint(-int(amp), int(amp)),
                        random.randint(-int(amp), int(amp)))
        mixing = True
        if frame >= quake_time:
            start_play()
            mixing = False
    else:
        mixing = False

    # Actualizar y dibujar puertas
    for d in doors:
        d.update(frame, mixing=mixing)
        highlight = (mode == "playing" and d.rect.collidepoint(pygame.mouse.get_pos()))
        d.draw(screen, quake_offset=quake_offset, highlight=highlight)

    # Pista: garrita verde asomando en una puerta aleatoria
    if mode in ("quake", "playing"):
        draw_claw(screen, doors[hint_index].rect)

    # Animaciones de resultado
    if mode == "success":
        # texto “¡CORRECTO!” azul con sombra
        draw_text_shadow("¡CORRECTO!", FONT_HUGE, (90, 180, 255), (W//2 - 260, 60))
        # lluvia de estrellas
        if frame < 12:
            for _ in range(30):
                sx = random.randint(60, W-60)
                sy = random.randint(120, int(H*0.7))
                stars.append(Star(sx, sy))
        for s in stars[:]:
            s.update()
            s.draw(screen)
            if s.life <= 0:
                stars.remove(s)
        if frame > 90 and not stars:
            start_quake()

    elif mode == "explosion":
        # monstruo gigante caricaturesco
        draw_monster_overlay(screen, frame)
        # texto verde con sombra
        draw_text_shadow("EL MONSTRUO TE ENCONTRÓ", FONT_BIG, (120, 255, 120),
                         (W//2 - 330, 60))
        # bomba/explosión
        if reveal_idx is None:
            reveal_idx = choose_winner()
        cx, cy = doors[reveal_idx].rect.center
        if frame < 24:
            draw_bomb(screen, cx, cy-40, fuse=True)
        for _ in range(24):
            boom.append(Shrapnel(cx, cy-20))
        for p in boom[:]:
            p.update()
            p.draw(screen)
            if p.life <= 0:
                boom.remove(p)
        if frame > 90:
            start_quake()

    # HUD
    hud = FONT_SM.render(f"Puntaje: {score}   Ronda: {rounds}", True, WHITE)
    screen.blit(hud, (20, 20))
    if mode == "playing":
        draw_text_shadow("Elegí una puerta", FONT_BIG, WHITE, (W//2 - 200, 20))

    pygame.display.flip()

pygame.quit()




