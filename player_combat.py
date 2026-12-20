# Player combat and CJ module
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time
# M2/start
import random
# M2/end
from config import STATE, WIN_W, WIN_H, FOV_Y
# M2/start
from world_map import is_water
from vehicle_cam_cheat import get_camera_vectors
from npc import trigger_crime, on_npc_killed, npc_body_colors, npc_leg_colors, npc_skin_colors, cop_skin_colors, init_entities
# M2/end


# Constants and player physics state
CROSSHAIR = [WIN_W // 2, WIN_H // 2]
GROUND_Z = 50.1
MOVE_STEP = 3.5
# M2/start
TURN_STEP = 6.0
CJ_SCALE = 0.55
# M2/end
JUMP_SPEED = 115.0
GRAVITY = 420.0
GROVE_X_MIN = 657.5
GROVE_X_MAX = 682.5
GROVE_Y_MIN = -1206.0
GROVE_Y_MAX = -1181.0
# M2/start
PLAYER_RADIUS = 3.5
LAND_RECTS = [
    (-2200.0, -1401.0, 2200.0, -381.0),
    (100.0, 49.0, 2200.0, 1401.0),
    (-2200.0, 49.0, -100.0, 1401.0),
]
BRIDGE_RECTS = [
    (800.0, -410.0, 850.0, 65.0),
    (-1100.0, -410.0, -1050.0, 65.0),
]
# M2/end

player_vz = 0.0
last_update_time = None
cj_quadric = None
# M2/start
MUZZLE_FLASH_TIME = 0.12
muzzle_flash_timer = 0.0
SHOOT_MAX_RANGE = 900.0
HIT_RADIUS = 14.0
ENTRANCE_PAD = (-1125.0, -986.0, -1085.0, -866.0)
L1_TOTAL_ENEMIES = 20
L1_MAX_ACTIVE = 5
L1_ENEMY_HP = 2
YELLOW_DELAY = 3.5
RED_PROMOTE_DELAY = 5.0
ENEMY_SHOT_INTERVAL = 2.0
FIRST_SHOT_GRACE = 1.0
BALCONY_Z = GROUND_Z + 43.0
L1_SPAWN_SPOTS = [
    (-1290.0, -1020.0, GROUND_Z),
    (-1290.0, -926.0, GROUND_Z),
    (-1290.0, -830.0, GROUND_Z),
    (-1360.0, -1010.0, GROUND_Z),
    (-1360.0, -926.0, GROUND_Z),
    (-1360.0, -840.0, GROUND_Z),
    (-1430.0, -975.0, GROUND_Z),
    (-1430.0, -875.0, GROUND_Z),
    (-1352.0, -1135.0, BALCONY_Z),
    (-1352.0, -1095.0, BALCONY_Z),
    (-1352.0, -1055.0, BALCONY_Z),
    (-1352.0, -795.0, BALCONY_Z),
    (-1352.0, -755.0, BALCONY_Z),
    (-1352.0, -715.0, BALCONY_Z),
]
L2_SPAWN_SPOTS = [
    (-1640.0, -1020.0, GROUND_Z),
    (-1640.0, -926.0, GROUND_Z),
    (-1640.0, -830.0, GROUND_Z),
    (-1710.0, -1010.0, GROUND_Z),
    (-1710.0, -926.0, GROUND_Z),
    (-1710.0, -840.0, GROUND_Z),
    (-1780.0, -975.0, GROUND_Z),
    (-1780.0, -875.0, GROUND_Z),
    (-1702.0, -1135.0, BALCONY_Z),
    (-1702.0, -1095.0, BALCONY_Z),
    (-1702.0, -1055.0, BALCONY_Z),
    (-1702.0, -795.0, BALCONY_Z),
    (-1702.0, -755.0, BALCONY_Z),
    (-1702.0, -715.0, BALCONY_Z),
]
STAGE_CONFIG = {
    1: {
        "total": 20,
        "max_active": 5,
        "hp": 2,
        "yellow_delay": 3.5,
        "red_promote": 5.0,
        "shot_interval": 2.0,
        "spots": L1_SPAWN_SPOTS,
        "room_x_max": -1125.0,
    },
    2: {
        "total": 10,
        "max_active": 5,
        "hp": 4,
        "yellow_delay": 2.75,
        "red_promote": 3.5,
        "shot_interval": 1.5,
        "spots": L2_SPAWN_SPOTS,
        "room_x_max": -1482.0,
    },
}
stage_spawned = 0
enemy_shot_timer = 0.0
enemy_shot_index = 0
BOSS_SCALE = CJ_SCALE * 3.0
BOSS_MAX_HP = 20
BOSS_X = -2085.0
BOSS_POSITIONS_Y = [-1085.0, -980.0, -872.0, -767.0]
BOSS_GREEN_TIME = 3.5
BOSS_YELLOW_TIME = 3.0
BOSS_RED_TIME = 5.0
BOSS_SHOT_INTERVAL = 1.0
BOSS_SLIDE_SPEED = 110.0
BOSS_COVER_BOXES = [
    (-1925.0, -1065.0, -1903.0, -960.0),
    (-1925.0, -890.0, -1903.0, -785.0),
]
boss_spawned = False
SKY_CX = 1525.0
SKY_CY = 649.0
SKY_ROOF_R = 120.0
SKY_ROOF_Z = GROUND_Z + 2800.0
SKY_GROUND_PAD = (SKY_CX - 245.0, SKY_CY - 20.0, SKY_CX - 205.0, SKY_CY + 20.0)
SKY_ROOF_PAD = (SKY_CX - 80.0, SKY_CY - 20.0, SKY_CX - 40.0, SKY_CY + 20.0)
on_sky_roof = False
falling_from_roof = False
fell_dead = False
# M2/end

# M2/start
# Check if point is inside a rectangular area with player padding
def in_rect(nx, ny, x1, y1, x2, y2):
    min_x, max_x = min(x1, x2), max(x1, x2)
    min_y, max_y = min(y1, y2), max(y1, y2)
    return (min_x - PLAYER_RADIUS <= nx <= max_x + PLAYER_RADIUS and
            min_y - PLAYER_RADIUS <= ny <= max_y + PLAYER_RADIUS)

# Convert point, dict, or rect obstacle into a 4-value rectangle
def to_rect(item, default_half):
    if isinstance(item, dict):
        if "pos" in item:
            cx, cy = item["pos"][0], item["pos"][1]
        else:
            cx, cy = item["x"], item["y"]
        hx = item.get("hx", default_half)
        hy = item.get("hy", default_half)
        return (cx - hx, cy - hy, cx + hx, cy + hy)
    if len(item) == 4:
        return item
    cx, cy = item[0], item[1]
    half = item[2] if len(item) == 3 else default_half
    return (cx - half, cy - half, cx + half, cy + half)

# Check if point is on walkable land or bridge
def on_land(nx, ny):
    for x1, y1, x2, y2 in LAND_RECTS + BRIDGE_RECTS + STATE["bridges"]:
        min_x, max_x = min(x1, x2), max(x1, x2)
        min_y, max_y = min(y1, y2), max(y1, y2)
        if (min_x + PLAYER_RADIUS <= nx <= max_x - PLAYER_RADIUS and
                min_y + PLAYER_RADIUS <= ny <= max_y - PLAYER_RADIUS):
            return True
    return False

# Check if CJ can move to target position without entering restricted areas
def can_move_to(nx, ny):
    if on_sky_roof:
        return True
    if is_water(nx, ny) or not on_land(nx, ny):
        return False

    # Hideout entrance lock, yellow permanent boss line, and active green stage lines
    if -1385.0 <= ny <= -395.0:
        if STATE["mission_stage"] == 0 and nx < -1125.0 + PLAYER_RADIUS:
            return False
        if nx < -1995.0 + PLAYER_RADIUS:
            return False
        if STATE["mission_stage"] == 1 and nx < -1235.0 + PLAYER_RADIUS:
            return False
        if STATE["mission_stage"] == 2 and nx < -1585.0 + PLAYER_RADIUS:
            return False

    for box in STATE["buildings"] + STATE["pools"] + STATE["fountains"]:
        if in_rect(nx, ny, *to_rect(box, 15.0)):
            return False

    for tree in STATE["trees"]:
        if in_rect(nx, ny, *to_rect(tree, 8.0)):
            return False

    for prop in STATE["props"]:
        if in_rect(nx, ny, *to_rect(prop, 6.0)):
            return False

    for car in STATE["cars"] + STATE["traffic_cars"]:
        if in_rect(nx, ny, *to_rect(car, 16.0)):
            return False

    for copter in STATE["copters"]:
        if in_rect(nx, ny, *to_rect(copter, 22.0)):
            return False

    return True
# M2/end

# Handle keyboard inputs for CJ movement, jump, interact, and gun toggle
def handle_combat_key(key):
    global player_vz
    k = key.lower() if isinstance(key, bytes) else key

    if k == b'g' and (STATE["busted"] or fell_dead):
        restart_game()
        return

    # M2/start
    if k == b'p':
        reset_mission()
        return
    # M2/end

    if STATE["game_over"]:
        return

    if k == b'f':
        STATE["interact_triggered"] = True
        # M2/start
        if STATE["mission_stage"] == 0 and is_on_entrance_pad():
            start_mission_stage(1)
        elif STATE["vehicle_mode"] == "FOOT" and not falling_from_roof:
            handle_skyscraper_teleport()
        # M2/end
        return

    if k == b'r':
        STATE["has_gun"] = not STATE["has_gun"]
        if STATE["has_gun"]:
            STATE["ammo"] = STATE["max_ammo"]
        return

    if STATE["vehicle_mode"] != "FOOT":
        return

    px, py, pz = STATE["player_pos"]
    rad = math.radians(STATE["player_rot"])
    fx = math.sin(rad)
    fy = -math.cos(rad)

    if k == b'w':
        px += fx * MOVE_STEP
        py += fy * MOVE_STEP
    elif k == b's':
        px -= fx * MOVE_STEP
        py -= fy * MOVE_STEP
    # M2/start
    elif k == b'a':
        STATE["player_rot"] = (STATE["player_rot"] + TURN_STEP) % 360.0
        return
    elif k == b'd':
        STATE["player_rot"] = (STATE["player_rot"] - TURN_STEP) % 360.0
        return
    # M2/end
    elif k == b' ' and not falling_from_roof:
        cur_ground = SKY_ROOF_Z if on_sky_roof else GROUND_Z
        if pz <= cur_ground + 0.05:
            player_vz = JUMP_SPEED

    # M2/start
    if can_move_to(px, py):
        STATE["player_pos"][0] = px
        STATE["player_pos"][1] = py
    # M2/end

# M2/start
# Check if CJ is standing on a rectangular pad
def is_on_pad(pad):
    px, py, _ = STATE["player_pos"]
    x1, y1, x2, y2 = pad
    return min(x1, x2) <= px <= max(x1, x2) and min(y1, y2) <= py <= max(y1, y2)

# Check if CJ is standing on the pale red hideout entrance pad
def is_on_entrance_pad():
    return is_on_pad(ENTRANCE_PAD)

# Teleport CJ between skyscraper ground pad and roof pad
def handle_skyscraper_teleport():
    global on_sky_roof, player_vz
    if not on_sky_roof and is_on_pad(SKY_GROUND_PAD):
        on_sky_roof = True
        player_vz = 0.0
        STATE["player_pos"] = [SKY_CX, SKY_CY, SKY_ROOF_Z]
    elif on_sky_roof and is_on_pad(SKY_ROOF_PAD):
        on_sky_roof = False
        player_vz = 0.0
        STATE["player_pos"] = [SKY_CX - 225.0, SKY_CY, GROUND_Z]

# Pick a random unoccupied spawn spot for the given stage
def pick_stage_spot(stage, exclude_spot=None):
    spots = STAGE_CONFIG[stage]["spots"]
    used = {(e["x"], e["y"], e["z"]) for e in STATE["mission_enemies"]}
    options = [s for s in spots if s not in used and s != exclude_spot]
    if not options:
        options = [s for s in spots if s not in used]
    return random.choice(options) if options else spots[0]

# Spawn one enemy for the given mission stage
def spawn_stage_enemy(stage, state="GREEN", exclude_spot=None):
    global stage_spawned
    cfg = STAGE_CONFIG[stage]
    sx, sy, sz = pick_stage_spot(stage, exclude_spot)
    enemy = {
        "x": sx,
        "y": sy,
        "z": sz,
        "rot": 90.0,
        "hp": cfg["hp"],
        "max_hp": cfg["hp"],
        "state": state,
        "timer": cfg["yellow_delay"] if state == "YELLOW" else 0.0,
        "red_timer": 0.0,
        "promoted": False,
        "flash": 0.0,
    }
    STATE["mission_enemies"].append(enemy)
    stage_spawned += 1

# Promote one green enemy to yellow if available
def promote_one_green():
    stage = STATE["mission_stage"]
    if stage not in STAGE_CONFIG:
        return
    greens = [e for e in STATE["mission_enemies"] if e["state"] == "GREEN"]
    if greens:
        chosen = random.choice(greens)
        chosen["state"] = "YELLOW"
        chosen["timer"] = STAGE_CONFIG[stage]["yellow_delay"]

# Reset mission, clear enemies, restore HP, and place CJ outside if inside hideout
def reset_mission():
    global stage_spawned, enemy_shot_timer, enemy_shot_index, boss_spawned
    STATE["mission_stage"] = 0
    STATE["mission_enemies"].clear()
    STATE["mission_kills"] = 0
    STATE["game_over"] = False
    STATE["hp"] = STATE["max_hp"]
    stage_spawned = 0
    enemy_shot_timer = FIRST_SHOT_GRACE
    enemy_shot_index = 0
    boss_spawned = False
    px, py, _ = STATE["player_pos"]
    if -2175.0 <= px <= -1125.0 and -1385.0 <= py <= -395.0:
        STATE["player_pos"][0] = -1105.0
        STATE["player_pos"][1] = -926.0
        STATE["player_pos"][2] = GROUND_Z
        STATE["player_rot"] = 270.0

# Start mission stage (1 for L1, 2 for L2) with 1 yellow and 4 green enemies
def start_mission_stage(stage):
    global stage_spawned, enemy_shot_timer, enemy_shot_index
    cfg = STAGE_CONFIG[stage]
    STATE["mission_stage"] = stage
    STATE["mission_enemies"].clear()
    STATE["mission_kills"] = 0
    STATE["mission_target"] = cfg["total"]
    stage_spawned = 0
    enemy_shot_timer = FIRST_SHOT_GRACE
    enemy_shot_index = 0
    for i in range(cfg["max_active"]):
        init_state = "YELLOW" if i < 1 else "GREEN"
        spawn_stage_enemy(stage, init_state)

# Check if CJ is behind one of the two Boss cover boxes relative to the Boss
def is_player_in_boss_cover(boss):
    px, py, _ = STATE["player_pos"]
    bx, by = boss["x"], boss["y"]
    steps = 20
    for i in range(1, steps):
        u = i / float(steps)
        sx = px + (bx - px) * u
        sy = py + (by - py) * u
        for x1, y1, x2, y2 in BOSS_COVER_BOXES:
            if min(x1, x2) <= sx <= max(x1, x2) and min(y1, y2) <= sy <= max(y1, y2):
                return True
    return False

# Spawn the Boss at a random one of the 4 fixed positions
def spawn_boss():
    global boss_spawned, enemy_shot_timer
    boss_spawned = True
    start_y = random.choice(BOSS_POSITIONS_Y)
    other_ys = [y for y in BOSS_POSITIONS_Y if y != start_y]
    target_y = random.choice(other_ys)
    boss = {
        "x": BOSS_X,
        "y": start_y,
        "z": GROUND_Z,
        "rot": 90.0,
        "hp": BOSS_MAX_HP,
        "max_hp": BOSS_MAX_HP,
        "state": "GREEN",
        "timer": BOSS_GREEN_TIME,
        "target_y": target_y,
        "yellow_hits": 0,
        "flash": 0.0,
        "is_boss": True,
        "hit_radius": 19.0,
    }
    STATE["mission_enemies"].clear()
    STATE["mission_enemies"].append(boss)
    STATE["mission_kills"] = 0
    STATE["mission_target"] = 1
    enemy_shot_timer = BOSS_SHOT_INTERVAL

# Update Boss trigger, Green/Yellow/Red cycle, sideways sliding, and cover-checked shooting
def update_boss(dt):
    global enemy_shot_timer
    if STATE["mission_stage"] != 3 or STATE["game_over"]:
        return

    px, py, _ = STATE["player_pos"]
    if not boss_spawned:
        if -1995.0 <= px <= -1920.0 and -1060.0 <= py <= -790.0:
            spawn_boss()
        return

    if not STATE["mission_enemies"]:
        return

    boss = STATE["mission_enemies"][0]
    if boss["flash"] > 0.0:
        boss["flash"] = max(0.0, boss["flash"] - dt)

    cj_in_boss_room = (-2175.0 <= px <= -1832.0 and -1385.0 <= py <= -395.0)
    if not cj_in_boss_room:
        return

    boss["timer"] -= dt
    if boss["state"] == "GREEN":
        dy = boss["target_y"] - boss["y"]
        step = BOSS_SLIDE_SPEED * dt
        if abs(dy) <= step:
            boss["y"] = boss["target_y"]
        else:
            boss["y"] += step if dy > 0 else -step
        if boss["timer"] <= 0.0:
            boss["y"] = boss["target_y"]
            boss["state"] = "YELLOW"
            boss["timer"] = BOSS_YELLOW_TIME
            boss["yellow_hits"] = 0
    elif boss["state"] == "YELLOW":
        if boss["timer"] <= 0.0:
            boss["state"] = "RED"
            boss["timer"] = BOSS_RED_TIME
            enemy_shot_timer = 0.4
    elif boss["state"] == "RED":
        if not is_player_in_boss_cover(boss):
            enemy_shot_timer -= dt
            if enemy_shot_timer <= 0.0:
                boss["flash"] = MUZZLE_FLASH_TIME
                take_damage(1)
                enemy_shot_timer = BOSS_SHOT_INTERVAL
        else:
            enemy_shot_timer = 0.4
        if boss["timer"] <= 0.0:
            boss["state"] = "GREEN"
            boss["timer"] = BOSS_GREEN_TIME
            other_ys = [y for y in BOSS_POSITIONS_Y if abs(y - boss["y"]) > 1.0]
            boss["target_y"] = random.choice(other_ys)

# Handle enemy death, promotion, respawn, and stage progression
def kill_mission_enemy(enemy):
    if enemy.get("is_boss"):
        if enemy in STATE["mission_enemies"]:
            STATE["mission_enemies"].remove(enemy)
        STATE["mission_kills"] = 1
        STATE["mission_stage"] = 4
        return

    was_active = enemy["state"] in ("YELLOW", "RED")
    dead_spot = (enemy["x"], enemy["y"], enemy["z"])
    if enemy in STATE["mission_enemies"]:
        STATE["mission_enemies"].remove(enemy)
    STATE["mission_kills"] += 1

    stage = STATE["mission_stage"]
    if stage not in STAGE_CONFIG:
        return

    if was_active:
        promote_one_green()

    cfg = STAGE_CONFIG[stage]
    if stage_spawned < cfg["total"]:
        spawn_stage_enemy(stage, "GREEN", exclude_spot=dead_spot)

    if STATE["mission_kills"] >= cfg["total"]:
        if stage == 1:
            start_mission_stage(2)
        elif stage == 2:
            STATE["mission_stage"] = 3
            STATE["mission_enemies"].clear()

# Update active L1/L2 enemy pointer states and shooting intervals
def update_mission_enemies(dt):
    global enemy_shot_timer, enemy_shot_index
    stage = STATE["mission_stage"]
    if stage not in STAGE_CONFIG or not STATE["mission_enemies"]:
        return

    cfg = STAGE_CONFIG[stage]
    px, py, _ = STATE["player_pos"]
    cj_in_room = (-2175.0 <= px <= cfg["room_x_max"] and -1385.0 <= py <= -395.0)

    for e in STATE["mission_enemies"]:
        if e["flash"] > 0.0:
            e["flash"] = max(0.0, e["flash"] - dt)

    if not cj_in_room or STATE["game_over"]:
        enemy_shot_timer = FIRST_SHOT_GRACE
        return

    for e in STATE["mission_enemies"]:
        if e["state"] == "YELLOW":
            e["timer"] -= dt
            if e["timer"] <= 0.0:
                e["state"] = "RED"
                e["red_timer"] = 0.0
                e["promoted"] = False
        elif e["state"] == "RED":
            e["red_timer"] += dt
            if not e["promoted"] and e["red_timer"] >= cfg["red_promote"]:
                e["promoted"] = True
                promote_one_green()

    reds = [e for e in STATE["mission_enemies"] if e["state"] == "RED"]
    if reds:
        enemy_shot_timer -= dt
        if enemy_shot_timer <= 0.0:
            shooter = reds[enemy_shot_index % len(reds)]
            enemy_shot_index = (enemy_shot_index + 1) % len(reds)
            shooter["flash"] = MUZZLE_FLASH_TIME
            take_damage(1)
            enemy_shot_timer = cfg["shot_interval"]
    else:
        enemy_shot_timer = FIRST_SHOT_GRACE

# Return HUD message for mission status or entrance prompt
def get_mission_hud_text():
    if fell_dead:
        return "FELL FROM ROOF! GAME OVER | Press G to Start Over"
    if STATE["busted"]:
        return "BUSTED! GAME OVER | Press G to Restart at Grove Street"
    if STATE["game_over"]:
        return "GAME OVER | Press P to Reset Mission"
    if not on_sky_roof and is_on_pad(SKY_GROUND_PAD):
        return "Press F to Go to Skyscraper Roof"
    if on_sky_roof and is_on_pad(SKY_ROOF_PAD):
        return "Press F to Return to Ground"
    if STATE["mission_stage"] == 0 and is_on_entrance_pad():
        return "Press F to Enter Hideout (Start L1)"
    if STATE["mission_stage"] == 1:
        left = STATE["mission_target"] - STATE["mission_kills"]
        return f"L1 Mission | Enemies Left: {left}/{STATE['mission_target']}"
    if STATE["mission_stage"] == 2:
        left = STATE["mission_target"] - STATE["mission_kills"]
        return f"L2 Mission | Enemies Left: {left}/{STATE['mission_target']}"
    if STATE["mission_stage"] == 3:
        if boss_spawned and STATE["mission_enemies"]:
            boss = STATE["mission_enemies"][0]
            return f"BOSS FIGHT | Boss HP: {boss['hp']}/{boss['max_hp']}"
        return "L2 CLEARED! Enter Boss Area between the cover boxes"
    if STATE["mission_stage"] == 4:
        px, py, _ = STATE["player_pos"]
        if -2175.0 <= px <= -1125.0 and -1385.0 <= py <= -395.0:
            return "MISSION COMPLETED! Press P to Play Again"
        return ""
    return ""
# M2/end

# Apply damage to CJ respecting god mode
def take_damage(amount=1):
    if STATE["god_mode"] or STATE["game_over"]:
        return
    STATE["hp"] = max(0, STATE["hp"] - amount)
    if STATE["hp"] <= 0:
        STATE["game_over"] = True

# M2/start
# Check if point is on one of the hideout elevated balcony footprints
def is_balcony_box(box):
    x1, y1, x2, y2 = box
    bx_min, bx_max = min(x1, x2), max(x1, x2)
    return (abs(bx_min - (-1468.0)) < 1.0 and abs(bx_max - (-1345.0)) < 1.0) or (
        abs(bx_min - (-1818.0)) < 1.0 and abs(bx_max - (-1695.0)) < 1.0
    )

# Check if a 3D line segment between camera and target is blocked by walls or cover
def has_line_of_sight(start_pt, end_pt):
    ax, ay, az = start_pt
    bx, by, bz = end_pt
    steps = 24
    for i in range(1, steps):
        u = i / float(steps)
        sx = ax + (bx - ax) * u
        sy = ay + (by - ay) * u
        sz = az + (bz - az) * u
        for box in STATE["buildings"]:
            x1, y1, x2, y2 = box
            if min(x1, x2) <= sx <= max(x1, x2) and min(y1, y2) <= sy <= max(y1, y2):
                if is_balcony_box(box):
                    if sz <= BALCONY_Z:
                        return False
                elif sz <= GROUND_Z + 115.0:
                    return False
        for prop in STATE["props"]:
            x1, y1, x2, y2 = to_rect(prop, 6.0)
            if min(x1, x2) <= sx <= max(x1, x2) and min(y1, y2) <= sy <= max(y1, y2):
                if sz <= GROUND_Z + 28.0:
                    return False
    return True

# Build 3D world ray from active camera through clicked screen pixel
def get_click_ray(mx, my):
    if STATE["cam_mode"] == "TPP" and STATE["vehicle_mode"] == "FOOT":
        cam_pos, look_at = get_cj_tpp_camera()
    else:
        cam_pos, look_at = get_camera_vectors()

    fx = look_at[0] - cam_pos[0]
    fy = look_at[1] - cam_pos[1]
    fz = look_at[2] - cam_pos[2]
    flen = math.sqrt(fx * fx + fy * fy + fz * fz)
    if flen < 1e-6:
        return cam_pos, (0.0, -1.0, 0.0)
    fx, fy, fz = fx / flen, fy / flen, fz / flen

    # Camera right = normalize(fwd x world_up(0,0,1))
    rx, ry, rz = fy, -fx, 0.0
    rlen = math.sqrt(rx * rx + ry * ry)
    if rlen < 1e-6:
        rx, ry, rz = 1.0, 0.0, 0.0
    else:
        rx, ry, rz = rx / rlen, ry / rlen, 0.0

    # Camera up = right x fwd
    ux = ry * fz - rz * fy
    uy = rz * fx - rx * fz
    uz = rx * fy - ry * fx

    ndc_x = (2.0 * mx / float(WIN_W)) - 1.0
    ndc_y = 1.0 - (2.0 * my / float(WIN_H))
    tan_y = math.tan(math.radians(FOV_Y / 2.0))
    tan_x = tan_y * 1.25

    dx = fx + rx * (ndc_x * tan_x) + ux * (ndc_y * tan_y)
    dy = fy + ry * (ndc_x * tan_x) + uy * (ndc_y * tan_y)
    dz = fz + rz * (ndc_x * tan_x) + uz * (ndc_y * tan_y)
    dlen = math.sqrt(dx * dx + dy * dy + dz * dz)
    return cam_pos, (dx / dlen, dy / dlen, dz / dlen)

# Extract target center (x, y, z) for any character dict
def get_target_center(target):
    if "pos" in target:
        tx, ty = target["pos"][0], target["pos"][1]
        tz = target["pos"][2] if len(target["pos"]) > 2 else GROUND_Z
    else:
        tx, ty = target["x"], target["y"]
        tz = target.get("z", GROUND_Z)
    return (tx, ty, tz + 7.5)

# Find closest visible character hit by the click ray
def find_shot_target(cam_pos, ray_dir):
    ox, oy, oz = cam_pos
    dx, dy, dz = ray_dir
    px0, py0, pz0 = STATE["player_pos"]
    eye_pos = (px0, py0, pz0 + 10.0)
    best_t = SHOOT_MAX_RANGE
    best_hit = None

    groups = [
        ("mission", STATE["mission_enemies"]),
        ("cop", STATE["cops"]),
        ("civilian", STATE["civilians"]),
    ]
    for kind, group in groups:
        for obj in group:
            if not isinstance(obj, dict):
                continue
            tx, ty, tz = get_target_center(obj)
            radius = obj.get("hit_radius", HIT_RADIUS)
            z_offsets = (6.0, 18.0, 30.0) if obj.get("is_boss") else (0.0, 10.0)
            hit_t = None
            for z_off in z_offsets:
                cz = tz + z_off
                vx, vy, vz = tx - ox, ty - oy, cz - oz
                t = vx * dx + vy * dy + vz * dz
                if t <= 0.0 or t >= best_t:
                    continue
                qx, qy, qz = ox + dx * t, oy + dy * t, oz + dz * t
                dist_sq = (tx - qx) ** 2 + (ty - qy) ** 2 + (cz - qz) ** 2
                if dist_sq <= radius * radius:
                    hit_t = t
                    break
            if hit_t is not None:
                if obj.get("is_boss"):
                    if not is_player_in_boss_cover(obj) and has_line_of_sight(eye_pos, (tx, ty, tz + 20.0)):
                        best_t = hit_t
                        best_hit = (kind, obj)
                elif has_line_of_sight(eye_pos, (tx, ty, tz)):
                    best_t = hit_t
                    best_hit = (kind, obj)

    return best_hit

# Apply 1 bullet damage to the hit character
def apply_bullet_hit(kind, target):
    global enemy_shot_timer
    if kind == "mission":
        if target.get("is_boss"):
            if target["state"] != "YELLOW":
                return
            target["hp"] -= 1
            target["yellow_hits"] = target.get("yellow_hits", 0) + 1
            if target["hp"] <= 0:
                kill_mission_enemy(target)
            elif target["yellow_hits"] >= 4:
                target["state"] = "RED"
                target["timer"] = BOSS_RED_TIME
                target["yellow_hits"] = 0
                enemy_shot_timer = 0.4
            return
        target["hp"] -= 1
        if target["hp"] <= 0:
            kill_mission_enemy(target)
        return

    default_hp = 3 if kind == "cop" else 1
    target["hp"] = target.get("hp", default_hp) - 1
    tx, ty, _ = get_target_center(target)
    trigger_crime(tx, ty)
    if target["hp"] <= 0:
        group = STATE["cops"] if kind == "cop" else STATE["civilians"]
        if target in group:
            idx = group.index(target)
            group.remove(target)
            if kind == "civilian":
                npc_body_colors.pop(idx)
                npc_leg_colors.pop(idx)
                npc_skin_colors.pop(idx)
            elif kind == "cop":
                cop_skin_colors.pop(idx)
        on_npc_killed(kind)

# Handle left-click shooting, ammo consumption, muzzle flash, and hit detection
def handle_shoot(mx, my):
    global muzzle_flash_timer
    if STATE["game_over"] or STATE["vehicle_mode"] != "FOOT":
        return
    if not STATE["has_gun"] or STATE["ammo"] <= 0:
        return
    CROSSHAIR[0] = mx
    CROSSHAIR[1] = WIN_H - my
    STATE["ammo"] -= 1
    muzzle_flash_timer = MUZZLE_FLASH_TIME

    cam_pos, ray_dir = get_click_ray(mx, my)
    hit = find_shot_target(cam_pos, ray_dir)
    if hit is not None:
        apply_bullet_hit(hit[0], hit[1])
# M2/end

# Update CJ jump physics, skyscraper roof fall, and Grove Street health reset
def update_player_and_bullets():
    global player_vz, last_update_time, muzzle_flash_timer
    global on_sky_roof, falling_from_roof, fell_dead
    now = time.time()
    if last_update_time is None:
        last_update_time = now
        return
    dt = min(now - last_update_time, 0.05)
    last_update_time = now

    # M2/start
    if muzzle_flash_timer > 0.0:
        muzzle_flash_timer = max(0.0, muzzle_flash_timer - dt)
    update_mission_enemies(dt)
    update_boss(dt)
    # M2/end

    if STATE["vehicle_mode"] == "FOOT":
        px, py, pz = STATE["player_pos"]
        # M2/start
        if on_sky_roof and math.hypot(px - SKY_CX, py - SKY_CY) > SKY_ROOF_R:
            on_sky_roof = False
            falling_from_roof = True
        cur_ground = SKY_ROOF_Z if on_sky_roof else GROUND_Z
        # M2/end
        if pz > cur_ground or player_vz > 0.0:
            pz += player_vz * dt
            player_vz -= GRAVITY * dt
            if pz <= cur_ground:
                pz = cur_ground
                player_vz = 0.0
                # M2/start
                if falling_from_roof:
                    falling_from_roof = False
                    if not STATE["god_mode"]:
                        STATE["hp"] = 0
                        STATE["game_over"] = True
                        fell_dead = True
                # M2/end
            STATE["player_pos"][2] = pz

    px, py, _ = STATE["player_pos"]
    if GROVE_X_MIN <= px <= GROVE_X_MAX and GROVE_Y_MIN <= py <= GROVE_Y_MAX:
        STATE["hp"] = STATE["max_hp"]

# Draw CJ character model
def draw_cj():
    global cj_quadric
    if STATE["vehicle_mode"] != "FOOT":
        return
    if cj_quadric is None:
        cj_quadric = gluNewQuadric()

    px, py, pz = STATE["player_pos"]
    glPushMatrix()
    glTranslatef(px, py, pz)
    glRotatef(STATE["player_rot"], 0, 0, 1)
    # M2/start
    glScalef(CJ_SCALE, CJ_SCALE, CJ_SCALE)
    # M2/end

    # Navy blue legs
    glColor3f(0.0, 0.05, 0.55)
    for lx in (-2.2, 2.2):
        glPushMatrix()
        glTranslatef(lx, 0.0, 4.0)
        glScalef(3.2, 3.2, 8.0)
        glutSolidCube(1.0)
        glPopMatrix()

    # White rectangular torso
    glColor3f(0.96, 0.96, 0.96)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 12.8)
    glScalef(8.4, 4.2, 9.0)
    glutSolidCube(1.0)
    glPopMatrix()

    # M2/start
    # Brown rectangular arms and pistol when equipped
    glColor3f(0.55, 0.32, 0.14)
    glPushMatrix()
    glTranslatef(6.0, 0.0, 12.75)
    glScalef(2.6, 2.8, 8.5)
    glutSolidCube(1.0)
    glPopMatrix()

    if STATE["has_gun"]:
        # Right arm raised forward holding gun
        glPushMatrix()
        glTranslatef(-6.0, -4.25, 15.5)
        glScalef(2.6, 8.5, 2.8)
        glutSolidCube(1.0)
        glPopMatrix()

        # Pistol grip and forward barrel
        glColor3f(0.32, 0.32, 0.32)
        glPushMatrix()
        glTranslatef(-6.0, -8.0, 15.8)
        glScalef(1.4, 2.0, 4.6)
        glutSolidCube(1.0)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(-6.0, -10.8, 18.0)
        glScalef(1.3, 7.6, 1.4)
        glutSolidCube(1.0)
        glPopMatrix()

        # Yellow muzzle flash dot at gun tip
        if muzzle_flash_timer > 0.0:
            glColor3f(1.0, 0.92, 0.15)
            glPushMatrix()
            glTranslatef(-6.0, -15.2, 18.0)
            gluSphere(cj_quadric, 1.5, 10, 10)
            glPopMatrix()
    else:
        glPushMatrix()
        glTranslatef(-6.0, 0.0, 12.75)
        glScalef(2.6, 2.8, 8.5)
        glutSolidCube(1.0)
        glPopMatrix()
    # M2/end

    # Round brown head
    glColor3f(0.55, 0.32, 0.14)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 21.0)
    gluSphere(cj_quadric, 3.3, 14, 14)
    glPopMatrix()

    glPopMatrix()

