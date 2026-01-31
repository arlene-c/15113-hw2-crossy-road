import pygame
import random
import sys

pygame.init()

# ------------------ CONSTANTS ------------------
WIDTH, HEIGHT = 600, 800
LANE_HEIGHT = 60
GRID_SIZE = 40
FPS = 60

# --- Colors (Vibrant Voxel Palette) ---
C_GRASS_TOP = (118, 214, 60)
C_GRASS_SIDE = (86, 172, 40)
C_GRASS_TUPT = (140, 230, 80) # Light Green for grass details

C_ROAD_TOP = (107, 115, 126)
C_ROAD_SIDE = (86, 92, 100)
C_ROAD_MARK = (255, 255, 255)

C_WATER_TOP = (108, 203, 237)
C_WATER_SIDE = (62, 149, 184)
C_WATER_FOAM = (220, 240, 255)
C_LILYPAD = (80, 190, 80)

C_CHICKEN_BODY = (255, 255, 255)
C_CHICKEN_RED = (219, 66, 66)
C_CHICKEN_ORANGE = (255, 176, 59)
C_SHADOW = (0, 0, 0, 50) 

# ------------------ SETUP ------------------
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Crossy Road Voxel - High Aesthetics")
clock = pygame.time.Clock()

try:
    font = pygame.font.Font(pygame.font.match_font('impact'), 30)
except:
    font = pygame.font.SysFont("Arial", 30, bold=True)

# ------------------ VOXEL DRAWING HELPERS ------------------
def draw_cube(surface, color, x, y, w, h, depth):
    r, g, b = color
    side_color = (max(0, r-40), max(0, g-40), max(0, b-40))
    top_color = (min(255, r+30), min(255, g+30), min(255, b+30))

    # Side Face (Right)
    pygame.draw.polygon(surface, side_color, [
        (x + w, y), (x + w + depth, y - depth),
        (x + w + depth, y - depth + h), (x + w, y + h)
    ])
    # Top Face
    pygame.draw.polygon(surface, top_color, [
        (x, y), (x + depth, y - depth),
        (x + w + depth, y - depth), (x + w, y)
    ])
    # Front Face
    pygame.draw.rect(surface, color, (x, y, w, h))

def create_voxel_chicken():
    w, h, depth = 30, 30, 10
    surf = pygame.Surface((w + depth + 5, h + depth + 10), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, C_SHADOW, (0, h-2, w+depth, 12)) # Shadow
    
    # Feet
    draw_cube(surf, C_CHICKEN_ORANGE, 5, 25, 5, 5, 0)
    draw_cube(surf, C_CHICKEN_ORANGE, 20, 25, 5, 5, 0)
    # Body
    draw_cube(surf, C_CHICKEN_BODY, 0, 5, 30, 20, 10)
    # Wing
    draw_cube(surf, (220,220,220), 25, 12, 5, 8, 8)
    # Beak & Comb
    draw_cube(surf, C_CHICKEN_ORANGE, 30, 10, 5, 5, 0)
    draw_cube(surf, C_CHICKEN_RED, 15, 3, 5, 4, 0) 
    # Eye
    pygame.draw.rect(surf, (0,0,0), (22, 9, 4, 4))
    return surf

def create_voxel_car(color):
    w, h, depth = 70, 30, 14
    surf = pygame.Surface((w + depth, h + depth + 10), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, C_SHADOW, (5, h-5, w, 15))
    draw_cube(surf, (30,30,30), 10, 20, 8, 8, 2) # Wheels
    draw_cube(surf, (30,30,30), 50, 20, 8, 8, 2)
    draw_cube(surf, color, 0, 10, w, 15, depth) # Chassis
    draw_cube(surf, (200, 240, 255), 10, 0, 40, 10, 10) # Cabin
    return surf

def create_voxel_tree():
    # A multi-tiered green tree
    w, h, depth = 40, 60, 10
    surf = pygame.Surface((w + depth, h + depth + 10), pygame.SRCALPHA)
    
    # Shadow
    pygame.draw.ellipse(surf, C_SHADOW, (5, h-5, 30, 10))
    
    # Trunk
    draw_cube(surf, (100, 60, 20), 12, 40, 16, 20, 8)
    
    # Leaves (3 tiers)
    c_leaves = (60, 160, 60)
    draw_cube(surf, c_leaves, 0, 25, 40, 15, 10) # Bottom
    draw_cube(surf, c_leaves, 5, 12, 30, 15, 10) # Middle
    draw_cube(surf, c_leaves, 10, 0, 20, 15, 10) # Top
    return surf

