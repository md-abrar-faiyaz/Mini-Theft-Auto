from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from config import STATE
from vehicle_cam_cheat import free_cam_pos
import random as rd
import math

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

def draw_map(cam_pos):
    # TODO (Member 01): Draw sky, ocean, island, river, bridges, Grove St, buildings, airport, trees
    # Placeholder ground quad so the template runs immediately:
    draw_sky_dome(free_cam_pos)
    # draw_water()
    draw_ocean(z=0.0)
    # draw_land()
    vehicle_mode = STATE["vehicle_mode"]
    if free_cam_pos[2] < 50.1 or vehicle_mode == "JETSKI":
        draw_road(left_x-900, top_y+1000, left_x-3800, top_y+1050, True)
        draw_road(left_x-900, top_y+550, left_x-950, top_y+1570, False)
        draw_road(left_x-1400, top_y+550, left_x-1450, top_y+1570, False)
        draw_road(left_x-1900, top_y+1050, left_x-1950, top_y+1570, False)
        draw_road(left_x-2900, top_y+550, left_x-2950, top_y+1570, False)
        draw_road(left_x-3800, top_y+550, left_x-3850, top_y+1570, False)

        draw_road(left_x-900, top_y+550, left_x-3800, top_y+575, False, True)
        draw_road(left_x-900, top_y+1545, left_x-3800, top_y+1570, False, True)
        # glLineWidth(6)
        

        
        draw_walk_way(left_x-950, top_y+990, left_x-3800, top_y+1000)
        draw_walk_way(left_x-950, top_y+1050, left_x-3800, top_y+1060)
        # 2. Vertical Road 1 (x: left_x-900 to left_x-950, y: top_y+550 to top_y+1570)
        draw_walk_way(left_x-890, top_y+550, left_x-900, top_y+1570)   # East side
        draw_walk_way(left_x-950, top_y+550, left_x-960, top_y+1570)   # West side

        # 3. Vertical Road 2 (x: left_x-1400 to left_x-1450, y: top_y+550 to top_y+1570)
        draw_walk_way(left_x-1390, top_y+550, left_x-1400, top_y+1570) # East side
        draw_walk_way(left_x-1450, top_y+550, left_x-1460, top_y+1570) # West side

        # 4. Vertical Road 3 - Lower Section (x: left_x-1900 to left_x-1950, y: top_y+1050 to top_y+1570)
        draw_walk_way(left_x-1890, top_y+1050, left_x-1900, top_y+1570) # East side
        draw_walk_way(left_x-1950, top_y+1050, left_x-1960, top_y+1570) # West side

        # 5. Vertical Road 4 (x: left_x-2900 to left_x-2950, y: top_y+550 to top_y+1570)
        draw_walk_way(left_x-2890, top_y+550, left_x-2900, top_y+1570) # East side
        draw_walk_way(left_x-2950, top_y+550, left_x-2960, top_y+1570) # West side

        # 6. Vertical Road 5 - West Edge (x: left_x-3800 to left_x-3850, y: top_y+550 to top_y+1570)
        draw_walk_way(left_x-3790, top_y+550, left_x-3800, top_y+1570) # East side
        draw_walk_way(left_x-3850, top_y+550, left_x-3860, top_y+1570)

        # draw_fence(left_x-950, top_y+550+25, left_x-1400, top_y+1000-25, True)
        x = left_x-950
        for i in range(6):
            if i != 0:
                x += -500
            if i == 2 or i == 3:
                continue
            if i == 5:
                x += 100
            # draw_fence(x, top_y+550+25, x-450, top_y+1000-25, True)
            # draw_fence(x, top_y + 550 + 25, x - 450, top_y + 1000 - 25, True)
            draw_living_house(x - 225, top_y + 775)

        # draw_car(left_x-1200, top_y+1025)
        # draw_house(left_x-950-((450/4)*3), top_y+550+25+(400*3/4))
        mid_split_x = left_x - 2425   # Exact midpoint of the 950-unit gap (475 units each)
        draw_grove_street(left_x - 1960, top_y + 575, mid_split_x, top_y + 990)
        draw_green_park(mid_split_x, top_y + 575, left_x - 2890, top_y + 990)

        draw_police_station(left_x - 960, top_y + 1060, left_x - 1390, top_y + 1545)
        draw_hospital(left_x - 1460, top_y + 1060, left_x - 1890, top_y + 1545)
        draw_school(left_x - 1960, top_y + 1060, left_x - 2890, top_y + 1545)
        draw_motel(left_x - 2960, top_y + 1060, left_x - 3790, top_y + 1545)
        # M2/start
        draw_enemy_hideout()
        # M2/end

        draw_airport(door_angle=-90.0)   # Pass 90.0 later when you want to animate the gate opening

        draw_bottom_left_island()

        # Left Bridge (aligned with Upper Island Vertical Road 3 & Bottom-Left Skyscraper Road)

        # Right Bridge (connects Upper Island to Bottom-Right Airport Island)




        draw_jeeps()

        

        draw_land1()
        draw_land2()
        draw_land3()
        draw_bridge(left_x - 1900.0, left_x - 1950.0, top_y + 1545.0, top_y + 2000.0)
        draw_bridge(right_x + 1700.0, right_x + 1650.0, top_y + 1545.0, top_y + 2000.0)
    else:
        draw_land1()
        draw_land2()
        draw_land3()

        draw_road(left_x-900, top_y+1000, left_x-3800, top_y+1050, True)
        draw_road(left_x-900, top_y+550, left_x-950, top_y+1570, False)
        draw_road(left_x-1400, top_y+550, left_x-1450, top_y+1570, False)
        draw_road(left_x-1900, top_y+1050, left_x-1950, top_y+1570, False)
        draw_road(left_x-2900, top_y+550, left_x-2950, top_y+1570, False)
        draw_road(left_x-3800, top_y+550, left_x-3850, top_y+1570, False)

        draw_road(left_x-900, top_y+550, left_x-3800, top_y+575, False, True)
        draw_road(left_x-900, top_y+1545, left_x-3800, top_y+1570, False, True)
        # glLineWidth(6)
        

        
        draw_walk_way(left_x-950, top_y+990, left_x-3800, top_y+1000)
        draw_walk_way(left_x-950, top_y+1050, left_x-3800, top_y+1060)
        # 2. Vertical Road 1 (x: left_x-900 to left_x-950, y: top_y+550 to top_y+1570)
        draw_walk_way(left_x-890, top_y+550, left_x-900, top_y+1570)   # East side
        draw_walk_way(left_x-950, top_y+550, left_x-960, top_y+1570)   # West side

        # 3. Vertical Road 2 (x: left_x-1400 to left_x-1450, y: top_y+550 to top_y+1570)
        draw_walk_way(left_x-1390, top_y+550, left_x-1400, top_y+1570) # East side
        draw_walk_way(left_x-1450, top_y+550, left_x-1460, top_y+1570) # West side

        # 4. Vertical Road 3 - Lower Section (x: left_x-1900 to left_x-1950, y: top_y+1050 to top_y+1570)
        draw_walk_way(left_x-1890, top_y+1050, left_x-1900, top_y+1570) # East side
        draw_walk_way(left_x-1950, top_y+1050, left_x-1960, top_y+1570) # West side

        # 5. Vertical Road 4 (x: left_x-2900 to left_x-2950, y: top_y+550 to top_y+1570)
        draw_walk_way(left_x-2890, top_y+550, left_x-2900, top_y+1570) # East side
        draw_walk_way(left_x-2950, top_y+550, left_x-2960, top_y+1570) # West side

        # 6. Vertical Road 5 - West Edge (x: left_x-3800 to left_x-3850, y: top_y+550 to top_y+1570)
        draw_walk_way(left_x-3790, top_y+550, left_x-3800, top_y+1570) # East side
        draw_walk_way(left_x-3850, top_y+550, left_x-3860, top_y+1570)

        # draw_fence(left_x-950, top_y+550+25, left_x-1400, top_y+1000-25, True)
        x = left_x-950
        for i in range(6):
            if i != 0:
                x += -500
            if i == 2 or i == 3:
                continue
            if i == 5:
                x += 100
            # draw_fence(x, top_y+550+25, x-450, top_y+1000-25, True)
            # draw_fence(x, top_y + 550 + 25, x - 450, top_y + 1000 - 25, True)
            draw_living_house(x - 225, top_y + 775)

        # draw_car(left_x-1200, top_y+1025)
        # draw_house(left_x-950-((450/4)*3), top_y+550+25+(400*3/4))
        mid_split_x = left_x - 2425   # Exact midpoint of the 950-unit gap (475 units each)
        draw_grove_street(left_x - 1960, top_y + 575, mid_split_x, top_y + 990)
        draw_green_park(mid_split_x, top_y + 575, left_x - 2890, top_y + 990)

        draw_police_station(left_x - 960, top_y + 1060, left_x - 1390, top_y + 1545)
        draw_hospital(left_x - 1460, top_y + 1060, left_x - 1890, top_y + 1545)
        draw_school(left_x - 1960, top_y + 1060, left_x - 2890, top_y + 1545)
        draw_motel(left_x - 2960, top_y + 1060, left_x - 3790, top_y + 1545)
        # M2/start
        draw_enemy_hideout()
        # M2/end

        draw_airport(door_angle=0.0)   # Pass 90.0 later when you want to animate the gate opening

            # Dummy jetskis on the empty left-side water beside the upper island
            # Dummy jetskis parked in two neat rows on the empty left-side strip of the upper island
        jetski_colors = [
            (0.95, 0.25, 0.20),  # Red
            (0.15, 0.65, 0.95),  # Blue
            (0.95, 0.82, 0.15),  # Yellow
            (0.20, 0.85, 0.40),  # Green
            (0.95, 0.50, 0.12),  # Orange
            (0.70, 0.25, 0.90),  # Purple
            (0.95, 0.40, 0.70),  # Pink
            (0.20, 0.90, 0.85),  # Cyan
        ]
        jetski_spots = []
        for i in range(8):
            jy = top_y + 620 + i * 120
            jetski_spots.append((left_x - 650, jy, 0.0,   jetski_colors[i]))
            jetski_spots.append((left_x - 780, jy, 180.0, jetski_colors[-(i + 1)]))

        for jx, jy, j_ang, j_col in jetski_spots:
            draw_jetski(jx, jy, j_ang, j_col)



        # draw_jeep(left_x - 1200, top_y + 1012.5, angle=0)
        draw_jeeps()
        draw_bottom_left_island()

        # Left Bridge (aligned with Upper Island Vertical Road 3 & Bottom-Left Skyscraper Road)
        draw_bridge(left_x - 1900.0, left_x - 1950.0, top_y + 1545.0, top_y + 2000.0)

        # Right Bridge (connects Upper Island to Bottom-Right Airport Island)
        draw_bridge(right_x + 1700.0, right_x + 1650.0, top_y + 1545.0, top_y + 2000.0)

        

