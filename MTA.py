import os
import sys
if sys.platform.startswith('linux'):
    os.environ['PYOPENGL_PLATFORM'] = 'glx'

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time
import random
import random as rd

WIN_W = 1300
WIN_H = 700
FOV_Y = 120

STATE = {
    "camera_post": [],
    "look_at": [],
    "player_pos": [562.5, -1186.0, 50.1],
    "player_rot": 0.0,
    "trees": [],
    "buildings": [],
    # M2/start
    "pools": [],
    "fountains": [],
    "props": [],
    "bridges": [],
    # M2/end
    "civilians": [],
    "cops": [],
    "traffic_cars": [],
    "t_car_dir": [],
    "bullets": [],
    "cars": [],
    "jetskis": [],
    "copters": [],
    "hp": 20,
    "max_hp": 20,
    "god_mode": False,
    "has_gun": False,
    "ammo": 0,
    "max_ammo": 20,
    "interact_triggered": False,
    "cam_mode": "TPP",
    "vehicle_mode": "FOOT",
    "wanted_cops": 0,
    "mission_stage": 0,
    # M2/start
    "mission_enemies": [],
    "mission_kills": 0,
    "mission_target": 20,
    # M2/end
    "game_over": False,
    "busted": False,
    "delT" : 0
}


map_width = 5500
map_height = 3902
right_x = -(map_width/2)
left_x = (map_width/2)
top_y = -(map_height/2)
bot_y = (map_height/2)
t_car_color = []
# M2/start
# Populate all map obstacle rectangles and bridges
def init_map():
    global t_car_color
    STATE["buildings"].clear()
    STATE["pools"].clear()
    STATE["trees"].clear()
    STATE["fountains"].clear()
    STATE["props"].clear()
    STATE["bridges"].clear()

    # Bridges connecting upper and lower islands
    STATE["bridges"].append((left_x - 1900.0, top_y + 1540.0, left_x - 1950.0, top_y + 2015.0))
    STATE["bridges"].append((right_x + 1700.0, top_y + 1540.0, right_x + 1650.0, top_y + 2015.0))

    # Living house lots (houses, garages, pools, garden trees, porch shrubs)
    x = left_x - 950.0
    for i in range(6):
        if i != 0:
            x += -500.0
        if i == 2 or i == 3:
            continue
        if i == 5:
            x += 100.0
        hx, hy = x - 225.0, top_y + 775.0
        STATE["buildings"].append((hx - 75.0, hy - 25.0, hx + 85.0, hy + 85.0))
        STATE["buildings"].append((hx - 175.0, hy - 15.0, hx - 75.0, hy + 55.0))
        STATE["pools"].append((hx + 75.0, hy - 165.0, hx + 195.0, hy - 65.0))
        STATE["trees"].append((hx + 115.0, hy + 65.0, 8.0))
        STATE["trees"].append((hx + 165.0, hy + 130.0, 8.0))
        for bx in (-60.0, -32.0, 32.0, 60.0):
            STATE["props"].append((hx + bx, hy + 91.0, 6.0))

    # Grove Street bungalows and trees
    mid_split_x = left_x - 2425.0
    gs_e, gs_w = left_x - 1960.0, mid_split_x
    gs_top = top_y + 575.0
    gcx = (gs_e + gs_w) / 2.0
    gcy = gs_top + 190.0
    for bx, by, hw, hd in [
        (gcx + 162.0, gcy - 15.0, 31.0, 42.0),
        (gcx + 115.0, gcy - 128.0, 38.0, 38.0),
        (gcx - 5.0, gcy - 155.0, 42.0, 31.0),
        (gcx - 122.0, gcy - 118.0, 38.0, 38.0),
        (gcx - 162.0, gcy + 5.0, 31.0, 42.0),
    ]:
        STATE["buildings"].append((bx - hw, by - hd, bx + hw, by + hd))
    for tx, ty in [
        (gcx + 175.0, gcy + 85.0),
        (gcx - 175.0, gcy + 95.0),
        (gcx + 185.0, gcy - 110.0),
        (gcx - 180.0, gcy - 135.0),
    ]:
        STATE["trees"].append((tx, ty, 8.0))

    # Green Park fountain, benches, and trees
    pk_e, pk_w = mid_split_x, left_x - 2890.0
    pk_top, pk_bot = top_y + 575.0, top_y + 990.0
    pk_cx = (pk_e + pk_w) / 2.0
    pk_cy = (pk_top + pk_bot) / 2.0
    STATE["fountains"].append((pk_cx - 26.0, pk_cy - 26.0, pk_cx + 26.0, pk_cy + 26.0))
    for bx, by in [
        (pk_cx + 38.0, pk_cy - 38.0),
        (pk_cx - 38.0, pk_cy - 38.0),
        (pk_cx + 38.0, pk_cy + 38.0),
        (pk_cx - 38.0, pk_cy + 38.0),
    ]:
        STATE["props"].append((bx - 9.0, by - 3.0, bx + 9.0, by + 3.0))
    for tx, ty in [
        (pk_e - 65.0, pk_top + 65.0), (pk_e - 155.0, pk_top + 115.0),
        (pk_w + 65.0, pk_top + 65.0), (pk_w + 155.0, pk_top + 115.0),
        (pk_e - 65.0, pk_bot - 65.0), (pk_e - 155.0, pk_bot - 115.0),
        (pk_w + 65.0, pk_bot - 65.0), (pk_w + 155.0, pk_bot - 115.0),
    ]:
        STATE["trees"].append((tx, ty, 8.0))

    # Police station building, trees, and parked cop cars
    ps_e, ps_w = left_x - 960.0, left_x - 1390.0
    ps_top = top_y + 1060.0
    ps_lot_e = ps_e - 300.0
    ps_by2 = ps_top + 280.0
    STATE["buildings"].append((ps_e - 15.0, ps_top + 60.0, ps_lot_e + 15.0, ps_by2))
    for tx in (ps_e - 75.0, ps_e - 225.0):
        for ty in (ps_by2 + 65.0, ps_by2 + 185.0):
            STATE["trees"].append((tx, ty, 8.0))
    for i in range(3):
        cx, cy = ps_w + 45.0, ps_top + 90.0 + i * 90.0
        STATE["props"].append((cx - 14.0, cy - 7.0, cx + 14.0, cy + 7.0))

    # Hospital building, ambulances, and trees
    hp_e, hp_w = left_x - 1460.0, left_x - 1890.0
    hp_top = top_y + 1060.0
    hp_bx1 = hp_e - 85.0
    hp_bx2 = hp_bx1 - 240.0
    hp_by1 = hp_top + 115.0
    hp_by2 = hp_by1 + 210.0
    STATE["buildings"].append((hp_bx1, hp_by1, hp_bx2, hp_by2))
    for ay in (hp_top + 130.0, hp_top + 230.0):
        ax = hp_w + 45.0
        STATE["props"].append((ax - 15.0, ay - 7.0, ax + 15.0, ay + 7.0))
    for ty in (hp_top + 70.0, hp_top + 190.0, hp_top + 310.0):
        STATE["trees"].append((hp_e - 42.0, ty, 8.0))
    for tx in (hp_bx1 - 45.0, hp_bx1 - 120.0, hp_bx1 - 195.0):
        STATE["trees"].append((tx, hp_by2 + 80.0, 8.0))

    # School U-wings, fountain, bushes, and tall trees
    sc_e, sc_w = left_x - 1960.0, left_x - 2890.0
    sc_top, sc_bot = top_y + 1060.0, top_y + 1545.0
    ux1, ux2 = sc_e - 135.0, sc_w + 135.0
    uy1, uy2 = sc_top + 35.0, sc_bot - 85.0
    cx1, cx2 = ux1 - 95.0, ux2 + 95.0
    cy_back = uy2 - 95.0
    STATE["buildings"].append((ux1, uy1, cx1, cy_back))
    STATE["buildings"].append((cx2, uy1, ux2, cy_back))
    STATE["buildings"].append((ux1, cy_back, ux2, uy2))
    ix1, ix2 = cx1 - 24.0, cx2 + 24.0
    iy_split = uy1 + 125.0
    fcx = (ix1 + ix2) / 2.0
    fcy = (iy_split + (cy_back - 24.0)) / 2.0
    STATE["fountains"].append((fcx - 28.0, fcy - 28.0, fcx + 28.0, fcy + 28.0))
    for bx, by in [
        (fcx + 48.0, fcy - 25.0), (fcx + 48.0, fcy + 25.0),
        (fcx - 48.0, fcy - 25.0), (fcx - 48.0, fcy + 25.0),
        (fcx - 25.0, fcy + 42.0), (fcx + 25.0, fcy + 42.0),
    ]:
        STATE["props"].append((bx, by, 7.0))
    for ty in (sc_top + 70.0, sc_top + 185.0, sc_top + 300.0, sc_top + 410.0):
        STATE["trees"].append((sc_e - 65.0, ty, 9.0))
        STATE["trees"].append((sc_w + 65.0, ty, 9.0))
    for tx in (ux1 - 80.0, ux1 - 240.0, ux1 - 440.0, ux2 + 80.0):
        STATE["trees"].append((tx, uy2 + 42.0, 9.0))

    # Motel buildings and parked cars
    mt_e, mt_w = left_x - 2960.0, left_x - 3790.0
    mt_top, mt_bot = top_y + 1060.0, top_y + 1545.0
    mt_by1, mt_by2 = mt_top + 60.0, mt_bot - 60.0
    b1_e, b1_w = mt_e - 20.0, mt_e - 140.0
    b3_w, b3_e = mt_w + 20.0, mt_w + 140.0
    mt_mid = (mt_e + mt_w) / 2.0
    b2_e, b2_w = mt_mid + 60.0, mt_mid - 60.0
    STATE["buildings"].append((b1_e, mt_by1, b1_w, mt_by2))
    STATE["buildings"].append((b2_e, mt_by1, b2_w, mt_by2))
    STATE["buildings"].append((b3_e, mt_by1, b3_w, mt_by2))
    lot1_cx = (b1_w + b2_e) / 2.0
    lot2_cx = (b2_w + b3_e) / 2.0
    for i in range(3):
        cy = mt_by1 + 65.0 + i * 105.0
        STATE["props"].append((lot1_cx - 14.0, cy - 7.0, lot1_cx + 14.0, cy + 7.0))
        STATE["props"].append((lot2_cx - 14.0, cy - 7.0, lot2_cx + 14.0, cy + 7.0))

    # Static jeep on main horizontal road
    jx, jy = left_x - 1200.0, top_y + 1012.5
    STATE["props"].append((jx - 16.0, jy - 8.0, jx + 16.0, jy + 8.0))

    # Bottom-left island skyscraper and parking lot cars
    y_isl_top = top_y + 2000.0
    road_e, road_w = left_x - 1900.0, left_x - 1950.0
    px_east, px_west = road_e + 335.0, road_w - 335.0
    py_top, py_bot = y_isl_top + 360.0, y_isl_top + 840.0
    for i in range(6):
        cx = px_east - 64.0 - i * 96.0
        STATE["props"].append((cx - 14.0, py_top + 78.0, cx + 14.0, py_top + 92.0))
        STATE["props"].append((cx - 14.0, py_bot - 92.0, cx + 14.0, py_bot - 78.0))
    tower_cx = px_east + 340.0
    tower_cy = (py_top + py_bot) / 2.0
    STATE["buildings"].append((tower_cx - 200.0, tower_cy - 200.0, tower_cx + 200.0, tower_cy + 200.0))

    # Airport terminals, runway walls, control tower, and parked planes
    ix_left, ix_right = right_x + 550.0, right_x + 2650.0
    iy_top, iy_bot = top_y + 2000.0, bot_y - 550.0
    ap_cx = (ix_left + ix_right) / 2.0
    ty1, ty2 = iy_top + 80.0, iy_top + 230.0
    gate_half = 70.0
    STATE["buildings"].append((ap_cx - gate_half, ty1, ix_left + 160.0, ty2))
    STATE["buildings"].append((ix_right - 160.0, ty1, ap_cx + gate_half, ty2))
    wx1, wx2 = ix_left + 75.0, ix_right - 75.0
    wy1, wy2 = ty2 + 15.0, iy_bot - 75.0
    STATE["buildings"].append((ap_cx - gate_half, wy1, wx1, wy1 + 8.0))
    STATE["buildings"].append((wx2, wy1, ap_cx + gate_half, wy1 + 8.0))
    STATE["buildings"].append((wx2, wy2 - 8.0, wx1, wy2))
    STATE["buildings"].append((wx1 + 8.0, wy1, wx1, wy2))
    STATE["buildings"].append((wx2, wy1, wx2 - 8.0, wy2))
    ry1, ry2 = wy1 + 85.0, wy2 - 65.0
    mid_y = (ry1 + 150.0 + ry2 - 150.0) / 2.0
    STATE["buildings"].append((ap_cx - 28.0, mid_y - 28.0, ap_cx + 28.0, mid_y + 28.0))
    STATE["props"].append((ap_cx - 355.0, ry1 - 13.0, ap_cx - 205.0, ry1 + 163.0))
    STATE["props"].append((ap_cx + 205.0, ry2 - 163.0, ap_cx + 355.0, ry2 + 13.0))

    # Enemy hideout walls, elevated balconies, crates, and boss cover
    hx_e, hx_w = -1125.0, -2175.0
    hy_n, hy_s = -1385.0, -395.0
    wt = 14.0
    door_y1, door_y2 = -996.0, -856.0
    STATE["buildings"].append((hx_e, hy_n, hx_w, hy_n + wt))
    STATE["buildings"].append((hx_e, hy_s - wt, hx_w, hy_s))
    STATE["buildings"].append((hx_w + wt, hy_n, hx_w, hy_s))
    for wx_e, wx_w in [(-1125.0, -1139.0), (-1468.0, -1482.0), (-1818.0, -1832.0)]:
        STATE["buildings"].append((wx_e, hy_n, wx_w, door_y1))
        STATE["buildings"].append((wx_e, door_y2, wx_w, hy_s))
    for bx_e, bx_w in [(-1345.0, -1468.0), (-1695.0, -1818.0)]:
        STATE["buildings"].append((bx_e, hy_n + wt, bx_w, -1040.0))
        STATE["buildings"].append((bx_e, -810.0, bx_w, hy_s - wt))
    for crate in [
        (-1275.0, -1220.0, -1315.0, -1120.0),
        (-1285.0, -760.0, -1325.0, -660.0),
        (-1600.0, -1310.0, -1635.0, -1240.0),
        (-1635.0, -1140.0, -1670.0, -1075.0),
        (-1630.0, -775.0, -1665.0, -710.0),
        (-1590.0, -610.0, -1625.0, -540.0),
        (-1903.0, -1065.0, -1925.0, -960.0),
        (-1903.0, -890.0, -1925.0, -785.0),
    ]:
        STATE["props"].append(crate)


    t_car_x = left_x - 975
    t_car_y1 = top_y + 1012.5
    t_car_y2 = top_y + 1037.5
    lane_switch = False
    for _ in range(9):
        if not lane_switch:
            STATE["traffic_cars"].append((t_car_x, t_car_y1))
            STATE["t_car_dir"].append(180)
        else:
            STATE["traffic_cars"].append((t_car_x, t_car_y2))
            STATE["t_car_dir"].append(0)
        t_car_color.append((rd.uniform(0,1), rd.uniform(0,1), rd.uniform(0,1)))
        t_car_x -= 300
        lane_switch = not lane_switch

    