# Draw 10-division green health bar HUD
def draw_health_bar():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    start_x = 12
    start_y = WIN_H - 62
    seg_w = 12
    seg_h = 18
    gap = 2
    max_hp = STATE["max_hp"]
    hp = STATE["hp"]
    total_w = max_hp * seg_w + (max_hp - 1) * gap

    # M2/start
    # Health bar dark frame
    glBegin(GL_QUADS)
    glColor3f(0.12, 0.12, 0.12)
    glVertex3f(start_x - 4, start_y - 4, 0.98)
    glVertex3f(start_x + total_w + 4, start_y - 4, 0.98)
    glVertex3f(start_x + total_w + 4, start_y + seg_h + 4, 0.98)
    glVertex3f(start_x - 4, start_y + seg_h + 4, 0.98)

    # Ten individual health segments
    for i in range(max_hp):
        x1 = start_x + i * (seg_w + gap)
        x2 = x1 + seg_w
        if i < hp:
            glColor3f(0.12, 0.85, 0.22)
        else:
            glColor3f(0.28, 0.28, 0.28)
        glVertex3f(x1, start_y, 0.99)
        glVertex3f(x2, start_y, 0.99)
        glVertex3f(x2, start_y + seg_h, 0.99)
        glVertex3f(x1, start_y + seg_h, 0.99)
    glEnd()
    # M2/end

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

