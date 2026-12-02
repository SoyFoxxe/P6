"""
Boat Buoyancy & Cargo Simulator  --  Pygame Version
Archimedes' Principle, Physics 101 practical
"""

import pygame
import math
import random

pygame.init()

WIDTH, HEIGHT = 1200, 750
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Boat Buoyancy & Cargo Simulator")

FONT_SMALL = pygame.font.SysFont("consolas", 15)
FONT_MED   = pygame.font.SysFont("consolas", 18, bold=True)
FONT_BIG   = pygame.font.SysFont("consolas", 24, bold=True)

SKY        = (191, 224, 255)
WAVE_COLOR = (200, 235, 255)

HULL_RED   = (160, 40, 40)
HULL_BLUE  = (30, 60, 120)
HULL_DARK  = (20, 20, 30)
DECK       = (180, 150, 120)
CABIN      = (240, 240, 240)
WINDOW     = (80, 160, 220)
CHIMNEY    = (50, 50, 50)

CARGO      = (255, 159, 64)
CARGO_EDGE = (90, 50, 0)
RED        = (220, 40, 40)
BLUE       = (50, 100, 240)
GREEN      = (30, 160, 30)
WHITE      = (255, 255, 255)
BLACK      = (0, 0, 0)
GRAY       = (140, 140, 140)
LIGHTGRAY  = (200, 200, 200)

g = 9.80
BOAT_WIDTH_M  = 3.0     
BOAT_HEIGHT_M = 1.5     
BOAT_LENGTH_M = 8.0     
V_MAX_HULL   = BOAT_LENGTH_M * BOAT_WIDTH_M * BOAT_HEIGHT_M   # 36 m^3
A_WATERPLANE = BOAT_LENGTH_M * BOAT_WIDTH_M                   # 24 m^2
BOAT_MASS    = 5000.0   
PX_PER_M = 80           # 1.5m * 80 = 120 pixels (matches the deck height perfectly)

FLUIDS = [
    ("Fresh water", 1000.0),
    ("Sea water",   1025.0),
    ("Oil",          850.0),
]

MAX_CARGO = 40000.0
BOX_MASS  = 1000.0      
N_BOXES   = 40          
WATER_LEVEL_Y = 430           
BOAT_CENTER_X = 440           
HELI_X = 440

fluid_index = 0

def compute_physics(cargo_mass, fluid_density):
    total_mass = BOAT_MASS + cargo_mass
    weight = total_mass * g
    v_required = total_mass / fluid_density
    floating = v_required <= V_MAX_HULL
    v_displaced = v_required if floating else V_MAX_HULL
    buoyant_force = fluid_density * v_displaced * g
    draft = v_displaced / A_WATERPLANE        
    return dict(total_mass=total_mass, weight=weight,
                v_required=v_required, v_displaced=v_displaced,
                buoyant_force=buoyant_force, draft=draft,
                floating=floating)

class BoxState:
    def __init__(self):
        self.active = False
        self.x = 0
        self.y = 0
        self.vy = 0
        self.target_x = 0
        self.target_y = 0
        self.landed = False

    def update(self, i, keel_y):
        col = i % 4  
        row = i // 4
        start_x = BOAT_CENTER_X - 90
        self.target_x = start_x + col * 34
        self.target_y = (keel_y - 120 - 22 - row * 22)
        
        if not self.landed:
            self.vy += 0.8
            self.y += self.vy
            if self.y >= self.target_y:
                self.y = self.target_y
                self.vy = 0
                self.landed = True
        else:
            self.y = self.target_y
            self.x = self.target_x

    def draw(self, win):
        pygame.draw.rect(win, CARGO, (self.x, self.y, 28, 20))
        pygame.draw.rect(win, CARGO_EDGE, (self.x, self.y, 28, 20), 2)

class Bubble:
    def __init__(self):
        self.active = False
        self.x = 0
        self.y = 0
        self.vy = 0
        self.r = 4

    def spawn(self, x, y):
        self.active = True
        self.x = x + random.uniform(-150, 150)
        self.y = y + 60
        self.vy = random.uniform(1.2, 2.6)
        self.r = random.randint(3, 6)

    def update(self):
        self.y -= self.vy
        if self.y < WATER_LEVEL_Y - 5:
            self.active = False

    def draw(self, win):
        pygame.draw.circle(win, WHITE, (int(self.x), int(self.y)), self.r, 1)