# Return True if position is outside islands and bridges
def is_water(x, y):
    walkable = [
        (-2200.0, -1401.0, 2200.0, -381.0),
        (100.0, 49.0, 2200.0, 1401.0),
        (-2200.0, 49.0, -100.0, 1401.0),
    ] + STATE["bridges"]
    for x1, y1, x2, y2 in walkable:
        if min(x1, x2) <= x <= max(x1, x2) and min(y1, y2) <= y <= max(y1, y2):
            return False
    return True
# M2/end

def draw_map():
    draw_sky_dome()
    draw_ocean()
    
    
    draw_land1()
    draw_land2()
    draw_land3()

    # horizontal road
    draw_road(left_x-900, top_y+1000, left_x-3800, top_y+1050, True)

    # vertical roads from left to right (upper island)
    draw_road(left_x-900, top_y+550, left_x-950, top_y+1570, False)
    draw_road(left_x-1400, top_y+550, left_x-1450, top_y+1570, False)
    draw_road(left_x-1900, top_y+1050, left_x-1950, top_y+1570, False)
    draw_road(left_x-2900, top_y+550, left_x-2950, top_y+1570, False)
    draw_road(left_x-3800, top_y+550, left_x-3850, top_y+1570, False)

    # horizontal walk way
    draw_walk_way(left_x-950, top_y+990, left_x-3800, top_y+1000)
    draw_walk_way(left_x-950, top_y+1050, left_x-3800, top_y+1060)
    
    # vertical walk ways
    draw_walk_way(left_x-890, top_y+550, left_x-900, top_y+1570)   
    draw_walk_way(left_x-950, top_y+550, left_x-960, top_y+1570)   
    
    draw_walk_way(left_x-1390, top_y+550, left_x-1400, top_y+1570) 
    draw_walk_way(left_x-1450, top_y+550, left_x-1460, top_y+1570) 
    
    draw_walk_way(left_x-1890, top_y+1050, left_x-1900, top_y+1570)
    draw_walk_way(left_x-1950, top_y+1050, left_x-1960, top_y+1570)
    
    draw_walk_way(left_x-2890, top_y+550, left_x-2900, top_y+1570) 
    draw_walk_way(left_x-2950, top_y+550, left_x-2960, top_y+1570) 
    
    draw_walk_way(left_x-3790, top_y+550, left_x-3800, top_y+1570) 
    draw_walk_way(left_x-3850, top_y+550, left_x-3860, top_y+1570)
    
    x = left_x-950
    for i in range(6):
        if i != 0:
            x += -500
        if i == 2 or i == 3:
            continue
        if i == 5:
            x += 100
        draw_living_house(x - 225, top_y + 775)

    mid_split_x = left_x - 2425   # divider of grove street and park
    draw_grove_street(left_x - 1960, top_y + 575, mid_split_x, top_y + 990)
    draw_green_park(mid_split_x, top_y + 575, left_x - 2890, top_y + 990)

    draw_police_station(left_x - 960, top_y + 1060, left_x - 1390, top_y + 1545)
    draw_hospital(left_x - 1460, top_y + 1060, left_x - 1890, top_y + 1545)
    draw_school(left_x - 1960, top_y + 1060, left_x - 2890, top_y + 1545)
    draw_motel(left_x - 2960, top_y + 1060, left_x - 3790, top_y + 1545)
    # M2/start
    draw_enemy_hideout()
    # M2/end
    draw_airport(door_angle=0)

    draw_airport(door_angle=0)   
    jetski_colors = [
        (0.95, 0.25, 0.20),  
        (0.15, 0.65, 0.95),  
        (0.95, 0.82, 0.15),  
        (0.20, 0.85, 0.40),  
        (0.95, 0.50, 0.12),  
        (0.70, 0.25, 0.90),  
        (0.95, 0.40, 0.70),  
        (0.20, 0.90, 0.85),  
    ]
    jetski_spots = []
    for i in range(8):
        jy = top_y + 620 + i * 120
        jetski_spots.append((left_x - 650, jy, 0,   jetski_colors[i]))
        jetski_spots.append((left_x - 780, jy, 180, jetski_colors[-(i + 1)]))

    for jx, jy, j_ang, j_col in jetski_spots:
        draw_map_jetski(jx, jy, j_ang, j_col)

    draw_jeeps()
    draw_bottom_left_island()

    # Left Bridge 
    draw_bridge(left_x - 1900, left_x - 1950, top_y + 1545, top_y + 2000)

    # Right Bridge 
    draw_bridge(right_x + 1700, right_x + 1650, top_y + 1545, top_y + 2000)


def draw_ocean():
    water_col = (0.05, 0.35, 0.68)  
    draw_circle_plane(0, 0, 0, 20000, water_col, 64)

def draw_walk_way(x1, y1, x2, y2):
    glBegin(GL_QUADS)
    glColor3f(172/255, 173/255, 168/255)
    glVertex3f(x1, y1, 50.1)
    glVertex3f(x1, y2, 50.1)
    glVertex3f(x2, y2, 50.1)
    glVertex3f(x2, y1, 50.1)
    glEnd()

# upper island
def draw_land1():
    glColor3f(34/255, 41/255, 47/255)
    glPushMatrix()
    glTranslatef(0, top_y+510+550, 0)
    glScalef(44, 10.2, 1)
    glutSolidCube(100)
    glPopMatrix()

# lower left island
def draw_land2():
    glColor3f(34/255, 41/255, 47/255)
    glPushMatrix()
    glTranslatef(left_x-1050-550, top_y+2000+676, 0)
    glScalef(14, 13.52, 1)
    glutSolidCube(100)
    glPopMatrix()

#lower right island
def draw_land3():
    glColor3f(34/255, 41/255, 47/255)
    glPushMatrix()
    glTranslatef(right_x+1050+550, top_y+2000+676, 0)
    glScalef(21, 13.52, 1)
    glutSolidCube(100)
    glPopMatrix()

def draw_road(x_left, y_top, x_right, y_bot, horizontal):
    glBegin(GL_QUADS)
    glColor3f(67/255, 82/255, 113/255)
    glVertex3f(x_left, y_top, 50.1)
    glVertex3f(x_left, y_bot, 50.1)
    glVertex3f(x_right, y_bot, 50.1)
    glVertex3f(x_right, y_top, 50.1)
    glEnd()

    glLineWidth(2)
    if horizontal:
        x = x_left
        y = (y_top + y_bot) / 2
        while x-20 > x_right:
            glBegin(GL_QUADS)
            glColor3f(1, 1, 1)
            glVertex3f(x, y, 50.1)
            glVertex3f(x, y-2, 50.1)
            glVertex3f(x-20, y-2, 50.1)
            glVertex3f(x-20, y, 50.1)
            glEnd()
            x -= 100
    else:
        x = (x_left + x_right) / 2
        y = y_top
        while y+20 < y_bot:
            glBegin(GL_QUADS)
            glColor3f(1, 1, 1)
            glVertex3f(x, y, 50.1)
            glVertex3f(x-2, y, 50.1)
            glVertex3f(x-2, y+20, 50.1)
            glVertex3f(x, y+20, 50.1)
            glEnd()
            y += 100

def draw_sky_dome():
    if STATE["cam_mode"] == "MAP":
        cam_pos = free_cam_pos
    else:
        cam_pos = STATE["player_pos"]
    cx, cy, _ = cam_pos
    
    glPushMatrix()
    glTranslatef(cx, cy, 0)              # Follow camera horizontally
    glColor3f(76/255, 199/255, 255/255)          # Clear Los Santos sky blue
    gluSphere(gluNewQuadric(), 6500, 16, 12)
    glPopMatrix()


def draw_jeep(x, y, angle, body_color):
    quad = gluNewQuadric()

    glPushMatrix()
    glTranslatef(x, y, 50.1)
    glRotatef(angle, 0, 0, 1)

    # wheels with rim
    wheel_positions = [
        (10.0, -6.3),   # Front-left
        (10.0,  6.3),   # Front-right
        (-10.0, -6.3),  # Rear-left
        (-10.0,  6.3),  # Rear-right
    ]
    for wx, wy in wheel_positions:
        glPushMatrix()
        glTranslatef(wx, wy, 3.5)
        glRotatef(90, 1, 0, 0)
        glTranslatef(0, 0, -1.2)
        glColor3f(0.10, 0.10, 0.10)
        gluCylinder(quad, 3.5, 3.5, 2.4, 12, 2)
        glTranslatef(0, 0, 1.2)
        glColor3f(0.75, 0.75, 0.78)
        gluSphere(quad, 1.8, 8, 8)
        glPopMatrix()

    # body
    glPushMatrix()
    glTranslatef(0.0, 0.0, 5.8)
    glScalef(30.0, 13.0, 4.0)
    glColor3f(*body_color)
    glutSolidCube(1.0)
    glPopMatrix()

    # hood
    glPushMatrix()
    glTranslatef(9.0, 0.0, 9.0)
    glScalef(11.0, 12.2, 3.2)
    glColor3f(body_color[0] * 0.92, body_color[1] * 0.92, body_color[2] * 0.92)
    glutSolidCube(1.0)
    glPopMatrix()

    # seats
    glColor3f(0.22, 0.16, 0.12)
    for sy in (-3.0, 3.0):
        glPushMatrix()
        glTranslatef(-1.5, sy, 8.6)
        glScalef(4.2, 4.2, 2.8)
        glutSolidCube(1.0)
        glPopMatrix()

    # glass
    glPushMatrix()
    glTranslatef(3.55, 0.0, 13.0)
    glRotatef(-12, 0, 1, 0)
    glScalef(1.1, 10.4, 3.5)
    glColor3f(0.68, 0.88, 0.96)
    glutSolidCube(1.0)
    glPopMatrix()

    # rear spare tire
    glPushMatrix()
    glTranslatef(-15.8, 0.0, 8.5)
    glRotatef(90, 0, 1, 0)
    glColor3f(0.10, 0.10, 0.10)
    gluCylinder(quad, 3.2, 3.2, 2.0, 12, 2)
    glColor3f(0.75, 0.75, 0.78)
    gluSphere(quad, 1.6, 8, 8)
    glPopMatrix()

    # bumber and lights
    glPushMatrix()
    glTranslatef(15.5, 0.0, 4.6)
    glScalef(1.6, 13.8, 1.6)
    glColor3f(0.20, 0.20, 0.22)
    glutSolidCube(1.0)
    glPopMatrix()

    glColor3f(1.0, 0.95, 0.45)
    for hy in (-4.0, 4.0):
        glPushMatrix()
        glTranslatef(14.6, hy, 8.6)
        gluSphere(quad, 1.0, 8, 8)
        glPopMatrix()

    glColor3f(0.95, 0.15, 0.15)
    for ty in (-4.5, 4.5):
        glPushMatrix()
        glTranslatef(-15.2, ty, 8.6)
        glutSolidCube(1.3)
        glPopMatrix()

    glPopMatrix()