# M2/start
# Draw mobster enemy model holding pistol by default
def draw_enemy(ex, ey, ez, erot, flash=0.0, scale=CJ_SCALE, is_boss=False):
    global cj_quadric
    if cj_quadric is None:
        cj_quadric = gluNewQuadric()

    glPushMatrix()
    glTranslatef(ex, ey, ez)
    glRotatef(erot, 0, 0, 1)
    glScalef(scale, scale, scale)

    # Black legs
    glColor3f(0.06, 0.06, 0.06) if is_boss else glColor3f(0.10, 0.10, 0.10)
    for lx in (-2.2, 2.2):
        glPushMatrix()
        glTranslatef(lx, 0.0, 4.0)
        glScalef(3.2, 3.2, 8.0)
        glutSolidCube(1.0)
        glPopMatrix()

    # Muted red torso (darker crimson for Boss)
    glColor3f(0.45, 0.06, 0.08) if is_boss else glColor3f(0.68, 0.16, 0.16)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 12.8)
    glScalef(8.4, 4.2, 9.0)
    glutSolidCube(1.0)
    glPopMatrix()

    # Muted red arms with right arm raised holding pistol
    glPushMatrix()
    glTranslatef(6.0, 0.0, 12.75)
    glScalef(2.6, 2.8, 8.5)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-6.0, -4.25, 15.5)
    glScalef(2.6, 8.5, 2.8)
    glutSolidCube(1.0)
    glPopMatrix()

    # Dark gray pistol in right hand
    glColor3f(0.32, 0.32, 0.32)
    glPushMatrix()
    glTranslatef(-6.0, -8.0, 15.8)
    glScalef(1.4, 2.0, 4.6)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-6.0, -10.8, 18.0)
    glScalef(1.3, 7.6, 1.4)
    glutSolidCube(1.0)
    glPopMatrix()

    # Enemy muzzle flash dot when shooting
    if flash > 0.0:
        glColor3f(1.0, 0.92, 0.15)
        glPushMatrix()
        glTranslatef(-6.0, -15.2, 18.0)
        gluSphere(cj_quadric, 1.5, 10, 10)
        glPopMatrix()

    # Light skin round head
    glColor3f(0.92, 0.76, 0.64)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 21.0)
    gluSphere(cj_quadric, 3.3, 14, 14)
    glPopMatrix()

    glPopMatrix()

