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

gari_to_cj_min = 35.0  # CJ gari theke koto kache thakle F kaj korbe
gari_step = 12.0         # W/S 
gari_turn = 5.0          # A/D 
cholonto_gari = None 

#   CAR    
#   JETSKI 
VEHICLES = [
    {"type": "CAR", "x": 557.5,  "y": -1040.0, "z": 50.1, "rot": 180.0, "color": (0.85, 0.10, 0.10)},  # Grove Street (red)
    {"type": "CAR", "x": 900.0,  "y": 650.0,   "z": 50.1, "rot": 90.0,  "color": (0.15, 0.35, 0.85)},  # skyscraper parking (blue)
    {"type": "CAR", "x": -457.5, "y": -470.0,  "z": 50.1, "rot": 0.0,   "color": (0.95, 0.75, 0.10)},  # motel parking (holud)
    {"type": "JETSKI", "x": 2225.0, "y": -1000.0, "z": 50.1, "rot": 90.0, "color": (0.95, 0.25, 0.20)}, # dock er pashe panite (lal)
]
 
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
    # X god mode take_damage() in player_combat checks this flag
    global god_msg_time
    
    if k == b'x':
        STATE["god_mode"] = not STATE["god_mode"]
        god_msg_time = time.time()
        print("God mode:", "ON" if STATE["god_mode"] else "OFF")
        return True   
                   #key was used
    return False        #not our key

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
    
    if handle_car_key(k):       # F (enter gari), W/A/S/D drive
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

#car logic starts
def find_near_car():
    # CJ finds nearest cat
    px, py, _ = STATE["player_pos"]
    kacher_gari, min_dis = None, gari_to_cj_min
    for i, v in enumerate(VEHICLES):
        dur = math.hypot(v["x"] - px, v["y"] - py)
        if dur <= min_dis:
            kacher_gari, min_dis = i, dur
    return kacher_gari

def enter_car(i):
    global cholonto_gari
    cholonto_gari = i
    STATE["vehicle_mode"] = VEHICLES[i]["type"]     # "CAR" ba "JETSKI", CJ invisible
    if VEHICLES[i]["type"] == "JETSKI":
        STATE["cam_mode"] = "FPP"      # jetski: shudhu FPP
    else:
        STATE["cam_mode"] = "TPP"      # gari: TPP diye shuru
    update_vehicles()                  # remove from obstacle
    print("Entered Gari", i)

def exit_car():
    global cholonto_gari
    from player_combat import can_move_to   # circular import erate function er vitore
    gari = VEHICLES[cholonto_gari]
    rad = math.radians(gari["rot"])
    fx, fy = math.sin(rad), -math.cos(rad)  # samner dik
    sx, sy = -fy, fx                        # Sider dik
    
    jayga = [(25 * sx, 25 * sy), (-25 * sx, -25 * sy), (-30 * fx, -30 * fy), (30 * fx, 30 * fy)]
    for ox, oy in jayga:
        nx, ny = gari["x"] + ox, gari["y"] + oy
        if can_move_to(nx, ny):
            STATE["player_pos"][0] = nx
            STATE["player_pos"][1] = ny
            STATE["player_pos"][2] = 50.1
            STATE["vehicle_mode"] = "FOOT"      # cj showed up
            STATE["cam_mode"] = "TPP"
            cholonto_gari = None
            print("Gari theke namlam")
            return
    print("Namar jayga nai")

def handle_car_key(k):
    # F
    if STATE["game_over"]:
        return False

    if k == b'f':
        if STATE["vehicle_mode"] in ("CAR", "JETSKI"):
            exit_car()                       # gari jetski  exit 
        elif STATE["vehicle_mode"] == "FOOT":
            i = find_near_car()             # find the near car 
            if i is not None:
                enter_car(i)
        return True

    if STATE["vehicle_mode"] == "JETSKI":
        return control_active_vehicle(k)    # jetski, no v, only wsd

    if STATE["vehicle_mode"] == "CAR":
        if k == b'v':
        
            STATE["cam_mode"] = "FPP" if STATE["cam_mode"] == "TPP" else "TPP"
            return True
        return control_active_vehicle(k)

    return False
