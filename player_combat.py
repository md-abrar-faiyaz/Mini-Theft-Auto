# Player combat and CJ module
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time
from config import STATE, WIN_W, WIN_H
# M2/start
from world_map import is_water
# M2/end

# Constants and player physics state
CROSSHAIR = [WIN_W // 2, WIN_H // 2]
GROUND_Z = 50.1
MOVE_STEP = 9.0
# M2/start
TURN_STEP = 6.0
CJ_SCALE = 0.55
# M2/end
JUMP_SPEED = 115.0
GRAVITY = 420.0
GROVE_X_MIN = 325.0
GROVE_X_MAX = 790.0
GROVE_Y_MIN = -1376.0
GROVE_Y_MAX = -961.0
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
    if is_water(nx, ny) or not on_land(nx, ny):
        return False

    # Hideout yellow permanent boss line and active green stage lines
    if -1385.0 <= ny <= -395.0:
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
    if STATE["game_over"]:
        return

    k = key.lower() if isinstance(key, bytes) else key

    if k == b'f':
        STATE["interact_triggered"] = True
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
    elif k == b' ' and pz <= GROUND_Z + 0.05:
        player_vz = JUMP_SPEED

    # M2/start
    if can_move_to(px, py):
        STATE["player_pos"][0] = px
        STATE["player_pos"][1] = py
    # M2/end

# Apply damage to CJ respecting god mode
def take_damage(amount=1):
    if STATE["god_mode"] or STATE["game_over"]:
        return
    STATE["hp"] = max(0, STATE["hp"] - amount)
    if STATE["hp"] <= 0:
        STATE["game_over"] = True

# M2/start
# Handle left-click shooting, ammo consumption, and muzzle flash timer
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
# M2/end

# Update CJ jump physics and Grove Street health reset
def update_player_and_bullets():
    global player_vz, last_update_time, muzzle_flash_timer
    now = time.time()
    if last_update_time is None:
        last_update_time = now
        return
    dt = min(now - last_update_time, 0.05)
    last_update_time = now

    # M2/start
    if muzzle_flash_timer > 0.0:
        muzzle_flash_timer = max(0.0, muzzle_flash_timer - dt)
    # M2/end

    if STATE["vehicle_mode"] == "FOOT":
        pz = STATE["player_pos"][2]
        if pz > GROUND_Z or player_vz > 0.0:
            pz += player_vz * dt
            player_vz -= GRAVITY * dt
            if pz <= GROUND_Z:
                pz = GROUND_Z
                player_vz = 0.0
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
    seg_w = 18
    seg_h = 18
    gap = 3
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