class Creature:
    def __init__(self, is_crocodile):
        self.is_crocodile = is_crocodile
        self.x = random.choice([random.randint(-100, 150), random.randint(700, 1000)])
        self.y = random.randint(WATER_LEVEL_Y + 80, HEIGHT - 80)
        self.speed = random.uniform(1.5, 3.0)
        self.wiggle = random.uniform(0, 10)

    def update(self):
        self.x -= self.speed
        self.wiggle += 0.15
        if self.x < -150:
            self.x = WIDTH + 150
            self.y = random.randint(WATER_LEVEL_Y + 80, HEIGHT - 80)

    def draw(self, win):
        bob_y = self.y + math.sin(self.wiggle) * 10
        
        if self.is_crocodile:
            pygame.draw.polygon(win, (40, 200, 40), [
                (self.x, bob_y), 
                (self.x-40, bob_y-15), 
                (self.x-80, bob_y), 
                (self.x-100, bob_y+10)
            ])
            pygame.draw.polygon(win, (20, 120, 20), [
                (self.x, bob_y), 
                (self.x-30, bob_y+10), 
                (self.x-80, bob_y)
            ])
            pygame.draw.circle(win, BLACK, (int(self.x-15), int(bob_y-5)), 3)
            pygame.draw.circle(win, WHITE, (int(self.x-15), int(bob_y-5)), 1)
            for i in range(3):
                pygame.draw.polygon(win, (20, 120, 20), [
                    (self.x-30-i*15, bob_y-10), 
                    (self.x-35-i*15, bob_y-20), 
                    (self.x-40-i*15, bob_y-10)
                ])
        else:
            pygame.draw.ellipse(win, (255, 120, 0), (self.x, bob_y, 50, 30))
            pygame.draw.polygon(win, (255, 120, 0), [
                (self.x+50, bob_y+15), 
                (self.x+75, bob_y-5), 
                (self.x+75, bob_y+35)
            ])
            pygame.draw.polygon(win, (255, 120, 0), [
                (self.x+20, bob_y), 
                (self.x+35, bob_y-20), 
                (self.x+45, bob_y)
            ])
            pygame.draw.circle(win, WHITE, (int(self.x+10), int(bob_y+10)), 6)
            pygame.draw.circle(win, BLACK, (int(self.x+10), int(bob_y+10)), 3)

class Helicopter:
    def __init__(self):
        self.rotor_angle = 0
        
    def update(self):
        self.rotor_angle += 0.5
        
    def draw(self, win):
        hx, hy = HELI_X, 120
        
        pygame.draw.line(win, GRAY, (hx, hy), (hx-70, hy), 8)
        pygame.draw.line(win, GRAY, (hx+40, hy), (hx+40, hy-20), 5)
        pygame.draw.circle(win, (200, 50, 50), (int(hx+40), int(hy-20)), 10)
        
        body = pygame.Rect(hx-30, hy-25, 70, 40)
        pygame.draw.ellipse(win, (40, 100, 180), body)
        pygame.draw.circle(win, WINDOW, (int(hx+15), int(hy-5)), 12)
        
        if math.cos(self.rotor_angle) > 0:
            pygame.draw.line(win, BLACK, (hx, hy-25), (hx-70, hy-25), 4)
            pygame.draw.line(win, BLACK, (hx, hy-25), (hx+70, hy-25), 4)
        else:
            pygame.draw.line(win, BLACK, (hx, hy-25), (hx-25, hy-45), 4)
            pygame.draw.line(win, BLACK, (hx, hy-25), (hx+25, hy-5), 4)
            
        pygame.draw.line(win, BLACK, (hx, hy-25), (hx, hy-35), 6)