#vehicle controls
def control_active_vehicle(k):
    # same logic as cj movements 
    
    gari = VEHICLES[cholonto_gari]
    rad = math.radians(gari["rot"])
    fx = math.sin(rad)          
    fy = -math.cos(rad)
    x, y, rot = gari["x"], gari["y"], gari["rot"]

    if k == b'w':
        x += fx * gari_step
        y += fy * gari_step
        
    elif k == b's':
        x -= fx * gari_step
        y -= fy * gari_step
        
    elif k == b'a':
        rot = (rot + gari_turn) % 360.0
        
    elif k == b'd':
        rot = (rot - gari_turn) % 360.0
        
    else:
        return False            

    if gari["type"] == "JETSKI":
        if jetski_can_move(x, y, rot):      # shudhu panite cholbe
            gari["x"], gari["y"], gari["rot"] = x, y, rot
        return True

    lege = not car_can_move(gari["x"], gari["y"], gari["rot"])
    
    if car_can_move(x, y, rot, traffic=not lege):
        gari["x"], gari["y"], gari["rot"] = x, y, rot
        
    return True



def car_corners(x, y, rot,lomba=15,chora=7.5): #wall collission 
    #four corner s
    rad = math.radians(rot)
    fx, fy = math.sin(rad), -math.cos(rad)   # (samne)
    sx, sy = -fy, fx                         # (pashe)
    dot  = [(x, y)]
    
    for f in (-lomba, lomba):    # pichon, samne
        for s in (-chora, chora):    # baam, daan
            dot.append((x + f * fx + s * sx, y + f * fy + s * sy))
            
    return dot

def jetski_can_move(x, y, rot):
    
    from world_map import is_water          # circular import erate function er vitore
    for px, py in car_corners(x, y, rot, 11, 5):
        if not is_water(px, py):
            return False
    return True

def car_can_move(x, y, rot, traffic=True):

    from player_combat import can_move_to   # circular import erate function er vitore
    jeep_list = STATE["traffic_cars"]
    if not traffic:
        STATE["traffic_cars"] = []          # check er somoy jeep gula ke lukai
    thik_ache = True
    for px, py in car_corners(x, y, rot):
        if not can_move_to(px, py):
            thik_ache = False
            break
    STATE["traffic_cars"] = jeep_list       # jeep gula abar ferot
    return thik_ache
 
def update_vehicles():
    
    run = STATE["vehicle_mode"] in ("CAR", "JETSKI") and cholonto_gari is not None
    
    STATE["cars"] = [(v["x"], v["y"], 16.0) for i, v in enumerate(VEHICLES)
                     if not (run and i == cholonto_gari)]
    
    if run:
        gari = VEHICLES[cholonto_gari]
        STATE["player_pos"][0] = gari["x"]
        STATE["player_pos"][1] = gari["y"]
        STATE["player_rot"] = gari["rot"]
 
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

    if STATE["vehicle_mode"] == "JETSKI" and STATE["cam_mode"] in ("FPP", "TPP"):
        # jetski: shudhu FPP, handle er samne theke soja samne
        js = VEHICLES[cholonto_gari]
        rad = math.radians(js["rot"])
        fx, fy = math.sin(rad), -math.cos(rad)
        cam_pos = (js["x"] + 8 * fx, js["y"] + 8 * fy, js["z"] + 19)
        look_at = (js["x"] + 100 * fx, js["y"] + 100 * fy, js["z"] + 8)
        return cam_pos, look_at
    
    if STATE["vehicle_mode"] == "CAR" and STATE["cam_mode"] == "FPP":
        # gari er ekdom samne (bumper), gari dekha jabe na, clear view
        gari = VEHICLES[cholonto_gari]
        rad = math.radians(gari["rot"])
        fx, fy = math.sin(rad), -math.cos(rad)
        cam_pos = (gari["x"] + 12 * fx, gari["y"] + 12 * fy, gari["z"] + 19)
        look_at = (gari["x"] + 100 * fx, gari["y"] + 100 * fy, gari["z"] + 8)
        return cam_pos, look_at

    if STATE["vehicle_mode"] == "CAR" and STATE["cam_mode"] == "TPP":
        # gari er pichone ar upore
        gari = VEHICLES[cholonto_gari]
        rad = math.radians(gari["rot"])
        fx, fy = math.sin(rad), -math.cos(rad)
        cam_pos = (gari["x"] - 50 * fx, gari["y"] - 50 * fy, gari["z"] + 24)
        look_at = (gari["x"] + 30 * fx, gari["y"] + 30 * fy, gari["z"] + 8)
        return cam_pos, look_at
    
    
    px, py, pz = STATE["player_pos"]
    rad = math.radians(STATE["player_rot"])
    cam_pos = (px-180 * math.sin(rad), py + 180 * math.cos(rad), pz + 110)
    look_at = (px,py,pz+40)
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
 