def draw_living_house(x, y, wall_color=(0.96, 0.96, 0.96), wood_roof=(34/255, 41/255, 47/255)):
    quad = gluNewQuadric()
    hw, hd = 220.0, 195.0   

    glPushMatrix()
    glTranslatef(x, y, 50.1)

    glBegin(GL_QUADS)
    # grass
    glColor3f(0.24, 0.48, 0.18)
    glVertex3f(-hw, -hd, 0.05)
    glVertex3f(hw, -hd, 0.05)
    glVertex3f(hw, hd, 0.05)   
    glVertex3f(-hw, hd, 0.05)

    # garage drive way
    glColor3f(0.64, 0.63, 0.60)
    glVertex3f(-175, 45, 0.15) 
    glVertex3f(-85, 45, 0.15)
    glVertex3f(-85, hd, 0.15)  
    glVertex3f(-175, hd, 0.15)


    glEnd()

   
    hx1, hx2 = -75.0, 85.0
    hy1, hy2 = -25.0, 85.0
    wall_h = 32.0
    roof_peak = 50.0
    hy_mid = (hy1 + hy2) / 2.0

    # house floor
    glBegin(GL_QUADS)
    glColor3f(0.55, 0.53, 0.50)
    glVertex3f(hx1 - 4, hy1 - 4, 0.2) 
    glVertex3f(hx2 + 4, hy1 - 4, 0.2)
    glVertex3f(hx2 + 4, hy2 + 12, 0.2) 
    glVertex3f(hx1 - 4, hy2 + 12, 0.2)

    glColor3f(*wall_color)
    # front wall 
    glVertex3f(hx1, hy2, 0.2)  
    glVertex3f(hx2, hy2, 0.2)
    glVertex3f(hx2, hy2, wall_h)
    glVertex3f(hx1, hy2, wall_h)
    # back wall 
    glVertex3f(hx1, hy1, 0.2)  
    glVertex3f(hx2, hy1, 0.2)
    glVertex3f(hx2, hy1, wall_h)
    glVertex3f(hx1, hy1, wall_h)
    # left wall 
    glVertex3f(hx1, hy1, 0.2)
    glVertex3f(hx1, hy2, 0.2)
    glVertex3f(hx1, hy2, wall_h)
    glVertex3f(hx1, hy1, wall_h)
    # right wall
    glVertex3f(hx2, hy1, 0.2)  
    glVertex3f(hx2, hy2, 0.2)
    glVertex3f(hx2, hy2, wall_h)
    glVertex3f(hx2, hy1, wall_h)

    # door
    glColor3f(0.35, 0.18, 0.07)
    glVertex3f(-12, hy2 + 0.3, 0.2)
    glVertex3f(12, hy2 + 0.3, 0.2)
    glVertex3f(12, hy2 + 0.3, 21.0) 
    glVertex3f(-12, hy2 + 0.3, 21.0)

    # windows
    glColor3f(0.62, 0.84, 0.95)
    for wx in (-48.0, 48.0):
        glVertex3f(wx - 14, hy2 + 0.3, 10.0) 
        glVertex3f(wx + 14, hy2 + 0.3, 10.0)
        glVertex3f(wx + 14, hy2 + 0.3, 23.0)
        glVertex3f(wx - 14, hy2 + 0.3, 23.0)

    # roof
    ov = 8.0
    glColor3f(*wood_roof)
    # Front roof slope
    glVertex3f(hx1 - ov, hy2 + ov, wall_h) 
    glVertex3f(hx2 + ov, hy2 + ov, wall_h)
    glVertex3f(hx2 + ov, hy_mid, roof_peak)
    glVertex3f(hx1 - ov, hy_mid, roof_peak)
    # Back roof slope
    glVertex3f(hx1 - ov, hy1 - ov, wall_h) 
    glVertex3f(hx2 + ov, hy1 - ov, wall_h)
    glVertex3f(hx2 + ov, hy_mid, roof_peak)
    glVertex3f(hx1 - ov, hy_mid, roof_peak)
    # roof gaps
    glColor3f(*wall_color)
    glVertex3f(hx1, hy1, wall_h)
    glVertex3f(hx1, hy2, wall_h)
    glVertex3f(hx1, hy_mid, roof_peak) 
    glVertex3f(hx1, hy_mid, roof_peak)

    glVertex3f(hx2, hy1, wall_h)
    glVertex3f(hx2, hy2, wall_h)
    glVertex3f(hx2, hy_mid, roof_peak)
    glVertex3f(hx2, hy_mid, roof_peak)
    glEnd()

    # garage
    gx1, gx2 = -175.0, -75.0
    gy1, gy2 = -15.0, 55.0
    gh = 26.0
    g_peak = 36.0
    gy_mid = (gy1 + gy2) / 2.0

    glBegin(GL_QUADS)
    glColor3f(wall_color[0] * 0.95, wall_color[1] * 0.95, wall_color[2] * 0.95)
    # Front, Back, Left walls
    glVertex3f(gx1, gy2, 0.2); 
    glVertex3f(gx2, gy2, 0.2); 
    glVertex3f(gx2, gy2, gh); 
    glVertex3f(gx1, gy2, gh)

    glVertex3f(gx1, gy1, 0.2); 
    glVertex3f(gx2, gy1, 0.2); 
    glVertex3f(gx2, gy1, gh); 
    glVertex3f(gx1, gy1, gh)

    glVertex3f(gx1, gy1, 0.2); 
    glVertex3f(gx1, gy2, 0.2); 
    glVertex3f(gx1, gy2, gh); 
    glVertex3f(gx1, gy1, gh)

    # Garage door
    glColor3f(0.78, 0.78, 0.80)
    glVertex3f(gx1 + 10, gy2 + 0.3, 0.2) 
    glVertex3f(gx2 - 10, gy2 + 0.3, 0.2)
    glVertex3f(gx2 - 10, gy2 + 0.3, 21.0)
    glVertex3f(gx1 + 10, gy2 + 0.3, 21.0)

    # Garage roof
    glColor3f(*wood_roof)
    glVertex3f(gx1 - 5, gy2 + 5, gh)
    glVertex3f(gx2, gy2 + 5, gh)
    glVertex3f(gx2, gy_mid, g_peak)   
    glVertex3f(gx1 - 5, gy_mid, g_peak)
    glVertex3f(gx1 - 5, gy1 - 5, gh) 
    glVertex3f(gx2, gy1 - 5, gh)
    glVertex3f(gx2, gy_mid, g_peak)   
    glVertex3f(gx1 - 5, gy_mid, g_peak)
    # roof gap
    glColor3f(*wall_color)
    glVertex3f(gx1, gy1, gh)
    glVertex3f(gx1, gy2, gh)
    glVertex3f(gx1, gy_mid, g_peak)
    glVertex3f(gx1, gy_mid, g_peak)
    glEnd()

    px1, px2 = 75.0, 195.0
    py1, py2 = -165.0, -65.0

    glBegin(GL_QUADS)
    # pool area
    glColor3f(0.84, 0.81, 0.75)
    glVertex3f(px1 - 12, py1 - 12, 0.22) 
    glVertex3f(px2 + 12, py1 - 12, 0.22)
    glVertex3f(px2 + 12, py2 + 12, 0.22)
    glVertex3f(px1 - 12, py2 + 12, 0.22)

    # water
    glColor3f(0.15, 0.80, 0.92)
    glVertex3f(px1 + 4, py1 + 4, 0.35)
    glVertex3f(px2 - 4, py1 + 4, 0.35)
    glVertex3f(px2 - 4, py2 - 4, 0.35) 
    glVertex3f(px1 + 4, py2 - 4, 0.35)

    glEnd()

    glBegin(GL_QUADS)
    # soil
    glColor3f(0.32, 0.20, 0.11)
    glVertex3f(80, 35, 0.20);  
    glVertex3f(190, 35, 0.20)
    glVertex3f(190, 160, 0.20); 
    glVertex3f(80, 160, 0.20)
    glEnd()

    # Colorful Garden Flowers 
    glPointSize(6)
    glBegin(GL_POINTS)
    flower_colors = [(0.95, 0.20, 0.25), (0.98, 0.85, 0.15), (0.85, 0.30, 0.85), (1.0, 0.55, 0.15)]
    idx = 0
    for fx in range(92, 185, 22):
        for fy in range(48, 155, 22):
            glColor3f(*flower_colors[idx % len(flower_colors)])
            glVertex3f(fx, fy, 1.2)
            idx += 1
    glEnd()

    # trees
    for tx, ty in [(115, 65), (165, 130)]:
        glPushMatrix()
        glTranslatef(tx, ty, 0.2)
        glColor3f(0.40, 0.24, 0.10)
        gluCylinder(quad, 4.0, 2.8, 28.0, 8, 2)
        glTranslatef(0, 0, 30.0)
        glColor3f(0.14, 0.50, 0.18)
        gluSphere(quad, 16.0, 10, 10)
        glPopMatrix()

    glPopMatrix()


def draw_grove_bungalow(x, y, angle, wall_rgb, roof_rgb):
    hw, hd = 42.0, 31.0
    wall_h = 24.0
    roof_peak = 36.0
    ov = 5.0

    glPushMatrix()
    glTranslatef(x, y, 50.25)
    glRotatef(angle, 0, 0, 1)

    glBegin(GL_QUADS)
    # Walls
    glColor3f(*wall_rgb)
    glVertex3f(-hw, -hd, 0);      glVertex3f(hw, -hd, 0)
    glVertex3f(hw, -hd, wall_h);  glVertex3f(-hw, -hd, wall_h)

    glVertex3f(-hw, hd, 0);       glVertex3f(hw, hd, 0)
    glVertex3f(hw, hd, wall_h);   glVertex3f(-hw, hd, wall_h)

    glVertex3f(-hw, -hd, 0);      glVertex3f(-hw, hd, 0)
    glVertex3f(-hw, hd, wall_h);  glVertex3f(-hw, -hd, wall_h)

    glVertex3f(hw, -hd, 0);       glVertex3f(hw, hd, 0)
    glVertex3f(hw, hd, wall_h);   glVertex3f(hw, -hd, wall_h)

    # Front Door & Windows facing the cul-de-sac (+Y)
    glColor3f(0.32, 0.16, 0.06)
    glVertex3f(-7, hd + 0.3, 0);    glVertex3f(7, hd + 0.3, 0)
    glVertex3f(7, hd + 0.3, 16);    glVertex3f(-7, hd + 0.3, 16)

    glColor3f(0.65, 0.85, 0.95)
    for wx in (-24.0, 24.0):
        glVertex3f(wx - 8, hd + 0.3, 8);  glVertex3f(wx + 8, hd + 0.3, 8)
        glVertex3f(wx + 8, hd + 0.3, 18); glVertex3f(wx - 8, hd + 0.3, 18)

    # Pitched Wooden Roof
    glColor3f(*roof_rgb)
    glVertex3f(-hw - ov, hd + ov, wall_h); glVertex3f(hw + ov, hd + ov, wall_h)
    glVertex3f(hw + ov, 0, roof_peak);     glVertex3f(-hw - ov, 0, roof_peak)

    glColor3f(roof_rgb[0] * 0.85, roof_rgb[1] * 0.85, roof_rgb[2] * 0.85)
    glVertex3f(-hw - ov, -hd - ov, wall_h); glVertex3f(hw + ov, -hd - ov, wall_h)
    glVertex3f(hw + ov, 0, roof_peak);      glVertex3f(-hw - ov, 0, roof_peak)

    # Left & Right Gable Triangles
    glColor3f(*wall_rgb)
    glVertex3f(-hw, -hd, wall_h); glVertex3f(-hw, hd, wall_h)
    glVertex3f(-hw, 0, roof_peak); glVertex3f(-hw, 0, roof_peak)

    glVertex3f(hw, -hd, wall_h);  glVertex3f(hw, hd, wall_h)
    glVertex3f(hw, 0, roof_peak);  glVertex3f(hw, 0, roof_peak)
    glEnd()

    glPopMatrix()


def draw_grove_street(x_east, y_top, x_west, y_bot):
    """
    Draws Grove Street inside [x_east .. x_west, y_top .. y_bot] (475 x 425):
    - Neighborhood lawn & sidewalks
    - Straight entry street from the horizontal road (y_bot) into the cul-de-sac circle
    - 5 iconic Grove Street houses arranged around the cul-de-sac
    """
    quad = gluNewQuadric()
    cx = (x_east + x_west) / 2.0      # Center X of Grove St block
    cy = y_top + 190.0                # Center Y of cul-de-sac circle
    radius = 108.0                    # Cul-de-sac road radius

    glBegin(GL_QUADS)
    # 1. Grove Street Neighborhood Grass Base (z = 50.12)
    glColor3f(0.22, 0.45, 0.17)
    glVertex3f(x_east, y_top, 50.12); glVertex3f(x_west, y_top, 50.12)
    glVertex3f(x_west, y_bot, 50.12); glVertex3f(x_east, y_bot, 50.12)

    # 2. Entry Road from Horizontal Road (y_bot) up to Cul-de-Sac (z = 50.18)
    glColor3f(67/255, 82/255, 113/255)
    glVertex3f(cx + 25, cy, 50.18);    glVertex3f(cx - 25, cy, 50.18)
    glVertex3f(cx - 25, y_bot, 50.18); glVertex3f(cx + 25, y_bot, 50.18)

    # Entry Sidewalks on both sides of the street (z = 50.20)
    glColor3f(172/255, 173/255, 168/255)
    glVertex3f(cx + 33, cy + 85, 50.20); glVertex3f(cx + 25, cy + 85, 50.20)
    glVertex3f(cx + 25, y_bot, 50.20);   glVertex3f(cx + 33, y_bot, 50.20)

    glVertex3f(cx - 25, cy + 85, 50.20); glVertex3f(cx - 33, cy + 85, 50.20)
    glVertex3f(cx - 33, y_bot, 50.20);   glVertex3f(cx - 25, y_bot, 50.20)

    # 3. Cul-de-Sac Sidewalk Ring (radius + 12, z = 50.16)
    steps = 24
    for i in range(steps):
        a1 = 2.0 * math.pi * i / steps
        a2 = 2.0 * math.pi * (i + 1) / steps
        r_out = radius + 12.0
        glColor3f(172/255, 173/255, 168/255)
        glVertex3f(cx, cy, 50.16)
        glVertex3f(cx + r_out * math.cos(a1), cy + r_out * math.sin(a1), 50.16)
        glVertex3f(cx + r_out * math.cos(a2), cy + r_out * math.sin(a2), 50.16)
        glVertex3f(cx, cy, 50.16)

    # 4. Cul-de-Sac Asphalt Circle (z = 50.19)
    for i in range(steps):
        a1 = 2.0 * math.pi * i / steps
        a2 = 2.0 * math.pi * (i + 1) / steps
        glColor3f(67/255, 82/255, 113/255)
        glVertex3f(cx, cy, 50.19)
        glVertex3f(cx + radius * math.cos(a1), cy + radius * math.sin(a1), 50.19)
        glVertex3f(cx + radius * math.cos(a2), cy + radius * math.sin(a2), 50.19)
        glVertex3f(cx, cy, 50.19)

    # 5. Green Health-Restore Pad in front of CJ's House (z = 50.24)
    glColor3f(0.10, 0.88, 0.25)
    glVertex3f(cx + 125, cy - 20, 50.24); glVertex3f(cx + 100, cy - 20, 50.24)
    glVertex3f(cx + 100, cy + 5, 50.24);  glVertex3f(cx + 125, cy + 5, 50.24)
    glEnd()

    # Center dashed line on entry road
    glLineWidth(2)
    glBegin(GL_LINES)
    glColor3f(1, 1, 1)
    y_dash = cy + radius
    while y_dash + 15 < y_bot:
        glVertex3f(cx, y_dash, 50.22)
        glVertex3f(cx, y_dash + 15, 50.22)
        y_dash += 35
    glEnd()

    draw_grove_bungalow(cx + 162, cy - 15,  90, (0.86, 0.78, 0.62), (0.42, 0.22, 0.12))
    
    draw_grove_bungalow(cx + 115, cy - 128, 35, (0.78, 0.82, 0.84), (0.35, 0.20, 0.12))
    
    draw_grove_bungalow(cx - 5,   cy - 155,  0, (0.88, 0.84, 0.74), (0.48, 0.25, 0.14))
    
    draw_grove_bungalow(cx - 122, cy - 118, -40, (0.76, 0.72, 0.64), (0.36, 0.19, 0.10))
    
    draw_grove_bungalow(cx - 162, cy + 5,  -90, (0.82, 0.86, 0.78), (0.40, 0.22, 0.12))

    # trees
    for tx, ty in [(cx + 175, cy + 85), (cx - 175, cy + 95), (cx + 185, cy - 110), (cx - 180, cy - 135)]:
        glPushMatrix()
        glTranslatef(tx, ty, 50.2)
        glColor3f(0.42, 0.26, 0.12)
        gluCylinder(quad, 3.5, 2.5, 34.0, 8, 2)
        glTranslatef(0, 0, 36.0)
        glColor3f(0.14, 0.52, 0.18)
        gluSphere(quad, 15.0, 10, 10)
        glPopMatrix()


