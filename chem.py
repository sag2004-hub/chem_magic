import cv2
import mediapipe as mp
import pygame
import sys
import math
import random

# ─── MediaPipe Setup ────────────────────────────────────────────────────────
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.6
)

# ─── Flame test colors (scientifically accurate RGB values) ─────────────────────────
metals = {
    "Li": {"name": "Lithium",   "color": (220,  30,  50), "pos": (60,  100)},   # Crimson/Carmine red
    "Na": {"name": "Sodium",    "color": (255, 200,  30), "pos": (150, 100)},   # Intense yellow-orange
    "K":  {"name": "Potassium", "color": (200,  80, 220), "pos": (240, 100)},   # Lilac/Violet
    "Ca": {"name": "Calcium",   "color": (255, 100,  20), "pos": (330, 100)},   # Brick red/Orange
    "Sr": {"name": "Strontium", "color": (255,  40,  60), "pos": (420, 100)},   # Bright crimson
    "Ba": {"name": "Barium",    "color": ( 80, 255,  80), "pos": (510, 100)},   # Yellowish green
    "Cu": {"name": "Copper",    "color": ( 30, 220, 180), "pos": (600, 100)},   # Blue-green/Cyan
    "Rb": {"name": "Rubidium",  "color": (180,  50, 180), "pos": (690, 100)},   # Red-violet
    "Cs": {"name": "Cesium",    "color": (140,  90, 255), "pos": (780, 100)},   # Blue-violet
    "Pb": {"name": "Lead",      "color": (160, 190, 230), "pos": (100, 220)},   # Pale blue
    "B":  {"name": "Boron",     "color": (120, 255, 120), "pos": (190, 220)},   # Bright green
    "In": {"name": "Indium",    "color": (100, 150, 255), "pos": (280, 220)},   # Indigo/Blue
    "Tl": {"name": "Thallium",  "color": (140, 255, 100), "pos": (370, 220)},   # Green
    "Zn": {"name": "Zinc",      "color": (180, 230, 180), "pos": (460, 220)},   # Bluish-green
    "As": {"name": "Arsenic",   "color": (180, 200, 255), "pos": (550, 220)},   # Pale blue
    "Se": {"name": "Selenium",  "color": (100, 180, 255), "pos": (640, 220)}    # Sky blue
}

# ─── Pygame Initialization ──────────────────────────────────────────────────
pygame.init()
WIDTH, HEIGHT = 900, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Virtual Chemistry Lab - Flame Test Experiment")
clock = pygame.time.Clock()

# Lab color scheme
LAB_WALL = (245, 245, 240)
BENCH_WOOD = (139, 115, 85)
BENCH_DARK = (101, 84, 63)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LABEL_BG = (250, 248, 245)
LABEL_BORDER = (80, 80, 80)
STEEL = (180, 190, 195)
STEEL_DARK = (120, 130, 135)

VIAL_SIZE = 60
flame_particles = []
frame_counter = 0
smoke_particles = []

# Create a separate surface for flame effects
flame_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

# ─── Helper Functions ───────────────────────────────────────────────────────
def draw_lab_background():
    # Wall with subtle gradient
    for y in range(0, HEIGHT, 2):
        color_factor = 1.0 - (y / HEIGHT) * 0.08
        color = tuple(int(c * color_factor) for c in LAB_WALL)
        pygame.draw.line(screen, color, (0, y), (WIDTH, y), 2)
    
    # Lab bench
    bench_y = 340
    pygame.draw.rect(screen, BENCH_DARK, (0, bench_y, WIDTH, HEIGHT - bench_y))
    pygame.draw.rect(screen, BENCH_WOOD, (0, bench_y, WIDTH, HEIGHT - bench_y - 20))
    
    # Bench edge highlight
    pygame.draw.line(screen, (160, 135, 100), (0, bench_y), (WIDTH, bench_y), 3)
    
    # Wood grain lines
    for i in range(5):
        y = bench_y + 40 + i * 40
        pygame.draw.line(screen, BENCH_DARK, (0, y), (WIDTH, y), 1)