class Boat:
    def __init__(self):
        self.cargo_mass = 0.0
        self.current_draft = 0.20
        self.draft_vel = 0.0
        self.tilt = 0.0
        self.phase = 0.0
        self.sinking_offset = 0.0
        self.bob = 0.0
        self.keel_screen_y = WATER_LEVEL_Y
        self.boxes = [BoxState() for _ in range(N_BOXES)]
        self.bubbles = [Bubble() for _ in range(20)]

    def update(self, rho):
        ph = compute_physics(self.cargo_mass, rho)
        target_draft = ph["draft"]

        stiffness = 0.12
        damping   = 0.85
        self.draft_vel += (target_draft - self.current_draft) * stiffness
        self.draft_vel *= damping
        self.current_draft += self.draft_vel

        if not ph["floating"]:
            self.tilt = min(self.tilt + 0.005, 0.4)
            self.sinking_offset += 0.03
            self.sinking_offset = min(self.sinking_offset, 2.5)
        else:
            self.tilt *= 0.95
            self.sinking_offset *= 0.95

        self.phase += 0.06
        self.bob = 0.03 * math.sin(self.phase * 1.6)

        # PX_PER_M is 80. At max draft (1.5m), this sinks exactly 120 pixels.
        draft_px = self.current_draft * PX_PER_M
        sink_px  = self.sinking_offset * 40
        bob_px   = self.bob * PX_PER_M
        self.keel_screen_y = (WATER_LEVEL_Y + draft_px + sink_px - bob_px)

        wanted = int(min(N_BOXES, self.cargo_mass / BOX_MASS))
        for i, b in enumerate(self.boxes):
            if i < wanted:
                if not b.active:
                    b.active = True
                    b.x = HELI_X - 10
                    b.y = 160
                    b.vy = 0
                    b.landed = False
                b.update(i, self.keel_screen_y)
            else:
                b.active = False

        for bb in self.bubbles:
            if not ph["floating"]:
                if not bb.active:
                    bb.spawn(BOAT_CENTER_X, WATER_LEVEL_Y)
                bb.update()
            else:
                bb.active = False

        return ph

    def draw(self, win):
        def rotate_point(x, y, angle):
            cx, cy = 0, -60
            xr = (x - cx) * math.cos(angle) - (y - cy) * math.sin(angle) + cx
            yr = (x - cx) * math.sin(angle) + (y - cy) * math.cos(angle) + cy
            return (BOAT_CENTER_X + xr, self.keel_screen_y + yr)

        angle = self.tilt
        
        hull_pts = [(-150, 0), (150, 0), (170, -120), (-170, -120)]
        rot_hull = [rotate_point(x, y, angle) for x, y in hull_pts]
        
        red_pts = [(-140, -30), (140, -30), (150, 0), (-150, 0)]
        rot_red = [rotate_point(x, y, angle) for x, y in red_pts]

        deck_pts = [(-165, -120), (165, -120), (165, -130), (-165, -130)]
        rot_deck = [rotate_point(x, y, angle) for x, y in deck_pts]

        pygame.draw.polygon(win, HULL_BLUE, rot_hull)
        pygame.draw.polygon(win, HULL_DARK, rot_hull, 3)
        pygame.draw.polygon(win, HULL_RED, rot_red)
        pygame.draw.polygon(win, DECK, rot_deck)

        cabin_pts = [(-130, -130), (-60, -130), (-60, -180), (-130, -180)]
        rot_cabin = [rotate_point(x, y, angle) for x, y in cabin_pts]
        pygame.draw.polygon(win, CABIN, rot_cabin)
        pygame.draw.polygon(win, HULL_DARK, rot_cabin, 2)

        for wx in [-120, -100, -80]:
            win_pts = [(wx, -140), (wx+12, -140), (wx+12, -160), (wx, -160)]
            rot_win = [rotate_point(x, y, angle) for x, y in win_pts]
            pygame.draw.polygon(win, WINDOW, rot_win)
            pygame.draw.polygon(win, HULL_DARK, rot_win, 1)

        chimney_pts = [(-110, -180), (-80, -180), (-80, -210), (-110, -210)]
        rot_chimney = [rotate_point(x, y, angle) for x, y in chimney_pts]
        pygame.draw.polygon(win, CHIMNEY, rot_chimney)
        pygame.draw.polygon(win, HULL_DARK, rot_chimney, 2)

        bow_pts = [(140, -130), (170, -120), (140, -90)]
        rot_bow = [rotate_point(x, y, angle) for x, y in bow_pts]
        pygame.draw.polygon(win, HULL_BLUE, rot_bow)
        pygame.draw.polygon(win, HULL_DARK, rot_bow, 2)

        mask = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.polygon(mask, (255, 255, 255, 255), rot_hull)

        water_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        
        water_color_deep = (32, 92, 150)
        water_color_top = (72, 150, 210)
        
        if FLUIDS[fluid_index][0] == "Sea water":
            water_color_deep = (10, 60, 130)
            water_color_top = (40, 120, 200)
        elif FLUIDS[fluid_index][0] == "Oil":
            water_color_deep = (30, 20, 10)
            water_color_top = (60, 40, 20)

        wave_pts = [(0, HEIGHT)]
        for x in range(0, WIDTH + 1, 8):
            wave = (6 * math.sin(x * 0.02 + self.phase) + 3 * math.sin(x * 0.05 - self.phase * 1.3))
            wave_pts.append((x, WATER_LEVEL_Y + wave))
        wave_pts.append((WIDTH, HEIGHT))
        
        pygame.draw.polygon(water_surf, (*water_color_deep, 160), wave_pts)
        
        top_pts = [(0, WATER_LEVEL_Y)] + [(x, WATER_LEVEL_Y + (y - WATER_LEVEL_Y) * 0.3) for x, y in wave_pts[1:-1]] + [(WIDTH, WATER_LEVEL_Y)]
        top_pts.append((WIDTH, WATER_LEVEL_Y + 40))
        top_pts.append((0, WATER_LEVEL_Y + 40))
        pygame.draw.polygon(water_surf, (*water_color_top, 160), top_pts)

        water_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        win.blit(water_surf, (0, 0))

        for b in self.boxes:
            if b.active: b.draw(win)
        for bb in self.bubbles:
            if bb.active: bb.draw(win)

    def draw_force_arrows(self, win, ph):
        scale = 0.00005 
        cx_up = BOAT_CENTER_X - 40
        cx_down = BOAT_CENTER_X + 40
        cy_center = self.keel_screen_y - 60

        up_len = min(ph["buoyant_force"] * scale, 120)
        self._arrow(win, cx_up, cy_center, cx_up, cy_center - up_len, RED, "F_b")
        txt_up = FONT_MED.render(f"F_b = {ph['buoyant_force']:,.0f} N", 1, RED)
        bg_up = pygame.Surface((txt_up.get_width()+4, txt_up.get_height()+4))
        bg_up.set_alpha(200)
        bg_up.fill(WHITE)
        win.blit(bg_up, (cx_up - txt_up.get_width()//2 - 2, cy_center - up_len - 30))
        win.blit(txt_up, (cx_up - txt_up.get_width()//2, cy_center - up_len - 28))

        dn_len = min(ph["weight"] * scale, 120)
        self._arrow(win, cx_down, cy_center, cx_down, cy_center + dn_len, BLUE, "W")
        txt_dn = FONT_MED.render(f"W = {ph['weight']:,.0f} N", 1, BLUE)
        bg_dn = pygame.Surface((txt_dn.get_width()+4, txt_dn.get_height()+4))
        bg_dn.set_alpha(200)
        bg_dn.fill(WHITE)
        win.blit(bg_dn, (cx_down - txt_dn.get_width()//2 - 2, cy_center + dn_len + 10))
        win.blit(txt_dn, (cx_down - txt_dn.get_width()//2, cy_center + dn_len + 12))

    def _arrow(self, win, x1, y1, x2, y2, color, label):
        pygame.draw.line(win, color, (x1, y1), (x2, y2), 5)
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length < 1: return
        ux, uy = dx / length, dy / length
        px, py = -uy, ux
        tip = (x2, y2)
        left  = (x2 - ux * 18 + px * 9, y2 - uy * 18 + py * 9)
        right = (x2 - ux * 18 - px * 9, y2 - uy * 18 - py * 9)
        pygame.draw.polygon(win, color, [tip, left, right])

class Slider:
    def __init__(self, x, y, w, h, min_v, max_v, start_v):
        self.rect = pygame.Rect(x, y, w, h)
        self.min_v = min_v
        self.max_v = max_v
        self.value = start_v
        self.dragging = False

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.inflate(0, 20).collidepoint(event.pos):
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            mx = event.pos[0]
            t = (mx - self.rect.x) / self.rect.w
            t = max(0.0, min(1.0, t))
            self.value = self.min_v + t * (self.max_v - self.min_v)
            self.value = round(self.value / 100) * 100

    def draw(self, win, label):
        pygame.draw.rect(win, GRAY, self.rect)
        t = (self.value - self.min_v) / (self.max_v - self.min_v)
        knob_x = self.rect.x + t * self.rect.w
        pygame.draw.circle(win, WHITE, (int(knob_x), self.rect.centery), 10)
        txt = FONT_SMALL.render(f"{label}: {self.value:,.0f} kg", 1, WHITE)
        win.blit(txt, (self.rect.x, self.rect.y - 20))

class Button:
    def __init__(self, x, y, w, h, label):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.clicked = False

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos):
            self.clicked = True
        else:
            self.clicked = False

    def draw(self, win):
        mouse = pygame.mouse.get_pos()
        hover = self.rect.collidepoint(mouse)
        color = (70, 100, 140) if hover else (40, 60, 90)
        pygame.draw.rect(win, color, self.rect, border_radius=6)
        pygame.draw.rect(win, LIGHTGRAY, self.rect, 2, border_radius=6)
        txt = FONT_MED.render(self.label, 1, WHITE)
        win.blit(txt, (self.rect.x + (self.rect.w - txt.get_width()) / 2, self.rect.y + (self.rect.h - txt.get_height()) / 2))

def main():
    global fluid_index
    input_text = ""
    input_active = False
    cargo_value = 0.0
    
    clock = pygame.time.Clock()
    boat = Boat()
    heli = Helicopter()
    
    creatures = []
    
    slider = Slider(50, 640, 350, 12, 0, MAX_CARGO, 0)
    btn_reset = Button(750, 625, 90, 34, "Reset")
    btn_plus  = Button(850, 625, 90, 34, "+1000")
    btn_minus = Button(950, 625, 90, 34, "-1000")
    btn_fluid = Button(1050, 625, 130, 34, "Cycle Fluid")
    
    input_rect = pygame.Rect(430, 630, 280, 30)
    
    def reset_creatures():
        creatures.clear()
        if fluid_index == 0:
            for _ in range(8):
                creatures.append(Creature(is_crocodile=True))
        elif fluid_index == 1:
            for _ in range(10):
                creatures.append(Creature(is_crocodile=False))

    reset_creatures()

    run = True
    while run:
        clock.tick(60)
        WIN.fill(SKY)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if input_rect.collidepoint(event.pos):
                    input_active = True
                else:
                    input_active = False
                    
            if event.type == pygame.KEYDOWN and input_active:
                if event.key == pygame.K_RETURN:
                    try:
                        val = float(input_text)
                        cargo_value = max(0, min(MAX_CARGO, val))
                        slider.value = cargo_value
                    except ValueError:
                        pass
                    input_text = ""
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    if event.unicode.isdigit() or event.unicode == '.':
                        input_text += event.unicode

            slider.handle(event)
            btn_reset.handle(event)
            btn_plus.handle(event)
            btn_minus.handle(event)
            btn_fluid.handle(event)

            if btn_reset.clicked:
                slider.value = 0
                cargo_value = 0.0
                input_text = ""
                fluid_index = 0
                boat = Boat()
                reset_creatures()
            if btn_plus.clicked:
                cargo_value = min(MAX_CARGO, slider.value + 1000)
                slider.value = cargo_value
            if btn_minus.clicked:
                cargo_value = max(0, slider.value - 1000)
                slider.value = cargo_value
            if btn_fluid.clicked:
                fluid_index = (fluid_index + 1) % len(FLUIDS)
                reset_creatures()

        if not input_active:
            cargo_value = slider.value
        else:
            slider.value = cargo_value
            
        boat.cargo_mass = cargo_value
        rho = FLUIDS[fluid_index][1]

        ph = boat.update(rho)
        heli.update()

        pygame.draw.circle(WIN, (255, 235, 130), (1080, 90), 45)

        # Draw base water (solid, so the fish have a background)
        water_base = pygame.Rect(0, WATER_LEVEL_Y, WIDTH, HEIGHT - WATER_LEVEL_Y)
        
        water_color_deep = (32, 92, 150)
        if FLUIDS[fluid_index][0] == "Sea water":
            water_color_deep = (10, 60, 130)
        elif FLUIDS[fluid_index][0] == "Oil":
            water_color_deep = (30, 20, 10)
            
        pygame.draw.rect(WIN, water_color_deep, water_base)

        # Draw the creatures
        for c in creatures:
            c.update()
            c.draw(WIN)

        # Draw the boat on top of the base water
        boat.draw(WIN)
        boat.draw_force_arrows(WIN, ph)
        heli.draw(WIN)

        draw_hud(WIN, ph, FLUIDS[fluid_index][0], rho, cargo_value, boat)

        slider.draw(WIN, "Cargo Slider")
        
        pygame.draw.rect(WIN, WHITE if input_active else GRAY, input_rect, 2)
        txt_surf = FONT_MED.render(input_text if input_active else f"{cargo_value:,.0f}", True, BLACK)
        WIN.blit(txt_surf, (input_rect.x + 5, input_rect.y + 5))
        lbl = FONT_SMALL.render("Type Cargo (kg) + Enter:", 1, WHITE)
        WIN.blit(lbl, (input_rect.x, input_rect.y - 20))

        btn_reset.draw(WIN)
        btn_plus.draw(WIN)
        btn_minus.draw(WIN)
        btn_fluid.draw(WIN)

        pygame.display.update()

    pygame.quit()

def draw_hud(win, ph, fluid_name, rho, cargo, boat):
    panel = pygame.Rect(980, 20, 200, 590)
    s = pygame.Surface((panel.w, panel.h), pygame.SRCALPHA)
    s.fill((20, 30, 45, 220))
    win.blit(s, (panel.x, panel.y))
    pygame.draw.rect(win, LIGHTGRAY, panel, 2)

    lines = [
        ("PHYSICS", FONT_MED, WHITE),
        ("-------------------", FONT_SMALL, GRAY),
        (f"Fluid: {fluid_name}", FONT_SMALL, WHITE),
        (f"rho = {rho:.0f} kg/m3", FONT_SMALL, WHITE),
        ("", FONT_SMALL, WHITE),
        (f"Boat mass  {BOAT_MASS:,.0f} kg", FONT_SMALL, WHITE),
        (f"Cargo      {cargo:,.0f} kg", FONT_SMALL, WHITE),
        (f"Total m    {ph['total_mass']:,.0f} kg", FONT_SMALL, WHITE),
        ("", FONT_SMALL, WHITE),
        (f"W = m*g    {ph['weight']:,.0f} N", FONT_SMALL, BLUE),
        (f"F_b        {ph['buoyant_force']:,.0f} N", FONT_SMALL, RED),
        ("", FONT_SMALL, WHITE),
        (f"V_required {ph['v_required']:.2f} m3", FONT_SMALL, WHITE),
        (f"V_disp     {ph['v_displaced']:.2f} m3", FONT_SMALL, WHITE),
        (f"V_max hull {V_MAX_HULL:.2f} m3", FONT_SMALL, WHITE),
        ("", FONT_SMALL, WHITE),
        (f"Draft      {boat.current_draft:.2f} m", FONT_SMALL, WHITE),
        ("", FONT_SMALL, WHITE),
        ("Equations:", FONT_SMALL, GRAY),
        ("  W = m*g", FONT_SMALL, GRAY),
        ("  V_disp = m/rho", FONT_SMALL, GRAY),
        ("  F_b = rho*V*g", FONT_SMALL, GRAY),
    ]
    y = panel.y + 10
    for txt, fnt, col in lines:
        surf = fnt.render(txt, 1, col)
        win.blit(surf, (panel.x + 10, y))
        y += surf.get_height() + 2

    if ph["floating"]:
        status, col = "FLOATING", GREEN
    else:
        status, col = "OVERLOADED - BOAT SINKING", RED
        
    surf = FONT_BIG.render(status, 1, col)
    win.blit(surf, (WIDTH/2 - surf.get_width()/2 - 200, 20))

if __name__ == "__main__":
    main()