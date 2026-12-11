from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from config import STATE
from vehicle_cam_cheat import free_cam_pos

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

        draw_fence(left_x-950, top_y+550+25, left_x-1400, top_y+1000-25, True)
        x = left_x-950
        for i in range(6):
            if i != 0:
                x += -500
            if i == 2 or i == 3:
                continue
            if i == 5:
                x += 100
            draw_fence(x, top_y+550+25, x-450, top_y+1000-25, True)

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
        while x-40 > x_right:
            glBegin(GL_LINES)
            glColor3f(1, 1, 1)
            glVertex3f(x, y, 50.1)
            glVertex3f(x-40, y, 50.1)
            glEnd()
            x -= 100
    else:
        x = (x_left + x_right) / 2
        y = y_top
        while y+40 < y_bot:
            glBegin(GL_LINES)
            glColor3f(1, 1, 1)
            glVertex3f(x, y, 50.1)
            glVertex3f(x, y+40, 50.1)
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