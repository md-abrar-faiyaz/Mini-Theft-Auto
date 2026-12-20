#imports 
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time
import random
from config import STATE, WIN_W, WIN_H, FOV_Y  
from world_map import is_water  #checks ahead water or not
from vehicle_cam_cheat import get_camera_vectors
from npc import trigger_crime, on_npc_killed, npc_body_colors, npc_leg_colors, npc_skin_colors, cop_skin_colors, init_entities
#mem 1 npc code

#cj move, grove heal area, walkable area, physics
crossh = [WIN_W // 2, WIN_H // 2]   #last clicked on screen 
ground_z = 50.1             #ground height
move_step = 3.5
turn_step = 6.0
cj_scale = 0.55  #added later bcz cj was too big 
jump_speed = 115.0
gravity = 420.0      #basically cj falling speed
grove_x_min = 657.5    #healing area size
grove_x_max = 682.5
grove_y_min = -1206.0
grove_y_max = -1181.0
player_radius = 3.5        #based on cj center point. to avoid cj half in building 
land_rects = [          #allowed area to walk 
    (-2200.0, -1401.0, 2200.0, -381.0),
    (100.0, 49.0, 2200.0, 1401.0),
    (-2200.0, 49.0, -100.0, 1401.0),
]
bridge_rects = [     #bridge area walk
    (800.0, -410.0, 850.0, 65.0),
    (-1100.0, -410.0, -1050.0, 65.0),
]
#physics, gun flash, mission 
player_vz = 0.0     #z axis cj pos
last_update_time = None
cj_quadric = None
gunflash_time = 0.12
gunflash_timer = 0.0
shoot_max_range = 900.0
hit_radius = 14.0
entry_area = (-1125.0, -986.0, -1085.0, -866.0)   #hideout entry red ar= 2
first_shot_wait = 1.0
balcony_z = ground_z + 43.0
l1_spawn_spots = [
    (-1290.0, -1020.0, ground_z),
    (-1290.0, -926.0, ground_z),
    (-1290.0, -830.0, ground_z),
    (-1360.0, -1010.0, ground_z),
    (-1360.0, -926.0, ground_z),
    (-1360.0, -840.0, ground_z),
    (-1430.0, -975.0, ground_z),
    (-1430.0, -875.0, ground_z),
    (-1352.0, -1135.0, balcony_z),
    (-1352.0, -1095.0, balcony_z),
    (-1352.0, -1055.0, balcony_z),
    (-1352.0, -795.0, balcony_z),
    (-1352.0, -755.0, balcony_z),
    (-1352.0, -715.0, balcony_z),
]
l2_spawn_spots = [
    (-1640.0, -1020.0, ground_z),
    (-1640.0, -926.0, ground_z),
    (-1640.0, -830.0, ground_z),
    (-1710.0, -1010.0, ground_z),
    (-1710.0, -926.0, ground_z),
    (-1710.0, -840.0, ground_z),
    (-1780.0, -975.0, ground_z),
    (-1780.0, -875.0, ground_z),
    (-1702.0, -1135.0, balcony_z),
    (-1702.0, -1095.0, balcony_z),
    (-1702.0, -1055.0, balcony_z),
    (-1702.0, -795.0, balcony_z),
    (-1702.0, -755.0, balcony_z),
    (-1702.0, -715.0, balcony_z),
]
mission_stage_settings = {
    1: {
        "total": 20,
        "max_active": 5,
        "hp": 2,
        "yellow_delay": 3.5,
        "red_turn": 5.0,
        "shot_interval": 2.0,
        "spots": l1_spawn_spots,
        "room_x_max": -1125.0,
    },
    2: {
        "total": 10,
        "max_active": 5,
        "hp": 4,
        "yellow_delay": 2.75,
        "red_turn": 3.5,
        "shot_interval": 1.5,
        "spots": l2_spawn_spots,
        "room_x_max": -1482.0,
    },
}
#boss, skyscrapper, 
stage_spawned = 0
enemy_shot_timer = 0.0
enemy_shot_index = 0
boss_scale = cj_scale * 3.0  
boss_max_hp = 20
boss_x = -2085.0         #boss fixed to one x axis point
boss_positions_y = [-1085.0, -980.0, -872.0, -767.0]     #boss slides sideway and stops in these y axis dots
boss_green_time = 3.5
boss_yellow_time = 3.0
boss_red_time = 5.0
boss_shot_interval = 1.0
boss_slide_speed = 110.0
boss_cover_boxes = [
    (-1925.0, -1065.0, -1903.0, -960.0),
    (-1925.0, -890.0, -1903.0, -785.0),
]
boss_spawned = False
sky_cx = 1525.0
sky_cy = 649.0
sky_roof_r = 120.0
sky_roof_z = ground_z + 2800.0
sky_ground_area = (sky_cx - 245.0, sky_cy - 20.0, sky_cx - 205.0, sky_cy + 20.0)    #tp areas, nicher taw
sky_roof_area = (sky_cx - 80.0, sky_cy - 20.0, sky_cx - 40.0, sky_cy + 20.0)
on_sky_roof = False
falling_from_roof = False
fell_dead = False

# AABB rectangle checks, checks and rectangle collides with cj area
def in_rect(nx, ny, x1, y1, x2, y2):     #AABB overlap check
    min_x, max_x = min(x1, x2), max(x1, x2)
    min_y, max_y = min(y1, y2), max(y1, y2)
    return (min_x - player_radius <= nx <= max_x + player_radius and
            min_y - player_radius <= ny <= max_y + player_radius)

#put a rectangular area around a object to check collision
#stretch half width all side to make a rect around object for easy collision check
def to_rect(item, default_half):
    if type(item) == dict:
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

# Check cj on walkable land or bridge
def on_land(nx, ny):
    for x1, y1, x2, y2 in land_rects + bridge_rects + STATE["bridges"]:
        min_x, max_x = min(x1, x2), max(x1, x2)
        min_y, max_y = min(y1, y2), max(y1, y2)
        if (min_x + player_radius <= nx <= max_x - player_radius and
                min_y + player_radius <= ny <= max_y - player_radius):
            return True
    return False

# Check if CJ can move in these
def can_move_to(nx, ny):
    if on_sky_roof:
        return True
    if is_water(nx, ny) or not on_land(nx, ny):
        return False
    #beofre F, no entry, no entry before level clear, boss yellow line never cross
    if -1385.0 <= ny <= -395.0:
        if STATE["mission_stage"] == 0 and nx < -1125.0 + player_radius: #main
            return False
        if nx < -1995.0 + player_radius:     #yellow never
            return False
        if STATE["mission_stage"] == 1 and nx < -1235.0 + player_radius:  #when stagwe 1
            return False
        if STATE["mission_stage"] == 2 and nx < -1585.0 + player_radius:  #when stage 2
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
    return True

# Handle keyboard inputs for CJ movement, jump, interact, gun equip
def handle_combat_key(key):
    global player_vz
    k = key.lower()
    #restart gmae G
    if k == b'g' and (STATE["busted"] or fell_dead):
        restart_game()
        return

    if k == b'p':
        reset_mission()
        return

    if STATE["game_over"]:
        return

    if k == b'f':
        STATE["interact_triggered"] = True
        if STATE["mission_stage"] == 0 and is_on_entry_area():
            start_mission_stage(1)
        elif STATE["vehicle_mode"] == "FOOT" and not falling_from_roof:
            handle_skyscraper_teleport()
        return

    if k == b'r':
        STATE["has_gun"] = not STATE["has_gun"]
        if STATE["has_gun"]:
            STATE["ammo"] = STATE["max_ammo"]
        return

    if STATE["vehicle_mode"] != "FOOT":
        return
    #move and make cj face forward
    px, py, pz = STATE["player_pos"]
    rad = math.radians(STATE["player_rot"])
    fx = math.sin(rad)
    fy = -math.cos(rad)

    if k == b'w':
        px += fx * move_step
        py += fy * move_step
    elif k == b's':
        px -= fx * move_step
        py -= fy * move_step
    elif k == b'a':
        STATE["player_rot"] = (STATE["player_rot"] + turn_step) % 360.0
        return
    elif k == b'd':
        STATE["player_rot"] = (STATE["player_rot"] - turn_step) % 360.0
        return
    elif k == b' ' and not falling_from_roof:
        cur_ground = sky_roof_z if on_sky_roof else ground_z
        if pz <= cur_ground + 0.05:
            player_vz = jump_speed

    if can_move_to(px, py):
        STATE["player_pos"][0] = px
        STATE["player_pos"][1] = py

# Check if CJ is standing on a rectangular area
def is_on_area(area):
    px, py, _ = STATE["player_pos"]
    x1, y1, x2, y2 = area
    return min(x1, x2) <= px <= max(x1, x2) and min(y1, y2) <= py <= max(y1, y2)

# Check if CJ is standing on the red hideout entry area
def is_on_entry_area():
    return is_on_area(entry_area)

# Teleport CJ between skyscraper ground and roof area
def handle_skyscraper_teleport():
    global on_sky_roof, player_vz
    if not on_sky_roof and is_on_area(sky_ground_area):
        on_sky_roof = True
        player_vz = 0.0
        STATE["player_pos"] = [sky_cx, sky_cy, sky_roof_z]
    elif on_sky_roof and is_on_area(sky_roof_area):
        on_sky_roof = False
        player_vz = 0.0
        STATE["player_pos"] = [sky_cx - 225.0, sky_cy, ground_z]

# Pick random unused spawn spot for the given stage, avoid last dead spot
def pick_stage_spot(stage, exclude_spot=None):
    spots = mission_stage_settings[stage]["spots"]
    used = {(e["x"], e["y"], e["z"]) for e in STATE["mission_enemies"]}
    options = [s for s in spots if s not in used and s != exclude_spot]
    if not options:
        options = [s for s in spots if s not in used]
    return random.choice(options) if options else spots[0]

# Spawn a enemy in empty place matching iwht mission
def spawn_stage_enemy(stage, state="GREEN", exclude_spot=None):
    global stage_spawned
    cfg = mission_stage_settings[stage]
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
        "turned": False,
        "flash": 0.0,
    }
    STATE["mission_enemies"].append(enemy)
    stage_spawned += 1

