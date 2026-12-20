from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time 
from config import STATE, WIN_W, WIN_H
 
# 3D map view settings (orbit camera, like Lab 3)
MAP_FOV = 50.0        # narrow "zoom" lens for the map (main.py uses 120)
map_angle = 90.0      # where the camera sits around the city (degrees)
map_radius = 3800.0   # distance from the city centre
map_height = 4200.0   # camera height
prev_cam_mode = "TPP" # camera mode to go back to when M is pressed again

# 2D top-down teleport map settings (T)
TOP_HEIGHT = 3300.0                       # camera height
TOP_HALF_H = 1600.0                       # half of the world height shown on screen
TOP_HALF_W = TOP_HALF_H * WIN_W / WIN_H   # half width, same shape as the window

VEHICLES = []  # Add dicts for cars, jetskis, and helicopter
 
free_cam_pos = [0.0, 900.0, 250.0]   # Start slightly above Grove St
free_cam_yaw = 0.0                   # Horizontal rotation (degrees)
free_cam_pitch = -15.0               # Vertical tilt (degrees, clamped -85 to +85)
 
def handle_free_cam_input(key):
    
    global free_cam_pos, free_cam_yaw, free_cam_pitch
 
    # C: cycle the camera  TPP -> FREE -> FALLBACK -> TPP
    if key in (b'c', b'C'):
        if STATE["cam_mode"] == "FREE":
            STATE["cam_mode"] = "FALLBACK"
        elif STATE["cam_mode"] == "FALLBACK":
            STATE["cam_mode"] = "TPP"
        else:
            STATE["cam_mode"] = "FREE"
        return True

    if STATE["cam_mode"] != "FREE":
        return False

    speed = 30.0       # Fast fly speed for a 5500 x 3000 map
    turn_speed = 5.0
    rad = math.radians(free_cam_yaw)
 
    # Forward / Backward (matches 3D.py coordinate convention)
    if key == b'w':
        free_cam_pos[0] += speed * math.sin(rad)
        free_cam_pos[1] -= speed * math.cos(rad)
    elif key == b's':
        free_cam_pos[0] -= speed * math.sin(rad)
        free_cam_pos[1] += speed * math.cos(rad)
 
    # Rotate Left / Right
    elif key == b'a':
        free_cam_yaw += turn_speed
    elif key == b'd':
        free_cam_yaw -= turn_speed
 
    # Fly Up / Down (Altitude)
    elif key == b'k':
        free_cam_pos[2] += speed
    elif key == b'l':
        free_cam_pos[2] = max(10.0, free_cam_pos[2] - speed)
 
    return True

god_msg_time = 0.0   # X hud text

def handle_god_mode(k):
    # X: toggle god mode (take_damage() in player_combat checks this flag)
    global god_msg_time
    if k == b'x':
        STATE["god_mode"] = not STATE["god_mode"]
        god_msg_time = time.time()
        print("God mode:", "ON" if STATE["god_mode"] else "OFF")
        return True     # key was used
    return False        # not our key

def get_cheat_hud_text():
     #when godmode it will show when off, when off it turnes off
    if STATE["god_mode"]:
        return "GOD MODE: ON"
    if time.time() - god_msg_time < 2.0:
        return "GOD MODE: OFF"
    return ""

def handle_teleport_key(k):
    # T: toggle the 2D top-down teleport map
    global prev_cam_mode
    if k == b't':
        if STATE["cam_mode"] != "TOPDOWN":
            prev_cam_mode = STATE["cam_mode"]
            STATE["cam_mode"] = "TOPDOWN"
        else:
            STATE["cam_mode"] = prev_cam_mode
        return True     # key was used
    return False        # not our key

def handle_free_cam_special(key):
    global free_cam_pitch
    if STATE["cam_mode"] != "FREE":
        return
    if key == GLUT_KEY_UP:
        free_cam_pitch = min(85.0, free_cam_pitch + 4.0)
    elif key == GLUT_KEY_DOWN:
        free_cam_pitch = max(-85.0, free_cam_pitch - 4.0)
 
def handle_vehicle_cam_key(key):
    global prev_cam_mode
    k = key.lower() if isinstance(key, bytes) else key
    
    if handle_god_mode(k):      # X
        return
    
    if handle_teleport_key(k):  # T
        return
    
    # M: toggle the top-down map view
    if k == b'm':
        if STATE["cam_mode"] != "MAP":
            prev_cam_mode = STATE["cam_mode"]
            STATE["cam_mode"] = "MAP"
        else:
            STATE["cam_mode"] = prev_cam_mode
        return
 