def draw_green_park(x_east, y_top, x_west, y_bot):
    quad = gluNewQuadric()
    cx = (x_east + x_west) / 2.0
    cy = (y_top + y_bot) / 2.0

    glBegin(GL_QUADS)

    # grass
    glColor3f(0.24, 0.62, 0.24)
    glVertex3f(x_east - 25, y_top + 25, 50.14); glVertex3f(x_west + 25, y_top + 25, 50.14)
    glVertex3f(x_west + 25, y_bot - 25, 50.14); glVertex3f(x_east - 25, y_bot - 25, 50.14)

    # paths
    glColor3f(0.76, 0.74, 0.68)
    
    glVertex3f(cx + 14, y_top, 50.18); glVertex3f(cx - 14, y_top, 50.18)
    glVertex3f(cx - 14, y_bot, 50.18); glVertex3f(cx + 14, y_bot, 50.18)
    
    glVertex3f(x_east, cy - 14, 50.18); glVertex3f(x_west, cy - 14, 50.18)
    glVertex3f(x_west, cy + 14, 50.18); glVertex3f(x_east, cy + 14, 50.18)

    # circle
    steps = 20
    for i in range(steps):
        a1 = 2.0 * math.pi * i / steps
        a2 = 2.0 * math.pi * (i + 1) / steps

        glColor3f(0.80, 0.78, 0.72)
        glVertex3f(cx, cy, 50.20)
        glVertex3f(cx + 55 * math.cos(a1), cy + 55 * math.sin(a1), 50.20)
        glVertex3f(cx + 55 * math.cos(a2), cy + 55 * math.sin(a2), 50.20)
        glVertex3f(cx, cy, 50.20)
        # fountain
        glColor3f(0.18, 0.78, 0.94)
        glVertex3f(cx, cy, 50.24)
        glVertex3f(cx + 26 * math.cos(a1), cy + 26 * math.sin(a1), 50.24)
        glVertex3f(cx + 26 * math.cos(a2), cy + 26 * math.sin(a2), 50.24)
        glVertex3f(cx, cy, 50.24)
    
    glEnd()

    # trees
    tree_spots = [
        (x_east - 65,  y_top + 65),  (x_east - 155, y_top + 115),
        (x_west + 65,  y_top + 65),  (x_west + 155, y_top + 115),
        (x_east - 65,  y_bot - 65),  (x_east - 155, y_bot - 115),
        (x_west + 65,  y_bot - 65),  (x_west + 155, y_bot - 115),
    ]
    for tx, ty in tree_spots:
        glPushMatrix()
        glTranslatef(tx, ty, 50.15)
        glColor3f(0.40, 0.24, 0.10)
        gluCylinder(quad, 4.5, 3.0, 32.0, 8, 2)
        glTranslatef(0, 0, 35.0)
        glColor3f(0.12, 0.48, 0.16)
        gluSphere(quad, 18.0, 10, 10)
        glPopMatrix()


def draw_cop_car(x, y):
    glPushMatrix()
    glTranslatef(x, y, 50.2)

    # Lower body
    glPushMatrix()
    glTranslatef(0, 0, 3)
    glScalef(28, 13, 4)
    glColor3f(0.1, 0.1, 0.1)
    glutSolidCube(1)
    glPopMatrix()

    # Upper cabin 
    glPushMatrix()
    glTranslatef(0, 0, 7)
    glScalef(14, 11, 4)
    glColor3f(0.95, 0.95, 0.95)
    glutSolidCube(1)
    glPopMatrix()

    # siren
    glPushMatrix()
    glTranslatef(0, -2.5, 9.5)
    glColor3f(1, 0, 0)
    glutSolidCube(2)
    glTranslatef(0, 5, 0)
    glColor3f(0, 0.3, 1)
    glutSolidCube(2)
    glPopMatrix()

    glPopMatrix()


def draw_tree(x, y):
    quad = gluNewQuadric()
    glPushMatrix()
    glTranslatef(x, y, 50.15)
    
    glColor3f(0.4, 0.25, 0.1)
    gluCylinder(quad, 4, 3, 28, 8, 1)
    
    glTranslatef(0, 0, 30)
    glColor3f(0.15, 0.5, 0.18)
    gluSphere(quad, 16, 8, 8)
    glPopMatrix()


def draw_police_station(x_east, y_top, x_west, y_bot):
    z = 50.1
    lot_east = x_east - 300.0   
    bx1, bx2 = x_east - 15, lot_east + 15
    by1, by2 = y_top + 60, y_top + 280
    bx_split = bx1 - 100
    h = 60.0

    # 1. Ground: Front concrete plaza, backyard green grass, and side asphalt parking lot
    glBegin(GL_QUADS)
    # Concrete plaza under & in front of building 
    glColor3f(0.65, 0.65, 0.65)
    glVertex3f(x_east, y_top, z + 0.05); glVertex3f(lot_east, y_top, z + 0.05)
    glVertex3f(lot_east, by2, z + 0.05);   glVertex3f(x_east, by2, z + 0.05)

    # Green grass lawn behind the building 
    glColor3f(0.22, 0.52, 0.20)
    glVertex3f(x_east, by2, z + 0.05);   glVertex3f(lot_east, by2, z + 0.05)
    glVertex3f(lot_east, y_bot, z + 0.05); glVertex3f(x_east, y_bot, z + 0.05)

    # parking lot on the right side
    glColor3f(0.2, 0.2, 0.22)
    glVertex3f(lot_east, y_top, z + 0.05); glVertex3f(x_west, y_top, z + 0.05)
    glVertex3f(x_west, y_bot, z + 0.05);   glVertex3f(lot_east, y_bot, z + 0.05)
    glEnd()

    # Trees in the backyard grass behind the building
    for tx in (x_east - 75, x_east - 225):
        for ty in (by2 + 65, by2 + 185):
            draw_tree(tx, ty)

    # 3 dummy cop cars in the side parking lot
    for i in range(3):
        draw_cop_car(x_west + 45, y_top + 90 + i * 90)

    # Two-Story Building (60 tall = 2 stories x 30)
    glBegin(GL_QUADS)
    # Solid wing 
    glColor3f(0.45, 0.48, 0.52)
    glVertex3f(bx1, by1, z);          glVertex3f(bx_split, by1, z)
    glVertex3f(bx_split, by1, z + h); glVertex3f(bx1, by1, z + h)

    glVertex3f(bx1, by2, z);          glVertex3f(bx_split, by2, z)
    glVertex3f(bx_split, by2, z + h); glVertex3f(bx1, by2, z + h)

    glVertex3f(bx1, by1, z);          glVertex3f(bx1, by2, z)
    glVertex3f(bx1, by2, z + h);      glVertex3f(bx1, by1, z + h)

    # Main wing 
    glColor3f(0.75, 0.78, 0.82)
    glVertex3f(bx_split, by1, z);     glVertex3f(bx2, by1, z)
    glVertex3f(bx2, by1, z + h);      glVertex3f(bx_split, by1, z + h)

    glVertex3f(bx_split, by2, z);     glVertex3f(bx2, by2, z)
    glVertex3f(bx2, by2, z + h);      glVertex3f(bx_split, by2, z + h)

    glVertex3f(bx2, by1, z);          glVertex3f(bx2, by2, z)
    glVertex3f(bx2, by2, z + h);      glVertex3f(bx2, by1, z + h)

    # Flat Roof
    glColor3f(0.25, 0.27, 0.30)
    glVertex3f(bx1, by1, z + h); glVertex3f(bx2, by1, z + h)
    glVertex3f(bx2, by2, z + h); glVertex3f(bx1, by2, z + h)

    # Entrance Door 
    cx = (bx_split + bx2) / 2.0
    glColor3f(0.25, 0.15, 0.08)
    glVertex3f(cx + 15, by1 - 0.3, z);      glVertex3f(cx - 15, by1 - 0.3, z)
    glVertex3f(cx - 15, by1 - 0.3, z + 20); glVertex3f(cx + 15, by1 - 0.3, z + 20)

    # Simple Solid Blue Windows
    glColor3f(0.2, 0.45, 0.75)
    for wx in (cx + 48, cx - 48):
        glVertex3f(wx + 16, by1 - 0.3, z + 8);  glVertex3f(wx - 16, by1 - 0.3, z + 8)
        glVertex3f(wx - 16, by1 - 0.3, z + 22); glVertex3f(wx + 16, by1 - 0.3, z + 22)

    for wx in (cx + 55, cx - 55):
        glVertex3f(wx + 14, by1 - 0.3, z + 38); glVertex3f(wx - 14, by1 - 0.3, z + 38)
        glVertex3f(wx - 14, by1 - 0.3, z + 52); glVertex3f(wx + 14, by1 - 0.3, z + 52)

    # Wider 2nd-floor window directly above the entrance door
    glVertex3f(cx + 32, by1 - 0.3, z + 38); glVertex3f(cx - 32, by1 - 0.3, z + 38)
    glVertex3f(cx - 32, by1 - 0.3, z + 52); glVertex3f(cx + 32, by1 - 0.3, z + 52)
    glEnd()


def draw_ambulance(x, y, angle=0.0):
    quad = gluNewQuadric()
    glPushMatrix()
    glTranslatef(x, y, 50.2)
    glRotatef(angle, 0, 0, 1)

    # Four Tires
    glColor3f(0.1, 0.1, 0.1)
    for wx, wy in [(9.5, -6.5), (9.5, 6.5), (-9.5, -6.5), (-9.5, 6.5)]:
        glPushMatrix()
        glTranslatef(wx, wy, 2.5)
        gluSphere(quad, 2.5, 8, 8)
        glPopMatrix()

    # Main Ambulance Body
    glPushMatrix()
    glTranslatef(-3.5, 0, 7.0)
    glScalef(22, 14, 8)
    glColor3f(0.96, 0.96, 0.96)
    glutSolidCube(1)
    glPopMatrix()

    # Lower Front Hood 
    glPushMatrix()
    glTranslatef(11.0, 0, 5.2)
    glScalef(8, 13.5, 4.4)
    glColor3f(0.92, 0.92, 0.92)
    glutSolidCube(1)
    glPopMatrix()

    # Roof Siren
    glPushMatrix()
    glTranslatef(4.0, 0, 11.8)
    glScalef(2.0, 5.0, 1.6)
    glColor3f(0.95, 0.1, 0.1)
    glutSolidCube(1)
    glPopMatrix()

    glPopMatrix()