def draw_water():
    glBegin(GL_QUADS)
    glColor3f(89/255, 153/255, 188/255)
    glVertex3f(left_x, top_y, 0)
    glVertex3f(left_x, bot_y, 0)
    glVertex3f(right_x, bot_y, 0)
    glVertex3f(right_x, top_y, 0)
    glEnd()

def draw_ocean(z=0.0):
    """
    Reuses draw_circle_plane() to draw a huge circular water surface.
    A large radius pushes the edge far away so it forms a flat horizon line.
    """
    water_col = (0.05, 0.35, 0.68)   # Deep ocean blue
    draw_circle_plane(0.0, 0.0, z, radius=20000.0, rgb=water_col, segments=64)



def draw_walk_way(x1, y1, x2, y2):
    glBegin(GL_QUADS)
    glColor3f(172/255, 173/255, 168/255)
    glVertex3f(x1, y1, 50.1)
    glVertex3f(x1, y2, 50.1)
    glVertex3f(x2, y2, 50.1)
    glVertex3f(x2, y1, 50.1)
    glEnd()

def draw_land():
    glBegin(GL_QUADS)
    glColor3f(0.2, 0.2, 0.2)
    glVertex3f(left_x-550, top_y+550, 0)
    glVertex3f(left_x-550, bot_y-550, 0)
    glVertex3f(right_x+550, bot_y-550, 0)
    glVertex3f(right_x+550, top_y+550, 0)
    glEnd()

    # width = 4400
    # height = 1020

def draw_land1():
    glColor3f(34/255, 41/255, 47/255)
    glPushMatrix()
    glTranslatef(0, top_y+510+550, 0)
    glScalef(44, 10.2, 1)
    glutSolidCube(100)
    glPopMatrix()

    # glBegin(GL_QUADS)
    # glColor3f(1, 0, 0)
    # glVertex3f(left_x-550, top_y+550, 50.1)
    # glVertex3f(left_x-550, top_y+1570, 50.1)
    # glVertex3f(right_x+550, top_y+1570, 50.1)
    # glVertex3f(right_x+550, top_y+550, 50.1)
    # glEnd()


def draw_land2():
    glColor3f(34/255, 41/255, 47/255)
    glPushMatrix()
    glTranslatef(left_x-1050-550, top_y+2000+676, 0)
    glScalef(14, 13.52, 1)
    glutSolidCube(100)
    glPopMatrix()

    # glBegin(GL_QUADS)
    # glColor3f(0, 1, 0)
    # glVertex3f(left_x-550, top_y+2000, 50.1)
    # glVertex3f(left_x-550, bot_y-550, 50.1) #top 49
    # glVertex3f(left_x-2650, bot_y-550, 50.1) #bot 1401
    # glVertex3f(left_x-2650, top_y+2000, 50.1)
    # glEnd()

