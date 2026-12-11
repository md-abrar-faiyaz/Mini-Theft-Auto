from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from config import STATE
from vehicle_cam_cheat import free_cam_pos
import random as rd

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
    draw_sky_dome(free_cam_pos)
    draw_water()
    # draw_land()
    vehicle_mode = STATE["vehicle_mode"]
    if free_cam_pos[2] < 50.1 or vehicle_mode == "JETSKI":
        draw_road(left_x-900, top_y+1000, left_x-3800, top_y+1050, True)
        draw_road(left_x-900, top_y+550, left_x-950, top_y+1570, False)
        draw_road(left_x-1400, top_y+550, left_x-1450, top_y+1570, False)
        draw_road(left_x-2400, top_y+550, left_x-2450, top_y+1570, False)
        draw_road(left_x-2900, top_y+550, left_x-2950, top_y+1570, False)
        

        draw_land1()
        draw_land2()
        draw_land3()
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

        # draw_fence(left_x-950, top_y+550+25, left_x-1400, top_y+1000-25, True)
        x = left_x-950
        for i in range(6):
            if i != 0:
                x += -500
            if i == 2 or i == 3:
                continue
            if i == 5:
                x += 100
            draw_fence(x, top_y+550+25, x-450, top_y+1000-25, True)

        draw_car(left_x-1200, top_y+1025)
        draw_house(left_x-950-((450/4)*3), top_y+550+25+(400*3/4))

def draw_water():
    glBegin(GL_QUADS)
    glColor3f(89/255, 153/255, 188/255)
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
    glColor3f(119/255, 174/255, 18/255)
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
    glColor3f(0.5, 0.5, 0.5)
    glPushMatrix()
    glTranslatef(left_x-1050-550, top_y+2000+676, 0)
    glScalef(21, 13.52, 1)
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
    glColor3f(0.5, 0.5, 0.5)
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

def draw_fence(left, top, right, bot, horizontal):
    # if horizontal:
        y = (top + bot) / 2
        glBegin(GL_QUADS)
        glColor3f(1, 1, 1)
        glVertex3f(left, y, 60)
        glVertex3f(left, y, 50.1)
        glVertex3f(right, y, 50.1)
        glVertex3f(right, y, 60)
        glEnd()
    # else:
        x = (left + right) / 2
        glBegin(GL_QUADS)
        glColor3f(1, 1, 1)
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