def draw_hospital(x_east, y_top, x_west, y_bot):
    z = 50.1
    story_h = 30.0
    h = 150.0   # 5 stories x 30 units = 150 tall


    bx1 = x_east - 85.0
    bx2 = bx1 - 240.0
    by1 = y_top + 115.0     
    by2 = by1 + 210.0       

    glBegin(GL_QUADS)
    # Green grass base across the lot (covers left side + backyard)
    glColor3f(0.22, 0.52, 0.20)
    glVertex3f(x_east, y_top, z + 0.04); glVertex3f(bx2, y_top, z + 0.04)
    glVertex3f(bx2, y_bot, z + 0.04);    glVertex3f(x_east, y_bot, z + 0.04)

    # Ambulance Parking Lot on the right/west side (bx2 .. x_west)
    glColor3f(0.22, 0.24, 0.28)
    glVertex3f(bx2, y_top, z + 0.05); glVertex3f(x_west, y_top, z + 0.05)
    glVertex3f(x_west, y_bot, z + 0.05); glVertex3f(bx2, y_bot, z + 0.05)

    # Drop-Off Car Roadway in front of the hospital (U-shaped driveway from y_top)
    glColor3f(0.26, 0.28, 0.32)
    # Left entry lane
    glVertex3f(bx1 - 20, y_top, z + 0.08);   glVertex3f(bx1 - 55, y_top, z + 0.08)
    glVertex3f(bx1 - 55, by1 - 15, z + 0.08); glVertex3f(bx1 - 20, by1 - 15, z + 0.08)
    # Right exit lane
    glVertex3f(bx2 + 55, y_top, z + 0.08);   glVertex3f(bx2 + 20, y_top, z + 0.08)
    glVertex3f(bx2 + 20, by1 - 15, z + 0.08); glVertex3f(bx2 + 55, by1 - 15, z + 0.08)
    # Horizontal drop-off lane passing right in front of the entrance
    glVertex3f(bx1 - 20, by1 - 50, z + 0.08); glVertex3f(bx2 + 20, by1 - 50, z + 0.08)
    glVertex3f(bx2 + 20, by1 - 15, z + 0.08); glVertex3f(bx1 - 20, by1 - 15, z + 0.08)
    glEnd()

    # 2 Simple Ambulances parked in the right-side parking area
    draw_ambulance(x_west + 45, y_top + 130)
    draw_ambulance(x_west + 45, y_top + 230)

    # Trees beside (left/east side) and behind the hospital
    for ty in (y_top + 70, y_top + 190, y_top + 310):
        draw_tree(x_east - 42, ty)
    for tx in (bx1 - 45, bx1 - 120, bx1 - 195):
        draw_tree(tx, by2 + 80)


    glBegin(GL_QUADS)
    # Four Brick-Colored Walls
    glColor3f(0.68, 0.25, 0.20)
    # Front wall (-Y)
    glVertex3f(bx1, by1, z);     glVertex3f(bx2, by1, z)
    glVertex3f(bx2, by1, z + h); glVertex3f(bx1, by1, z + h)
    # Back wall (+Y)
    glVertex3f(bx1, by2, z);     glVertex3f(bx2, by2, z)
    glVertex3f(bx2, by2, z + h); glVertex3f(bx1, by2, z + h)
    # Left/East wall
    glColor3f(0.60, 0.22, 0.18)
    glVertex3f(bx1, by1, z);     glVertex3f(bx1, by2, z)
    glVertex3f(bx1, by2, z + h); glVertex3f(bx1, by1, z + h)
    # Right/West wall
    glVertex3f(bx2, by1, z);     glVertex3f(bx2, by2, z)
    glVertex3f(bx2, by2, z + h); glVertex3f(bx2, by1, z + h)

    # Flat Roof
    glColor3f(0.32, 0.30, 0.30)
    glVertex3f(bx1, by1, z + h); glVertex3f(bx2, by1, z + h)
    glVertex3f(bx2, by2, z + h); glVertex3f(bx1, by2, z + h)

    # Cream-Colored Divider Lines Separating the 5 Levels (at z = 30, 60, 90, 120)
    glColor3f(0.95, 0.91, 0.80)
    for level in range(1, 5):
        lz = z + level * story_h
        # Front band
        glVertex3f(bx1 + 0.3, by1 - 0.3, lz - 1.5); glVertex3f(bx2 - 0.3, by1 - 0.3, lz - 1.5)
        glVertex3f(bx2 - 0.3, by1 - 0.3, lz + 1.5); glVertex3f(bx1 + 0.3, by1 - 0.3, lz + 1.5)
        # Back band
        glVertex3f(bx1 + 0.3, by2 + 0.3, lz - 1.5); glVertex3f(bx2 - 0.3, by2 + 0.3, lz - 1.5)
        glVertex3f(bx2 - 0.3, by2 + 0.3, lz + 1.5); glVertex3f(bx1 + 0.3, by2 + 0.3, lz + 1.5)
        # East side band
        glVertex3f(bx1 + 0.3, by1 - 0.3, lz - 1.5); glVertex3f(bx1 + 0.3, by2 + 0.3, lz - 1.5)
        glVertex3f(bx1 + 0.3, by2 + 0.3, lz + 1.5); glVertex3f(bx1 + 0.3, by1 - 0.3, lz + 1.5)
        # West side band
        glVertex3f(bx2 - 0.3, by1 - 0.3, lz - 1.5); glVertex3f(bx2 - 0.3, by2 + 0.3, lz - 1.5)
        glVertex3f(bx2 - 0.3, by2 + 0.3, lz + 1.5); glVertex3f(bx2 - 0.3, by1 - 0.3, lz + 1.5)

    # Front Entrance Door (Center of 1st Floor)
    cx = (bx1 + bx2) / 2.0
    glColor3f(0.45, 0.78, 0.92)
    glVertex3f(cx + 18, by1 - 0.4, z);      glVertex3f(cx - 18, by1 - 0.4, z)
    glVertex3f(cx - 18, by1 - 0.4, z + 22); glVertex3f(cx + 18, by1 - 0.4, z + 22)

    # Simple Red Cross Emblem on Top Floor Front Wall
    glColor3f(0.95, 0.95, 0.95)
    glVertex3f(cx + 16, by1 - 0.4, z + 124); glVertex3f(cx - 16, by1 - 0.4, z + 124)
    glVertex3f(cx - 16, by1 - 0.4, z + 146); glVertex3f(cx + 16, by1 - 0.4, z + 146)
    glColor3f(0.90, 0.10, 0.10)
    glVertex3f(cx + 3, by1 - 0.6, z + 127); glVertex3f(cx - 3, by1 - 0.6, z + 127)
    glVertex3f(cx - 3, by1 - 0.6, z + 143); glVertex3f(cx + 3, by1 - 0.6, z + 143)
    glVertex3f(cx + 9, by1 - 0.6, z + 132); glVertex3f(cx - 9, by1 - 0.6, z + 132)
    glVertex3f(cx - 9, by1 - 0.6, z + 138); glVertex3f(cx + 9, by1 - 0.6, z + 138)


    canopy_h = 25.0
    # Canopy Roof over the drop-off lane (y from by1 - 52 to by1)
    glColor3f(0.92, 0.88, 0.78)
    glVertex3f(cx + 35, by1 - 52, z + canopy_h); glVertex3f(cx - 35, by1 - 52, z + canopy_h)
    glVertex3f(cx - 35, by1,      z + canopy_h); glVertex3f(cx + 35, by1,      z + canopy_h)

    glColor3f(0.68, 0.25, 0.20)
    glVertex3f(cx + 35, by1 - 52, z + canopy_h - 3); glVertex3f(cx - 35, by1 - 52, z + canopy_h - 3)
    glVertex3f(cx - 35, by1 - 52, z + canopy_h);     glVertex3f(cx + 35, by1 - 52, z + canopy_h)
    glEnd()

    # Two Pillars supporting the front corners of the drop-off roof
    quad = gluNewQuadric()
    glColor3f(0.92, 0.88, 0.78)
    for px in (cx + 30, cx - 30):
        glPushMatrix()
        glTranslatef(px, by1 - 48, z)
        gluCylinder(quad, 3.0, 3.0, canopy_h, 10, 1)
        glPopMatrix()


def draw_tall_tree(x, y):
    quad = gluNewQuadric()
    glPushMatrix()
    glTranslatef(x, y, 50.15)
    # Taller trunk (42 units)
    glColor3f(0.40, 0.24, 0.10)
    gluCylinder(quad, 4.5, 3.2, 42, 8, 1)
    # Larger canopy
    glTranslatef(0, 0, 45)
    glColor3f(0.13, 0.48, 0.16)
    gluSphere(quad, 20, 8, 8)
    glPopMatrix()


def draw_box_quads(x1, y1, z1, x2, y2, z2, wall_rgb, top_rgb):
    glBegin(GL_QUADS)
    glColor3f(*wall_rgb)
    # Front & Back (-Y / +Y)
    glVertex3f(x1, y1, z1); glVertex3f(x2, y1, z1); glVertex3f(x2, y1, z2); glVertex3f(x1, y1, z2)
    glVertex3f(x1, y2, z1); glVertex3f(x2, y2, z1); glVertex3f(x2, y2, z2); glVertex3f(x1, y2, z2)
    # East & West (+X / -X)
    glVertex3f(x1, y1, z1); glVertex3f(x1, y2, z1); glVertex3f(x1, y2, z2); glVertex3f(x1, y1, z2)
    glVertex3f(x2, y1, z1); glVertex3f(x2, y2, z1); glVertex3f(x2, y2, z2); glVertex3f(x2, y1, z2)
    # Top Face
    glColor3f(*top_rgb)
    glVertex3f(x1, y1, z2); glVertex3f(x2, y1, z2); glVertex3f(x2, y2, z2); glVertex3f(x1, y2, z2)
    glEnd()


