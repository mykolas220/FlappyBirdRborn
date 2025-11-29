import pygame
import random
import sys
import math

# ---------- Config ----------
FPS = 60
WIDTH, HEIGHT = 0, 0 # Set in init
GRAVITY = 0.25
FLAP_VELOCITY = -7
PIPE_SPEED = 4
PIPE_GAP = 200
PIPE_FREQUENCY = 1500

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (100, 100, 100)
CYAN = (0, 255, 255)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)

# Init
pygame.init()
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Flappy Ultimate")

# Icon
try:
    icon = pygame.image.load('icon.png')
    pygame.display.set_icon(icon)
except:
    pass

clock = pygame.time.Clock()
font_lg = pygame.font.SysFont('Segoe UI', 60, bold=True)
font_md = pygame.font.SysFont('Segoe UI', 30)
font_sm = pygame.font.SysFont('Consolas', 20)

# ---------- Game State ----------
GAME_MODE = "MENU" # MENU, PLAYING, PAUSED
SUB_MODE = "CLASSIC" # CLASSIC, FIGHT
DIFFICULTY = "NORMAL" # EASY, NORMAL, HARD, CUSTOM
MAP_THEME = "Plains"
TIME_OF_DAY = 0 # 0-1000
TIME_SPEED = 1

# Players
BIRD_TYPES = ["Owl", "Eagle", "Parrot", "Phoenix", "Dragon", "Duo"]
p1_type = "Owl"
p2_type = "Parrot"

# Console
show_console = False
console_text = ""
console_history = []

# Creative
creative_inventory_open = False

# ---------- Classes ----------

