from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
from config import STATE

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

    speed = 60.0        # Fast fly speed for a 5500 x 3000 map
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
    elif key == b'q':
        free_cam_pos[2] += speed
    elif key == b'e':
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
    # TODO (Member 03): Handle F (enter/exit), V (camera view), M (map view), X (god mode), Q/E (heli z)
    pass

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
    px, py, pz = STATE["player_pos"]
    rad = math.radians(STATE["player_rot"])
    cam_pos = (px - 180 * math.sin(rad), py + 180 * math.cos(rad), pz + 110)
    look_at = (px, py, pz + 40)
    return cam_pos, look_at

def draw_vehicles():
    # TODO (Member 03): Draw cars, jetskis, and helicopter
    pass