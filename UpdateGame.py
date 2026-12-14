import pygame as pg
class UpdateGame:
    def __init__(self, mc, everyone_list, camera, win, background, bg_rect):
        self.mc = mc
        self.everyone_list = everyone_list
        self.cam = camera
        self.win = win
        self.background = background
        self.bg_rect = bg_rect

    def update(self, dt):
        events = pg.event.get()

        # event handling
        for e in events:
            if e.type == pg.QUIT or (
                e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE):
                pg.quit()
                sys.exit()
            

        # blit screen
        # camera
        self.cam.update(self.mc.rect)

        # reset the screen
        self.win.blit(self.background, self.cam.apply(self.bg_rect))

        # update player
        self.mc.update(dt, self.everyone_list)
        print(self.mc.angular_v)
        self.win.blit(self.mc.rotated_surf, self.cam.apply(self.mc.rotated_rect))

        # update NPCs
        for individual in self.everyone_list:
            if individual is not self.mc:
                individual.update(dt, self.everyone_list)
                self.win.blit(individual.rotated_surf, self.cam.apply(individual.rotated_rect))

        return self.win