class Bird:
    def __init__(self, x, y, bird_type, key, left_key, right_key):
        self.x = x
        self.y = y
        self.bird_type = bird_type
        self.key = key
        self.left_key = left_key
        self.right_key = right_key
        self.vel = 0
        self.x_vel = 0
        self.rect = pygame.Rect(x, y, 40, 40)
        self.alive = True
        self.score = 0
        self.health = 100
        self.ammo = 0
        self.god_mode = False
        self.wing_angle = 0
        self.gun_type = "PISTOL" # PISTOL, SHOTGUN, SNIPER, MINIGUN
        self.facing_right = True
        
        # Stats & Looks
        self.color = YELLOW
        if bird_type == "Owl": self.color = (101, 67, 33)
        elif bird_type == "Eagle": self.color = WHITE
        elif bird_type == "Parrot": self.color = RED
        elif bird_type == "Phoenix": self.color = ORANGE
        elif bird_type == "Dragon": self.color = (0, 100, 0)
        elif bird_type == "Duo": self.color = (88, 204, 2) # Duo Green

    def flap(self):
        if self.alive or self.god_mode:
            self.vel = FLAP_VELOCITY
            self.wing_angle = -45

    def move(self):
        if self.alive or self.god_mode:
            self.vel += GRAVITY
            self.y += self.vel
            self.x += self.x_vel
            
            self.rect.y = int(self.y)
            self.rect.x = int(self.x)
            
            # Friction
            self.x_vel *= 0.9

            # Wing Animation
            if self.vel < 0: self.wing_angle = -30
            else: 
                self.wing_angle += 5
                if self.wing_angle > 45: self.wing_angle = 45

            # Clamp Y
            if self.y > HEIGHT - 40: 
                self.y = HEIGHT - 40
                if not self.god_mode and SUB_MODE == "CLASSIC": self.alive = False
                elif not self.god_mode: self.vel = -self.vel * 0.6
            if self.y < 0: 
                self.y = 0
                self.vel = 0
            
            # Clamp X (Fight Mode)
            if SUB_MODE == "FIGHT":
                if self.x < 0: self.x = 0
                if self.x > WIDTH - 40: self.x = WIDTH - 40

    def move_horizontal(self, speed):
        if self.alive or self.god_mode:
            self.x_vel = speed
            if speed > 0: self.facing_right = True
            if speed < 0: self.facing_right = False

    def draw(self, win):
        if not self.alive and not self.god_mode: return

        # Glow for God Mode
        if self.god_mode:
            pygame.draw.circle(win, CYAN, self.rect.center, 30, 2)

        try:
            # Draw specific bird type
            if self.bird_type == "Dragon": self.draw_dragon(win)
            elif self.bird_type == "Phoenix": self.draw_phoenix(win)
            elif self.bird_type == "Duo": self.draw_duo(win)
            else: self.draw_generic(win)
        except Exception as e:
            print(f"Error drawing bird {self.bird_type}: {e}")
            self.draw_generic(win)

        # Health Bar
        if SUB_MODE == "FIGHT":
            pygame.draw.rect(win, RED, (self.rect.x, self.rect.y - 10, 40, 5))
            pygame.draw.rect(win, GREEN, (self.rect.x, self.rect.y - 10, 40 * (self.health/100), 5))

    def draw_generic(self, win):
        # Body
        pygame.draw.rect(win, self.color, self.rect, border_radius=8)
        # Face
        eye_x = self.rect.x + 30 if self.facing_right else self.rect.x + 2
        pygame.draw.circle(win, WHITE, (eye_x, self.rect.y + 12), 8)
        pygame.draw.circle(win, BLACK, (eye_x + (2 if self.facing_right else -2), self.rect.y + 12), 3)
        # Beak
        beak_x = self.rect.x + 35 if self.facing_right else self.rect.x - 5
        pygame.draw.polygon(win, ORANGE, [(beak_x, self.rect.y + 18), (beak_x + (10 if self.facing_right else -10), self.rect.y + 23), (beak_x, self.rect.y + 28)])
        # Wing
        wing_surf = pygame.Surface((25, 15), pygame.SRCALPHA)
        pygame.draw.ellipse(wing_surf, (self.color[0]//1.2, self.color[1]//1.2, self.color[2]//1.2), (0,0,25,15))
        rotated_wing = pygame.transform.rotate(wing_surf, -self.wing_angle if self.facing_right else self.wing_angle)
        win.blit(rotated_wing, (self.rect.x - 5, self.rect.y + 15))

    def draw_dragon(self, win):
        # Green Body with scales
        pygame.draw.rect(win, (0, 100, 0), self.rect, border_radius=5)
        # Spikes on back
        for i in range(3):
            spike_x = self.rect.x + 5 + i*10
            pygame.draw.polygon(win, (0, 50, 0), [(spike_x, self.rect.y), (spike_x+5, self.rect.y-10), (spike_x+10, self.rect.y)])
        # Eye
        eye_x = self.rect.x + 30 if self.facing_right else self.rect.x + 5
        pygame.draw.circle(win, YELLOW, (eye_x, self.rect.y + 15), 5)
        pygame.draw.line(win, BLACK, (eye_x, self.rect.y + 10), (eye_x, self.rect.y + 20), 2) # Slit pupil
        # Wing (Bat like)
        wing_color = (139, 0, 0)
        pygame.draw.polygon(win, wing_color, [(self.rect.centerx, self.rect.centery), (self.rect.centerx-20, self.rect.centery-20), (self.rect.centerx+20, self.rect.centery-20)])

    def draw_phoenix(self, win):
        # Orange glowing body
        pygame.draw.rect(win, ORANGE, self.rect, border_radius=10)
        # Fire particles (simple circles)
        if random.random() < 0.5:
            pygame.draw.circle(win, YELLOW, (self.rect.x + random.randint(0, 40), self.rect.y + random.randint(0, 40)), 3)
        # Eye
        eye_x = self.rect.x + 30 if self.facing_right else self.rect.x + 5
        pygame.draw.circle(win, WHITE, (eye_x, self.rect.y + 12), 6)
        # Tail feathers
        pygame.draw.polygon(win, RED, [(self.rect.x, self.rect.y+20), (self.rect.x-10, self.rect.y+10), (self.rect.x-10, self.rect.y+30)])

    def draw_duo(self, win):
        # Green Owl shape
        pygame.draw.ellipse(win, (88, 204, 2), self.rect)
        # Big Eyes
        eye_x_l = int(self.rect.x + 10)
        eye_x_r = int(self.rect.x + 30)
        eye_y = int(self.rect.y + 15)
        pygame.draw.circle(win, WHITE, (eye_x_l, eye_y), 10)
        pygame.draw.circle(win, WHITE, (eye_x_r, eye_y), 10)
        pygame.draw.circle(win, BLACK, (eye_x_l + 2, eye_y), 4)
        pygame.draw.circle(win, BLACK, (eye_x_r - 2, eye_y), 4)
        # Beak
        cx, cy = int(self.rect.centerx), int(self.rect.centery)
        pygame.draw.polygon(win, ORANGE, [(cx-5, cy), (cx+5, cy), (cx, cy+8)])

class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = 80
        gap = PIPE_GAP
        if DIFFICULTY == "EASY": gap = 250
        if DIFFICULTY == "HARD": gap = 150
        
        self.height = random.randint(100, HEIGHT - gap - 100)
        self.top_rect = pygame.Rect(x, 0, self.width, self.height)
        self.bot_rect = pygame.Rect(x, self.height + gap, self.width, HEIGHT - (self.height + gap))
        self.passed = False

    def move(self):
        speed = PIPE_SPEED
        if DIFFICULTY == "EASY": speed = 3
        if DIFFICULTY == "HARD": speed = 6
        self.x -= speed
        self.top_rect.x = self.x
        self.bot_rect.x = self.x

    def draw(self, win):
        color = (0, 200, 0)
        if MAP_THEME == "Cave": color = (100, 100, 100)
        if MAP_THEME == "Forest": color = (139, 69, 19)
        if MAP_THEME == "Mountains": color = (150, 150, 180)
        
        pygame.draw.rect(win, color, self.top_rect)
        pygame.draw.rect(win, color, self.bot_rect)
        pygame.draw.rect(win, BLACK, self.top_rect, 3)
        pygame.draw.rect(win, BLACK, self.bot_rect, 3)

class Bullet:
    def __init__(self, x, y, direction, owner, btype="PISTOL"):
        self.rect = pygame.Rect(x, y, 10, 5)
        self.direction = direction
        self.owner = owner
        self.btype = btype
        self.speed = 15
        self.damage = 10
        self.color = YELLOW
        
        if btype == "SNIPER":
            self.speed = 30
            self.damage = 40
            self.rect.width = 20
            self.color = RED
        elif btype == "SHOTGUN":
            self.speed = 12
            self.damage = 15
            self.rect.height = 8
            self.color = ORANGE
        elif btype == "MINIGUN":
            self.speed = 20
            self.damage = 5
            self.rect.width = 5
            self.color = WHITE

    def move(self):
        self.rect.x += self.speed * self.direction

    def draw(self, win):
        pygame.draw.rect(win, self.color, self.rect)

class Item:
    def __init__(self, x, y, type="AMMO"):
        self.rect = pygame.Rect(x, y, 30, 30)
        self.type = type # AMMO, HEALTH, GUN_SNIPER, GUN_SHOTGUN, GUN_MINIGUN
    
    def move(self):
        self.rect.x -= 3
    
    def draw(self, win):
        color = PURPLE
        label = "?"
        if self.type == "AMMO": 
            color = PURPLE
            label = "A"
        elif self.type == "HEALTH": 
            color = RED
            label = "H"
        elif "GUN" in self.type:
            color = BLUE
            label = "G"
            
        pygame.draw.rect(win, color, self.rect)
        pygame.draw.rect(win, WHITE, self.rect, 2)
        txt = font_sm.render(label, True, WHITE)
        win.blit(txt, (self.rect.x + 8, self.rect.y + 5))

class Button:
    def __init__(self, text, x, y, w, h, action, color=(0, 100, 200)):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)
        self.action = action
        self.base_color = color
        self.hover = False

    def draw(self, win):
        color = (min(self.base_color[0]+50, 255), min(self.base_color[1]+50, 255), min(self.base_color[2]+50, 255)) if self.hover else self.base_color
        pygame.draw.rect(win, color, self.rect, border_radius=10)
        pygame.draw.rect(win, WHITE, self.rect, 3, border_radius=10)
        
        txt = font_md.render(self.text, True, WHITE)
        win.blit(txt, (self.rect.centerx - txt.get_width()//2, self.rect.centery - txt.get_height()//2))

    def check_click(self, pos):
        if self.rect.collidepoint(pos): return self.action
        return None

    def check_hover(self, pos):
        self.hover = self.rect.collidepoint(pos)

# ---------- Globals ----------
p1 = None
p2 = None
pipes = []
bullets = []
items = []
buttons = []
particles = [] # For cave dust

def init_game():
    global p1, p2, pipes, bullets, items, particles
    p1 = Bird(100, HEIGHT//2, p1_type, pygame.K_SPACE, pygame.K_a, pygame.K_d)
    p2 = Bird(100, HEIGHT//2 + 50, p2_type, pygame.K_RETURN, pygame.K_LEFT, pygame.K_RIGHT)
    pipes = []
    bullets = []
    items = []
    particles = []

def setup_menu():
    global buttons
    cx = WIDTH // 2
    cy = HEIGHT // 2
    buttons = [
        Button("PLAY CLASSIC", cx - 320, cy - 150, 300, 80, "START_CLASSIC", (0, 150, 0)),
        Button("PLAY FIGHT", cx + 20, cy - 150, 300, 80, "START_FIGHT", (150, 0, 0)),
        
        Button(f"Difficulty: {DIFFICULTY}", cx - 320, cy - 50, 300, 60, "TOGGLE_DIFF"),
        Button(f"Map: {MAP_THEME}", cx + 20, cy - 50, 300, 60, "TOGGLE_MAP"),
        
        Button(f"P1: {p1_type}", cx - 320, cy + 30, 300, 60, "TOGGLE_P1"),
        Button(f"P2: {p2_type}", cx + 20, cy + 30, 300, 60, "TOGGLE_P2"),
        
        Button("EXIT", cx - 100, cy + 150, 200, 60, "EXIT", (50, 50, 50))
    ]

def draw_creative_inventory():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    screen.blit(overlay, (0,0))
    
    cx, cy = WIDTH//2, HEIGHT//2
    pygame.draw.rect(screen, GRAY, (cx - 300, cy - 250, 600, 500), border_radius=20)
    pygame.draw.rect(screen, WHITE, (cx - 300, cy - 250, 600, 500), 5, border_radius=20)
    
    title = font_lg.render("CREATIVE MENU", True, WHITE)
    screen.blit(title, (cx - title.get_width()//2, cy - 230))
    
    items_list = [
        ("Give Ammo", (cx - 200, cy - 100)),
        ("Heal All", (cx, cy - 100)),
        ("God Mode", (cx + 200, cy - 100)),
        ("Give Sniper", (cx - 200, cy)),
        ("Give Shotgun", (cx, cy)),
        ("Give Minigun", (cx + 200, cy)),
        ("Clear Pipes", (cx - 200, cy + 100)),
        ("Toggle Day/Night", (cx, cy + 100)),
        ("Close (E)", (cx + 200, cy + 100))
    ]
    
    for text, pos in items_list:
        btn_rect = pygame.Rect(pos[0]-90, pos[1]-30, 180, 60)
        pygame.draw.rect(screen, BLUE, btn_rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, btn_rect, 2, border_radius=10)
        txt = font_sm.render(text, True, WHITE)
        screen.blit(txt, (btn_rect.centerx - txt.get_width()//2, btn_rect.centery - txt.get_height()//2))
        
        if pygame.mouse.get_pressed()[0]:
            mpos = pygame.mouse.get_pos()
            if btn_rect.collidepoint(mpos):
                handle_creative_action(text)
                pygame.time.delay(200)

def handle_creative_action(action):
    global creative_inventory_open, TIME_OF_DAY
    if action == "Close (E)": creative_inventory_open = False
    if action == "Give Ammo": 
        p1.ammo += 50
        p2.ammo += 50
    if action == "Heal All":
        p1.health = 100
        p2.health = 100
        p1.alive = True
        p2.alive = True
    if action == "God Mode":
        p1.god_mode = not p1.god_mode
        p2.god_mode = not p2.god_mode
    if action == "Give Sniper":
        p1.gun_type = "SNIPER"
        p2.gun_type = "SNIPER"
    if action == "Give Shotgun":
        p1.gun_type = "SHOTGUN"
        p2.gun_type = "SHOTGUN"
    if action == "Give Minigun":
        p1.gun_type = "MINIGUN"
        p2.gun_type = "MINIGUN"
    if action == "Clear Pipes":
        pipes.clear()
    if action == "Toggle Day/Night":
        TIME_OF_DAY = (TIME_OF_DAY + 500) % 1000

def process_command(cmd):
    global GAME_MODE, DIFFICULTY, TIME_OF_DAY
    parts = cmd.split()
    if not parts: return
    op = parts[0].lower()
    
    if op == "/gamemode":
        if len(parts) > 1:
            if parts[1] in ["c", "creative", "1"]:
                p1.god_mode = True
                p2.god_mode = True
                console_history.append("Set gamemode to Creative")
            elif parts[1] in ["s", "survival", "0"]:
                p1.god_mode = False
                p2.god_mode = False
                console_history.append("Set gamemode to Survival")
    elif op == "/give":
        if len(parts) > 1:
            if parts[1] == "gun":
                p1.ammo += 100
                p2.ammo += 100
                console_history.append("Gave 100 ammo")
            elif parts[1] == "sniper":
                p1.gun_type = "SNIPER"
                p2.gun_type = "SNIPER"
                console_history.append("Gave Snipers")
    elif op == "/time":
        if len(parts) > 1:
            try:
                TIME_OF_DAY = int(parts[1])
                console_history.append(f"Set time to {TIME_OF_DAY}")
            except: pass
    elif op == "/difficulty":
        if len(parts) > 1:
            DIFFICULTY = parts[1].upper()
            console_history.append(f"Set difficulty to {DIFFICULTY}")
    elif op == "/kill":
        p1.alive = False
        p2.alive = False
        console_history.append("Killed all players")
    else:
        console_history.append(f"Unknown command: {op}")

def draw_background():
    if MAP_THEME == "Plains":
        screen.fill((135, 206, 235))
        pygame.draw.rect(screen, (34, 139, 34), (0, HEIGHT-50, WIDTH, 50))
    elif MAP_THEME == "Cave":
        screen.fill((30, 30, 30))
        pygame.draw.rect(screen, (50, 50, 50), (0, HEIGHT-50, WIDTH, 50))
        # Cave Dust
        if random.random() < 0.1:
            particles.append([random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(2, 5)])
        for p in particles:
            p[1] += 1
            pygame.draw.circle(screen, (100, 100, 100), (p[0], p[1]), p[2])
            if p[1] > HEIGHT: particles.remove(p)
    elif MAP_THEME == "Forest":
        screen.fill((100, 150, 100))
        pygame.draw.rect(screen, (101, 67, 33), (0, HEIGHT-50, WIDTH, 50))
    elif MAP_THEME == "Mountains":
        screen.fill((200, 220, 255)) # Icy Sky
        # Draw Mountains
        pygame.draw.polygon(screen, (100, 100, 120), [(0, HEIGHT), (300, HEIGHT-400), (600, HEIGHT)])
        pygame.draw.polygon(screen, (120, 120, 140), [(400, HEIGHT), (800, HEIGHT-500), (1200, HEIGHT)])
        pygame.draw.polygon(screen, (150, 150, 170), [(900, HEIGHT), (WIDTH, HEIGHT-300), (WIDTH+200, HEIGHT)])
        pygame.draw.rect(screen, WHITE, (0, HEIGHT-50, WIDTH, 50)) # Snow

def main():
    global GAME_MODE, SUB_MODE, DIFFICULTY, MAP_THEME, p1_type, p2_type, TIME_OF_DAY, show_console, console_text, creative_inventory_open
    
    init_game()
    setup_menu()
    
    run = True
    while run:
        dt = clock.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()
        
        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT: run = False
            
            if event.type == pygame.KEYDOWN:
                if show_console:
                    if event.key == pygame.K_RETURN:
                        process_command(console_text)
                        console_text = ""
                        show_console = False
                    elif event.key == pygame.K_BACKSPACE:
                        console_text = console_text[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        show_console = False
                    else:
                        console_text += event.unicode
                else:
                    if event.key == pygame.K_SLASH:
                        show_console = True
                    elif event.key == pygame.K_e and GAME_MODE == "PLAYING":
                        creative_inventory_open = not creative_inventory_open
                    elif event.key == pygame.K_ESCAPE:
                        if creative_inventory_open: creative_inventory_open = False
                        elif GAME_MODE == "PLAYING": GAME_MODE = "MENU"
                        elif GAME_MODE == "MENU": run = False
                    
                    if GAME_MODE == "PLAYING" and not creative_inventory_open:
                        if event.key == p1.key: p1.flap()
                        if event.key == p2.key: p2.flap()
                        
                        # Shooting
                        if SUB_MODE == "FIGHT":
                            if event.key == p1.key and p1.ammo > 0:
                                p1.ammo -= 1
                                if p1.gun_type == "SHOTGUN":
                                    bullets.append(Bullet(p1.rect.right, p1.rect.centery, 1, p1, "SHOTGUN"))
                                    bullets.append(Bullet(p1.rect.right, p1.rect.centery-10, 1, p1, "SHOTGUN"))
                                    bullets.append(Bullet(p1.rect.right, p1.rect.centery+10, 1, p1, "SHOTGUN"))
                                else:
                                    bullets.append(Bullet(p1.rect.right, p1.rect.centery, 1, p1, p1.gun_type))
                            
                            if event.key == p2.key and p2.ammo > 0:
                                p2.ammo -= 1
                                if p2.gun_type == "SHOTGUN":
                                    bullets.append(Bullet(p2.rect.left, p2.rect.centery, -1, p2, "SHOTGUN"))
                                    bullets.append(Bullet(p2.rect.left, p2.rect.centery-10, -1, p2, "SHOTGUN"))
                                    bullets.append(Bullet(p2.rect.left, p2.rect.centery+10, -1, p2, "SHOTGUN"))
                                else:
                                    bullets.append(Bullet(p2.rect.left, p2.rect.centery, -1, p2, p2.gun_type))

            if event.type == pygame.MOUSEBUTTONDOWN and not show_console:
                if GAME_MODE == "MENU":
                    for btn in buttons:
                        action = btn.check_click(mouse_pos)
                        if action == "START_CLASSIC": 
                            GAME_MODE = "PLAYING"
                            SUB_MODE = "CLASSIC"
                            init_game()
                        if action == "START_FIGHT": 
                            GAME_MODE = "PLAYING"
                            SUB_MODE = "FIGHT"
                            init_game()
                        if action == "EXIT": run = False
                        if action == "TOGGLE_DIFF":
                            diffs = ["EASY", "NORMAL", "HARD"]
                            DIFFICULTY = diffs[(diffs.index(DIFFICULTY)+1)%3]
                            setup_menu()
                        if action == "TOGGLE_MAP":
                            themes = ["Plains", "Cave", "Forest", "Mountains"]
                            MAP_THEME = themes[(themes.index(MAP_THEME)+1)%len(themes)]
                            setup_menu()
                        if action == "TOGGLE_P1":
                            p1_type = BIRD_TYPES[(BIRD_TYPES.index(p1_type)+1)%len(BIRD_TYPES)]
                            setup_menu()
                        if action == "TOGGLE_P2":
                            p2_type = BIRD_TYPES[(BIRD_TYPES.index(p2_type)+1)%len(BIRD_TYPES)]
                            setup_menu()

        # Logic
        if GAME_MODE == "PLAYING" and not creative_inventory_open:
            TIME_OF_DAY = (TIME_OF_DAY + TIME_SPEED) % 1000
            
            # Movement Input
            keys = pygame.key.get_pressed()
            if SUB_MODE == "FIGHT":
                if keys[p1.left_key]: p1.move_horizontal(-5)
                elif keys[p1.right_key]: p1.move_horizontal(5)
                else: p1.move_horizontal(0)
                
                if keys[p2.left_key]: p2.move_horizontal(-5)
                elif keys[p2.right_key]: p2.move_horizontal(5)
                else: p2.move_horizontal(0)
            
            p1.move()
            p2.move()
            
            # Pipes
            if SUB_MODE == "CLASSIC":
                if pygame.time.get_ticks() % PIPE_FREQUENCY < 20:
                    if len(pipes) == 0 or pipes[-1].x < WIDTH - 300:
                        pipes.append(Pipe(WIDTH))
                
                for p in pipes[:]:
                    p.move()
                    if p.x < -100: pipes.remove(p)
                    for bird in [p1, p2]:
                        if not bird.god_mode and bird.alive:
                            if bird.rect.colliderect(p.top_rect) or bird.rect.colliderect(p.bot_rect):
                                bird.alive = False
                            if not p.passed and p.x < bird.x:
                                bird.score += 1
                                if bird == p1: p.passed = True

            # Fight
            if SUB_MODE == "FIGHT":
                if random.randint(0, 100) < 2:
                    itype = "AMMO"
                    r = random.random()
                    if r < 0.1: itype = "GUN_SNIPER"
                    elif r < 0.2: itype = "GUN_SHOTGUN"
                    elif r < 0.3: itype = "GUN_MINIGUN"
                    elif r < 0.5: itype = "HEALTH"
                    items.append(Item(WIDTH, random.randint(50, HEIGHT-50), itype))
                
                for i in items[:]:
                    i.move()
                    if i.rect.x < -50: items.remove(i)
                    for bird in [p1, p2]:
                        if bird.alive and bird.rect.colliderect(i.rect):
                            if i.type == "AMMO": bird.ammo += 10
                            elif i.type == "HEALTH": bird.health = min(100, bird.health + 25)
                            elif "GUN" in i.type: bird.gun_type = i.type.split("_")[1]
                            if i in items: items.remove(i)

                for b in bullets[:]:
                    b.move()
                    if b.rect.x < 0 or b.rect.x > WIDTH: bullets.remove(b)
                    for bird in [p1, p2]:
                        if bird != b.owner and bird.alive and b.rect.colliderect(bird.rect):
                            if not bird.god_mode:
                                bird.health -= b.damage
                                if bird.health <= 0: bird.alive = False
                            if b in bullets: bullets.remove(b)

        # Drawing
        draw_background()

        # Day/Night Overlay
        if TIME_OF_DAY > 500:
            alpha = int(150 * math.sin((TIME_OF_DAY-500)/500 * 3.14))
            night_surf = pygame.Surface((WIDTH, HEIGHT))
            night_surf.fill((0, 0, 50))
            night_surf.set_alpha(alpha)
            screen.blit(night_surf, (0,0))

        if GAME_MODE == "MENU":
            title = font_lg.render("FLAPPY ULTIMATE", True, WHITE)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
            for btn in buttons:
                btn.check_hover(mouse_pos)
                btn.draw(screen)
        
        elif GAME_MODE == "PLAYING":
            for p in pipes: p.draw(screen)
            for i in items: i.draw(screen)
            for b in bullets: b.draw(screen)
            p1.draw(screen)
            p2.draw(screen)
            
            # HUD
            score_txt = font_md.render(f"P1: {p1.score} | P2: {p2.score}", True, WHITE)
            screen.blit(score_txt, (20, 20))
            
            if SUB_MODE == "FIGHT":
                ammo_txt = font_sm.render(f"P1: {p1.ammo} ({p1.gun_type}) | P2: {p2.ammo} ({p2.gun_type})", True, WHITE)
                screen.blit(ammo_txt, (20, 60))

            if creative_inventory_open:
                draw_creative_inventory()

        # Console Overlay
        if show_console:
            pygame.draw.rect(screen, (0, 0, 0, 180), (0, HEIGHT-40, WIDTH, 40))
            txt = font_sm.render(">" + console_text, True, WHITE)
            screen.blit(txt, (10, HEIGHT-35))
            
            # History
            y = HEIGHT - 70
            for line in reversed(console_history[-5:]):
                h_txt = font_sm.render(line, True, (200, 200, 200))
                screen.blit(h_txt, (10, y))
                y -= 25

        pygame.display.update()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