def create_voxel_rock():
    w, h, depth = 35, 20, 10
    surf = pygame.Surface((w + depth, h + depth + 5), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, C_SHADOW, (0, h-5, w+depth, 10))
    draw_cube(surf, (140, 140, 150), 0, 0, w, h, depth)
    return surf

def create_voxel_log():
    w, h, depth = 100, 30, 10
    surf = pygame.Surface((w + depth, h + depth + 5), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, C_SHADOW, (5, h-5, w, 12))
    draw_cube(surf, (120, 60, 20), 0, 5, w, 20, depth) # Log
    pygame.draw.rect(surf, (140,80,30), (w, 5, depth, 20)) # End grain
    return surf

# --- Pre-render Assets ---
chicken_img = create_voxel_chicken()
tree_img = create_voxel_tree()
rock_img = create_voxel_rock()
car_colors = [(200, 60, 60), (60, 60, 200), (60, 180, 60), (220, 220, 40)]
car_imgs = [create_voxel_car(c) for c in car_colors]
log_img = create_voxel_log()

# ------------------ CLASSES ------------------
class Entity:
    def __init__(self, x, y, width, height, speed, img, type_name="entity"):
        self.rect = pygame.Rect(x, y, width, height)
        self.speed = speed
        self.img = img
        self.type_name = type_name
        self.visual_y_offset = -20 
        
        # Adjust visual offset for tall objects like trees
        if type_name == "tree":
             self.visual_y_offset = -50 
        elif type_name == "rock":
             self.visual_y_offset = -15

    def draw(self, screen_offset_y):
        screen.blit(self.img, (self.rect.x, self.rect.y + screen_offset_y + self.visual_y_offset))