# Draw downward-pointing 2D triangle pointer above enemy
def draw_enemy_pointer(ex, ey, ez, state):
    if state == "RED":
        glColor3f(0.95, 0.15, 0.15)
    elif state == "YELLOW":
        glColor3f(0.98, 0.88, 0.12)
    else:
        glColor3f(0.15, 0.90, 0.25)

    z_tip = ez + 15.5
    z_top = ez + 25.5
    half_w = 5.5
    glBegin(GL_QUADS)
    glVertex3f(ex, ey - half_w, z_top)
    glVertex3f(ex, ey + half_w, z_top)
    glVertex3f(ex, ey, z_tip)
    glVertex3f(ex, ey, z_tip)
    glEnd()

# Draw small HP dots under enemy feet
def draw_enemy_hp_dots(ex, ey, ez, hp, max_hp):
    global cj_quadric
    if cj_quadric is None:
        cj_quadric = gluNewQuadric()
    spacing = 4.2
    start_y = ey - (max_hp - 1) * spacing * 0.5
    glColor3f(0.15, 0.95, 0.25)
    for i in range(hp):
        glPushMatrix()
        glTranslatef(ex + 4.5, start_y + i * spacing, ez + 1.5)
        gluSphere(cj_quadric, 1.4, 8, 8)
        glPopMatrix()