def draw_school(x_east, y_top, x_west, y_bot):
    z = 50.1
    h = 60.0   # 2-story flat-roof school building

    # Outer bounds of the Squared U-Shaped School Building (centered in the 950 x 485 plot)
    ux1 = x_east - 135.0
    ux2 = x_west + 135.0       # Building outer width = 680
    uy1 = y_top + 35.0         # Open side of U faces the top road
    uy2 = y_bot - 85.0         # Leaves 85 units behind for backyard trees
    wing_w = 95.0              # Thickness of the 3 U-wings

    # Inner courtyard bounds (inside the U building)
    cx1 = ux1 - wing_w
    cx2 = ux2 + wing_w
    cy_back = uy2 - wing_w

    glBegin(GL_QUADS)
    # Full green grass base covering the whole yellow lot
    glColor3f(0.22, 0.52, 0.20)
    glVertex3f(x_east, y_top, z + 0.04); glVertex3f(x_west, y_top, z + 0.04)
    glVertex3f(x_west, y_bot, z + 0.04); glVertex3f(x_east, y_bot, z + 0.04)

    # Squared U-Shaped Walkway hugging the inside of the school wings (width = 24)
    w_th = 24.0
    glColor3f(0.76, 0.75, 0.70)
    glVertex3f(cx1, uy1, z + 0.07);          glVertex3f(cx1 - w_th, uy1, z + 0.07)
    glVertex3f(cx1 - w_th, cy_back, z + 0.07); glVertex3f(cx1, cy_back, z + 0.07)

    glVertex3f(cx2 + w_th, uy1, z + 0.07);   glVertex3f(cx2, uy1, z + 0.07)
    glVertex3f(cx2, cy_back, z + 0.07);      glVertex3f(cx2 + w_th, cy_back, z + 0.07)

    glVertex3f(cx1, cy_back - w_th, z + 0.07); glVertex3f(cx2, cy_back - w_th, z + 0.07)
    glVertex3f(cx2, cy_back, z + 0.07);        glVertex3f(cx1, cy_back, z + 0.07)


    ix1, ix2 = cx1 - w_th, cx2 + w_th
    iy_split = uy1 + 125.0

    # Front Asphalt Parking Area
    glColor3f(0.22, 0.24, 0.28)
    glVertex3f(ix1 - 25, y_top, z + 0.08);    glVertex3f(ix2 + 25, y_top, z + 0.08)
    glVertex3f(ix2 + 25, iy_split, z + 0.08); glVertex3f(ix1 - 25, iy_split, z + 0.08)

    # Courtyard Grass around the Fountain
    glColor3f(0.25, 0.58, 0.22)
    glVertex3f(ix1, iy_split, z + 0.08);        glVertex3f(ix2, iy_split, z + 0.08)
    glVertex3f(ix2, cy_back - w_th, z + 0.08);  glVertex3f(ix1, cy_back - w_th, z + 0.08)
    glEnd()

    for ty in (y_top + 70, y_top + 185, y_top + 300, y_top + 410):
        draw_tall_tree(x_east - 65, ty)
        draw_tall_tree(x_west + 65, ty)

    for tx in (ux1 - 80, ux1 - 240, ux1 - 440, ux2 + 80):
        draw_tall_tree(tx, uy2 + 42)    


    wall_col = (0.76, 0.34, 0.26)   # Reddish terracotta/brick school walls
    roof_col = (0.34, 0.34, 0.36)   # Flat concrete roof
    cream_col = (0.95, 0.91, 0.80)  # Cream divider & vertical column trim

    # East (Left) Wing
    draw_box_quads(ux1, uy1, z, cx1, cy_back, z + h, wall_col, roof_col)
    # West (Right) Wing
    draw_box_quads(cx2, uy1, z, ux2, cy_back, z + h, wall_col, roof_col)
    # South (Back) Wing connecting both sides into a full U
    draw_box_quads(ux1, cy_back, z, ux2, uy2, z + h, wall_col, roof_col)

    glBegin(GL_QUADS)
    glColor3f(*cream_col)

    # Horizontal Cream Rectangle Level Divider (z = 50.1 + 30) 
    lz1, lz2 = z + 28.5, z + 31.5
    off = 0.35

    # Front (-Y) tips of East & West wings
    glVertex3f(ux1 + off, uy1 - off, lz1); glVertex3f(cx1 - off, uy1 - off, lz1)
    glVertex3f(cx1 - off, uy1 - off, lz2); glVertex3f(ux1 + off, uy1 - off, lz2)

    glVertex3f(cx2 + off, uy1 - off, lz1); glVertex3f(ux2 - off, uy1 - off, lz1)
    glVertex3f(ux2 - off, uy1 - off, lz2); glVertex3f(cx2 + off, uy1 - off, lz2)

    # Inner courtyard walls (East inner, West inner, Back inner)
    glVertex3f(cx1 - off, uy1 - off, lz1);     glVertex3f(cx1 - off, cy_back - off, lz1)
    glVertex3f(cx1 - off, cy_back - off, lz2); glVertex3f(cx1 - off, uy1 - off, lz2)

    glVertex3f(cx2 + off, uy1 - off, lz1);     glVertex3f(cx2 + off, cy_back - off, lz1)
    glVertex3f(cx2 + off, cy_back - off, lz2); glVertex3f(cx2 + off, uy1 - off, lz2)

    glVertex3f(cx1 - off, cy_back - off, lz1); glVertex3f(cx2 + off, cy_back - off, lz1)
    glVertex3f(cx2 + off, cy_back - off, lz2); glVertex3f(cx1 - off, cy_back - off, lz2)

    # Outer walls (East outer, West outer, Back outer)
    glVertex3f(ux1 + off, uy1 - off, lz1); glVertex3f(ux1 + off, uy2 + off, lz1)
    glVertex3f(ux1 + off, uy2 + off, lz2); glVertex3f(ux1 + off, uy1 - off, lz2)

    glVertex3f(ux2 - off, uy1 - off, lz1); glVertex3f(ux2 - off, uy2 + off, lz1)
    glVertex3f(ux2 - off, uy2 + off, lz2); glVertex3f(ux2 - off, uy1 - off, lz2)

    glVertex3f(ux1 + off, uy2 + off, lz1); glVertex3f(ux2 - off, uy2 + off, lz1)
    glVertex3f(ux2 - off, uy2 + off, lz2); glVertex3f(ux1 + off, uy2 + off, lz2)

    # Vertical Cream Rectangles (Pilasters / Columns from z to z + h) 
    # 1. Along the Back Inner Wall (facing the courtyard & fountain)
    for vx in range(int(cx2 + 35), int(cx1 - 20), 65):
        glVertex3f(vx + 2.5, cy_back - 0.4, z);     glVertex3f(vx - 2.5, cy_back - 0.4, z)
        glVertex3f(vx - 2.5, cy_back - 0.4, z + h); glVertex3f(vx + 2.5, cy_back - 0.4, z + h)

    # 2. Along the Inner & Outer Side Walls of East and West Wings
    for vy in range(int(uy1 + 25), int(cy_back - 10), 65):
        # Inner courtyard walls
        glVertex3f(cx1 - 0.4, vy - 2.5, z);     glVertex3f(cx1 - 0.4, vy + 2.5, z)
        glVertex3f(cx1 - 0.4, vy + 2.5, z + h); glVertex3f(cx1 - 0.4, vy - 2.5, z + h)

        glVertex3f(cx2 + 0.4, vy - 2.5, z);     glVertex3f(cx2 + 0.4, vy + 2.5, z)
        glVertex3f(cx2 + 0.4, vy + 2.5, z + h); glVertex3f(cx2 + 0.4, vy - 2.5, z + h)

        # Outer side walls
        glVertex3f(ux1 + 0.4, vy - 2.5, z);     glVertex3f(ux1 + 0.4, vy + 2.5, z)
        glVertex3f(ux1 + 0.4, vy + 2.5, z + h); glVertex3f(ux1 + 0.4, vy - 2.5, z + h)

        glVertex3f(ux2 - 0.4, vy - 2.5, z);     glVertex3f(ux2 - 0.4, vy + 2.5, z)
        glVertex3f(ux2 - 0.4, vy + 2.5, z + h); glVertex3f(ux2 - 0.4, vy - 2.5, z + h)

    # 3. Front (-Y) Facades of the Two U-Arms
    for fx in ((ux1 + cx1) / 2.0, (ux2 + cx2) / 2.0):
        glVertex3f(fx + 2.5, uy1 - 0.4, z);     glVertex3f(fx - 2.5, uy1 - 0.4, z)
        glVertex3f(fx - 2.5, uy1 - 0.4, z + h); glVertex3f(fx + 2.5, uy1 - 0.4, z + h)
    glEnd()

    door_cx = (cx1 + cx2) / 2.0
    glBegin(GL_QUADS)
    # Cream Door Frame
    glColor3f(*cream_col)
    glVertex3f(door_cx + 22, cy_back - 0.35, z);      glVertex3f(door_cx - 22, cy_back - 0.35, z)
    glVertex3f(door_cx - 22, cy_back - 0.35, z + 24); glVertex3f(door_cx + 22, cy_back - 0.35, z + 24)

    # Dark Brown Double Door
    glColor3f(0.32, 0.16, 0.07)
    glVertex3f(door_cx + 18, cy_back - 0.5, z);      glVertex3f(door_cx - 18, cy_back - 0.5, z)
    glVertex3f(door_cx - 18, cy_back - 0.5, z + 21); glVertex3f(door_cx + 18, cy_back - 0.5, z + 21)
    glEnd()

    fcx = (ix1 + ix2) / 2.0
    fcy = (iy_split + (cy_back - w_th)) / 2.0
    stone = (0.82, 0.80, 0.76)
    water = (0.15, 0.78, 0.95)

    draw_box_quads(fcx + 28, fcy - 28, z + 0.1,  fcx - 28, fcy + 28, z + 6.0,  stone, water)
    draw_box_quads(fcx + 18, fcy - 18, z + 6.0,  fcx - 18, fcy + 18, z + 12.0, stone, water)
    draw_box_quads(fcx + 9,  fcy - 9,  z + 12.0, fcx - 9,  fcy + 9,  z + 18.0, stone, water)

    # Bushes around the Fountain
    quad = gluNewQuadric()
    glColor3f(0.14, 0.46, 0.15)
    for bx, by in [
        (fcx + 48, fcy - 25), (fcx + 48, fcy + 25),
        (fcx - 48, fcy - 25), (fcx - 48, fcy + 25),
        (fcx - 25, fcy + 42), (fcx + 25, fcy + 42),
    ]:
        glPushMatrix()
        glTranslatef(bx, by, z + 4.5)
        gluSphere(quad, 6.5, 8, 8)
        glPopMatrix()

def draw_dummy_car(x, y, body_rgb=(0.25, 0.45, 0.75)):
    glPushMatrix()
    glTranslatef(x, y, 50.2)

    # Lower body
    glPushMatrix()
    glTranslatef(0, 0, 3)
    glScalef(28, 13, 4)
    glColor3f(*body_rgb)
    glutSolidCube(1)
    glPopMatrix()

    # Upper cabin
    glPushMatrix()
    glTranslatef(0, 0, 7)
    glScalef(14, 11, 4)
    glColor3f(body_rgb[0] * 0.85, body_rgb[1] * 0.85, body_rgb[2] * 0.85)
    glutSolidCube(1)
    glPopMatrix()

    glPopMatrix()


def draw_motel_building(x1, y1, x2, y2, z=50.1):
    story_h = 30.0
    total_h = 60.0
    pad = 8.0   # Overhang amount for divider & roof

    ground_col = (212/255, 173/255, 172/255)
    upper_col = (0.76, 0.88, 0.78)
    cream_col = (0.96, 0.94, 0.88)

    # 1. Ground Floor (z to z + 30)
    draw_box_quads(x1, y1, z, x2, y2, z + story_h, ground_col, ground_col)

    # 2. Overhanging Cream-White Floor Divider Slab (z + 29 to z + 32)
    draw_box_quads(
        x1 + pad, y1 - pad, z + story_h - 1.0,
        x2 - pad, y2 + pad, z + story_h + 2.0,
        cream_col, cream_col
    )

    # 3. Upper Floor (z + 32 to z + 60)
    draw_box_quads(x1, y1, z + story_h + 2.0, x2, y2, z + total_h, upper_col, upper_col)

    # 4. Overhanging Cream-White Roof Slab (z + 60 to z + 63)
    draw_box_quads(
        x1 + pad, y1 - pad, z + total_h,
        x2 - pad, y2 + pad, z + total_h + 3.0,
        cream_col, cream_col
    )

    # 5. Loop of [Window - Door - Window] on Each Floor (East & West long walls)
    door_col = (0.35, 0.18, 0.08)
    win_col = (0.28, 0.55, 0.78)
    num_rooms = 4
    room_len = (y2 - y1) / num_rooms

    glBegin(GL_QUADS)
    for floor_z in (z, z + story_h + 2.0):
        for r in range(num_rooms):
            ry = y1 + (r + 0.5) * room_len   # Center Y of each room

            # East (+X) facing wall (offset +0.35)
            # Middle door
            glColor3f(*door_col)
            glVertex3f(x1 + 0.35, ry - 7,  floor_z + 0.5)
            glVertex3f(x1 + 0.35, ry + 7,  floor_z + 0.5)
            glVertex3f(x1 + 0.35, ry + 7,  floor_z + 20)
            glVertex3f(x1 + 0.35, ry - 7,  floor_z + 20)
            # Two windows beside the door
            glColor3f(*win_col)
            for wy in (ry - 22, ry + 22):
                glVertex3f(x1 + 0.35, wy - 7, floor_z + 8)
                glVertex3f(x1 + 0.35, wy + 7, floor_z + 8)
                glVertex3f(x1 + 0.35, wy + 7, floor_z + 20)
                glVertex3f(x1 + 0.35, wy - 7, floor_z + 20)

            # West (-X) facing wall (offset -0.35)
            glColor3f(*door_col)
            glVertex3f(x2 - 0.35, ry - 7,  floor_z + 0.5)
            glVertex3f(x2 - 0.35, ry + 7,  floor_z + 0.5)
            glVertex3f(x2 - 0.35, ry + 7,  floor_z + 20)
            glVertex3f(x2 - 0.35, ry - 7,  floor_z + 20)

            glColor3f(*win_col)
            for wy in (ry - 22, ry + 22):
                glVertex3f(x2 - 0.35, wy - 7, floor_z + 8)
                glVertex3f(x2 - 0.35, wy + 7, floor_z + 8)
                glVertex3f(x2 - 0.35, wy + 7, floor_z + 20)
                glVertex3f(x2 - 0.35, wy - 7, floor_z + 20)
    glEnd()


def draw_motel(x_east, y_top, x_west, y_bot):
    z = 50.1
    b_w = 120.0               # Width of each vertical motel building
    by1 = y_top + 60.0        # Top margin from horizontal road
    by2 = y_bot - 60.0        # Bottom margin (365 units deep)

    # X positions of the 3 vertical buildings (East, Middle, West)
    b1_e = x_east - 20.0;                 b1_w = b1_e - b_w
    b3_w = x_west + 20.0;                 b3_e = b3_w + b_w
    mid_x = (x_east + x_west) / 2.0
    b2_e = mid_x + b_w / 2.0;             b2_w = mid_x - b_w / 2.0

    # 1. Ground: Concrete border + Asphalt parking lots in between the 3 buildings
    glBegin(GL_QUADS)
    glColor3f(0.62, 0.62, 0.60)
    glVertex3f(x_east, y_top, z + 0.04); glVertex3f(x_west, y_top, z + 0.04)
    glVertex3f(x_west, y_bot, z + 0.04); glVertex3f(x_east, y_bot, z + 0.04)

    # Asphalt Parking Lot 1 (between Left & Middle buildings)
    glColor3f(0.20, 0.22, 0.26)
    glVertex3f(b1_w, y_top, z + 0.06); glVertex3f(b2_e, y_top, z + 0.06)
    glVertex3f(b2_e, y_bot, z + 0.06); glVertex3f(b1_w, y_bot, z + 0.06)

    # Asphalt Parking Lot 2 (between Middle & Right buildings)
    glVertex3f(b2_w, y_top, z + 0.06); glVertex3f(b3_e, y_top, z + 0.06)
    glVertex3f(b3_e, y_bot, z + 0.06); glVertex3f(b2_w, y_bot, z + 0.06)
    glEnd()

    # 2. Draw the 3 Vertical 2-Story Motel Buildings
    draw_motel_building(b1_e, by1, b1_w, by2, z)
    draw_motel_building(b2_e, by1, b2_w, by2, z)
    draw_motel_building(b3_e, by1, b3_w, by2, z)

    # 3. Dummy Cars in Both Parking Lots (between the buildings)
    lot1_cx = (b1_w + b2_e) / 2.0
    lot2_cx = (b2_w + b3_e) / 2.0

    car_colors = [(0.75, 0.20, 0.20), (0.20, 0.45, 0.78), (0.85, 0.72, 0.20)]
    for i, col in enumerate(car_colors):
        cy = by1 + 65.0 + i * 105.0
        draw_dummy_car(lot1_cx, cy, col)
        draw_dummy_car(lot2_cx, cy, col[::-1])
    

def draw_dummy_plane(x, y, angle=0.0, scale=1.6):
    quad = gluNewQuadric()
    glPushMatrix()
    glTranslatef(x, y, 50.2 + 16.0 * scale)
    glRotatef(angle, 0, 0, 1)
    glScalef(scale, scale, scale)

    # 1. Fuselage Body (Cylinder along X-axis + 2 Sphere Ends)
    glColor3f(0.95, 0.95, 0.97)
    glPushMatrix()
    glRotatef(90, 0, 1, 0)
    glTranslatef(0, 0, -45)
    gluCylinder(quad, 9.0, 9.0, 90.0, 12, 2)
    gluSphere(quad, 9.0, 10, 10)          # Tail end sphere
    glTranslatef(0, 0, 90.0)
    gluSphere(quad, 9.0, 10, 10)          # Nose end sphere
    glPopMatrix()

    # 2. Main Wings & Rear Tail Fin (GL_QUADS)
    glBegin(GL_QUADS)
    glColor3f(0.82, 0.85, 0.90)
    # Main Wings (spanning Y: -55 to +55)
    glVertex3f(18, -55, -2); glVertex3f(-8, -55, -2)
    glVertex3f(-14, 55, -2); glVertex3f(12, 55, -2)

    # Rear Horizontal Stabilizer
    glVertex3f(-32, -22, 0); glVertex3f(-46, -22, 0)
    glVertex3f(-46,  22, 0); glVertex3f(-32,  22, 0)

    # Vertical Tail Fin (Blue accent)
    glColor3f(0.15, 0.42, 0.82)
    glVertex3f(-28, 0, 5);  glVertex3f(-46, 0, 5)
    glVertex3f(-48, 0, 32); glVertex3f(-38, 0, 32)
    glEnd()

    # 3. Two Turbo Engines under the Wings (Cylinders)
    glColor3f(0.35, 0.37, 0.40)
    for ey in (-26.0, 26.0):
        glPushMatrix()
        glTranslatef(-6.0, ey, -7.5)
        glRotatef(90, 0, 1, 0)
        gluCylinder(quad, 4.0, 4.0, 18.0, 10, 1)
        glPopMatrix()

    glPopMatrix()


