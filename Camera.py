import pygame as pg

class Camera:
    def __init__(self, win_width, win_height, world_width, world_height):
        self.offset = pg.math.Vector2(0, 0)
        self.win_width = win_width
        self.win_height = win_height
        self.world_width = world_width
        self.world_height = world_height

    def update(self, target_rect):
        cam_x = target_rect.centerx - self.win_width // 2
        cam_y = target_rect.centery - self.win_height // 2
        cam_x = max(0, min(cam_x, self.world_width - self.win_width))
        cam_y = max(0, min(cam_y, self.world_height - self.win_height))
        self.offset.update(cam_x, cam_y)

    def apply(self, rect):
        return rect.move(-self.offset.x, -self.offset.y)