def draw_land3():
    glColor3f(34/255, 41/255, 47/255)
    glPushMatrix()
    glTranslatef(right_x+1050+550, top_y+2000+676, 0)
    glScalef(21, 13.52, 1)
    glutSolidCube(100)
    glPopMatrix()

    # glBegin(GL_QUADS)
    # glColor3f(0, 0, 1)
    # glVertex3f(right_x+550, top_y+2000, 50.1)
    # glVertex3f(right_x+550, bot_y-550, 50.1)
    # glVertex3f(right_x+2650, bot_y-550, 50.1)
    # glVertex3f(right_x+2650, top_y+2000, 50.1)
    # glEnd()

def draw_road(x_left, y_top, x_right, y_bot, horizontal, walkway=False):
    glBegin(GL_QUADS)
    glColor3f(67/255, 82/255, 113/255)
    if walkway:
        glColor3f(172/255, 173/255, 168/255)
    glVertex3f(x_left, y_top, 50.1)
    glVertex3f(x_left, y_bot, 50.1)
    glVertex3f(x_right, y_bot, 50.1)
    glVertex3f(x_right, y_top, 50.1)
    glEnd()

    if walkway:
        return
    glLineWidth(2)
    if horizontal:
        x = x_left
        y = (y_top + y_bot) / 2
        while x-20 > x_right:
            glBegin(GL_LINES)
            glColor3f(1, 1, 1)
            glVertex3f(x, y, 50.1)
            glVertex3f(x-20, y, 50.1)
            glEnd()
            x -= 100
    else:
        x = (x_left + x_right) / 2
        y = y_top
        while y+20 < y_bot:
            glBegin(GL_LINES)
            glColor3f(1, 1, 1)
            glVertex3f(x, y, 50.1)
            glVertex3f(x, y+20, 50.1)
            glEnd()
            y += 100

def draw_fence(left, top, right, bot, last=False):
    # if horizontal:
        # y = (top + bot) / 2
        # glBegin(GL_QUADS)
        # glColor3f(1, 1, 1)
        # glVertex3f(left, y, 60)
        # glVertex3f(left, y, 50.1)
        # glVertex3f(right, y, 50.1)
        # glVertex3f(right, y, 60)
        # glEnd()
    # else:
        # x = (left + right) / 2
        # glBegin(GL_QUADS)
        # glColor3f(1, 1, 1)
        # glVertex3f(x, top, 60)
        # glVertex3f(x, top, 50.1)
        # glVertex3f(x, bot+25, 50.1)
        # glVertex3f(x, bot+25, 60)
        # glEnd()

        y = top
        glBegin(GL_QUADS)
        glColor3f(0,0,0)
        glVertex3f(left, y, 60)
        glVertex3f(left, y, 50.1)
        glVertex3f(right, y, 50.1)
        glVertex3f(right, y, 60)
        glEnd()  

        # y = bot
        # glBegin(GL_QUADS)
        # glColor3f(1, 1, 1)
        # glVertex3f(left, y, 60)
        # glVertex3f(left, y, 50.1)
        # glVertex3f(right, y, 50.1)
        # glVertex3f(right, y, 60)
        # glEnd()   

        
        x = left
        glBegin(GL_QUADS)
        glColor3f(0,0,1)
        glVertex3f(x, top, 60)
        glVertex3f(x, top, 50.1)
        glVertex3f(x, bot+25, 50.1)
        glVertex3f(x, bot+25, 60)
        glEnd() 

        if not last:
            x = right
            glBegin(GL_QUADS)
            glColor3f(0,0,0)
            glVertex3f(x, top, 60)
            glVertex3f(x, top, 50.1)
            glVertex3f(x, bot+25, 50.1)
            glVertex3f(x, bot+25, 60)
            glEnd()

color = (rd.uniform(0,1), rd.uniform(0,1), rd.uniform(0,1))
color1 = (rd.uniform(0,1), rd.uniform(0,1), rd.uniform(0,1))

def draw_car(x, y):
    glColor3f(0, 0, 0)
    glPushMatrix()
    glTranslatef(x, y+13.5, 50.1)
    glTranslatef(8, -4, 2)
    gluSphere(gluNewQuadric(), 2, 10, 10)
    # gluCylinder(gluNewQuadric(), 4, 4, 2, 10, 10)
    glTranslatef(0, 8, 0)
    gluSphere(gluNewQuadric(), 2, 10, 10)
    glTranslatef(-16, 0, 0)
    gluSphere(gluNewQuadric(), 2, 10, 10)
    glTranslatef(0, -8, 0)
    gluSphere(gluNewQuadric(), 2, 10, 10)
    glTranslatef(8, 4, 2)
    glTranslatef(0, 0, 2)
    glScalef(8, 2.5, 1)
    glColor3f(color[0], color[1], color[2])
    glutSolidCube(4)
    glScalef(1/8, 1/2.5, 1)
    glTranslatef(0, 0, 4)
    glScalef(4, 2.5, 1)
    glColor3f(*color)
    glutSolidCube(4)
    glPopMatrix()


def draw_house(x, y):
    glPushMatrix()
    glTranslatef(x, y, 50.1)
    glTranslatef(450/8, 23, 15) 
    glScalef(1.25, 4, 1) # x = (30*1.25/2) + (x+56.25), y = (30*4/2) + (y+23)
    glColor3f(*color1)
    glutSolidCube(30)
    glScalef(1/1.25, 1/4, 1)
    glTranslatef(-450/6, 775/12-23, 0) # x = x -18.75, y = y + 64.58
    glScalef(4, 1.25, 1) # x = -18.75 - 60 = -78.75, y = 64.58 + 18.75 = 83.33
    glutSolidCube(30) 
    glPopMatrix()

    glBegin(GL_QUADS)
    glColor3f(0.6, 0.2, 0.9)
    glVertex3f(x+75, y+64.58, 50.1+45)
    glVertex3f(x+75, y+83.33, 50.1+30)
    glVertex3f(x-78.75, y+83.33, 50.1+30)
    glVertex3f(x-78.75, y+64.58, 50.1+45)
    glEnd()

    glBegin(GL_QUADS)
    glColor3f(0.6, 0.2, 0.9)
    glVertex3f(x+75, y+64.58, 50.1+45)
    glVertex3f(x+75, y+45.83, 50.1+30)
    glVertex3f(x-78.75, y+45.83, 50.1+30)
    glVertex3f(x-78.75, y+64.58, 50.1+45)
    glEnd()


def draw_sky_dome(cam_pos):
    cx, cy, _ = cam_pos
    
    glPushMatrix()
    glTranslatef(cx, cy, 0)              # Follow camera horizontally
    glColor3f(76/255, 199/255, 255/255)          # Clear Los Santos sky blue
    gluSphere(gluNewQuadric(), 6500, 16, 12)
    glPopMatrix()