def draw_helipad(cx, cy, z=50.15):
    glBegin(GL_QUADS)
    # Concrete base square (140 x 140)
    glColor3f(0.60, 0.62, 0.64)
    glVertex3f(cx + 70, cy - 70, z); glVertex3f(cx - 70, cy - 70, z)
    glVertex3f(cx - 70, cy + 70, z); glVertex3f(cx + 70, cy + 70, z)

    # Dark asphalt inner pad (110 x 110)
    glColor3f(0.22, 0.24, 0.28)
    glVertex3f(cx + 55, cy - 55, z + 0.05); glVertex3f(cx - 55, cy - 55, z + 0.05)
    glVertex3f(cx - 55, cy + 55, z + 0.05); glVertex3f(cx + 55, cy + 55, z + 0.05)

    # Yellow 'H' marking in the center
    glColor3f(0.95, 0.85, 0.15)
    # Left bar
    glVertex3f(cx - 22, cy - 30, z + 0.1); glVertex3f(cx - 12, cy - 30, z + 0.1)
    glVertex3f(cx - 12, cy + 30, z + 0.1); glVertex3f(cx - 22, cy + 30, z + 0.1)
    # Right bar
    glVertex3f(cx + 12, cy - 30, z + 0.1); glVertex3f(cx + 22, cy - 30, z + 0.1)
    glVertex3f(cx + 22, cy + 30, z + 0.1); glVertex3f(cx + 12, cy + 30, z + 0.1)
    # Middle crossbar
    glVertex3f(cx - 12, cy - 6, z + 0.1);  glVertex3f(cx + 12, cy - 6, z + 0.1)
    glVertex3f(cx + 12, cy + 6, z + 0.1);  glVertex3f(cx - 12, cy + 6, z + 0.1)
    glEnd()


def draw_control_tower(cx, cy, z=50.15):
    quad = gluNewQuadric()
    glPushMatrix()
    glTranslatef(cx, cy, z)

    # 1. Concrete Shaft (height 180)
    glColor3f(0.78, 0.78, 0.80)
    gluCylinder(quad, 26.0, 22.0, 180.0, 12, 2)

    # 2. Wider Glass Observation Room (z = 180 to 215)
    glTranslatef(0, 0, 180.0)
    glColor3f(0.35, 0.70, 0.90)
    gluCylinder(quad, 32.0, 40.0, 35.0, 12, 2)

    # 3. Flat Roof Cap (z = 215 to 223)
    glTranslatef(0, 0, 35.0)
    glColor3f(0.92, 0.92, 0.94)
    gluCylinder(quad, 44.0, 44.0, 8.0, 12, 1)

    # Top Antenna Mast
    glTranslatef(0, 0, 8.0)
    glColor3f(0.25, 0.25, 0.28)
    gluCylinder(quad, 2.5, 1.5, 35.0, 6, 1)

    glPopMatrix()


def draw_airport(door_angle=0.0):
    z = 50.1
    ix_left = right_x + 550.0     # -2200
    ix_right = right_x + 2650.0   # -100
    iy_top = top_y + 2000.0       # 49
    iy_bot = bot_y - 550.0        # 1401
    cx = (ix_left + ix_right) / 2.0

    rw = 50.0
    draw_road(ix_right, iy_top, ix_left, iy_top + rw, True)
    draw_road(ix_right, iy_bot - rw, ix_left, iy_bot, True)
    draw_road(ix_left + rw, iy_top, ix_left, iy_bot, False)
    draw_road(ix_right, iy_top, ix_right - rw, iy_bot, False)

    term_h = 120.0
    story_h = 30.0
    roof_pad = 12.0
    ty1 = iy_top + rw + 30.0
    ty2 = ty1 + 150.0
    gate_half = 70.0

    glass_col = (0.38, 0.72, 0.90)
    white_roof = (0.96, 0.96, 0.98)

    t1_w, t1_e = ix_left + 160.0, cx - gate_half
    t2_w, t2_e = cx + gate_half, ix_right - 160.0

    
    wx1 = ix_left + rw + 25.0
    wx2 = ix_right - rw - 25.0
    wy1 = ty2 + 15.0
    wy2 = iy_bot - rw - 25.0
    wall_h = 48.0   # Increased from 28.0 to 48.0
    wall_col = (0.72, 0.72, 0.74)


    rw3 = 150.0
    rx1 = wx1 + 65.0
    rx2 = wx2 - 65.0
    ry1 = wy1 + 85.0
    ry2 = wy2 - 65.0

    draw_road(rx2, ry1, rx1, ry1 + rw3, True)
    draw_road(rx2, ry2 - rw3, rx1, ry2, True)
    draw_road(rx1 + rw3, ry1, rx1, ry2, False)
    draw_road(rx2, ry1, rx2 - rw3, ry2, False)

    mid_y = (ry1 + rw3 + ry2 - rw3) / 2.0
    draw_helipad(cx - 260.0, mid_y, z + 0.05)
    draw_helipad(cx + 260.0, mid_y, z + 0.05)
    draw_control_tower(cx, mid_y, z + 0.05)

    draw_dummy_plane(cx - 280.0, ry1 + rw3 / 2.0, angle=0.0, scale=1.6)
    draw_dummy_plane(cx + 280.0, ry2 - rw3 / 2.0, angle=180.0, scale=1.6)

    draw_box_quads(cx - gate_half, wy1, z, wx1, wy1 + 8, z + wall_h, wall_col, wall_col)
    draw_box_quads(wx2, wy1, z, cx + gate_half, wy1 + 8, z + wall_h, wall_col, wall_col)
    draw_box_quads(wx2, wy2 - 8, z, wx1, wy2, z + wall_h, wall_col, wall_col)
    draw_box_quads(wx1 + 8, wy1, z, wx1, wy2, z + wall_h, wall_col, wall_col)
    draw_box_quads(wx2, wy1, z, wx2 - 8, wy2, z + wall_h, wall_col, wall_col)

    door_col = (0.85, 0.65, 0.15)
    glPushMatrix()
    glTranslatef(cx - gate_half, wy1 + 4.0, z)
    glRotatef(-door_angle, 0, 0, 1)
    draw_box_quads(gate_half - 1.0, -3.0, 0.0, 0.0, 3.0, wall_h - 2.0, door_col, door_col)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(cx + gate_half, wy1 + 4.0, z)
    glRotatef(door_angle, 0, 0, 1)
    draw_box_quads(0.0, -3.0, 0.0, -(gate_half - 1.0), 3.0, wall_h - 2.0, door_col, door_col)
    glPopMatrix()

    for te, tw in ((t1_e, t1_w), (t2_e, t2_w)):
        # Glass terminal body
        draw_box_quads(te, ty1, z, tw, ty2, z + term_h, glass_col, glass_col)
        # Extended white flat roof
        draw_box_quads(te + roof_pad, ty1 - roof_pad, z + term_h,
                        tw - roof_pad, ty2 + roof_pad, z + term_h + 6.0,
                        white_roof, white_roof)
        # 3 Horizontal White Level Separators (at z = 30, 60, 90)
        for level in range(1, 4):
            lz = z + level * story_h
            draw_box_quads(te + 1.5, ty1 - 1.5, lz - 1.5,
                            tw - 1.5, ty2 + 1.5, lz + 1.5,
                            white_roof, white_roof)
    

def draw_circle_plane(cx, cy, z, radius, rgb, segments):
    glColor3f(*rgb)
    glBegin(GL_QUADS)
    for i in range(segments):
        a1 = 2.0 * math.pi * i / segments
        a2 = 2.0 * math.pi * (i + 1) / segments
        glVertex3f(cx, cy, z)
        glVertex3f(cx + radius * math.cos(a1), cy + radius * math.sin(a1), z)
        glVertex3f(cx + radius * math.cos(a2), cy + radius * math.sin(a2), z)
        glVertex3f(cx, cy, z)
    glEnd()

def draw_bush(x, y, z=50.15):
    quad = gluNewQuadric()
    glPushMatrix()
    glTranslatef(x, y, z + 4.5)
    glColor3f(0.14, 0.46, 0.15)
    gluSphere(quad, 7.0, 8, 8)
    glPopMatrix()

def draw_skyscraper_200(cx, cy, z=50.1):
    quad = gluNewQuadric()
    floor_h = 5.0   # 400 x 5 = 2000 units total height 
    bldg_col = (0.48, 0.56, 0.64)   # Realistic steel/glass skyscraper blue-grey
    roof_col = (0.24, 0.26, 0.28)   # Dark charcoal flat roof

    # 1. BASE CYLINDER: First 200 levels (NO shrinking)
    base_r = 200.0
    base_h = 400 * floor_h          # 1000 units

    glPushMatrix()
    glTranslatef(cx, cy, z)
    glColor3f(*bldg_col)
    gluCylinder(quad, base_r, base_r, base_h, 32, 1)
    glPopMatrix()

    draw_circle_plane(cx, cy, z + base_h, base_r, roof_col, segments=32)

    # 2. UPPER 200 LEVELS (201 to 400): Shrink by 15 per tier across 5 tiers
    shrink = 40.0
    tier_h = 80 * floor_h           # 200 units per tier (5 x 40 = 200 levels)

    for t_idx in range(1, 3):
        r = base_r - t_idx * shrink
        z1 = z + base_h + (t_idx - 1) * tier_h
        z2 = z1 + tier_h

        glPushMatrix()
        glTranslatef(cx, cy, z1)
        glColor3f(*bldg_col)
        gluCylinder(quad, r, r, tier_h, 32, 1)
        glPopMatrix()

        # Flat circular plane covering the top of each tier
        draw_circle_plane(cx, cy, z2, r, roof_col, segments=32)

    # M2/start
    # Light blue ground and roof teleport pads for skyscraper
    top_z = z + base_h + 2 * tier_h + 0.25
    glBegin(GL_QUADS)
    glColor3f(0.35, 0.78, 0.98)
    glVertex3f(cx - 245.0, cy - 20.0, z + 0.16)
    glVertex3f(cx - 205.0, cy - 20.0, z + 0.16)
    glVertex3f(cx - 205.0, cy + 20.0, z + 0.16)
    glVertex3f(cx - 245.0, cy + 20.0, z + 0.16)

    glVertex3f(cx - 80.0, cy - 20.0, top_z)
    glVertex3f(cx - 40.0, cy - 20.0, top_z)
    glVertex3f(cx - 40.0, cy + 20.0, top_z)
    glVertex3f(cx - 80.0, cy + 20.0, top_z)
    glEnd()
    # M2/end

def draw_bottom_left_island():
    z = 50.1

    # Match draw_land3()'s vertical bounds: top_y + 2000 .. bot_y - 550
    y_island_top = top_y + 2000.0
    y_island_bot = bot_y - 550.0

    road_e = left_x - 1900.0
    road_w = left_x - 1950.0
    road_y1 = y_island_top
    road_y2 = y_island_top + 360.0


    # 1. Aligned Bridge Entry Road (x: left_x-1900 to left_x-1950)
    draw_road(road_e, road_y1, road_w, road_y2, False)

    # 2. Bigger Parking Lot (720 wide x 480 deep)
    px_east = road_e + 335.0
    px_west = road_w - 335.0
    py_top = road_y2
    py_bot = py_top + 480.0

    glBegin(GL_QUADS)
    glColor3f(0.20, 0.22, 0.26)
    glVertex3f(px_east, py_top, z + 0.05); glVertex3f(px_west, py_top, z + 0.05)
    glVertex3f(px_west, py_bot, z + 0.05); glVertex3f(px_east, py_bot, z + 0.05)
    glEnd()

    glLineWidth(2)
    glBegin(GL_LINES)
    glColor3f(0.94, 0.94, 0.94)
    for row_y in (py_top + 55.0, py_bot - 115.0):
        for i in range(14):
            sx = px_east - 40.0 - i * 48.0
            glVertex3f(sx, row_y, z + 0.08)
            glVertex3f(sx, row_y + 60.0, z + 0.08)
    glEnd()
    glLineWidth(1)

    colors = [(0.75, 0.20, 0.20), (0.20, 0.45, 0.78), (0.85, 0.72, 0.20), (0.25, 0.65, 0.35)]
    for i in range(6):
        col = colors[i % len(colors)]
        draw_dummy_car(px_east - 64.0 - i * 96.0, py_top + 85.0, col)
        draw_dummy_car(px_east - 64.0 - i * 96.0, py_bot - 85.0, col[::-1])

    # 3. 200-Story Round Stepped Skyscraper (Left/East of Parking Lot)
    tower_cx = px_east + 340.0
    tower_cy = (py_top + py_bot) / 2.0
    draw_skyscraper_200(tower_cx, tower_cy, z)