# Turn one green enemy to yellow
def turn_one_green():
    stage = STATE["mission_stage"]
    if stage not in mission_stage_settings:
        return
    greens = [e for e in STATE["mission_enemies"] if e["state"] == "GREEN"]
    if greens:
        chosen = random.choice(greens)
        chosen["state"] = "YELLOW"
        chosen["timer"] = mission_stage_settings[stage]["yellow_delay"]

# Reset mission, clear enemies, restore hp, and place CJ outside if inside hideout
def reset_mission():
    global stage_spawned, enemy_shot_timer, enemy_shot_index, boss_spawned
    STATE["mission_stage"] = 0
    STATE["mission_enemies"].clear()
    STATE["mission_kills"] = 0
    STATE["game_over"] = False
    STATE["hp"] = STATE["max_hp"]
    stage_spawned = 0
    enemy_shot_timer = first_shot_wait
    enemy_shot_index = 0
    boss_spawned = False
    px, py, _ = STATE["player_pos"]
    if -2175.0 <= px <= -1125.0 and -1385.0 <= py <= -395.0:
        STATE["player_pos"][0] = -1105.0
        STATE["player_pos"][1] = -926.0
        STATE["player_pos"][2] = ground_z
        STATE["player_rot"] = 270.0

# Start mission stage
def start_mission_stage(stage):
    global stage_spawned, enemy_shot_timer, enemy_shot_index
    cfg = mission_stage_settings[stage]
    STATE["mission_stage"] = stage
    STATE["mission_enemies"].clear()
    STATE["mission_kills"] = 0
    STATE["mission_target"] = cfg["total"]
    stage_spawned = 0
    enemy_shot_timer = first_shot_wait
    enemy_shot_index = 0
    for i in range(cfg["max_active"]):
        init_state = "YELLOW" if i < 1 else "GREEN"
        spawn_stage_enemy(stage, init_state)