class Player:
    def __init__(self):
        self.size = 30
        # FIX: Calculate exact center of the starting lane (Lane 0)
        # Lane 0 Y is at (HEIGHT - LANE_HEIGHT)
        # We want to center the 30px player in the 60px lane
        lane_y = HEIGHT - LANE_HEIGHT
        centering_offset = (LANE_HEIGHT - self.size) // 2
        
        self.rect = pygame.Rect(WIDTH//2 - self.size//2, lane_y + centering_offset, self.size, self.size)
        self.score = 0
        self.on_log_speed = 0
        self.visual_y_offset = -25 

    def update(self):
        self.rect.x += self.on_log_speed
        self.rect.x = max(0, min(WIDTH-self.size, self.rect.x))

    def draw(self):
        # Draw slightly higher than rect to look like standing "on" the ground
        screen.blit(chicken_img, (self.rect.x - 5, self.rect.y + self.visual_y_offset))

class Lane:
    def __init__(self, lane_type, index):
        self.lane_type = lane_type
        self.index = index
        self.cars = []
        self.logs = []
        self.obstacles = [] # Trees and Rocks
        self.decor_pos = [] # Grass tufts or Lilypads
        self.y_pos = 0 

        # 1. Setup DECORATION (Static visuals) to prevent glitching
        if lane_type == "grass":
            # Generate random positions ONCE
            for _ in range(random.randint(5, 10)):
                dx = random.randint(0, WIDTH)
                dy = random.randint(5, LANE_HEIGHT - 5)
                self.decor_pos.append((dx, dy))
                
            # Maybe add Trees or Rocks (Obstacles)
            # Safe start area (first 3 lanes) has no trees
            if index > 3:
                for _ in range(random.randint(0, 2)):
                    ox = random.randint(0, WIDTH - 40)
                    # Snap to grid roughly
                    ox = (ox // GRID_SIZE) * GRID_SIZE
                    
                    if random.random() < 0.7:
                        # Tree
                        self.obstacles.append(Entity(ox, 0, 30, 20, 0, tree_img, "tree"))
                    else:
                        # Rock
                        self.obstacles.append(Entity(ox, 0, 35, 20, 0, rock_img, "rock"))

        elif lane_type == "river":
            # Lilypads
            for _ in range(random.randint(2, 5)):
                dx = random.randint(0, WIDTH)
                dy = random.randint(5, LANE_HEIGHT - 5)
                self.decor_pos.append((dx, dy))

        # 2. Setup MOVING ENTITIES
        if lane_type == "road":
            direction = random.choice([-1, 1])
            speed = random.randint(2, 5) * direction
            for i in range(random.randint(1, 3)):
                start_x = random.randint(0, WIDTH)
                car_visual = random.choice(car_imgs)
                self.cars.append(Entity(start_x, 0, 70, 30, speed, car_visual, "car"))
                
        elif lane_type == "river":
            direction = random.choice([-1, 1])
            speed = random.randint(2, 4) * direction
            for i in range(random.randint(2, 3)):
                start_x = random.randint(0, WIDTH)
                self.logs.append(Entity(start_x, 0, 100, 30, speed, log_img, "log"))

    def get_y(self, scroll_offset):
        return HEIGHT - ((self.index + 1) * LANE_HEIGHT) + scroll_offset

    def update(self, lane_y):
        self.y_pos = lane_y
        
        # Update cars
        for car in self.cars:
            car.rect.y = lane_y + (LANE_HEIGHT - car.rect.height) // 2
            car.rect.x += car.speed
            if car.speed > 0 and car.rect.x > WIDTH: car.rect.x = -100
            if car.speed < 0 and car.rect.x < -100: car.rect.x = WIDTH

        # Update logs
        for log in self.logs:
            log.rect.y = lane_y + (LANE_HEIGHT - log.rect.height) // 2
            log.rect.x += log.speed
            if log.speed > 0 and log.rect.x > WIDTH: log.rect.x = -150
            if log.speed < 0 and log.rect.x < -150: log.rect.x = WIDTH
            
        # Update obstacles (Trees/Rocks) - They just follow the lane Y
        for obs in self.obstacles:
            # Center them vertically in the lane
            obs.rect.y = lane_y + (LANE_HEIGHT - obs.rect.height) // 2

    def draw_terrain(self):
        y = self.y_pos
        h = LANE_HEIGHT
        depth = 10 
        
        if self.lane_type == "grass":
            # Side & Top
            pygame.draw.rect(screen, C_GRASS_SIDE, (0, y + h, WIDTH, depth))
            pygame.draw.rect(screen, C_GRASS_TOP, (0, y, WIDTH, h))
            
            # Draw PRE-GENERATED decorations (No flicker!)
            for (dx, dy) in self.decor_pos:
                # dy is relative to lane top
                draw_y = y + dy
                pygame.draw.rect(screen, C_GRASS_TUPT, (dx, draw_y, 6, 6))

        elif self.lane_type == "road":
            pygame.draw.rect(screen, C_ROAD_SIDE, (0, y + h, WIDTH, depth))
            pygame.draw.rect(screen, C_ROAD_TOP, (0, y, WIDTH, h))
            pygame.draw.line(screen, C_ROAD_MARK, (0, y + h - 5), (WIDTH, y + h - 5), 3)

        elif self.lane_type == "river":
            water_offset = 10
            pygame.draw.rect(screen, C_WATER_SIDE, (0, y + h + water_offset, WIDTH, depth))
            pygame.draw.rect(screen, C_WATER_TOP, (0, y + water_offset, WIDTH, h))
            pygame.draw.line(screen, C_WATER_FOAM, (0, y + water_offset), (WIDTH, y + water_offset), 4)
            
            # Lilypads
            for (dx, dy) in self.decor_pos:
                draw_y = y + water_offset + dy
                pygame.draw.ellipse(screen, C_LILYPAD, (dx, draw_y, 20, 10))

# ------------------ GAME HELPERS ------------------
def generate_new_lane(index):
    if index < 3: return Lane("grass", index) 
    r = random.random()
    if r < 0.4: return Lane("grass", index)
    elif r < 0.7: return Lane("road", index)
    else: return Lane("river", index)

def draw_score(score):
    score_surf = font.render(f"SCORE: {score}", True, (255,255,255))
    shadow_surf = font.render(f"SCORE: {score}", True, (0,0,0))
    screen.blit(shadow_surf, (22, 22))
    screen.blit(score_surf, (20, 20))

def game_over_screen(score):
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0,0,0))
    screen.blit(overlay, (0,0))
    t1 = font.render("GAME OVER", True, C_CHICKEN_ORANGE)
    t2 = font.render(f"Final Score: {score}", True, (255,255,255))
    t3 = font.render("Press R to Restart", True, (200,200,200))
    screen.blit(t1, (WIDTH//2 - t1.get_width()//2, HEIGHT//2 - 60))
    screen.blit(t2, (WIDTH//2 - t2.get_width()//2, HEIGHT//2))
    screen.blit(t3, (WIDTH//2 - t3.get_width()//2, HEIGHT//2 + 60))
    pygame.display.flip()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                waiting = False

# ------------------ MAIN ------------------
def main():
    player = Player()
    lanes = {i: generate_new_lane(i) for i in range(15)}
    scroll_y = 0
    game_over = False
    
    while not game_over:
        clock.tick(FPS)
        
        # --- INPUT ---
        move_x, move_y = 0, 0
        moved = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                player.on_log_speed = 0
                if event.key == pygame.K_UP:
                    move_y = -LANE_HEIGHT
                    player.score += 1
                    moved = True
                elif event.key == pygame.K_DOWN:
                    move_y = LANE_HEIGHT
                    moved = True
                elif event.key == pygame.K_LEFT:
                    move_x = -GRID_SIZE
                    moved = True
                elif event.key == pygame.K_RIGHT:
                    move_x = GRID_SIZE
                    moved = True

        # --- LOGIC ---
        
        # 1. Proposed Move
        if moved:
            future_rect = player.rect.move(move_x, move_y)
            
            # 2. Check Tree/Rock Collisions (Static obstacles)
            blocked = False
            # Find the lane the player is trying to move INTO
            for lane in lanes.values():
                # Simple check: are we roughly in this lane's Y band?
                # Note: This is an approximation. A robust system uses grid coords.
                # But for this visual demo, checking collision with obstacles in ALL lanes is fine (and safer).
                for obs in lane.obstacles:
                    # Shrink hitbox slightly to be forgiving
                    hitbox = obs.rect.inflate(-15, -15) 
                    if future_rect.colliderect(hitbox):
                        blocked = True
                        break
                if blocked: break
            
            if not blocked:
                # Apply move
                if move_y < 0 and player.rect.y <= HEIGHT * 0.4:
                    # Scroll world instead of player
                    scroll_y += LANE_HEIGHT
                    # Add new lane
                    highest_idx = max(lanes.keys())
                    lanes[highest_idx + 1] = generate_new_lane(highest_idx + 1)
                else:
                    player.rect = future_rect

        # Clamp X
        player.rect.x = max(0, min(WIDTH - player.size, player.rect.x))

        # 3. Update Lanes
        keys_to_remove = [k for k, l in lanes.items() if l.get_y(scroll_y) > HEIGHT + 50]
        for k in keys_to_remove: del lanes[k]

        current_lane = None
        player_center_y = player.rect.centery
        
        for lane in lanes.values():
            y = lane.get_y(scroll_y)
            lane.update(y)
            if y <= player_center_y < y + LANE_HEIGHT:
                current_lane = lane

        
        # 4. Check Deaths & Collisions
        if current_lane:
            if current_lane.lane_type == "road":
                # CAR COLLISION
                for car in current_lane.cars:
                    # Keep car hitboxes slightly smaller for fairness
                    if player.rect.colliderect(car.rect.inflate(-15, -15)):
                        game_over = True

            elif current_lane.lane_type == "river":
                # LOG LOGIC
                on_log = False
                for log in current_lane.logs:
                    # FIX: Use the FULL log rect (do not inflate/shrink it)
                    # We also add a tiny margin of error (inflate 5px) to be generous
                    if player.rect.colliderect(log.rect.inflate(5, 5)):
                        player.on_log_speed = log.speed
                        on_log = True
                        break
                
                if not on_log:
                    game_over = True
            else:
                # On grass or other safe lanes
                player.on_log_speed = 0
                
        player.update()

        # --- DRAWING ---
        screen.fill((100, 200, 255)) 

        # 1. Draw Terrain (Back to Front)
        sorted_indices = sorted(lanes.keys(), reverse=True)
        for idx in sorted_indices:
            lanes[idx].draw_terrain()

        # 2. Draw 3D Entities (Z-Sorted by Y position)
        render_list = []
        render_list.append({'y': player.rect.bottom, 'type': 'player', 'obj': player})
        
        for lane in lanes.values():
            for car in lane.cars:
                render_list.append({'y': car.rect.bottom, 'type': 'entity', 'obj': car})
            for log in lane.logs:
                render_list.append({'y': log.rect.bottom, 'type': 'entity', 'obj': log})
            for obs in lane.obstacles:
                render_list.append({'y': obs.rect.bottom, 'type': 'entity', 'obj': obs})

        # Sort: items higher on screen (lower Y) draw first
        render_list.sort(key=lambda k: k['y'])

        for item in render_list:
            if item['type'] == 'player':
                item['obj'].draw()
            else:
                item['obj'].draw(0)

        draw_score(player.score)
        pygame.display.flip()

    game_over_screen(player.score)
    main()

if __name__ == "__main__":
    main()