def draw_beakers():
    """Draw laboratory beakers on the bench"""
    # Left beaker
    beaker1_x, beaker1_y = 700, 480
    pygame.draw.polygon(screen, (200, 220, 240), [
        (beaker1_x - 30, beaker1_y),
        (beaker1_x - 25, beaker1_y - 60),
        (beaker1_x + 25, beaker1_y - 60),
        (beaker1_x + 30, beaker1_y)
    ])
    pygame.draw.polygon(screen, (150, 180, 210), [
        (beaker1_x - 30, beaker1_y),
        (beaker1_x - 25, beaker1_y - 60),
        (beaker1_x + 25, beaker1_y - 60),
        (beaker1_x + 30, beaker1_y)
    ], 2)
    # Water inside
    pygame.draw.polygon(screen, (100, 180, 220), [
        (beaker1_x - 28, beaker1_y - 5),
        (beaker1_x - 23, beaker1_y - 40),
        (beaker1_x + 23, beaker1_y - 40),
        (beaker1_x + 28, beaker1_y - 5)
    ])
    
    # Right beaker
    beaker2_x, beaker2_y = 800, 470
    pygame.draw.polygon(screen, (200, 220, 240), [
        (beaker2_x - 25, beaker2_y),
        (beaker2_x - 22, beaker2_y - 50),
        (beaker2_x + 22, beaker2_y - 50),
        (beaker2_x + 25, beaker2_y)
    ])
    pygame.draw.polygon(screen, (150, 180, 210), [
        (beaker2_x - 25, beaker2_y),
        (beaker2_x - 22, beaker2_y - 50),
        (beaker2_x + 22, beaker2_y - 50),
        (beaker2_x + 25, beaker2_y)
    ], 2)

def draw_erlenmeyer_flask():
    """Draw an Erlenmeyer flask"""
    flask_x, flask_y = 650, 520
    
    # Flask body
    flask_points = [
        (flask_x, flask_y),
        (flask_x - 35, flask_y - 50),
        (flask_x - 20, flask_y - 80),
        (flask_x - 15, flask_y - 100),
        (flask_x + 15, flask_y - 100),
        (flask_x + 20, flask_y - 80),
        (flask_x + 35, flask_y - 50)
    ]
    pygame.draw.polygon(screen, (210, 230, 245), flask_points)
    pygame.draw.polygon(screen, (160, 190, 220), flask_points, 2)
    
    # Liquid inside
    liquid_points = [
        (flask_x - 2, flask_y - 10),
        (flask_x - 30, flask_y - 45),
        (flask_x - 18, flask_y - 70),
        (flask_x + 18, flask_y - 70),
        (flask_x + 30, flask_y - 45),
        (flask_x + 2, flask_y - 10)
    ]
    pygame.draw.polygon(screen, (255, 180, 100), liquid_points)
    
    # Flask neck
    pygame.draw.rect(screen, (210, 230, 245), (flask_x - 10, flask_y - 120, 20, 20))
    pygame.draw.rect(screen, (160, 190, 220), (flask_x - 10, flask_y - 120, 20, 20), 2)

def draw_microscope():
    """Draw a microscope"""
    mic_x, mic_y = 750, 400
    
    # Base
    pygame.draw.ellipse(screen, (100, 110, 120), (mic_x - 30, mic_y, 60, 15))
    
    # Arm
    pygame.draw.rect(screen, (120, 130, 140), (mic_x - 5, mic_y - 50, 10, 50))
    pygame.draw.circle(screen, (140, 150, 160), (mic_x, mic_y - 50), 8)
    
    # Head
    pygame.draw.circle(screen, (110, 120, 130), (mic_x, mic_y - 70), 15)
    
    # Eyepiece
    pygame.draw.rect(screen, (90, 100, 110), (mic_x - 6, mic_y - 90, 12, 20))
    pygame.draw.circle(screen, (70, 80, 90), (mic_x, mic_y - 92), 8)

