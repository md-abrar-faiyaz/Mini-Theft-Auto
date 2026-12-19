from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
from config import STATE, WIN_W, WIN_H
 
# Map view settings
MAP_HEIGHT = 3300.0                      # camera height, above the tallest building (~2850)
MAP_HALF_H = 1600.0                      # half of the world height shown on screen
MAP_HALF_W = MAP_HALF_H * WIN_W / WIN_H  # half width, same shape as the window
prev_cam_mode = "TPP"                    # camera mode to go back to when M is pressed again
 
VEHICLES = []  # Add dicts for cars, jetskis, and helicopter
 
free_cam_pos = [0.0, 900.0, 250.0]   # Start slightly above Grove St
free_cam_yaw = 0.0                   # Horizontal rotation (degrees)
free_cam_pitch = -15.0               # Vertical tilt (degrees, clamped -85 to +85)
 
def handle_free_cam_input(key):
    global free_cam_pos, free_cam_yaw, free_cam_pitch
 
    # Press 'C' to toggle Free-Roam Fly Camera on/off
    if key == b'c':
        STATE["cam_mode"] = "FREE" if STATE["cam_mode"] != "FREE" else "TPP"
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
 
    # M: toggle the top-down map view
    if k == b'm':
        if STATE["cam_mode"] != "MAP":
            prev_cam_mode = STATE["cam_mode"]
            STATE["cam_mode"] = "MAP"
        else:
            STATE["cam_mode"] = prev_cam_mode
        return
 
def setup_map_projection():
    # Flat (orthographic) top-down lens for the map: no perspective
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-MAP_HALF_W, MAP_HALF_W, -MAP_HALF_H, MAP_HALF_H)
    glScalef(1, 1, 1 / 1700.0)     # squeeze depth so the whole city fits
    glTranslatef(0, 0, 1700.0)     # keep only things below the camera
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
 
def handle_map_teleport(mx, my):
    # TODO (Member 03): Convert click (mx, my) in MAP mode to world (x, y) and teleport player
    pass
 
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
        cam_pos = (0.0, 1.0, MAP_HEIGHT)    # high above the map centre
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
    if STATE["cam_mode"] != "MAP":
        return
    px, py, _ = STATE["player_pos"]
    draw_sphere(px, py, 3000, 1, 0.15, 0.15, 45)   # red outer dot
    draw_sphere(px, py, 3050, 1, 1, 1, 20)         # white centre (higher, so it is on top)
 
def draw_vehicles():
    # TODO (Member 03): Draw cars, jetskis, and helicopter
    draw_map_marker()
 