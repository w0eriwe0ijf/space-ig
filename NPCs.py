import math
from PhysicsEngine import *
import pygame as pg
from pygame.math import *


class NPC:
    def __init__(self, world):
        self._init_visuals(world)
        self._init_physics()
        self.physics = PhysicsEngine()

    def _init_visuals(self, world):
        width = 100
        height = 100

        # object hitbox
        self.world_rect = world
        self.surf = pg.Surface((width, height), pg.SRCALPHA)
        self.surf.fill((0, 225, 0))
        self.rect = self.surf.get_rect()
        # center uses cartesian
        self.rect.center = [self.world_rect.w / 2.1, self.world_rect.h / 2.1]

        # rotated versions for blit
        self.rotated_surf = pg.Surface((width, height), pg.SRCALPHA)
        self.rotated_surf.fill((0, 225, 0))
        self.rotated_rect = self.rotated_surf.get_rect()
        self.rotated_rect.center = self.rect.center

    def _init_physics(self):
        # object physics, where the engine is responsible for updating these
        self.mass = 100  # mass units should be kg, as with all SI units
        self.position = Vector2(self.rect.center)
        self.velocity = Vector2(0, 0)
        self.acceleration = Vector2(0, 0)
        self.angular_p = 0  # facing east (degrees)
        self.angular_v = 0  # degrees per second
        self.angular_a = 0
        self.MoI = self.mass * ((self.rect.height / 13.23) ** 2) / 6  # moment of inertia, resistance to rotation

    
    @property
    def angular_velocity(self):
        """Provides angular velocity in radians/sec for PhysicsEngine."""
        return math.radians(self.angular_v)

    @angular_velocity.setter
    def angular_velocity(self, rad_per_sec):
        """Converts radians/sec back to degrees/sec when updated."""
        self.angular_v = math.degrees(rad_per_sec)

    def update(self, dt, everyone):
        if dt < 0.016:
            dt = 0.01666

        # update velocity
        self.velocity += self.physics.change_linear_velocity(self.acceleration, dt)
        if self.velocity.length() < 0.1:
            self.velocity = Vector2(0, 0)

        # collisions instantly change velocity and spin
        for individual in everyone:
            if individual is not self:
                overlap_offset = self.physics.mask_collision(
                    self.rotated_surf,
                    individual.rotated_surf,
                    (self.rotated_rect.topleft, individual.rotated_rect.topleft),
                )
                if overlap_offset:
                    # 1. Convert local mask overlap into a world-space contact point
                    contact_point = Vector2(self.rotated_rect.topleft) + Vector2(overlap_offset)

                    # 2. Resolve off-center hit (handles both linear push and spin from impact)
                    self.velocity, new_ang_vel_rad = self.physics.resolve_off_center(
                        self, individual, contact_point
                    )
                    self.angular_velocity = new_ang_vel_rad

                    # 3. Resolve direct spin-to-spin transfer
                    self.angular_velocity = self.physics.resolve_rotational_collision(
                        self, individual
                    )

        # update actual positions
        self.position += self.physics.update_position(self.velocity, dt)
        self.angular_p += self.physics.update_angle(self.angular_v, dt)
        self.angular_p %= 360

        # update appearance of rotation
        self.rect.center = self.position
        self.rotated_surf = pg.transform.rotate(self.surf, self.angular_p)
        self.rotated_rect = self.rotated_surf.get_rect(center=self.rect.center)
