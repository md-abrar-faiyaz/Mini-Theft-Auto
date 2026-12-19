from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from config import STATE
from world_map import left_x, right_x, top_y, bot_y
import math
import random

NPC_SCALE = 0.55
GROUND_Z = 50.1
NPC_SPEED = 45.0
COP_PATROL_SPEED = 45.0
COP_CHASE_SPEED = 60.0
ALERT_RADIUS = 80.0
LOSE_RADIUS = 200.0
MAX_COPS = 30
COP_RADIUS = 3.5
CATCH_RADIUS = 8.0
COP_RESET_SPOT = (left_x - 3500.0, top_y + 995.0, 90.0)  # Horizontal walkway, facing East


npc_quadric = None

SKIN_TONES = [
    (0.55, 0.32, 0.14),  # Brown
    (0.95, 0.85, 0.72),  # Cream White
]
COP_SKIN_TONES = [
    (0.95, 0.85, 0.72),  # White
    (0.18, 0.13, 0.10),  # Black
]

# Separate parallel color lists (just like t_car_color in world_map.py)
npc_body_colors = []
npc_leg_colors = []
npc_skin_colors = []
cop_skin_colors = []

# Escalation counters
civ_kills_count = 0
cop_wave_spawn = 2   # Spawns 2, then 4, then 6... up to MAX_COPS = 30

def _add_npc(x, y, rot):
    STATE["civilians"].append({"x": x, "y": y, "z": GROUND_Z, "rot": rot, "hp": 1})
    npc_body_colors.append((random.random(), random.random(), random.random()))
    npc_leg_colors.append((random.random(), random.random(), random.random()))
    npc_skin_colors.append(random.choice(SKIN_TONES))

def _add_cop(x, y, rot, chasing=False):
    if len(STATE["cops"]) >= MAX_COPS:
        return
    STATE["cops"].append({
        "x": x,
        "y": y,
        "z": GROUND_Z,
        "rot": rot,
        "hp": 3,
        "chasing": chasing,
    })
    cop_skin_colors.append(random.choice(COP_SKIN_TONES))

def _cop_blocked(nx, ny):
    """Simple obstacle check for cops against buildings, trees, props, pools, fountains, and cars."""
    obstacles = (
        STATE["buildings"] + STATE["pools"] + STATE["fountains"] +
        STATE["trees"] + STATE["props"] + STATE["cars"] + STATE["traffic_cars"]
    )
    for item in obstacles:
        if len(item) == 4:
            x1, y1, x2, y2 = item
            min_x, max_x = min(x1, x2), max(x1, x2)
            min_y, max_y = min(y1, y2), max(y1, y2)
        else:
            cx, cy = item[0], item[1]
            half = item[2] if len(item) >= 3 else 8.0
            min_x, max_x = cx - half, cx + half
            min_y, max_y = cy - half, cy + half
        if (min_x - COP_RADIUS <= nx <= max_x + COP_RADIUS and
                min_y - COP_RADIUS <= ny <= max_y + COP_RADIUS):
            return True
    return False

def init_entities():
    global civ_kills_count, cop_wave_spawn
    STATE["civilians"].clear()
    STATE["cops"].clear()
    npc_body_colors.clear()
    npc_leg_colors.clear()
    npc_skin_colors.clear()
    cop_skin_colors.clear()
    civ_kills_count = 0
    cop_wave_spawn = 2

    # 1. Civilians on horizontal road walkways (16 NPCs)
    hx = left_x - 3750.0
    for _ in range(8):
        _add_npc(hx, top_y + 995.0,  90.0)   # East (+X)
        _add_npc(hx, top_y + 1055.0, 270.0)  # West (-X)
        hx += 380.0

    # 2. Civilians on vertical road walkways (24 NPCs)
    v_roads = [
        (left_x - 895.0,  top_y + 560.0),
        (left_x - 1395.0, top_y + 560.0),
        (left_x - 1895.0, top_y + 1060.0),
        (left_x - 2895.0, top_y + 560.0),
        (left_x - 3795.0, top_y + 560.0),
        (left_x - 3855.0, top_y + 560.0),
    ]
    for vx, vy_start in v_roads:
        vy = vy_start
        for j in range(4):
            rot = 180.0 if (j % 2 == 0) else 0.0
            _add_npc(vx, vy, rot)
            vy += 120.0

    # 3. 10 Policemen on upper island walkways
    cop_spots = [
        (left_x - 3500.0, top_y + 995.0,  90.0),
        (left_x - 2600.0, top_y + 995.0,  90.0),
        (left_x - 1700.0, top_y + 1055.0, 270.0),
        (left_x - 1100.0, top_y + 1055.0, 270.0),
        (left_x - 955.0,  top_y + 700.0,  180.0),
        (left_x - 1455.0, top_y + 800.0,  180.0),
        (left_x - 1955.0, top_y + 1200.0, 180.0),
        (left_x - 2955.0, top_y + 750.0,  0.0),
        (left_x - 3795.0, top_y + 900.0,  0.0),
        (left_x - 3855.0, top_y + 1250.0, 0.0),
    ]
    for cx, cy, crot in cop_spots:
        _add_cop(cx, cy, crot, chasing=False)