# Check if CJ is behind boxes
def is_player_in_boss_cover(boss):
    px, py, _ = STATE["player_pos"]
    bx, by = boss["x"], boss["y"]
    steps = 20
    for i in range(1, steps):
        u = i / steps
        sx = px + (bx - px) * u
        sy = py + (by - py) * u
        for x1, y1, x2, y2 in boss_cover_boxes:
            if min(x1, x2) <= sx <= max(x1, x2) and min(y1, y2) <= sy <= max(y1, y2):
                return True
    return False

# Spawn the Boss at a random pos b2n 4 pos
def spawn_boss():
    global boss_spawned, enemy_shot_timer
    boss_spawned = True
    start_y = random.choice(boss_positions_y)
    other_ys = [y for y in boss_positions_y if y != start_y]
    target_y = random.choice(other_ys)
    boss = {
        "x": boss_x,
        "y": start_y,
        "z": ground_z,
        "rot": 90.0,
        "hp": boss_max_hp,
        "max_hp": boss_max_hp,
        "state": "GREEN",
        "timer": boss_green_time,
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
    enemy_shot_timer = boss_shot_interval

# Update Boss shotting, sliding, behind box cover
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
        step = boss_slide_speed * dt
        if abs(dy) <= step:
            boss["y"] = boss["target_y"]
        else:
            boss["y"] += step if dy > 0 else -step
        if boss["timer"] <= 0.0:
            boss["y"] = boss["target_y"]
            boss["state"] = "YELLOW"
            boss["timer"] = boss_yellow_time
            boss["yellow_hits"] = 0
    elif boss["state"] == "YELLOW":
        if boss["timer"] <= 0.0:
            boss["state"] = "RED"
            boss["timer"] = boss_red_time
            enemy_shot_timer = 0.4
    elif boss["state"] == "RED":
        if not is_player_in_boss_cover(boss):
            enemy_shot_timer -= dt
            if enemy_shot_timer <= 0.0:
                boss["flash"] = gunflash_time
                take_damage(1)
                enemy_shot_timer = boss_shot_interval
        else:
            enemy_shot_timer = 0.4
        if boss["timer"] <= 0.0:
            boss["state"] = "GREEN"
            boss["timer"] = boss_green_time
            other_ys = [y for y in boss_positions_y if y != boss["y"]]
            boss["target_y"] = random.choice(other_ys)

#check for enemy kill, respawn and next level proggression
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
    if stage not in mission_stage_settings:
        return

    if was_active:
        turn_one_green()

    cfg = mission_stage_settings[stage]
    if stage_spawned < cfg["total"]:
        spawn_stage_enemy(stage, "GREEN", exclude_spot=dead_spot)

    if STATE["mission_kills"] >= cfg["total"]:
        if stage == 1:
            start_mission_stage(2)
        elif stage == 2:
            STATE["mission_stage"] = 3
            STATE["mission_enemies"].clear()

# Update pointer over enemy
def update_mission_enemies(dt):
    global enemy_shot_timer, enemy_shot_index
    stage = STATE["mission_stage"]
    if stage not in mission_stage_settings or not STATE["mission_enemies"]:
        return

    cfg = mission_stage_settings[stage]
    px, py, _ = STATE["player_pos"]
    cj_in_room = (-2175.0 <= px <= cfg["room_x_max"] and -1385.0 <= py <= -395.0)

    for e in STATE["mission_enemies"]:
        if e["flash"] > 0.0:
            e["flash"] = max(0.0, e["flash"] - dt)

    if not cj_in_room or STATE["game_over"]:
        enemy_shot_timer = first_shot_wait
        return

    for e in STATE["mission_enemies"]:
        if e["state"] == "YELLOW":
            e["timer"] -= dt
            if e["timer"] <= 0.0:
                e["state"] = "RED"
                e["red_timer"] = 0.0
                e["turned"] = False
        elif e["state"] == "RED":
            e["red_timer"] += dt
            if not e["turned"] and e["red_timer"] >= cfg["red_turn"]:
                e["turned"] = True
                turn_one_green()

    reds = [e for e in STATE["mission_enemies"] if e["state"] == "RED"]
    if reds:
        enemy_shot_timer -= dt
        if enemy_shot_timer <= 0.0:
            shooter = reds[enemy_shot_index % len(reds)]
            enemy_shot_index = (enemy_shot_index + 1) % len(reds)
            shooter["flash"] = gunflash_time
            take_damage(1)
            enemy_shot_timer = cfg["shot_interval"]
    else:
        enemy_shot_timer = first_shot_wait

# Texts based on interaction 
def get_mission_hud_text():
    if fell_dead:
        return "FELL FROM ROOF! GAME OVER | Press G to Start Over"
    if STATE["busted"]:
        return "BUSTED! GAME OVER | Press G to Restart at Grove Street"
    if STATE["game_over"]:
        return "GAME OVER | Press P to Reset Mission"
    if not on_sky_roof and is_on_area(sky_ground_area):
        return "Press F to Go to Skyscraper Roof"
    if on_sky_roof and is_on_area(sky_roof_area):
        return "Press F to Return to Ground"
    if STATE["mission_stage"] == 0 and is_on_entry_area():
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

# damage and game over logic
def take_damage(amount=1):
    if STATE["god_mode"] or STATE["game_over"]:
        return
    STATE["hp"] = max(0, STATE["hp"] - amount)
    if STATE["hp"] <= 0:
        STATE["game_over"] = True

# to spawn at edge of balcony
def is_balcony_box(box):
    x1, y1, x2, y2 = box
    bx_min, bx_max = min(x1, x2), max(x1, x2)
    return (bx_min == -1468.0 and bx_max == -1345.0) or (
        bx_min == -1818.0 and bx_max == -1695.0
    )

# check if point of sight in blocked
def has_line_of_sight(start_pt, end_pt):
    ax, ay, az = start_pt
    bx, by, bz = end_pt
    steps = 24
    for i in range(1, steps):
        u = i / steps
        sx = ax + (bx - ax) * u
        sy = ay + (by - ay) * u
        sz = az + (bz - az) * u
        for box in STATE["buildings"]:
            x1, y1, x2, y2 = box
            if min(x1, x2) <= sx <= max(x1, x2) and min(y1, y2) <= sy <= max(y1, y2):
                if is_balcony_box(box):
                    if sz <= balcony_z:
                        return False
                elif sz <= ground_z + 115.0:
                    return False
        for prop in STATE["props"]:
            x1, y1, x2, y2 = to_rect(prop, 6.0)
            if min(x1, x2) <= sx <= max(x1, x2) and min(y1, y2) <= sy <= max(y1, y2):
                if sz <= ground_z + 28.0:
                    return False
    return True

# makes a 3D ray of shooting based on 2D mouse click by using camera FOV
def get_click_ray(mx, my):
    if STATE["cam_mode"] == "TPP" and STATE["vehicle_mode"] == "FOOT":
        cam_pos, look_at = get_cj_tpp_camera()
    else:
        cam_pos, look_at = get_camera_vectors()

    fx = look_at[0] - cam_pos[0]
    fy = look_at[1] - cam_pos[1]
    fz = look_at[2] - cam_pos[2]
    flen = math.sqrt(fx * fx + fy * fy + fz * fz)
    if flen == 0:
        return cam_pos, (0.0, -1.0, 0.0)
    fx, fy, fz = fx / flen, fy / flen, fz / flen
    rx, ry, rz = fy, -fx, 0.0
    rlen = math.sqrt(rx * rx + ry * ry)
    if rlen == 0:
        rx, ry, rz = 1.0, 0.0, 0.0
    else:
        rx, ry, rz = rx / rlen, ry / rlen, 0.0

    ux = ry * fz - rz * fy
    uy = rz * fx - rx * fz
    uz = rx * fy - ry * fx

    ndc_x = (2.0 * mx / WIN_W) - 1.0
    ndc_y = 1.0 - (2.0 * my / WIN_H)
    tan_y = math.tan(math.radians(FOV_Y / 2.0))
    tan_x = tan_y * 1.25

    dx = fx + rx * (ndc_x * tan_x) + ux * (ndc_y * tan_y)
    dy = fy + ry * (ndc_x * tan_x) + uy * (ndc_y * tan_y)
    dz = fz + rz * (ndc_x * tan_x) + uz * (ndc_y * tan_y)
    dlen = math.sqrt(dx * dx + dy * dy + dz * dz)
    return cam_pos, (dx / dlen, dy / dlen, dz / dlen)

def get_target_center(target):
    if "pos" in target:
        tx, ty = target["pos"][0], target["pos"][1]
        tz = target["pos"][2] if len(target["pos"]) > 2 else ground_z
    else:
        tx, ty = target["x"], target["y"]
        tz = target.get("z", ground_z)
    return (tx, ty, tz + 7.5)

# Find closest object ot be hit by bullet 
def find_shot_target(cam_pos, ray_dir):
    ox, oy, oz = cam_pos
    dx, dy, dz = ray_dir
    px0, py0, pz0 = STATE["player_pos"]
    eye_pos = (px0, py0, pz0 + 10.0)
    best_t = shoot_max_range
    best_hit = None

    groups = [
        ("mission", STATE["mission_enemies"]),
        ("cop", STATE["cops"]),
        ("civilian", STATE["civilians"]),
    ]
    for kind, group in groups:
        for obj in group:
            tx, ty, tz = get_target_center(obj)
            radius = obj.get("hit_radius", hit_radius)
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

# Apply damage to the hit character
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
                target["timer"] = boss_red_time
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

# gun, shoot, bullet logic
def handle_shoot(mx, my):
    global gunflash_timer
    if STATE["game_over"] or STATE["vehicle_mode"] != "FOOT":
        return
    if not STATE["has_gun"] or STATE["ammo"] <= 0:
        return
    crossh[0] = mx
    crossh[1] = WIN_H - my
    STATE["ammo"] -= 1
    gunflash_timer = gunflash_time

    cam_pos, ray_dir = get_click_ray(mx, my)
    hit = find_shot_target(cam_pos, ray_dir)
    if hit is not None:
        apply_bullet_hit(hit[0], hit[1])
# CJ jump, roof fall, health reset update
def update_player_and_bullets():
    global player_vz, last_update_time, gunflash_timer
    global on_sky_roof, falling_from_roof, fell_dead
    now = time.time()
    if last_update_time is None:
        last_update_time = now
        return
    dt = min(now - last_update_time, 0.05)
    last_update_time = now

    if gunflash_timer > 0.0:
        gunflash_timer = max(0.0, gunflash_timer - dt)
    update_mission_enemies(dt)
    update_boss(dt)

    if STATE["vehicle_mode"] == "FOOT":
        px, py, pz = STATE["player_pos"]
        if on_sky_roof and math.hypot(px - sky_cx, py - sky_cy) > sky_roof_r:
            on_sky_roof = False
            falling_from_roof = True
        cur_ground = sky_roof_z if on_sky_roof else ground_z
        if pz > cur_ground or player_vz > 0.0:
            pz += player_vz * dt
            player_vz -= gravity * dt
            if pz <= cur_ground:
                pz = cur_ground
                player_vz = 0.0
                if falling_from_roof:
                    falling_from_roof = False
                    if not STATE["god_mode"]:
                        STATE["hp"] = 0
                        STATE["game_over"] = True
                        fell_dead = True
            STATE["player_pos"][2] = pz

    px, py, _ = STATE["player_pos"]
    if grove_x_min <= px <= grove_x_max and grove_y_min <= py <= grove_y_max:
        STATE["hp"] = STATE["max_hp"]

# Draw CJ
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
    glScalef(cj_scale, cj_scale, cj_scale)

    #legs
    glColor3f(0.0, 0.05, 0.55)
    for lx in (-2.2, 2.2):
        glPushMatrix()
        glTranslatef(lx, 0.0, 4.0)
        glScalef(3.2, 3.2, 8.0)
        glutSolidCube(1.0)
        glPopMatrix()

    # body
    glColor3f(0.96, 0.96, 0.96)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 12.8)
    glScalef(8.4, 4.2, 9.0)
    glutSolidCube(1.0)
    glPopMatrix()

    # arm
    glColor3f(0.55, 0.32, 0.14)
    glPushMatrix()
    glTranslatef(6.0, 0.0, 12.75)
    glScalef(2.6, 2.8, 8.5)
    glutSolidCube(1.0)
    glPopMatrix()

    if STATE["has_gun"]:
        # Right arm with gun
        glPushMatrix()
        glTranslatef(-6.0, -4.25, 15.5)
        glScalef(2.6, 8.5, 2.8)
        glutSolidCube(1.0)
        glPopMatrix()

        # gun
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

        # gun flash
        if gunflash_timer > 0.0:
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

    #head
    glColor3f(0.55, 0.32, 0.14)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 21.0)
    gluSphere(cj_quadric, 3.3, 14, 14)
    glPopMatrix()

    glPopMatrix()

