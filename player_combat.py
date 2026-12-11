from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from config import STATE, WIN_W, WIN_H

CROSSHAIR = [WIN_W // 2, WIN_H // 2]

def handle_combat_key(key):
    # TODO (Member 02): Handle R (equip/reload), Space (jump), P (open parachute)
    pass

def handle_shoot(mx, my):
    # TODO (Member 02): Update crosshair and spawn bullet on left click
    pass

def update_player_and_bullets():
    # TODO (Member 02): Move bullets, check hits, parachute gravity/glide, Grove St heal, mission stages
    pass

def draw_player_and_bullets():
    # TODO (Member 02): Draw Roblox-style CJ, gun, parachute, and bullets
    # Placeholder cube at player_pos so you can test movement immediately:
    px, py, pz = STATE["player_pos"]
    glPushMatrix()
    glTranslatef(px, py, pz + 25)
    glRotatef(STATE["player_rot"], 0, 0, 1)
    glColor3f(0.1, 0.7, 0.2)
    glutSolidCube(20)
    glPopMatrix()