def draw_jeep(x, y, angle, body_color):
    """
    Draws a classic open-top Jeep centered at (x, y) on z = 50.1.
    Dimensions: ~32 units long (X), ~15 units wide (Y), ~16 units tall (Z).
    Fits cleanly inside a single 25-unit lane of a 50-unit two-way road.
    """
    quad = gluNewQuadric()

    glPushMatrix()
    glTranslatef(x, y, 50.1)
    glRotatef(angle, 0, 0, 1)

    # 1. Four Off-Road Tires + Rims (Radius = 3.5, total width across tires = 15.0)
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
        glColor3f(0.75, 0.75, 0.78)
        gluSphere(quad, 1.8, 8, 8)
        glPopMatrix()

    # 2. Lower Chassis / Tub (30 long x 13 wide x 4 tall)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 5.8)
    glScalef(30.0, 13.0, 4.0)
    glColor3f(*body_color)
    glutSolidCube(1.0)
    glPopMatrix()

    # 3. Front Engine Hood (+X side)
    glPushMatrix()
    glTranslatef(9.0, 0.0, 9.0)
    glScalef(11.0, 12.2, 3.2)
    glColor3f(body_color[0] * 0.92, body_color[1] * 0.92, body_color[2] * 0.92)
    glutSolidCube(1.0)
    glPopMatrix()

    # 4. Open-Top Cargo Bed Walls & Rear Tailgate
    for sy in (-5.5, 5.5):
        glPushMatrix()
        glTranslatef(-6.5, sy, 9.2)
        glScalef(17.0, 1.8, 2.8)
        glColor3f(*body_color)
        glutSolidCube(1.0)
        glPopMatrix()
    glPushMatrix()
    glTranslatef(-14.2, 0.0, 9.2)
    glScalef(1.8, 12.8, 2.8)
    glColor3f(*body_color)
    glutSolidCube(1.0)
    glPopMatrix()

    # 5. Front Seats
    glColor3f(0.22, 0.16, 0.12)
    for sy in (-3.0, 3.0):
        glPushMatrix()
        glTranslatef(-1.5, sy, 8.6)
        glScalef(4.2, 4.2, 2.8)
        glutSolidCube(1.0)
        glPopMatrix()

    # 6. Windshield Frame + Glass
    glPushMatrix()
    glTranslatef(3.5, 0.0, 12.8)
    glRotatef(-12, 0, 1, 0)
    glScalef(1.0, 12.4, 5.0)
    glColor3f(*body_color)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(3.55, 0.0, 13.0)
    glRotatef(-12, 0, 1, 0)
    glScalef(1.1, 10.4, 3.5)
    glColor3f(0.68, 0.88, 0.96)
    glutSolidCube(1.0)
    glPopMatrix()

    # 7. Rear Roll Bar
    glColor3f(0.15, 0.15, 0.15)
    for ry in (-5.5, 5.5):
        glPushMatrix()
        glTranslatef(-8.5, ry, 10.2)
        gluCylinder(quad, 0.55, 0.55, 5.5, 8, 1)
        glPopMatrix()
    glPushMatrix()
    glTranslatef(-8.5, -5.5, 15.6)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(quad, 0.55, 0.55, 11.0, 8, 1)
    glPopMatrix()

    # 8. Rear Spare Tire (-X)
    glPushMatrix()
    glTranslatef(-15.8, 0.0, 8.5)
    glRotatef(90, 0, 1, 0)
    glColor3f(0.10, 0.10, 0.10)
    gluCylinder(quad, 3.2, 3.2, 2.0, 12, 2)
    glColor3f(0.75, 0.75, 0.78)
    gluSphere(quad, 1.6, 8, 8)
    glPopMatrix()

    # 9. Front Bumper, Headlights & Taillights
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
    """
    Draws a complete 450 x 400 residential lot centered at (x, y) on z = 50.1:
    - Green grass lawn + stone walkway & driveway
    - One-story living house with pitched wooden roof, porch, door & windows
    - Attached 2-car garage with driveway
    - Swimming pool with stone border & turquoise water
    - Landscaped garden with flowerbeds & trees
    """
    quad = gluNewQuadric()
    hw, hd = 220.0, 195.0   # Fits cleanly inside the 450 x 400 fenced plot

    glPushMatrix()
    glTranslatef(x, y, 50.1)

    # ==========================================================
    # 1. REALISTIC LOT PLANE (Green Lawn + Walkway & Driveway)
    # ==========================================================
    glBegin(GL_QUADS)
    # Base Lawn (Rich natural grass green, z = 0.05)
    glColor3f(0.24, 0.48, 0.18)
    glVertex3f(-hw, -hd, 0.05); glVertex3f(hw, -hd, 0.05)
    glVertex3f(hw, hd, 0.05);   glVertex3f(-hw, hd, 0.05)

    # Lighter manicured front lawn patch (z = 0.08)
    glColor3f(0.29, 0.55, 0.21)
    glVertex3f(-20, 20, 0.08);  glVertex3f(205, 20, 0.08)
    glVertex3f(205, 185, 0.08); glVertex3f(-20, 185, 0.08)

    # Garage Concrete Driveway (leading from garage to bottom/road edge +Y, z = 0.15)
    glColor3f(0.64, 0.63, 0.60)
    glVertex3f(-175, 45, 0.15); glVertex3f(-85, 45, 0.15)
    glVertex3f(-85, hd, 0.15);  glVertex3f(-175, hd, 0.15)

    # Front Entrance Stone Walkway (connecting driveway to front porch, z = 0.15)
    glColor3f(0.74, 0.71, 0.65)
    glVertex3f(-85, 85, 0.15);  glVertex3f(25, 85, 0.15)
    glVertex3f(25, 112, 0.15);  glVertex3f(-85, 112, 0.15)

    # Side Walkway to Garden & Pool (z = 0.15)
    glVertex3f(25, -110, 0.15); glVertex3f(48, -110, 0.15)
    glVertex3f(48, 112, 0.15);  glVertex3f(25, 112, 0.15)
    glEnd()

    # ==========================================================
    # 2. ONE-STORY LIVING HOUSE (Center-Left: x in [-75, 85], y in [-25, 85])
    # ==========================================================
    hx1, hx2 = -75.0, 85.0
    hy1, hy2 = -25.0, 85.0
    wall_h = 32.0
    roof_peak = 50.0
    hy_mid = (hy1 + hy2) / 2.0

    # House Foundation / Porch Slab (z = 0.2)
    glBegin(GL_QUADS)
    glColor3f(0.55, 0.53, 0.50)
    glVertex3f(hx1 - 4, hy1 - 4, 0.2);  glVertex3f(hx2 + 4, hy1 - 4, 0.2)
    glVertex3f(hx2 + 4, hy2 + 12, 0.2); glVertex3f(hx1 - 4, hy2 + 12, 0.2)

    # Four Exterior Walls
    glColor3f(*wall_color)
    # Front wall (+Y)
    glVertex3f(hx1, hy2, 0.2);    glVertex3f(hx2, hy2, 0.2)
    glVertex3f(hx2, hy2, wall_h); glVertex3f(hx1, hy2, wall_h)
    # Back wall (-Y)
    glVertex3f(hx1, hy1, 0.2);    glVertex3f(hx2, hy1, 0.2)
    glVertex3f(hx2, hy1, wall_h); glVertex3f(hx1, hy1, wall_h)
    # Left wall (-X)
    glVertex3f(hx1, hy1, 0.2);    glVertex3f(hx1, hy2, 0.2)
    glVertex3f(hx1, hy2, wall_h); glVertex3f(hx1, hy1, wall_h)
    # Right wall (+X)
    glVertex3f(hx2, hy1, 0.2);    glVertex3f(hx2, hy2, 0.2)
    glVertex3f(hx2, hy2, wall_h); glVertex3f(hx2, hy1, wall_h)

    # Front Wooden Door (offset +0.3 outside hy2)
    glColor3f(0.35, 0.18, 0.07)
    glVertex3f(-12, hy2 + 0.3, 0.2);  glVertex3f(12, hy2 + 0.3, 0.2)
    glVertex3f(12, hy2 + 0.3, 21.0);  glVertex3f(-12, hy2 + 0.3, 21.0)

    # Front & Back Glass Windows
    glColor3f(0.62, 0.84, 0.95)
    for wx in (-48.0, 48.0):
        # Front windows
        glVertex3f(wx - 14, hy2 + 0.3, 10.0); glVertex3f(wx + 14, hy2 + 0.3, 10.0)
        glVertex3f(wx + 14, hy2 + 0.3, 23.0); glVertex3f(wx - 14, hy2 + 0.3, 23.0)
        # Back windows facing pool
        glVertex3f(wx - 14, hy1 - 0.3, 10.0); glVertex3f(wx + 14, hy1 - 0.3, 10.0)
        glVertex3f(wx + 14, hy1 - 0.3, 23.0); glVertex3f(wx - 14, hy1 - 0.3, 23.0)

    # Pitched Wooden Roof (with overhang)
    ov = 8.0
    glColor3f(*wood_roof)
    # Front roof slope
    glVertex3f(hx1 - ov, hy2 + ov, wall_h); glVertex3f(hx2 + ov, hy2 + ov, wall_h)
    glVertex3f(hx2 + ov, hy_mid, roof_peak); glVertex3f(hx1 - ov, hy_mid, roof_peak)
    # Back roof slope
    glColor3f(wood_roof[0] * 0.88, wood_roof[1] * 0.88, wood_roof[2] * 0.88)
    glVertex3f(hx1 - ov, hy1 - ov, wall_h); glVertex3f(hx2 + ov, hy1 - ov, wall_h)
    glVertex3f(hx2 + ov, hy_mid, roof_peak); glVertex3f(hx1 - ov, hy_mid, roof_peak)
    # Left & Right triangular gable ends (repeated apex vertex)
    glColor3f(*wall_color)
    glVertex3f(hx1, hy1, wall_h); glVertex3f(hx1, hy2, wall_h)
    glVertex3f(hx1, hy_mid, roof_peak); glVertex3f(hx1, hy_mid, roof_peak)
    glVertex3f(hx2, hy1, wall_h); glVertex3f(hx2, hy2, wall_h)
    glVertex3f(hx2, hy_mid, roof_peak); glVertex3f(hx2, hy_mid, roof_peak)
    glEnd()

    # Wooden Roof Planks / Ridge Lines
    glLineWidth(2)
    glBegin(GL_LINES)
    glColor3f(60/255, 60/255, 60/255)
    glVertex3f(hx1 - ov, hy_mid, roof_peak + 0.2)
    glVertex3f(hx2 + ov, hy_mid, roof_peak + 0.2)
    for plank_x in range(int(hx1), int(hx2) + 1, 20):
        glVertex3f(plank_x, hy2 + ov, wall_h + 0.2)
        glVertex3f(plank_x, hy_mid, roof_peak + 0.2)
        glVertex3f(plank_x, hy1 - ov, wall_h + 0.2)
        glVertex3f(plank_x, hy_mid, roof_peak + 0.2)
    glEnd()

    # ==========================================================
    # 3. ATTACHED GARAGE (Left Side: x in [-175, -75], y in [-15, 55])
    # ==========================================================
    gx1, gx2 = -175.0, -75.0
    gy1, gy2 = -15.0, 55.0
    gh = 26.0
    g_peak = 36.0
    gy_mid = (gy1 + gy2) / 2.0

    glBegin(GL_QUADS)
    glColor3f(wall_color[0] * 0.95, wall_color[1] * 0.95, wall_color[2] * 0.95)
    # Front, Back, Left walls
    glVertex3f(gx1, gy2, 0.2); glVertex3f(gx2, gy2, 0.2); glVertex3f(gx2, gy2, gh); glVertex3f(gx1, gy2, gh)
    glVertex3f(gx1, gy1, 0.2); glVertex3f(gx2, gy1, 0.2); glVertex3f(gx2, gy1, gh); glVertex3f(gx1, gy1, gh)
    glVertex3f(gx1, gy1, 0.2); glVertex3f(gx1, gy2, 0.2); glVertex3f(gx1, gy2, gh); glVertex3f(gx1, gy1, gh)

    # Garage Shutter Door facing Driveway (+Y)
    glColor3f(0.78, 0.78, 0.80)
    glVertex3f(gx1 + 10, gy2 + 0.3, 0.2); glVertex3f(gx2 - 10, gy2 + 0.3, 0.2)
    glVertex3f(gx2 - 10, gy2 + 0.3, 21.0); glVertex3f(gx1 + 10, gy2 + 0.3, 21.0)

    # Garage Wooden Roof
    glColor3f(*wood_roof)
    glVertex3f(gx1 - 5, gy2 + 5, gh); glVertex3f(gx2, gy2 + 5, gh)
    glVertex3f(gx2, gy_mid, g_peak);   glVertex3f(gx1 - 5, gy_mid, g_peak)
    glVertex3f(gx1 - 5, gy1 - 5, gh); glVertex3f(gx2, gy1 - 5, gh)
    glVertex3f(gx2, gy_mid, g_peak);   glVertex3f(gx1 - 5, gy_mid, g_peak)
    # Left Gable
    glColor3f(*wall_color)
    glVertex3f(gx1, gy1, gh); glVertex3f(gx1, gy2, gh)
    glVertex3f(gx1, gy_mid, g_peak); glVertex3f(gx1, gy_mid, g_peak)
    glEnd()

    # Horizontal ribs on Garage Door
    glBegin(GL_LINES)
    glColor3f(0.45, 0.45, 0.48)
    for rz in (5.0, 10.0, 15.0, 19.0):
        glVertex3f(gx1 + 10, gy2 + 0.5, rz)
        glVertex3f(gx2 - 10, gy2 + 0.5, rz)
    glEnd()

    # ==========================================================
    # 4. SWIMMING POOL (Back-Right Yard: x in [75, 195], y in [-165, -65])
    # ==========================================================
    px1, px2 = 75.0, 195.0
    py1, py2 = -165.0, -65.0

    glBegin(GL_QUADS)
    # Stone Pool Deck Border (z = 0.22)
    glColor3f(0.84, 0.81, 0.75)
    glVertex3f(px1 - 12, py1 - 12, 0.22); glVertex3f(px2 + 12, py1 - 12, 0.22)
    glVertex3f(px2 + 12, py2 + 12, 0.22); glVertex3f(px1 - 12, py2 + 12, 0.22)

    # Pool Inner Rim (z = 0.28)
    glColor3f(0.12, 0.45, 0.65)
    glVertex3f(px1, py1, 0.28); glVertex3f(px2, py1, 0.28)
    glVertex3f(px2, py2, 0.28); glVertex3f(px1, py2, 0.28)

    # Clear Turquoise Pool Water (z = 0.35)
    glColor3f(0.15, 0.80, 0.92)
    glVertex3f(px1 + 4, py1 + 4, 0.35); glVertex3f(px2 - 4, py1 + 4, 0.35)
    glVertex3f(px2 - 4, py2 - 4, 0.35); glVertex3f(px1 + 4, py2 - 4, 0.35)

    # White Diving Board on Right Edge
    glColor3f(0.95, 0.95, 0.95)
    glVertex3f(px2 - 14, -120, 1.5); glVertex3f(px2 + 8, -120, 1.5)
    glVertex3f(px2 + 8, -110, 1.5);  glVertex3f(px2 - 14, -110, 1.5)
    glEnd()

    # ==========================================================
    # 5. LANDSCAPED GARDEN (Front-Right Yard: x in [75, 195], y in [30, 165])
    # ==========================================================
    glBegin(GL_QUADS)
    # Dark Mulch Soil Flowerbed (z = 0.20)
    glColor3f(0.32, 0.20, 0.11)
    glVertex3f(80, 35, 0.20);  glVertex3f(190, 35, 0.20)
    glVertex3f(190, 160, 0.20); glVertex3f(80, 160, 0.20)
    glEnd()

    # Colorful Garden Flowers (GL_POINTS)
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

    # Two Decorative Garden Trees & Front Hedges
    for tx, ty in [(115, 65), (165, 130)]:
        glPushMatrix()
        glTranslatef(tx, ty, 0.2)
        glColor3f(0.40, 0.24, 0.10)
        gluCylinder(quad, 4.0, 2.8, 28.0, 8, 2)
        glTranslatef(0, 0, 30.0)
        glColor3f(0.14, 0.50, 0.18)
        gluSphere(quad, 16.0, 10, 10)
        glPopMatrix()

    # Green Shrubs along front porch
    glColor3f(0.16, 0.45, 0.16)
    for bx in (-60, -32, 32, 60):
        glPushMatrix()
        glTranslatef(bx, hy2 + 6, 4.5)
        gluSphere(quad, 5.5, 8, 8)
        glPopMatrix()

    glPopMatrix()