def draw_periodic_table_poster():
    """Draw a mini periodic table poster on the wall"""
    poster_x, poster_y = 700, 150
    poster_w, poster_h = 150, 100
    
    # Poster background
    pygame.draw.rect(screen, WHITE, (poster_x, poster_y, poster_w, poster_h))
    pygame.draw.rect(screen, (100, 100, 120), (poster_x, poster_y, poster_w, poster_h), 3)
    
    # Title
    font = pygame.font.SysFont("Arial", 10, bold=True)
    title = font.render("PERIODIC TABLE", True, (50, 50, 70))
    screen.blit(title, (poster_x + 20, poster_y + 10))
    
    # Draw mini element boxes
    colors = [(200, 100, 100), (100, 200, 100), (100, 100, 200), (200, 200, 100)]
    for row in range(3):
        for col in range(6):
            color = colors[(row + col) % len(colors)]
            box_x = poster_x + 15 + col * 22
            box_y = poster_y + 30 + row * 22
            pygame.draw.rect(screen, color, (box_x, box_y, 18, 18))
            pygame.draw.rect(screen, (80, 80, 90), (box_x, box_y, 18, 18), 1)

def draw_lab_notebook():
    """Draw a lab notebook"""
    notebook_x, notebook_y = 50, 500
    
    # Notebook cover
    pygame.draw.rect(screen, (80, 120, 160), (notebook_x, notebook_y, 80, 60), border_radius=3)
    pygame.draw.rect(screen, (60, 90, 130), (notebook_x, notebook_y, 80, 60), 2, border_radius=3)
    
    # Spiral binding
    for i in range(5):
        pygame.draw.circle(screen, (200, 200, 210), (notebook_x + 10 + i * 15, notebook_y), 3)
    
    # Label
    small_font = pygame.font.SysFont("Arial", 9, bold=True)
    label = small_font.render("LAB", True, WHITE)
    screen.blit(label, (notebook_x + 28, notebook_y + 20))
    label2 = small_font.render("NOTES", True, WHITE)
    screen.blit(label2, (notebook_x + 20, notebook_y + 35))

