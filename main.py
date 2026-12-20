# Platform setup for PyOpenGL
import os
import sys
if sys.platform.startswith('linux'):
    os.environ['PYOPENGL_PLATFORM'] = 'glx'

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
from time import time

from config import STATE, WIN_W, WIN_H, FOV_Y
from world_map import init_map, draw_map
from npc import init_entities, update_entities, draw_entities, update_t_cars
#M2/start
from player_combat import (
    crossh, handle_combat_key, handle_shoot,
    update_player_and_bullets, draw_player_and_bullets,
    draw_health_bar, get_cj_tpp_camera, get_mission_hud_text,
    draw_boss_pointer_hud
)#M2/end
from vehicle_cam_cheat import (setup_map_projection,
                               handle_map_special,
    handle_vehicle_cam_key, handle_map_teleport,
    control_active_vehicle, update_vehicles,
    draw_vehicles, get_camera_vectors, handle_free_cam_input,
    handle_free_cam_special,get_cheat_hud_text
)

prev_time = time()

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
    curr_time = time()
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
    
    draw_map(cam_pos)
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