def draw_grove_bungalow(x, y, angle, wall_rgb, roof_rgb):
    """
    Compact San Andreas-style Grove Street bungalow (~85 x 62, wall height 24).
    Smaller than the 450 x 400 living house lots so 5 fit cleanly around the cul-de-sac.
    """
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

    # 6. Five Iconic Grove Street Houses Around the Cul-de-Sac Circle
    # House 1: CJ's House (East side, facing West toward circle)
    draw_grove_bungalow(cx + 162, cy - 15,  90, (0.86, 0.78, 0.62), (0.42, 0.22, 0.12))
    # House 2: Sweet's House (North-East side, facing South-West)
    draw_grove_bungalow(cx + 115, cy - 128, 35, (0.78, 0.82, 0.84), (0.35, 0.20, 0.12))
    # House 3: Top Center Cul-de-Sac House (North side, facing South)
    draw_grove_bungalow(cx - 5,   cy - 155,  0, (0.88, 0.84, 0.74), (0.48, 0.25, 0.14))
    # House 4: Ryder's House (North-West side, facing South-East)
    draw_grove_bungalow(cx - 122, cy - 118, -40, (0.76, 0.72, 0.64), (0.36, 0.19, 0.10))
    # House 5: West Corner House (West side, facing East toward circle)
    draw_grove_bungalow(cx - 162, cy + 5,  -90, (0.82, 0.86, 0.78), (0.40, 0.22, 0.12))

    # Grove Street Palm/Neighborhood Trees in yards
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
    """
    Draws a public Green Park inside [x_east .. x_west, y_top .. y_bot] (475 x 425),
    matching the exact size of Grove Street right next to it.
    """
    quad = gluNewQuadric()
    cx = (x_east + x_west) / 2.0
    cy = (y_top + y_bot) / 2.0

    glBegin(GL_QUADS)
    # 1. Lush Park Grass Field (z = 50.12)
    glColor3f(0.18, 0.54, 0.20)
    glVertex3f(x_east, y_top, 50.12); glVertex3f(x_west, y_top, 50.12)
    glVertex3f(x_west, y_bot, 50.12); glVertex3f(x_east, y_bot, 50.12)

    # Inner Mowed Grass Lawn (z = 50.14)
    glColor3f(0.24, 0.62, 0.24)
    glVertex3f(x_east - 25, y_top + 25, 50.14); glVertex3f(x_west + 25, y_top + 25, 50.14)
    glVertex3f(x_west + 25, y_bot - 25, 50.14); glVertex3f(x_east - 25, y_bot - 25, 50.14)

    # 2. Park Stone Walking Paths (North-South & East-West Crosswalks, z = 50.18)
    glColor3f(0.76, 0.74, 0.68)
    # North-South path connecting top walkway to bottom horizontal road
    glVertex3f(cx + 14, y_top, 50.18); glVertex3f(cx - 14, y_top, 50.18)
    glVertex3f(cx - 14, y_bot, 50.18); glVertex3f(cx + 14, y_bot, 50.18)
    # East-West path
    glVertex3f(x_east, cy - 14, 50.18); glVertex3f(x_west, cy - 14, 50.18)
    glVertex3f(x_west, cy + 14, 50.18); glVertex3f(x_east, cy + 14, 50.18)

    # 3. Central Circular Plaza & Fountain Base (z = 50.20)
    steps = 20
    for i in range(steps):
        a1 = 2.0 * math.pi * i / steps
        a2 = 2.0 * math.pi * (i + 1) / steps
        # Stone Plaza (radius 55)
        glColor3f(0.80, 0.78, 0.72)
        glVertex3f(cx, cy, 50.20)
        glVertex3f(cx + 55 * math.cos(a1), cy + 55 * math.sin(a1), 50.20)
        glVertex3f(cx + 55 * math.cos(a2), cy + 55 * math.sin(a2), 50.20)
        glVertex3f(cx, cy, 50.20)
        # Blue Fountain Water Basin (radius 26, z = 50.24)
        glColor3f(0.18, 0.78, 0.94)
        glVertex3f(cx, cy, 50.24)
        glVertex3f(cx + 26 * math.cos(a1), cy + 26 * math.sin(a1), 50.24)
        glVertex3f(cx + 26 * math.cos(a2), cy + 26 * math.sin(a2), 50.24)
        glVertex3f(cx, cy, 50.24)

    # 4. Wooden Park Benches around the Central Plaza (z = 52.0)
    glColor3f(0.45, 0.25, 0.10)
    for bx, by, bw, bd in [
        (cx + 38, cy - 38, 18, 6),
        (cx - 38, cy - 38, 18, 6),
        (cx + 38, cy + 38, 18, 6),
        (cx - 38, cy + 38, 18, 6),
    ]:
        glVertex3f(bx - bw/2, by - bd/2, 52.5); glVertex3f(bx + bw/2, by - bd/2, 52.5)
        glVertex3f(bx + bw/2, by + bd/2, 52.5); glVertex3f(bx - bw/2, by + bd/2, 52.5)
    glEnd()

    # Central Fountain Tiered Pillar
    glPushMatrix()
    glTranslatef(cx, cy, 50.24)
    glColor3f(0.86, 0.85, 0.82)
    gluCylinder(quad, 6.0, 4.5, 16.0, 10, 2)
    glTranslatef(0, 0, 16.0)
    glColor3f(0.45, 0.88, 0.98)
    gluSphere(quad, 7.5, 10, 10)
    glPopMatrix()

    # 5. Park Trees in the 4 Grass Quadrants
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

    # Lower body (black)
    glPushMatrix()
    glTranslatef(0, 0, 3)
    glScalef(28, 13, 4)
    glColor3f(0.1, 0.1, 0.1)
    glutSolidCube(1)
    glPopMatrix()

    # Upper cabin (white)
    glPushMatrix()
    glTranslatef(0, 0, 7)
    glScalef(14, 11, 4)
    glColor3f(0.95, 0.95, 0.95)
    glutSolidCube(1)
    glPopMatrix()

    # Red & blue siren lights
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
    # Brown trunk
    glColor3f(0.4, 0.25, 0.1)
    gluCylinder(quad, 4, 3, 28, 8, 1)
    # Green canopy
    glTranslatef(0, 0, 30)
    glColor3f(0.15, 0.5, 0.18)
    gluSphere(quad, 16, 8, 8)
    glPopMatrix()