# Draw remaining Boss HP dots in two neat rows over Boss head
def draw_boss_hp_dots(ex, ey, ez, hp, max_hp):
    global cj_quadric
    if cj_quadric is None:
        cj_quadric = gluNewQuadric()
    per_row = 10
    spacing = 4.6
    start_y = ey - (per_row - 1) * spacing * 0.5
    glColor3f(0.15, 0.95, 0.25)
    for i in range(hp):
        row = i // per_row
        col = i % per_row
        glPushMatrix()
        glTranslatef(ex, start_y + col * spacing, ez + 44.0 + row * 4.8)
        gluSphere(cj_quadric, 1.5, 8, 8)
        glPopMatrix()

# Draw fixed borderless Boss state pointer under CJ on screen while Boss is alive
def draw_boss_pointer_hud():
    if STATE["mission_stage"] != 3 or not boss_spawned or not STATE["mission_enemies"]:
        return
    boss = STATE["mission_enemies"][0]
    if not boss.get("is_boss"):
        return

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    cx = WIN_W // 2
    box_w = 100
    box_h = 40
    x1 = cx - box_w // 2
    x2 = cx + box_w // 2
    y1 = 135
    y2 = y1 + box_h

    glBegin(GL_QUADS)
    if boss["state"] == "RED":
        glColor3f(0.95, 0.15, 0.15)
    elif boss["state"] == "YELLOW":
        glColor3f(0.98, 0.88, 0.12)
    else:
        glColor3f(0.15, 0.90, 0.25)
    glVertex3f(x1, y1, 0.99)
    glVertex3f(x2, y1, 0.99)
    glVertex3f(x2, y2, 0.99)
    glVertex3f(x1, y2, 0.99)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