def draw_bridge(x_east, x_west, y_start, y_end, z_ground=50.1):
    
    road_col = (0.20, 0.22, 0.25)
    rail_col = (0.78, 0.78, 0.80)
    pillar_col = (0.55, 0.55, 0.58)

    length = y_end - y_start          # River span (~455 units)
    ramp = 60.0                       # Length of sloped / and \ ends
    rail_h = 26.0                     # Height of the railing above the road
    bar_t = 4.0                       # Thickness of railing beams & thin pillars
    z_top = z_ground + rail_h


    glBegin(GL_QUADS)
    glColor3f(*road_col)
    glVertex3f(x_east, y_start, z_ground + 0.12)
    glVertex3f(x_west, y_start, z_ground + 0.12)
    glVertex3f(x_west, y_end,   z_ground + 0.12)
    glVertex3f(x_east, y_end,   z_ground + 0.12)

    # White dashed center line along the bridge
    glColor3f(0.95, 0.95, 0.95)
    cx = (x_east + x_west) / 2.0
    for dy in range(int(y_start + 20), int(y_end - 20), 45):
        glVertex3f(cx + 1.5, dy,      z_ground + 0.16)
        glVertex3f(cx - 1.5, dy,      z_ground + 0.16)
        glVertex3f(cx - 1.5, dy + 22, z_ground + 0.16)
        glVertex3f(cx + 1.5, dy + 22, z_ground + 0.16)
    glEnd()


    # 3 vertical pillar positions evenly dividing the flat top span
    y_p1 = y_start + ramp
    y_p3 = y_end - ramp
    y_p2 = (y_p1 + y_p3) / 2.0        # Middle pillar

    glBegin(GL_QUADS)
    glColor3f(*rail_col)
    for rx in (x_east, x_west):
        # Sloped start ramp: /
        glVertex3f(rx, y_start, z_ground);         glVertex3f(rx, y_p1, z_top - bar_t)
        glVertex3f(rx, y_p1,    z_top);            glVertex3f(rx, y_start, z_ground + bar_t)

        # Top horizontal rail beam: ''''''|''''''
        glVertex3f(rx, y_p1, z_top - bar_t);       glVertex3f(rx, y_p3, z_top - bar_t)
        glVertex3f(rx, y_p3, z_top);               glVertex3f(rx, y_p1, z_top)

        # Sloped end ramp: \
        glVertex3f(rx, y_p3, z_top - bar_t);       glVertex3f(rx, y_end, z_ground)
        glVertex3f(rx, y_end, z_ground + bar_t);   glVertex3f(rx, y_p3, z_top)

        # 3 thin vertical rectangular pillars in between (|)
        for py in (y_p1, y_p2, y_p3):
            glVertex3f(rx, py - bar_t/2, z_ground); glVertex3f(rx, py + bar_t/2, z_ground)
            glVertex3f(rx, py + bar_t/2, z_top);    glVertex3f(rx, py - bar_t/2, z_top)
    glEnd()

    quad = gluNewQuadric()
    glPushMatrix()
    glTranslatef(cx, (y_start + y_end) / 2.0, 0.0)   # Starts at water floor z = 0
    glColor3f(*pillar_col)
    gluCylinder(quad, 14.0, 14.0, z_ground, 16, 1)   # Connects water up to bridge deck
    glPopMatrix()

# M2/start
# Draw dashed boundary line on hideout floor
def draw_hideout_dashed_line(x_line, y_start, y_end, z_floor, rgb):
    glBegin(GL_QUADS)
    glColor3f(*rgb)
    y = y_start + 15.0
    while y + 30.0 < y_end:
        glVertex3f(x_line + 3.0, y, z_floor)
        glVertex3f(x_line - 3.0, y, z_floor)
        glVertex3f(x_line - 3.0, y + 30.0, z_floor)
        glVertex3f(x_line + 3.0, y + 30.0, z_floor)
        y += 60.0
    glEnd()

# Draw elevated warehouse second-floor balcony with support pillars
def draw_hideout_balcony(x_e, y_n, x_w, y_s, z):
    deck_z = z + 38.0
    deck_top = z + 43.0
    deck_col = (0.36, 0.42, 0.50)
    top_col = (0.45, 0.50, 0.56)
    pillar_col = (0.28, 0.30, 0.34)

    # Elevated platform deck
    draw_box_quads(x_e, y_n, deck_z, x_w, y_s, deck_top, deck_col, top_col)

    # Front support pillars
    for py in (y_n + 14.0, (y_n + y_s) / 2.0, y_s - 14.0):
        draw_box_quads(x_e, py - 5.0, z, x_e - 10.0, py + 5.0, deck_z, pillar_col, pillar_col)

# Draw 3-room grey warehouse enemy hideout with L1, L2, and Boss areas
def draw_enemy_hideout():
    z = 50.1
    hx_e, hx_w = -1125.0, -2175.0
    hy_n, hy_s = -1385.0, -395.0
    wt = 14.0
    wall_h = 115.0
    door_h = 72.0
    door_y1, door_y2 = -996.0, -856.0

    wall_col = (0.50, 0.52, 0.54)
    inner_wall_col = (0.44, 0.46, 0.48)
    roof_col = (0.38, 0.40, 0.43)
    floor_col = (0.30, 0.32, 0.34)

    # Interior concrete floor
    glBegin(GL_QUADS)
    glColor3f(*floor_col)
    glVertex3f(hx_e, hy_n, z + 0.08)
    glVertex3f(hx_w, hy_n, z + 0.08)
    glVertex3f(hx_w, hy_s, z + 0.08)
    glVertex3f(hx_e, hy_s, z + 0.08)

    # Pale red mission trigger pad outside main entrance
    glColor3f(0.85, 0.38, 0.38)
    glVertex3f(-1085.0, -986.0, z + 0.14)
    glVertex3f(-1125.0, -986.0, z + 0.14)
    glVertex3f(-1125.0, -866.0, z + 0.14)
    glVertex3f(-1085.0, -866.0, z + 0.14)
    glEnd()

    # Outer north, south, and west walls
    draw_box_quads(hx_e, hy_n, z, hx_w, hy_n + wt, z + wall_h, wall_col, roof_col)
    draw_box_quads(hx_e, hy_s - wt, z, hx_w, hy_s, z + wall_h, wall_col, roof_col)
    draw_box_quads(hx_w + wt, hy_n, z, hx_w, hy_s, z + wall_h, wall_col, roof_col)

    # Entrance wall and two interior divider walls with center doorways
    for idx, (wx_e, wx_w) in enumerate([(-1125.0, -1139.0), (-1468.0, -1482.0), (-1818.0, -1832.0)]):
        col = wall_col if idx == 0 else inner_wall_col
        draw_box_quads(wx_e, hy_n, z, wx_w, door_y1, z + wall_h, col, roof_col)
        draw_box_quads(wx_e, door_y2, z, wx_w, hy_s, z + wall_h, col, roof_col)
        draw_box_quads(wx_e, door_y1, z + door_h, wx_w, door_y2, z + wall_h, col, roof_col)

    # Overhead grey warehouse roof
    draw_box_quads(hx_e + 6.0, hy_n - 6.0, z + wall_h, hx_w - 6.0, hy_s + 6.0, z + wall_h + 6.0, roof_col, roof_col)

    # Dashed floor boundaries (green for L1/L2, yellow for Boss)
    draw_hideout_dashed_line(-1235.0, hy_n + wt, hy_s - wt, z + 0.16, (0.15, 0.85, 0.25))
    draw_hideout_dashed_line(-1585.0, hy_n + wt, hy_s - wt, z + 0.16, (0.15, 0.85, 0.25))
    draw_hideout_dashed_line(-1995.0, hy_n + wt, hy_s - wt, z + 0.16, (0.95, 0.85, 0.15))

    # Elevated second-floor balconies in L1 and L2
    for bx_e, bx_w in [(-1345.0, -1468.0), (-1695.0, -1818.0)]:
        draw_hideout_balcony(bx_e, hy_n + wt, bx_w, -1040.0, z)
        draw_hideout_balcony(bx_e, -810.0, bx_w, hy_s - wt, z)

    # Random wooden crates in L1 and L2
    crate_col = (0.58, 0.40, 0.24)
    crate_top = (0.66, 0.48, 0.30)
    for x1, y1, x2, y2, ch in [
        (-1275.0, -1220.0, -1315.0, -1120.0, 24.0),
        (-1285.0, -760.0, -1325.0, -660.0, 24.0),
        (-1600.0, -1310.0, -1635.0, -1240.0, 22.0),
        (-1635.0, -1140.0, -1670.0, -1075.0, 22.0),
        (-1630.0, -775.0, -1665.0, -710.0, 22.0),
        (-1590.0, -610.0, -1625.0, -540.0, 22.0),
    ]:
        draw_box_quads(x1, y1, z, x2, y2, z + ch, crate_col, crate_top)

    # Large player cover boxes in Boss area
    cover_col = (0.72, 0.42, 0.18)
    cover_top = (0.82, 0.52, 0.24)
    for x1, y1, x2, y2 in [
        (-1903.0, -1065.0, -1925.0, -960.0),
        (-1903.0, -890.0, -1925.0, -785.0),
    ]:
        draw_box_quads(x1, y1, z, x2, y2, z + 28.0, cover_col, cover_top)
# M2/end

def draw_jeeps():
    for i, jeep in enumerate(STATE["traffic_cars"]):
        angle = STATE["t_car_dir"][i]
        draw_jeep(*jeep, angle, t_car_color[i])

def draw_map_jetski(x, y, angle=0.0, body_color=(0.95, 0.25, 0.20)):
    quad = gluNewQuadric()

    glPushMatrix()
    glTranslatef(x, y, 50.1)
    glRotatef(angle, 0, 0, 1)

    # 1. Lower Hull (wide flat base)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 2.0)
    glScalef(22.0, 10.0, 3.0)
    glColor3f(0.92, 0.92, 0.95)
    glutSolidCube(1.0)
    glPopMatrix()

    # 2. Upper Body / Nose
    glPushMatrix()
    glTranslatef(2.0, 0.0, 4.8)
    glScalef(16.0, 7.0, 3.2)
    glColor3f(*body_color)
    glutSolidCube(1.0)
    glPopMatrix()

    # 3. Seat (dark grey cushion toward the back)
    glPushMatrix()
    glTranslatef(-4.5, 0.0, 6.8)
    glScalef(8.5, 4.2, 1.8)
    glColor3f(0.15, 0.15, 0.18)
    glutSolidCube(1.0)
    glPopMatrix()

    # 4. Handlebar Post & Bar (toward the front)
    glColor3f(0.20, 0.20, 0.22)
    glPushMatrix()
    glTranslatef(5.0, 0.0, 6.0)
    gluCylinder(quad, 0.8, 0.6, 4.5, 8, 1)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(5.0, -3.5, 10.5)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(quad, 0.5, 0.5, 7.0, 8, 1)
    glPopMatrix()

    glPopMatrix()


NPC_SCALE = 0.55
GROUND_Z = 50.1
NPC_SPEED = 45.0
COP_PATROL_SPEED = 45.0
COP_CHASE_SPEED = 60.0
ALERT_RADIUS = 100
LOSE_RADIUS = 600.0
MAX_COPS = 30
COP_RADIUS = 3.5
CATCH_RADIUS = 8.0
COP_RESET_SPOT = (left_x - 3500.0, top_y + 995.0, 90.0)  # Horizontal walkway, facing East


npc_quadric = None

SKIN_TONES = [
    (0.55, 0.32, 0.14),  
    (0.95, 0.85, 0.72),  
]
COP_SKIN_TONES = [
    (0.95, 0.85, 0.72),  
    (0.18, 0.13, 0.10),  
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
    
    for px, py in car_corners(x, y, rot, 11, 5):
        if not is_water(px, py):
            return False
    return True

def car_can_move(x, y, rot, traffic=True):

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

#imports 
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
            draw_enemy_hp_dots(enemy["x"], enemy["y"], enemy["z"], enemy["hp"], enemy.get("max_hp"))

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

# Platform setup for PyOpenGL


#M2/start

prev_time = time.time()

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def keyboardListener(key, x, y):
    if handle_free_cam_input(key):
        return
    handle_combat_key(key)
    handle_vehicle_cam_key(key)


def specialKeyListener(key, x, y):
    handle_free_cam_input(key)
    handle_free_cam_special(key)
    handle_map_special(key)   # M3: arrow keys orbit the 3D map
    # Optional camera/debug adjustments
    pass

def mouseListener(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if STATE["cam_mode"] in ("MAP", "TOPDOWN"): #M3 changes
            handle_map_teleport(x, y)
        else:
            handle_shoot(x, y)

def idle():
    global prev_time
    curr_time = time.time()
    STATE["delT"] = curr_time - prev_time
    prev_time = curr_time
    if not STATE["game_over"]:
        update_vehicles()
        update_player_and_bullets()
        update_entities()
        update_t_cars()
    glutPostRedisplay()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WIN_W, WIN_H)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(FOV_Y, 1.25, 10, 20000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    #M3 start
    if STATE["cam_mode"] in ("MAP", "TOPDOWN"):    
        setup_map_projection() 
    #End

    # M2/start
    if STATE["cam_mode"] == "TPP" and STATE["vehicle_mode"] == "FOOT":
        cam_pos, look_at = get_cj_tpp_camera()
    else:
        cam_pos, look_at = get_camera_vectors()
    # M2/end
    gluLookAt(*cam_pos, 
              *look_at, 
              0, 0, 1)
    
    draw_map()
    draw_vehicles()
    draw_entities()
    draw_player_and_bullets()

    gun_txt = f"GUN ({STATE['ammo']}/{STATE['max_ammo']})" if STATE["has_gun"] else "UNARMED"
    draw_text(10, WIN_H - 30, f"HP: {STATE['hp']}/{STATE['max_hp']} | {gun_txt} | Mode: {STATE['vehicle_mode']} | Cam: {STATE['cam_mode']}")
    draw_health_bar()
    # M2/start
    draw_boss_pointer_hud()
    mission_txt = get_mission_hud_text()
    if mission_txt:
        draw_text(10, WIN_H - 95, mission_txt)
    # M2/end
    
    # M3/start
    cheat_txt = get_cheat_hud_text()
    if cheat_txt:
        draw_text(WIN_W - 190, WIN_H - 30, cheat_txt)   # upore daan kone
    #end
    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Mini Theft Auto (MTA)")
    # M2/start
    glEnable(GL_DEPTH_TEST)
    # M2/end

    init_map()
    init_entities()

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()