def draw_police_station(x_east, y_top, x_west, y_bot):
    z = 50.1
    lot_east = x_east - 300.0   # Left 300 = building + yard, Right 150 = parking lot
    bx1, bx2 = x_east - 15, lot_east + 15
    by1, by2 = y_top + 60, y_top + 280
    bx_split = bx1 - 100
    h = 60.0

    # 1. Ground: Front concrete plaza, backyard green grass, and side asphalt parking lot
    glBegin(GL_QUADS)
    # Concrete plaza under & in front of building (y_top .. by2)
    glColor3f(0.65, 0.65, 0.65)
    glVertex3f(x_east, y_top, z + 0.05); glVertex3f(lot_east, y_top, z + 0.05)
    glVertex3f(lot_east, by2, z + 0.05);   glVertex3f(x_east, by2, z + 0.05)

    # Green grass lawn behind the building (by2 .. y_bot)
    glColor3f(0.22, 0.52, 0.20)
    glVertex3f(x_east, by2, z + 0.05);   glVertex3f(lot_east, by2, z + 0.05)
    glVertex3f(lot_east, y_bot, z + 0.05); glVertex3f(x_east, y_bot, z + 0.05)

    # Asphalt parking lot on the right side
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

    # 2. Two-Story Building (60 tall = 2 stories x 30)
    glBegin(GL_QUADS)
    # Part 1: Solid wing (no windows)
    glColor3f(0.45, 0.48, 0.52)
    glVertex3f(bx1, by1, z);          glVertex3f(bx_split, by1, z)
    glVertex3f(bx_split, by1, z + h); glVertex3f(bx1, by1, z + h)

    glVertex3f(bx1, by2, z);          glVertex3f(bx_split, by2, z)
    glVertex3f(bx_split, by2, z + h); glVertex3f(bx1, by2, z + h)

    glVertex3f(bx1, by1, z);          glVertex3f(bx1, by2, z)
    glVertex3f(bx1, by2, z + h);      glVertex3f(bx1, by1, z + h)

    # Part 2: Main wing (with windows)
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

    # Entrance Door (center of Part 2, 1st floor)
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

    # 1. Four Tires
    glColor3f(0.1, 0.1, 0.1)
    for wx, wy in [(9.5, -6.5), (9.5, 6.5), (-9.5, -6.5), (-9.5, 6.5)]:
        glPushMatrix()
        glTranslatef(wx, wy, 2.5)
        gluSphere(quad, 2.5, 8, 8)
        glPopMatrix()

    # 2. Main Ambulance Body (White)
    glPushMatrix()
    glTranslatef(-3.5, 0, 7.0)
    glScalef(22, 14, 8)
    glColor3f(0.96, 0.96, 0.96)
    glutSolidCube(1)
    glPopMatrix()

    # 3. Lower Front Hood (+X side)
    glPushMatrix()
    glTranslatef(11.0, 0, 5.2)
    glScalef(8, 13.5, 4.4)
    glColor3f(0.92, 0.92, 0.92)
    glutSolidCube(1)
    glPopMatrix()

    # 4. Roof Siren (Red)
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

    # Split X across the 450-unit green square:
    # Left 85 = side trees, Middle 240 = hospital + drop-off, Right 125 = ambulance parking
    bx1 = x_east - 85.0
    bx2 = bx1 - 240.0
    by1 = y_top + 115.0     # Leaves 115 units in front for the drop-off roadway & canopy
    by2 = by1 + 210.0       # Leaves 160 units behind for backyard grass & trees

    # ==========================================================
    # 1. GROUND: GREEN LAWN, AMBULANCE PARKING & DROP-OFF ROADWAY
    # ==========================================================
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

    # ==========================================================
    # 2. FIVE-STORY BRICK HOSPITAL BUILDING (Height = 150)
    # ==========================================================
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

    # ==========================================================
    # 3. DROP-OFF CANOPY ROOF & TWO SUPPORT PILLARS
    # ==========================================================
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
    """
    Helper using strictly glVertex3f (GL_QUADS) to draw a 3D box
    with a distinct top face color (used for building wings & fountain water tiers).
    """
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

    # ==========================================================
    # 1. BASE GRASS & SQUARED U-SHAPED WALKWAY
    # ==========================================================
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

    # ==========================================================
    # 2. INSIDE THE U: FRONT PARKING LOT & FOUNTAIN GRASS GARDEN
    # ==========================================================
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

    # ==========================================================
    # 3. SQUARED U-SHAPED SCHOOL BUILDING (Reddish Tone + Flat Roof)
    # ==========================================================
    wall_col = (0.76, 0.34, 0.26)   # Reddish terracotta/brick school walls
    roof_col = (0.34, 0.34, 0.36)   # Flat concrete roof
    cream_col = (0.95, 0.91, 0.80)  # Cream divider & vertical column trim

    # East (Left) Wing
    draw_box_quads(ux1, uy1, z, cx1, cy_back, z + h, wall_col, roof_col)
    # West (Right) Wing
    draw_box_quads(cx2, uy1, z, ux2, cy_back, z + h, wall_col, roof_col)
    # South (Back) Wing connecting both sides into a full U
    draw_box_quads(ux1, cy_back, z, ux2, uy2, z + h, wall_col, roof_col)

    # ==========================================================
    # 3B. CREAM HORIZONTAL LEVEL DIVIDER & VERTICAL RECTANGLE COLUMNS
    # ==========================================================
    glBegin(GL_QUADS)
    glColor3f(*cream_col)

    # --- Horizontal Cream Rectangle Level Divider (z = 50.1 + 30) ---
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

    # --- Vertical Cream Rectangles (Pilasters / Columns from z to z + h) ---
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

    # ==========================================================
    # 4. SQUARED 3-TIER FOUNTAIN (3 Stacked Cubes via glVertex3f)
    # ==========================================================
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

    # ==========================================================
    # 5. TALLER TREES IN THE REMAINING SPACE (Sides & Back)
    # ==========================================================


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
    """
    Draws one 2-story vertical motel building:
    - x1 > x2 (East to West), y1 < y2 (North to South)
    - Ground floor: rgb(212, 173, 172)
    - Upper floor:  paste colored (0.76, 0.88, 0.78)
    - Cream-white floor divider & roof slabs extend 8 units past all walls
    """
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
    """
    Larger parked airplane centered at (x, y) on z = 50.2:
    - Body: gluCylinder + 2 gluSphere end caps
    - Wings & Tail: GL_QUADS
    - Turbo Engines: 2 gluCylinders under the wings
    """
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
    """
    Simple helipad: concrete pad + dark circle + yellow 'H' using GL_QUADS.
    """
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
    """
    Simple airport control tower: cylinder shaft + glass observation deck + flat roof.
    """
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

    # ==========================================================
    # 1. PERIMETER ROAD AROUND THE ISLAND
    # ==========================================================
    rw = 50.0
    draw_road(ix_right, iy_top, ix_left, iy_top + rw, True)
    draw_road(ix_right, iy_bot - rw, ix_left, iy_bot, True)
    draw_road(ix_left + rw, iy_top, ix_left, iy_bot, False)
    draw_road(ix_right, iy_top, ix_right - rw, iy_bot, False)

    # ==========================================================
    # 2. TWO 4-STORY GLASS TERMINALS WITH LEVEL SEPARATORS
    # ==========================================================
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

    
    # ==========================================================
    # 3. TALLER RUNWAY WALLS & TWO-DIRECTIONAL ENTRANCE DOORS
    # ==========================================================
    wx1 = ix_left + rw + 25.0
    wx2 = ix_right - rw - 25.0
    wy1 = ty2 + 15.0
    wy2 = iy_bot - rw - 25.0
    wall_h = 48.0   # Increased from 28.0 to 48.0
    wall_col = (0.72, 0.72, 0.74)

    

    # ==========================================================
    # 4. RECTANGULAR BORDER RUNWAY (3x Normal Road Width = 150)
    # ==========================================================
    rw3 = 150.0
    rx1 = wx1 + 65.0
    rx2 = wx2 - 65.0
    ry1 = wy1 + 85.0
    ry2 = wy2 - 65.0

    draw_road(rx2, ry1, rx1, ry1 + rw3, True)
    draw_road(rx2, ry2 - rw3, rx1, ry2, True)
    draw_road(rx1 + rw3, ry1, rx1, ry2, False)
    draw_road(rx2, ry1, rx2 - rw3, ry2, False)

    # ==========================================================
    # 5. TWO HELIPADS & CONTROL TOWER IN THE MIDDLE OF RUNWAY AREA
    # ==========================================================
    mid_y = (ry1 + rw3 + ry2 - rw3) / 2.0
    draw_helipad(cx - 260.0, mid_y, z + 0.05)
    draw_helipad(cx + 260.0, mid_y, z + 0.05)
    draw_control_tower(cx, mid_y, z + 0.05)

    # ==========================================================
    # 6. LARGER DUMMY PLANES ON THE RUNWAY
    # ==========================================================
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
    