def draw_chemical_vials():
    font = pygame.font.SysFont("Arial", 14, bold=True)
    small_font = pygame.font.SysFont("Arial", 11)
    
    for symbol, data in metals.items():
        x, y = data["pos"]
        color = data["color"]
        
        # Vial shadow
        shadow = pygame.Surface((VIAL_SIZE + 4, VIAL_SIZE + 14), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 30), shadow.get_rect())
        screen.blit(shadow, (x - VIAL_SIZE//2 + 2, y - 18))
        
        # Vial glass body
        vial_rect = pygame.Rect(x - VIAL_SIZE//2, y - 20, VIAL_SIZE, VIAL_SIZE + 10)
        pygame.draw.rect(screen, (220, 235, 245), vial_rect, border_radius=5)
        pygame.draw.rect(screen, (180, 200, 220), vial_rect, 2, border_radius=5)
        
        # Chemical solution inside
        solution_rect = pygame.Rect(x - VIAL_SIZE//2 + 5, y + 10, VIAL_SIZE - 10, 45)
        solution_color = tuple(min(255, c + 100) for c in color[:3])
        pygame.draw.rect(screen, solution_color, solution_rect, border_radius=3)
        
        # Glass shine effect
        shine = pygame.Surface((15, 35), pygame.SRCALPHA)
        pygame.draw.ellipse(shine, (255, 255, 255, 100), shine.get_rect())
        screen.blit(shine, (x - VIAL_SIZE//2 + 8, y - 10))
        
        # Cap/stopper
        cap_rect = pygame.Rect(x - VIAL_SIZE//2 + 15, y - 25, VIAL_SIZE - 30, 10)
        pygame.draw.rect(screen, STEEL_DARK, cap_rect, border_radius=2)
        pygame.draw.rect(screen, STEEL, cap_rect, border_radius=2)
        
        # Label
        label_width = VIAL_SIZE - 8
        label_height = 35
        label_rect = pygame.Rect(x - label_width//2, y + 20, label_width, label_height)
        pygame.draw.rect(screen, LABEL_BG, label_rect, border_radius=2)
        pygame.draw.rect(screen, LABEL_BORDER, label_rect, 1, border_radius=2)
        
        # Chemical symbol
        symbol_text = font.render(symbol, True, BLACK)
        screen.blit(symbol_text, (x - symbol_text.get_width()//2, y + 22))
        
        # Chemical name
        name_text = small_font.render(data["name"], True, (60, 60, 60))
        screen.blit(name_text, (x - name_text.get_width()//2, y + 39))

def draw_bunsen_burner(flame_color, intensity=1.0):
    burner_x = WIDTH // 2
    burner_y = HEIGHT - 120
    
    # Base platform
    pygame.draw.ellipse(screen, STEEL_DARK, (burner_x - 50, burner_y + 80, 100, 20))
    pygame.draw.ellipse(screen, STEEL, (burner_x - 50, burner_y + 78, 100, 20))
    
    # Burner column
    pygame.draw.rect(screen, STEEL_DARK, (burner_x - 15, burner_y + 20, 30, 60))
    pygame.draw.rect(screen, STEEL, (burner_x - 14, burner_y + 20, 28, 60))
    
    # Air control collar
    pygame.draw.ellipse(screen, (100, 100, 110), (burner_x - 22, burner_y + 45, 44, 15))
    pygame.draw.line(screen, (70, 70, 80), (burner_x - 22, burner_y + 52), (burner_x + 22, burner_y + 52), 2)
    
    # Burner top/barrel
    barrel_points = [
        (burner_x - 20, burner_y + 20),
        (burner_x - 18, burner_y - 5),
        (burner_x + 18, burner_y - 5),
        (burner_x + 20, burner_y + 20)
    ]
    pygame.draw.polygon(screen, STEEL_DARK, barrel_points)
    pygame.draw.polygon(screen, STEEL, barrel_points, 0)
    pygame.draw.lines(screen, (160, 170, 175), False, barrel_points, 2)
    
    # Top opening
    pygame.draw.ellipse(screen, (50, 50, 60), (burner_x - 18, burner_y - 8, 36, 8))

def draw_realistic_flame(x, y, color, intensity):
    global frame_counter, smoke_particles
    
    if intensity < 0.1:
        return
    
    # Clear flame surface
    flame_surface.fill((0, 0, 0, 0))
    
    # Large and prominent flame
    flame_height = 180 + 25 * math.sin(frame_counter * 0.12)
    base_width = 55 * intensity
    
    # BLUE BASE FLAME - FULLY COVERS BURNER OPENING
    blue_base_height = 45
    blue_points = [
        (x - 30, y),       # Wide enough to cover burner
        (x - 22, y - blue_base_height),
        (x - 10, y - blue_base_height - 15),
        (x + 10, y - blue_base_height - 15),
        (x + 22, y - blue_base_height),
        (x + 30, y)
    ]
    pygame.draw.polygon(flame_surface, (60, 130, 255, int(220 * intensity)), blue_points)
    
    # Inner bright blue cone
    inner_blue = [
        (x - 18, y - 5),
        (x - 10, y - 35),
        (x + 10, y - 35),
        (x + 18, y - 5)
    ]
    pygame.draw.polygon(flame_surface, (100, 170, 255, int(200 * intensity)), inner_blue)
    
    # Outer glow layers
    glow_layers = [
        (1.8, 25),
        (1.5, 45),
        (1.2, 70),
        (0.9, 100)
    ]
    
    # Start colored flame above blue base
    flame_start_y = y - 40
    
    for scale, alpha in glow_layers:
        glow_height = (flame_height - 40) * scale
        glow_width = base_width * scale
        glow_color = (int(color[0]), int(color[1]), int(color[2]), int(alpha * intensity))
        
        glow_points = []
        segments = 12
        for j in range(segments + 1):
            t = j / segments
            angle = t * math.pi
            
            wave = math.sin(t * 8 + frame_counter * 0.18) * 8
            width = glow_width * math.sin(angle) * (1.0 - t * 0.3) + wave
            height = t * glow_height
            
            px = x + math.cos(angle - math.pi/2) * width
            py = flame_start_y - height
            glow_points.append((int(px), int(py)))
        
        pygame.draw.polygon(flame_surface, glow_color, glow_points)
    
    # Main flame body
    main_height = (flame_height - 40) * 0.85
    for layer in range(3):
        alpha = 220 - layer * 40
        layer_scale = 1.0 - layer * 0.15
        
        flame_color = (
            min(255, int(color[0] * 1.1 + 40)),
            min(255, int(color[1] * 1.1 + 40)),
            min(255, int(color[2] * 1.1 + 40)),
            alpha
        )
        
        flame_points = []
        segments = 15
        for j in range(segments + 1):
            t = j / segments
            angle = t * math.pi
            
            wave = math.sin(t * 6 + frame_counter * 0.15 + layer * 0.5) * 6 * intensity
            width = base_width * layer_scale * math.sin(angle) * (1.0 - t * 0.4) + wave
            height = t * main_height * layer_scale
            
            px = x + math.cos(angle - math.pi/2) * width
            py = flame_start_y - height
            flame_points.append((int(px), int(py)))
        
        pygame.draw.polygon(flame_surface, flame_color, flame_points)
    
    # Bright white-hot core
    core_height = (flame_height - 40) * 0.6
    core_width = base_width * 0.4
    
    for i in range(3):
        core_alpha = 240 - i * 60
        core_scale = 1.0 - i * 0.25
        
        core_color = (255, 255, min(255, 200 + int(color[1] * 0.2)), core_alpha)
        
        core_points = []
        segments = 10
        for j in range(segments + 1):
            t = j / segments
            angle = t * math.pi
            
            width = core_width * core_scale * math.sin(angle) * (1.0 - t * 0.5)
            height = t * core_height * core_scale
            
            px = x + math.cos(angle - math.pi/2) * width
            py = flame_start_y - height
            core_points.append((int(px), int(py)))
        
        pygame.draw.polygon(flame_surface, core_color, core_points)
    
    # Sparks and embers
    if random.random() < 0.5 * intensity:
        for _ in range(random.randint(2, 5)):
            flame_particles.append({
                'x': x + random.randint(-15, 15),
                'y': y - 20,
                'vx': random.uniform(-1.5, 1.5),
                'vy': random.uniform(-4, -2),
                'life': random.randint(25, 50),
                'color': color,
                'size': random.uniform(2.5, 5)
            })
    
    # Smoke particles
    if intensity > 0.3 and random.random() < 0.2:
        smoke_particles.append({
            'x': x + random.randint(-8, 8),
            'y': flame_start_y - (flame_height - 40) + random.randint(-10, 10),
            'vx': random.uniform(-0.8, 0.8),
            'vy': random.uniform(-1.2, -0.6),
            'life': random.randint(70, 120),
            'size': random.uniform(4, 8)
        })
    
    # Update and draw smoke particles
    smoke_to_remove = []
    for particle in smoke_particles:
        particle['x'] += particle['vx']
        particle['y'] += particle['vy']
        particle['life'] -= 1
        particle['size'] += 0.08
        particle['vx'] *= 0.98
        
        if particle['life'] <= 0:
            smoke_to_remove.append(particle)
        else:
            life_ratio = particle['life'] / 120
            alpha = int(60 * life_ratio)
            size = int(particle['size'])
            
            smoke_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            smoke_color = (140, 140, 150, alpha)
            pygame.draw.circle(smoke_surf, smoke_color, (size, size), size)
            flame_surface.blit(smoke_surf, (int(particle['x'] - size), int(particle['y'] - size)))
    
    for particle in smoke_to_remove:
        smoke_particles.remove(particle)
    
    # Update and draw flame particles
    to_remove = []
    for particle in flame_particles:
        particle['x'] += particle['vx']
        particle['y'] += particle['vy']
        particle['vy'] += 0.08
        particle['vx'] *= 0.98
        particle['life'] -= 1
        
        if particle['life'] <= 0:
            to_remove.append(particle)
        else:
            life_ratio = particle['life'] / 50
            alpha = int(255 * life_ratio * intensity)
            size = int(particle['size'] * (0.5 + life_ratio * 0.5))
            
            # Glow around particle
            glow_size = size * 2
            glow_surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
            glow_color = (int(particle['color'][0]), int(particle['color'][1]), int(particle['color'][2]), int(alpha * 0.4))
            pygame.draw.circle(glow_surf, glow_color, (glow_size, glow_size), glow_size)
            flame_surface.blit(glow_surf, (int(particle['x'] - glow_size), int(particle['y'] - glow_size)))
            
            # Bright particle center
            spark_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            spark_color = (
                min(255, int(particle['color'][0] * 1.2)),
                min(255, int(particle['color'][1] * 1.2)),
                min(255, int(particle['color'][2] * 1.2)),
                alpha
            )
            pygame.draw.circle(spark_surf, spark_color, (size, size), size)
            flame_surface.blit(spark_surf, (int(particle['x'] - size), int(particle['y'] - size)))
    
    for particle in to_remove:
        flame_particles.remove(particle)
    
    # Blit flame surface to screen
    screen.blit(flame_surface, (0, 0))

def draw_lab_equipment():
    # Safety goggles icon
    goggles_x, goggles_y = 50, 450
    pygame.draw.ellipse(screen, (100, 150, 200), (goggles_x, goggles_y, 40, 25))
    pygame.draw.ellipse(screen, (100, 150, 200), (goggles_x + 50, goggles_y, 40, 25))
    pygame.draw.line(screen, (50, 50, 60), (goggles_x + 40, goggles_y + 12), 
                    (goggles_x + 50, goggles_y + 12), 3)
    
    # Test tube rack
    rack_x = WIDTH - 120
    rack_y = 450
    pygame.draw.rect(screen, BENCH_DARK, (rack_x, rack_y, 80, 40))
    for i in range(4):
        hole_x = rack_x + 15 + i * 20
        pygame.draw.circle(screen, BENCH_WOOD, (hole_x, rack_y + 10), 6)
        # Test tubes in rack
        pygame.draw.rect(screen, (180, 200, 220), (hole_x - 4, rack_y - 30, 8, 35), border_radius=2)
        pygame.draw.rect(screen, (100, 150, 200), (hole_x - 4, rack_y - 10, 8, 15), border_radius=2)
    
    # Gas tube
    tube_start = (WIDTH // 2 - 80, HEIGHT - 100)
    tube_end = (WIDTH // 2 - 20, HEIGHT - 100)
    pygame.draw.line(screen, (80, 90, 100), tube_start, tube_end, 8)
    pygame.draw.line(screen, (120, 130, 140), tube_start, tube_end, 4)

def get_selected_metal(fx, fy):
    for symbol, data in metals.items():
        x, y = data["pos"]
        dist = math.sqrt((fx - x)**2 + (fy - y)**2)
        if dist <= VIAL_SIZE//2 + 10:
            return symbol
    return None

def draw_title_bar():
    font = pygame.font.SysFont("Arial", 26, bold=True)
    small_font = pygame.font.SysFont("Arial", 12)
    
    # Title background with gradient
    for i in range(60):
        color_factor = 0.8 + (i / 60) * 0.2
        color = tuple(int(c * color_factor) for c in (60, 80, 100))
        pygame.draw.line(screen, color, (0, i), (WIDTH, i))
    
    # Title text with shadow
    title = font.render("FLAME TEST EXPERIMENT", True, (240, 240, 240))
    title_shadow = font.render("FLAME TEST EXPERIMENT", True, (30, 40, 50))
    screen.blit(title_shadow, (WIDTH//2 - title.get_width()//2 + 2, 17))
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 15))
    
    subtitle = small_font.render("Point to a chemical sample to test its flame color", True, (200, 210, 220))
    screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, 45))

def draw_finger_pointer(fx, fy):
    if fx is None or fy is None:
        return
    
    # Glowing pointer
    for i in range(3):
        radius = 20 - i * 5
        alpha = 100 - i * 30
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (255, 100, 100, alpha), (radius, radius), radius)
        screen.blit(surf, (fx - radius, fy - radius))
    
    pygame.draw.circle(screen, (255, 255, 200), (fx, fy), 8)
    pygame.draw.circle(screen, (255, 50, 50), (fx, fy), 12, 2)
    
    # Crosshair
    pygame.draw.line(screen, WHITE, (fx - 15, fy), (fx - 5, fy), 2)
    pygame.draw.line(screen, WHITE, (fx + 5, fy), (fx + 15, fy), 2)
    pygame.draw.line(screen, WHITE, (fx, fy - 15), (fx, fy - 5), 2)
    pygame.draw.line(screen, WHITE, (fx, fy + 5), (fx, fy + 15), 2)

# ─── Main Loop ──────────────────────────────────────────────────────────────
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

selected_symbol = None
current_flame_color = BLACK
flame_intensity = 0.0
target_intensity = 0.0
last_selection = None
selection_time = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release()
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                cap.release()
                pygame.quit()
                sys.exit()

    frame_counter += 1
    
    # ─── Read & Process Webcam ──────────────────────────────────────────────
    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    finger_x = finger_y = None

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            tip = hand_landmarks.landmark[8]
            h, w, _ = frame.shape
            finger_x = int(tip.x * w * (WIDTH / w))
            finger_y = int(tip.y * h * (HEIGHT / h))

    # ─── Update Selection Logic ────────────────────────────────────────────
    if finger_x is not None and finger_y is not None:
        metal = get_selected_metal(finger_x, finger_y)
        
        if metal:
            if metal != last_selection:
                selection_time = frame_counter
                last_selection = metal
            
            if frame_counter - selection_time > 15:
                selected_symbol = metal
                current_flame_color = metals[metal]["color"]
                target_intensity = 1.0
        else:
            target_intensity = 0.3 if selected_symbol else 0.0
    else:
        target_intensity = max(0, target_intensity - 0.02)

    # Smooth flame intensity transition
    flame_intensity += (target_intensity - flame_intensity) * 0.08
    
    # Add flame flicker
    if flame_intensity > 0.5:
        flicker = math.sin(frame_counter * 0.2) * 0.03
        current_intensity = max(0.7, flame_intensity + flicker)
    else:
        current_intensity = flame_intensity

    # ─── Draw Everything ──────────────────────────────────────────────────
    draw_lab_background()
    draw_title_bar()
    
    # Lab decorations on wall
    draw_periodic_table_poster()
    draw_microscope()
    
    # Equipment on bench
    draw_lab_notebook()
    draw_beakers()
    draw_erlenmeyer_flask()
    draw_chemical_vials()
    
    # Bunsen burner FIRST (drawn before flame)
    draw_bunsen_burner(current_flame_color, current_intensity)
    
    # Lab equipment
    draw_lab_equipment()
    
    # Flame LAST (on top of everything)
    if current_intensity > 0.1:
        draw_realistic_flame(WIDTH // 2, HEIGHT - 125, current_flame_color, current_intensity)
    
    # Finger pointer on very top
    draw_finger_pointer(finger_x, finger_y)

    pygame.display.flip()
    clock.tick(60)

cap.release()
pygame.quit()