# Return close GTA-style third-person camera behind CJ on foot
def get_cj_tpp_camera():
    px, py, pz = STATE["player_pos"]
    rad = math.radians(STATE["player_rot"])
    cam_pos = (px - 26.0 * math.sin(rad), py + 26.0 * math.cos(rad), pz + 21.0)
    look_at = (px + 35.0 * math.sin(rad), py - 35.0 * math.cos(rad), pz + 11.0)
    return cam_pos, look_at
# M2/end

# Draw player and bullets entry point
def draw_player_and_bullets():
    draw_cj()
    # M2/start
    for enemy in STATE["mission_enemies"]:
        if enemy.get("is_boss"):
            draw_enemy(enemy["x"], enemy["y"], enemy["z"], enemy["rot"], enemy["flash"], BOSS_SCALE, True)
            draw_boss_hp_dots(enemy["x"], enemy["y"], enemy["z"], enemy["hp"], enemy["max_hp"])
        else:
            draw_enemy(enemy["x"], enemy["y"], enemy["z"], enemy["rot"], enemy["flash"])
            draw_enemy_pointer(enemy["x"], enemy["y"], enemy["z"], enemy["state"])
            draw_enemy_hp_dots(enemy["x"], enemy["y"], enemy["z"], enemy["hp"], enemy.get("max_hp", L1_ENEMY_HP))
    # M2/end

def restart_game():
    """Full restart when caught by police: sends CJ back to Grove Street and resets everything."""
    global on_sky_roof, falling_from_roof, fell_dead, player_vz
    reset_mission()
    STATE["busted"] = False
    on_sky_roof = False
    falling_from_roof = False
    fell_dead = False
    player_vz = 0.0
    STATE["player_pos"] = [562.5, -1186.0, GROUND_Z]
    STATE["player_rot"] = 0.0
    STATE["has_gun"] = False
    STATE["ammo"] = 0
    STATE["vehicle_mode"] = "FOOT"
    STATE["wanted_cops"] = 0
    STATE["bullets"].clear()
    STATE["god_mode"] = False     # M3 for turning off cheats
    STATE["cam_mode"] = "TPP"     # M3 back to the normal cam
    init_entities()