def trigger_crime(x, y):
    # Alert any cop within ALERT_RADIUS (30 units) of the crime / player
    for cop in STATE["cops"]:
        dist = math.hypot(cop["x"] - x, cop["y"] - y)
        if dist <= ALERT_RADIUS:
            cop["chasing"] = True

def _spawn_cops_near_player(count):
    px, py, _ = STATE["player_pos"]
    for _ in range(count):
        if len(STATE["cops"]) >= MAX_COPS:
            break
        angle = random.uniform(0.0, 2.0 * math.pi)
        dist = 200
        sx = px + dist * math.cos(angle)
        sy = py + dist * math.sin(angle)
        _add_cop(sx, sy, 0.0, chasing=True)

def on_npc_killed(npc_type):
    global civ_kills_count, cop_wave_spawn
    if npc_type == "civilian":
        civ_kills_count += 1
        if civ_kills_count % 3 == 0:
            _spawn_cops_near_player(2)
    elif npc_type == "cop":
        _spawn_cops_near_player(cop_wave_spawn)
        cop_wave_spawn += 2   # Arithmetic escalation: 2, 4, 6, 8...

def update_entities():
    dt = min(STATE["delT"], 0.05)
    px, py, _ = STATE["player_pos"]

    # 1. Update Civilians (straight wrap-around patrolling)
    for npc in STATE["civilians"]:
        rot = npc["rot"]
        if rot == 90.0:
            npc["x"] += NPC_SPEED * dt
            if npc["x"] > left_x - 950.0:
                npc["x"] = left_x - 3800.0
        elif rot == 270.0:
            npc["x"] -= NPC_SPEED * dt
            if npc["x"] < left_x - 3800.0:
                npc["x"] = left_x - 950.0
        elif rot == 180.0:
            npc["y"] += NPC_SPEED * dt
            if npc["y"] > top_y + 1570.0:
                npc["y"] = top_y + 1050.0 if (left_x - 1960.0 <= npc["x"] <= left_x - 1890.0) else top_y + 550.0
        elif rot == 0.0:
            npc["y"] -= NPC_SPEED * dt
            min_y = top_y + 1050.0 if (left_x - 1960.0 <= npc["x"] <= left_x - 1890.0) else top_y + 550.0
            if npc["y"] < min_y:
                npc["y"] = top_y + 1570.0

    # 2. Update Cops (patrol or chase with obstacle sliding)
    for cop in STATE["cops"]:
        cx, cy = cop["x"], cop["y"]
        dx = px - cx
        dy = py - cy
        dist = math.hypot(dx, dy)

        if cop["chasing"]:
            if dist <= CATCH_RADIUS:
                STATE["game_over"] = True
                STATE["busted"] = True
                return
            elif dist > LOSE_RADIUS:
                cop["chasing"] = False
                cop["x"], cop["y"], cop["rot"] = COP_RESET_SPOT
            elif dist > 1.0:
                step = COP_CHASE_SPEED * dt
                vx = (dx / dist) * step
                vy = (dy / dist) * step

                # Face the player
                cop["rot"] = math.degrees(math.atan2(dx, -dy))

                # Try diagonal move; if blocked, slide along X or Y axis
                if not _cop_blocked(cx + vx, cy + vy):
                    cop["x"] += vx
                    cop["y"] += vy
                elif not _cop_blocked(cx + vx, cy):
                    cop["x"] += vx
                elif not _cop_blocked(cx, cy + vy):
                    cop["y"] += vy
        else:
            # Patrol along walkways just like civilians
            rot = cop["rot"]
            if abs(rot - 90.0) < 1.0:
                cop["x"] += COP_PATROL_SPEED * dt
                if cop["x"] > left_x - 950.0:
                    cop["x"] = left_x - 3800.0
            elif abs(rot - 270.0) < 1.0:
                cop["x"] -= COP_PATROL_SPEED * dt
                if cop["x"] < left_x - 3800.0:
                    cop["x"] = left_x - 950.0
            elif abs(rot - 180.0) < 1.0:
                cop["y"] += COP_PATROL_SPEED * dt
                if cop["y"] > top_y + 1570.0:
                    cop["y"] = top_y + 1050.0 if (left_x - 1960.0 <= cop["x"] <= left_x - 1890.0) else top_y + 550.0
            else:
                cop["y"] -= COP_PATROL_SPEED * dt
                min_y = top_y + 1050.0 if (left_x - 1960.0 <= cop["x"] <= left_x - 1890.0) else top_y + 550.0
                if cop["y"] < min_y:
                    cop["y"] = top_y + 1570.0