def draw_circle_plane(cx, cy, z, radius, rgb, segments=32):
    """Draws a flat circular plane (cap/roof) at height z using GL_QUADS."""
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
    """
    400-story round skyscraper centered at (cx, cy):
    - Levels 1-200:   1 straight cylinder (radius 280, height 1000)
    - Levels 201-400: 5 shrinking tiers of 40 stories each (shrink = 15/tier)
    - Realistic blue-grey steel/glass color, no floor separators
    """
    quad = gluNewQuadric()
    floor_h = 5.0   # 400 x 5 = 2000 units total height (fits comfortably in camera view)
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

    # 0. Green Grass Base aligned with draw_land3's Y coordinates
    # glBegin(GL_QUADS)
    # glColor3f(0.22, 0.52, 0.20)
    # glVertex3f(left_x - 900.0,  y_island_top, z + 0.02)
    # glVertex3f(left_x - 2900.0, y_island_top, z + 0.02)
    # glVertex3f(left_x - 2900.0, y_island_bot, z + 0.02)
    # glVertex3f(left_x - 900.0,  y_island_bot, z + 0.02)
    # glEnd()

    # 1. Aligned Bridge Entry Road (x: left_x-1900 to left_x-1950)
    draw_road(road_e, road_y1, road_w, road_y2, False)

    # for ty in range(int(road_y1 + 55), int(road_y2 - 20), 90):
    #     draw_tall_tree(road_e + 55.0, ty)
    #     draw_tall_tree(road_w - 55.0, ty)
    #     draw_bush(road_e + 32.0, ty + 40.0)
    #     draw_bush(road_w - 32.0, ty + 40.0)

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

    # 4. Fill Remaining Empty Space with Tall Trees & Bushes
    # for tx in range(int(px_west + 70), int(px_east - 40), 120):
    #     draw_tall_tree(tx, py_bot + 75.0)
    #     draw_bush(tx + 45.0, py_bot + 45.0)

    # for ty in (py_top + 80.0, py_top + 220.0, py_top + 360.0):
    #     draw_tall_tree(px_west - 85.0, ty)
    #     draw_tall_tree(px_west - 210.0, ty)
    #     draw_bush(px_west - 145.0, ty + 35.0)


def draw_bridge(x_east, x_west, y_start, y_end, z_ground=50.1):
    
    road_col = (0.20, 0.22, 0.25)
    rail_col = (0.78, 0.78, 0.80)
    pillar_col = (0.55, 0.55, 0.58)

    length = y_end - y_start          # River span (~455 units)
    ramp = 60.0                       # Length of sloped / and \ ends
    rail_h = 26.0                     # Height of the railing above the road
    bar_t = 4.0                       # Thickness of railing beams & thin pillars
    z_top = z_ground + rail_h

    # ==========================================================
    # 1. BRIDGE ROAD DECK (connecting the two islands)
    # ==========================================================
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

    # ==========================================================
    # 2. SIDE RAILINGS:  /|''''''|''''''|\  (GL_QUADS)
    #    Built on both the East (x_east) and West (x_west) edges
    # ==========================================================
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

    # ==========================================================
    # 3. ONE CYLINDRICAL SUPPORT PILLAR UNDERNEATH (into water)
    # ==========================================================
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

def draw_jetski(x, y, angle=0.0, body_color=(0.95, 0.25, 0.20)):
    """Draws a simple dummy jetski floating on the ocean (z = 1.0)."""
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

