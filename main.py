# this file is where the main loop is
# do not put any logical code in this file
import sys
from Player import *
from NPCs import *
from Camera import *
from UpdateGame import UpdateGame

pg.init()
clock = pg.time.Clock()

# dimensions of the window
width, height = (800, 600)
win = pg.display.set_mode((width, height), pg.RESIZABLE)
window_rect = win.get_rect()

# entire map
world_width, world_height = 5000, 5000
world_rect = pg.Rect(0, 0, world_width, world_height)

background = pg.image.load("BackGround.jpg").convert()
background = pg.transform.scale(background, (world_width, world_height))
bg_rect = background.get_rect()

# create main character object
mc = Player(world_rect)
everyone_list = [mc, NPC(world_rect)]

# create other objects
cam = Camera(win.get_width(), win.get_height(), world_rect.width, world_rect.height)

# create updater
updater = UpdateGame(mc, everyone_list, cam, win, background, bg_rect)


while True:
    dt = min(clock.tick(60) /1000, 1/30)
    win = updater.update(dt)
    pg.display.flip()