def setup_map_projection():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    
    if STATE["cam_mode"] == "TOPDOWN":
        # Flat 2D lens: no perspective, the map looks like a paper map
        gluOrtho2D(-TOP_HALF_W, TOP_HALF_W, -TOP_HALF_H, TOP_HALF_H)
        glScalef(1, 1, 1 / 1700.0)     # squeeze depth so the whole city fits
        glTranslatef(0, 0, 1700.0)     # keep only things below the camera
        
    else:
        # 3D map:
        gluPerspective(MAP_FOV, WIN_W / WIN_H, 10, 20000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def handle_map_special(key):
    # Arrow keys orbit the 3D map camera (same idea as Lab 3)
    global map_angle, map_height
    if STATE["cam_mode"] != "MAP":
        return
    if key == GLUT_KEY_LEFT:
        map_angle += 3
    if key == GLUT_KEY_RIGHT:
        map_angle -= 3
    if key == GLUT_KEY_UP:
        map_height += 100
    if key == GLUT_KEY_DOWN:
        map_height = max(600, map_height - 100) 

def screen_to_world(mx, my):
    # 2D map 
    eye_x = -TOP_HALF_W + (mx / WIN_W) * 2 * TOP_HALF_W   # left,right
    eye_y = TOP_HALF_H - (my / WIN_H) * 2 * TOP_HALF_H    # top,bottom 
    # Camera looks down with screen-right = -x and screen-up = -y
    return -eye_x, -eye_y

def handle_map_teleport(mx, my):
    # Left click on the 2D map: move CJ to that point
    if STATE["cam_mode"] != "TOPDOWN":
        return
    wx, wy = screen_to_world(mx, my)
    STATE["player_pos"][0] = wx
    STATE["player_pos"][1] = wy
    STATE["player_pos"][2] = 50.1
    STATE["vehicle_mode"] = "FOOT"
    STATE["cam_mode"] = "TPP"
    print(f"Teleported to ({wx:.0f}, {wy:.0f})")
 
def control_active_vehicle(key):
    # TODO (Member 03): Handle W/S/A/D driving/piloting for active vehicle
    pass
 
def update_vehicles():
    # TODO (Member 03): Update vehicle physics and check land (car) vs water (jetski) rules
    pass
 
def get_camera_vectors():
    # TODO (Member 03): Return (camera_pos, look_at) for TPP, HOOD, and MAP modes
    if STATE["cam_mode"] == "FREE":
        cx, cy, cz = free_cam_pos
        yaw_rad = math.radians(free_cam_yaw)
        pitch_rad = math.radians(free_cam_pitch)
 
        # Calculate 3D look-at point 200 units ahead of camera
        horiz_dist = 200.0 * math.cos(pitch_rad)
        lx = cx + horiz_dist * math.sin(yaw_rad)
        ly = cy - horiz_dist * math.cos(yaw_rad)
        lz = cz + 200.0 * math.sin(pitch_rad)
        return (cx, cy, cz), (lx, ly, lz)
 
    if STATE["cam_mode"] == "MAP":
        rad = math.radians(map_angle)
        cam_pos = (map_radius * math.cos(rad), map_radius * math.sin(rad), map_height)
        look_at = (0.0, 0.0, 50.1)          # always look at the city centre
        return cam_pos, look_at
    
    if STATE["cam_mode"] == "TOPDOWN":
        cam_pos = (0.0, 1.0, TOP_HEIGHT)    # high above the map centre
        look_at = (0.0, 0.0, 50.1)          # straight down at the ground
        return cam_pos, look_at
 
    px, py, pz = STATE["player_pos"]
    rad = math.radians(STATE["player_rot"])
    cam_pos = (px - 180 * math.sin(rad), py + 180 * math.cos(rad), pz + 110)
    look_at = (px, py, pz + 40)
    return cam_pos, look_at
 

def draw_sphere(x, y, z, r, g, b, radius):
    glPushMatrix()
    glTranslatef(x, y, z)
    glColor3f(r, g, b)
    gluSphere(gluNewQuadric(), radius, 32, 32)
    glPopMatrix()
 
def draw_cylinder(x, y, z, r, g, b, bottom, top, height):
    glPushMatrix()
    glTranslatef(x, y, z)
    glColor3f(r, g, b)
    quadric = gluNewQuadric()
    gluCylinder(quadric, bottom, top, height, 32, 32)
    glPopMatrix()
 
def draw_box(x, y, z, sx, sy, sz, r, g, b, size):
    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(sx, sy, sz)
    glColor3f(r, g, b)
    glutSolidCube(size)
    glPopMatrix()
 
#map marker
def draw_map_marker():
    # Big red-and-white dot over CJ so you can find him on the map
    if STATE["cam_mode"] not in ("MAP", "TOPDOWN"):
        return
    px, py, pz = STATE["player_pos"]
    draw_cylinder(px, py, pz, 1, 0.15, 0.15, 6, 6, 250)   # tall red pole on CJ
    draw_sphere(px, py, pz + 270, 1, 0.15, 0.15, 30)      # red ball on top
 
def draw_vehicles():
    # TODO (Member 03): Draw cars, jetskis, and helicopter
    draw_map_marker()
 