def draw_npc(npc, idx):
    global npc_quadric
    if npc_quadric is None:
        npc_quadric = gluNewQuadric()

    glPushMatrix()
    glTranslatef(npc["x"], npc["y"], npc["z"])
    glRotatef(npc["rot"], 0, 0, 1)
    glScalef(NPC_SCALE, NPC_SCALE, NPC_SCALE)

    # Random colored legs
    glColor3f(*npc_leg_colors[idx])
    for lx in (-2.2, 2.2):
        glPushMatrix()
        glTranslatef(lx, 0.0, 4.0)
        glScalef(3.2, 3.2, 8.0)
        glutSolidCube(1.0)
        glPopMatrix()

    # Random colored torso
    glColor3f(*npc_body_colors[idx])
    glPushMatrix()
    glTranslatef(0.0, 0.0, 12.8)
    glScalef(8.4, 4.2, 9.0)
    glutSolidCube(1.0)
    glPopMatrix()

    # Skin-colored arms
    glColor3f(*npc_skin_colors[idx])
    for ax in (-6.0, 6.0):
        glPushMatrix()
        glTranslatef(ax, 0.0, 12.75)
        glScalef(2.6, 2.8, 8.5)
        glutSolidCube(1.0)
        glPopMatrix()

    # Skin-colored round head
    glColor3f(*npc_skin_colors[idx])
    glPushMatrix()
    glTranslatef(0.0, 0.0, 21.0)
    gluSphere(npc_quadric, 3.3, 14, 14)
    glPopMatrix()

    glPopMatrix()

def draw_cop(cop, idx):
    global npc_quadric
    if npc_quadric is None:
        npc_quadric = gluNewQuadric()

    blue = (0.12, 0.25, 0.65)
    skin = cop_skin_colors[idx]

    glPushMatrix()
    glTranslatef(cop["x"], cop["y"], cop["z"])
    glRotatef(cop["rot"], 0, 0, 1)
    glScalef(NPC_SCALE, NPC_SCALE, NPC_SCALE)

    # Blue legs
    glColor3f(*blue)
    for lx in (-2.2, 2.2):
        glPushMatrix()
        glTranslatef(lx, 0.0, 4.0)
        glScalef(3.2, 3.2, 8.0)
        glutSolidCube(1.0)
        glPopMatrix()

    # Blue torso
    glColor3f(*blue)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 12.8)
    glScalef(8.4, 4.2, 9.0)
    glutSolidCube(1.0)
    glPopMatrix()

    # Thin black belt (cylinder around waist)
    glColor3f(0.06, 0.06, 0.06)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 8.4)
    gluCylinder(npc_quadric, 4.4, 4.4, 1.3, 12, 1)
    glPopMatrix()

    # Skin-colored arms (white or black)
    glColor3f(*skin)
    for ax in (-6.0, 6.0):
        glPushMatrix()
        glTranslatef(ax, 0.0, 12.75)
        glScalef(2.6, 2.8, 8.5)
        glutSolidCube(1.0)
        glPopMatrix()

    # Skin-colored round head
    glColor3f(*skin)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 21.0)
    gluSphere(npc_quadric, 3.3, 14, 14)
    glPopMatrix()

    # Police cap (two cubes: one bigger base, one smaller top/visor)
    glColor3f(0.08, 0.14, 0.38)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 24.4)
    glScalef(6.4, 6.4, 2.0)
    glutSolidCube(1.0)
    glPopMatrix()

    glColor3f(0.05, 0.05, 0.08)
    glPushMatrix()
    glTranslatef(0.0, -2.6, 23.6)
    glScalef(4.2, 3.0, 1.0)
    glutSolidCube(1.0)
    glPopMatrix()

    glPopMatrix()