def draw_car(gari):
    r, g, b = gari["color"]
    glPushMatrix()
    glTranslatef(gari["x"], gari["y"], gari["z"])
    glRotatef(gari["rot"], 0, 0, 1)      # pura gari ghuray
    
    # 4 ta chaka:made with spare
    for wx in (-7.5, 7.5):
        for wy in (-9.5, 9.5):
            glPushMatrix()
            glTranslatef(wx, wy, 3.5)
            glScalef(0.45, 1, 1)         # bol ke chepta kore tyre er shape
            draw_sphere(0, 0, 0, 0.08, 0.08, 0.08, 3.5)
            glPopMatrix()

    draw_box(0, 0, 6, 15, 30, 5, r, g, b, 1)                              # nicher body
    draw_box(0, 3, 11, 13, 14, 5, 0.55, 0.80, 0.95, 1)                    # kacher cabin
    draw_box(0, 3, 13.8, 13.4, 14.4, 0.8, r * 0.8, g * 0.8, b * 0.8, 1)  # roof

    for lx in (-4.5, 4.5):
        draw_box(lx, -15.2, 6.5, 3, 0.6, 2, 1.0, 1.0, 0.6, 1)   # headlight
        draw_box(lx, 15.2, 6.5, 3, 0.6, 2, 0.9, 0.1, 0.1, 1)    # taillight 
    glPopMatrix()

def draw_jetski(js):
    r, g, b = js["color"]
    glPushMatrix()
    glTranslatef(js["x"], js["y"], js["z"])
    glRotatef(js["rot"], 0, 0, 1)        #
    draw_box(0, 0, 1.5, 10, 22, 3, 0.92, 0.92, 0.95, 1)    

    # gol nak (samne): sphere ke chepta kore
    glPushMatrix()
    glTranslatef(0, -11, 2.0)
    glScalef(1, 1.3, 0.45)
    draw_sphere(0, 0, 0, 0.92, 0.92, 0.95, 5)
    glPopMatrix()

    draw_box(0, -2, 4.5, 7, 15, 3, r, g, b, 1)              # rongin upor body
    draw_box(0, 4, 6.8, 4.5, 8, 1.8, 0.15, 0.15, 0.18, 1)   # kalo seat 

    draw_cylinder(0, -5, 6, 0.2, 0.2, 0.22, 0.8, 0.6, 4)     # handle er khuti 
    glPushMatrix()
    glTranslatef(-3.5, -5, 10)
    glRotatef(90, 0, 1, 0)               # cylindere x er dike
    draw_cylinder(0, 0, 0, 0.2, 0.2, 0.22, 0.5, 0.5, 7)      # handlebar
    glPopMatrix()
    glPopMatrix()

def draw_vehicles():
    draw_map_marker()
    for v in VEHICLES:
        if v["type"] == "CAR":
            draw_car(v)
        elif v["type"] == "JETSKI":
            draw_jetski(v)
 