# green health bar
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

    # Health segments
    glBegin(GL_QUADS)
    for i in range(max_hp):
        x1 = start_x + i * (seg_w + gap)
        x2 = x1 + seg_w
        if i < hp:
            glColor3f(0.06, 0.55, 0.14)
        else:
            glColor3f(0.28, 0.28, 0.28)
        glVertex3f(x1, start_y, 0.99)
        glVertex3f(x2, start_y, 0.99)
        glVertex3f(x2, start_y + seg_h, 0.99)
        glVertex3f(x1, start_y + seg_h, 0.99)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

# Draw enemy with gun
def draw_enemy(ex, ey, ez, erot, flash=0.0, scale=cj_scale, is_boss=False):
    global cj_quadric
    if cj_quadric is None:
        cj_quadric = gluNewQuadric()

    glPushMatrix()
    glTranslatef(ex, ey, ez)
    glRotatef(erot, 0, 0, 1)
    glScalef(scale, scale, scale)

    # legs
    glColor3f(0.06, 0.06, 0.06) if is_boss else glColor3f(0.10, 0.10, 0.10)
    for lx in (-2.2, 2.2):
        glPushMatrix()
        glTranslatef(lx, 0.0, 4.0)
        glScalef(3.2, 3.2, 8.0)
        glutSolidCube(1.0)
        glPopMatrix()

    # body
    glColor3f(0.45, 0.06, 0.08) if is_boss else glColor3f(0.68, 0.16, 0.16)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 12.8)
    glScalef(8.4, 4.2, 9.0)
    glutSolidCube(1.0)
    glPopMatrix()

    #right arm with gun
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

    # gun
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

    # gun lfahs
    if flash > 0.0:
        glColor3f(1.0, 0.92, 0.15)
        glPushMatrix()
        glTranslatef(-6.0, -15.2, 18.0)
        gluSphere(cj_quadric, 1.5, 10, 10)
        glPopMatrix()

    # head
    glColor3f(0.92, 0.76, 0.64)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 21.0)
    gluSphere(cj_quadric, 3.3, 14, 14)
    glPopMatrix()

    glPopMatrix()