def draw_entities():
    for i, npc in enumerate(STATE["civilians"]):
        draw_npc(npc, i)
    for i, cop in enumerate(STATE["cops"]):
        draw_cop(cop, i)


def update_t_cars():
    for i, jeep in enumerate(STATE["traffic_cars"]):
        t_car_x, t_car_y = jeep
        DEL_T = STATE["delT"]
        angle = STATE["t_car_dir"][i]
        p_x, p_y, _ = STATE["player_pos"]

        # Move forward
        if angle == 0 and not (t_car_x + 10 < p_x < t_car_x + 20 and t_car_y + 10 > p_y > t_car_y - 10):
            t_car_x += DEL_T * 150
        elif angle == 180 and not (t_car_x - 10 > p_x > t_car_x - 20 and t_car_y + 10 > p_y > t_car_y - 10):
            t_car_x -= DEL_T * 150
        elif angle == 270 and not (t_car_y - 10 > p_y > t_car_y - 20 and t_car_x + 10 > p_x > t_car_x - 10):
            t_car_y -= DEL_T * 150
        elif angle == 90 and not (t_car_y + 10 < p_y < t_car_y + 20 and t_car_x + 10 > p_x > t_car_x - 10):
            t_car_y += DEL_T * 150

        # ==========================================================
        # 1. UPPER ISLAND - MAIN HORIZONTAL ROAD (y ~ top_y + 1012.5)
        # ==========================================================
        # Going West (180): Left turn into Motel vertical road at left_x - 3812.5
        if left_x - 3825 < t_car_x < left_x - 3790 and t_car_y == top_y + 1012.5 and angle == 180:
            t_car_x = left_x - 3812.5
            t_car_y -= 25
            STATE["t_car_dir"][i] = 270

        # Going West (180): Left turn into School-Motel road at left_x - 2925
        elif left_x - 2900 < t_car_x < left_x - 2950 and top_y + 1000 < t_car_y < top_y + 1050 and angle == 180:
            t_car_x = left_x - 2912.5
            # t_car_y = top_y + 990
            STATE["t_car_dir"][i] = 270

        # Going West (180): Left turn onto Left Bridge road at left_x - 1925
        elif left_x - 1900 < t_car_x < left_x - 1925 and top_y + 990 < t_car_y < top_y + 1040 and angle == 180:
            t_car_x = left_x - 1912.5
            # t_car_y = top_y + 990
            STATE["t_car_dir"][i] = 90

        # Going West (180): Left turn into Police-Hospital road at left_x - 1425
        elif left_x - 1400 < t_car_x < left_x - 1450 and top_y + 1000 < t_car_y < top_y + 1050 and angle == 180:
            t_car_x = left_x - 1412.5
            t_car_y -= 25
            STATE["t_car_dir"][i] = 270

        elif left_x - 2900 > t_car_x > left_x - 2950 and top_y + 1000 < t_car_y < top_y + 1050 and angle == 0:
            t_car_x = left_x - 2937.5
            t_car_y += 25
            STATE["t_car_dir"][i] = 90

        elif left_x - 1400 > t_car_x > left_x - 1450 and top_y + 1000 < t_car_y < top_y + 1050 and angle == 0:
            t_car_x = left_x - 1437.5
            t_car_y += 25
            STATE["t_car_dir"][i] = 90

        elif left_x - 1400 > t_car_x > left_x - 1450 and top_y + 1000 < t_car_y < top_y + 1050 and angle == 180:
            t_car_x = left_x - 1412.5
            t_car_y -= 25
            STATE["t_car_dir"][i] = 270

        elif left_x - 2900 > t_car_x > left_x - 2950 and top_y + 1000 < t_car_y < top_y + 1050 and angle == 180:
            t_car_x = left_x - 2912.5
            t_car_y -= 25
            STATE["t_car_dir"][i] = 270

        # Going East (0): Left turn into Police East road at left_x - 925
        elif left_x - 900 > t_car_x > left_x - 950 and top_y + 1000 < t_car_y < top_y + 1050 and angle == 0:
            t_car_x = left_x - 937.5
            t_car_y += 25
            STATE["t_car_dir"][i] = 90

        # ==========================================================
        # 2. UPPER ISLAND - VERTICAL ROADS (DEAD ENDS -> U-TURN)
        # ==========================================================
        # Top dead ends (y <= top_y + 50) -> U-turn to South (270)
        elif t_car_y < top_y + 560 and angle == 270:
            t_car_x -= 25
            t_car_y += 25
            STATE["t_car_dir"][i] = 90

        # Bottom dead ends (y >= top_y + 1545) on Motel / School / Police roads -> U-turn to North (90)
        elif top_y + 1600 > t_car_y > top_y + 1560 and angle == 90 and not (left_x - 1950 <= t_car_x <= left_x - 1900) and not (left_x - 3850 <= t_car_x <= left_x - 3800):
            t_car_y = top_y + 1540
            t_car_x += 25
            STATE["t_car_dir"][i] = 270

        # Returning North (90) to Main Horizontal Road -> turn West (180)
        elif top_y + 1000 < t_car_y < top_y + 1050 and angle == 270 and not (left_x - 1950 <= t_car_x <= left_x - 1900) and not (left_x - 950 < t_car_x < left_x - 900):
            t_car_y = top_y + 1037.5
            t_car_x += 50
            STATE["t_car_dir"][i] = 0

        elif top_y + 1000 < t_car_y < top_y + 1050 and not (left_x - 3800 > t_car_x > left_x - 3850) and angle == 90:
            t_car_y = top_y + 1012.5
            t_car_x -= 25
            STATE["t_car_dir"][i] = 180

        # ==========================================================
        # 3. LEFT BRIDGE & BOTTOM-LEFT ISLAND (SKYSCRAPER ROAD)
        # ==========================================================
        # Bottom-Left Parking Lot dead end -> U-turn North (90) back over Left Bridge
        elif left_x - 1950 < t_car_x < left_x - 1900 and t_car_y == top_y + 1037.5 and angle == 0:
            t_car_x = left_x - 1937.5
            t_car_y += 25
            STATE["t_car_dir"][i] = 90

        elif t_car_x == left_x - 1937.5 and t_car_y > top_y + 2350 and angle == 90:
            # t_car_y = top_y + 2350
            t_car_x += 25
            STATE["t_car_dir"][i] = 270

        # Returning South (270) over Left Bridge to Main Horizontal Road -> turn East (0)
        elif left_x - 1950 <= t_car_x <= left_x - 1900 and top_y + 1000 < t_car_y < top_y + 1050 and angle == 270:
            t_car_y = top_y + 1037.5
            t_car_x += 25
            STATE["t_car_dir"][i] = 0

        # ==========================================================
        # 4. RIGHT BRIDGE & BOTTOM-RIGHT ISLAND (AIRPORT LOOP)
        # ==========================================================
        # Crossing Right Bridge South (90) into Airport Top Perimeter Road -> turn West (180)
        elif t_car_x == left_x - 3837.5 and top_y + 2000 < t_car_y and angle == 90:
            t_car_y = top_y + 2012.5
            t_car_x -= 25
            STATE["t_car_dir"][i] = 180

        # Airport Top-Left Corner (going West 180) -> turn South (90) down Left border
        elif t_car_x < right_x + 550 and top_y + 2000 < t_car_y < top_y + 2050 and angle == 180:
            t_car_x = right_x + 567.5
            t_car_y = top_y + 2045
            STATE["t_car_dir"][i] = 90

        # Airport Bottom-Left Corner (going South 90) -> turn East (0) along Bottom border
        elif t_car_x == right_x + 567.5 and t_car_y > bot_y - 585 and angle == 90:
            t_car_x = right_x + 585
            t_car_y = bot_y - 562.5
            STATE["t_car_dir"][i] = 0

        # Airport Bottom-Right Corner (going East 0) -> turn North (270) up Right border
        elif t_car_x > right_x + 2615 and t_car_y > bot_y - 600 and angle == 0:
            t_car_x = right_x + 2637.5
            t_car_y = bot_y - 585
            STATE["t_car_dir"][i] = 270

        # Airport Top-Right Corner (going North 270) -> turn West (180) back along Top border
        elif right_x + 2650 > t_car_x > right_x + 2600 and t_car_y < top_y + 2035 and angle == 270:
            t_car_x = right_x + 2615
            t_car_y = top_y + 2012.5
            STATE["t_car_dir"][i] = 180

        elif top_y + 2000 < t_car_y < top_y + 2050 and left_x - 3790 > t_car_x > left_x - 3800 and angle == 180:
            t_car_x = left_x - 3812.5
            t_car_y -= 25
            STATE["t_car_dir"][i] = 270

        STATE["traffic_cars"][i] = (t_car_x, t_car_y)
