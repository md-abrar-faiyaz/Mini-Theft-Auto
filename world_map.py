from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from config import STATE

map_width = 5500
map_height = 3902
right_x = -(map_width/2)
left_x = (map_width/2)
top_y = -(map_height/2)
bot_y = (map_height/2)

def init_map():
    # TODO (Member 01): Precompute circle vertices, tree positions, and SOLID_BOXES
    pass

def is_water(x, y):
    # TODO (Member 01): Return True if (x, y) is in the river, canal, or ocean
    return False

def draw_map(cam_pos):
    # TODO (Member 01): Draw sky, ocean, island, river, bridges, Grove St, buildings, airport, trees
    # Placeholder ground quad so the template runs immediately:
    draw_water()
    # draw_land()
    draw_land1()
    draw_land2()
    draw_land3()

def draw_water():
    glBegin(GL_QUADS)
    glColor3f(102/255, 1, 1)
    glVertex3f(left_x, top_y, 0)
    glVertex3f(left_x, bot_y, 0)
    glVertex3f(right_x, bot_y, 0)
    glVertex3f(right_x, top_y, 0)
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
    glColor3f(0.5, 0.5, 0.5)
    glPushMatrix()
    glTranslatef(0, top_y+510+550, 0)
    glScalef(44, 10.2, 1)
    glutSolidCube(100)
    glPopMatrix()

    glBegin(GL_QUADS)
    glColor3f(1, 0, 0)
    glVertex3f(left_x-550, top_y+550, 50.1)
    glVertex3f(left_x-550, top_y+1570, 50.1)
    glVertex3f(right_x+550, top_y+1570, 50.1)
    glVertex3f(right_x+550, top_y+550, 50.1)
    glEnd()

def draw_land2():
    glColor3f(0.5, 0.5, 0.5)
    glPushMatrix()
    glTranslatef(left_x-1050-550, top_y+2000+676, 0)
    glScalef(21, 13.52, 1)
    glutSolidCube(100)
    glPopMatrix()

    glBegin(GL_QUADS)
    glColor3f(0, 1, 0)
    glVertex3f(left_x-550, top_y+2000, 50.1)
    glVertex3f(left_x-550, bot_y-550, 50.1) #top 49
    glVertex3f(left_x-2650, bot_y-550, 50.1) #bot 1401
    glVertex3f(left_x-2650, top_y+2000, 50.1)
    glEnd()

def draw_land3():
    glColor3f(0.5, 0.5, 0.5)
    glPushMatrix()
    glTranslatef(right_x+1050+550, top_y+2000+676, 0)
    glScalef(21, 13.52, 1)
    glutSolidCube(100)
    glPopMatrix()

    glBegin(GL_QUADS)
    glColor3f(0, 0, 1)
    glVertex3f(right_x+550, top_y+2000, 50.1)
    glVertex3f(right_x+550, bot_y-550, 50.1)
    glVertex3f(right_x+2650, bot_y-550, 50.1)
    glVertex3f(right_x+2650, top_y+2000, 50.1)
    glEnd()