# pointer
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

# Enemy HP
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

# Boss hp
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

# Boss pointer state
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

# Camera behind CJ GTA style
def get_cj_tpp_camera():
    px, py, pz = STATE["player_pos"]
    rad = math.radians(STATE["player_rot"])
    cam_pos = (px - 26.0 * math.sin(rad), py + 26.0 * math.cos(rad), pz + 21.0)
    look_at = (px + 35.0 * math.sin(rad), py - 35.0 * math.cos(rad), pz + 11.0)
    return cam_pos, look_at

# Draw player and bullets entry point
def draw_player_and_bullets():
    draw_cj()
    for enemy in STATE["mission_enemies"]:
        if enemy.get("is_boss"):
            draw_enemy(enemy["x"], enemy["y"], enemy["z"], enemy["rot"], enemy["flash"], boss_scale, True)
            draw_boss_hp_dots(enemy["x"], enemy["y"], enemy["z"], enemy["hp"], enemy["max_hp"])
        else:
            draw_enemy(enemy["x"], enemy["y"], enemy["z"], enemy["rot"], enemy["flash"])
            draw_enemy_pointer(enemy["x"], enemy["y"], enemy["z"], enemy["state"])
            draw_enemy_hp_dots(enemy["x"], enemy["y"], enemy["z"], enemy["hp"], enemy.get("max_hp", l1_enemy_hp))

def restart_game():
    """Full restart when caught by police: sends CJ back to Grove Street and resets everything."""
    global on_sky_roof, falling_from_roof, fell_dead, player_vz
    reset_mission()
    STATE["busted"] = False
    on_sky_roof = False
    falling_from_roof = False
    fell_dead = False
    player_vz = 0.0
    STATE["player_pos"] = [562.5, -1186.0, ground_z]
    STATE["player_rot"] = 0.0
    STATE["has_gun"] = False
    STATE["ammo"] = 0
    STATE["vehicle_mode"] = "FOOT"
    STATE["wanted_cops"] = 0
    STATE["bullets"].clear()
    STATE["god_mode"] = False     
    STATE["cam_mode"] = "TPP"    
    init_entities()