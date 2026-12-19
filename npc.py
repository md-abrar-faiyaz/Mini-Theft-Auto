from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from config import STATE
from world_map import left_x, right_x, top_y, bot_y
import math

def init_entities():
    # TODO (Member 01): Spawn initial civilians, cops, and traffic cars
    pass

def trigger_crime(x, y):
    # TODO (Member 01): Alert cops within range of (x, y)
    pass

def on_npc_killed(npc_type):
    # TODO (Member 01): Handle 3-civilian rule & arithmetic cop wave escalation (up to 30)
    pass

def update_entities():
    # TODO (Member 01): Move civilians, police pursuit, gangster shooting, and non-colliding traffic
    pass

def draw_entities():
    # TODO (Member 01): Draw civilians (city & beach), police, gangsters, and traffic cars
    pass

# def update_t_cars():
    # for i, jeep in enumerate(STATE["traffic_cars"]):
    #     t_car_x, t_car_y = jeep
    #     DEL_T = STATE["delT"]
    #     angle = STATE["t_car_dir"][i]
    #     if angle == 0:
    #         t_car_x += DEL_T * 80
    #     elif angle == 180:
    #         t_car_x -= DEL_T * 80
    #     elif angle == 270:
    #         t_car_y -= DEL_T * 80
    #     elif angle == 90:
    #         t_car_y += DEL_T * 80

    #     if t_car_x < left_x - 3800 and angle != 270:
    #         t_car_x = left_x - 3812.5
    #         t_car_y = top_y + 990
    #         STATE["t_car_dir"][i] = 270

        

    #     STATE["traffic_cars"][i] = ((t_car_x, t_car_y))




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
