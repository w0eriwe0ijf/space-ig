# this file will contain a physics engine class
# the class will calculate physical behaviour of objects
from pygame.math import *
import pygame as pg

class PhysicsEngine:
    def __init__(self):
        pass

    # collision handling -----------------------------------------------------------------------------------------------
    # mask collision is just check collision
    @staticmethod
    def mask_collision(A: pg.Surface, B: pg.Surface, locations: tuple[tuple, tuple]):
        # pass in self.rotated_surf and a tuple containg the locations of the rects
        # uses pygame.mask for better collision between rotated objects
        A_mask = pg.mask.from_surface(A)
        B_mask = pg.mask.from_surface(B)
        distance = tuple(x - y for x, y in zip(locations[1], locations[0]))
        collisions = A_mask.overlap(B_mask, distance)
        return collisions

    # linear collision, transfer linear momentum
    # restitution is the total energy that remains in the system
    # since restitution = 0.8, 80% of all energy remains as linear motion energy
    @staticmethod
    def resolve_linear_collision(A, B):
        """Resolves elastic collision between two objects in-place."""
        # Ensure vectors
        vel_A = pg.math.Vector2(A.velocity)
        vel_B = pg.math.Vector2(B.velocity)

        # Collision normal (from A to B)
        center_A = pg.math.Vector2(A.rect.center)
        center_B = pg.math.Vector2(B.rect.center)

        normal = center_B - center_A
        if normal.length_squared() == 0:
            normal = pg.math.Vector2(1, 0)
        normal = normal.normalize()

        # Relative velocity
        vel_rel = vel_B - vel_A
        vel_along_normal = vel_rel.dot(normal)

        # Skip if already moving apart
        if vel_along_normal > 0:
            return A.velocity

        # Coefficient of restitution (1.0 = perfectly elastic)
        e = 0.8

        # Impulse scalar
        impulse_scalar = -(1 + e) * vel_along_normal
        impulse_scalar /= (1.0 / A.mass + 1.0 / B.mass)

        # Apply impulse
        impulse = normal * impulse_scalar
        return A.velocity - (impulse / A.mass)

    # linear to rotational motion
    # the remaining 20% (or less) is going into rotational energy
    # you may also have 15% of energy going into rotation, while the remaining 5% is heat or deformation
    # let's not consider heat and deformation for now
    @staticmethod
    def resolve_off_center(A, B, contact_point):
        """
        Calculates new linear and angular velocities for object A after an off-center hit.
        contact_point: Vector2 or tuple of the world-space collision point.
        Returns: (new_velocity_A, new_angular_velocity_A)
        """
        vel_A = pg.math.Vector2(A.velocity)
        vel_B = pg.math.Vector2(B.velocity)
        contact = pg.math.Vector2(contact_point)

        # Collision normal (from A to B)
        center_A = pg.math.Vector2(A.rect.center)
        center_B = pg.math.Vector2(B.rect.center)
        normal = center_B - center_A
        if normal.length_squared() == 0:
            normal = pg.math.Vector2(1, 0)
        normal = normal.normalize()

        # Lever arms from centers to contact point
        r_A = contact - center_A
        r_B = contact - center_B

        # Velocity at the exact contact point includes both linear motion and spin
        # In 2D, tangential velocity from spin is (-w * r.y, w * r.x)
        rot_vel_A = pg.math.Vector2(-A.angular_velocity * r_A.y, A.angular_velocity * r_A.x)
        rot_vel_B = pg.math.Vector2(-B.angular_velocity * r_B.y, B.angular_velocity * r_B.x)

        vel_rel = (vel_B + rot_vel_B) - (vel_A + rot_vel_A)
        vel_along_normal = vel_rel.dot(normal)

        # Skip if already moving apart
        if vel_along_normal > 0:
            return A.velocity, A.angular_velocity

        e = 0.8

        # Cross products (2D scalar cross product: r.x * n.y - r.y * n.x)
        r_A_cross_n = r_A.cross(normal)
        r_B_cross_n = r_B.cross(normal)

        # Denominator accounts for mass AND resistance to rotation (MoI)
        inv_mass_sum = (1.0 / A.mass) + (1.0 / B.mass) + \
                       (r_A_cross_n ** 2) / A.MoI + (r_B_cross_n ** 2) / B.MoI

        impulse_scalar = -(1 + e) * vel_along_normal / inv_mass_sum
        impulse = normal * impulse_scalar

        # Update linear velocity and angular velocity for A
        new_vel_A = vel_A - (impulse / A.mass)
        new_ang_vel_A = A.angular_velocity - (r_A.cross(impulse) / A.MoI)

        return new_vel_A, new_ang_vel_A


    # rotational to rotational motion
    # the object that is hit will receive some rotational motion in the opposite direction
    # for now, assume square shape, so moment of inertia (resistance to rotation) is mass * (side_length^2) / 6
    @staticmethod
    def resolve_rotational_collision(A, B):
        """
        Transfers angular momentum between two spinning objects.
        Assumes A and B have .MoI and .angular_velocity attributes.
        Returns: new_angular_velocity_A
        """
        # Relative angular velocity
        # Note: When two objects touch and spin, they push each other in opposite rotational directions
        w_A = A.angular_velocity
        w_B = B.angular_velocity

        # Combined angular velocity approaching the contact surface
        rel_w = w_A + w_B

        # Skip if spinning in compatible directions without friction/clash
        if rel_w == 0:
            return w_A

        e = 0.8 # Restitution (energy kept in rotation)

        # Angular impulse scalar using Moments of Inertia (MoI)
        angular_impulse = -(1 + e) * rel_w / ((1.0 / A.MoI) + (1.0 / B.MoI))

        # Apply impulse to A (reverses/reduces spin based on B's resistance)
        new_w_A = w_A + (angular_impulse / A.MoI)
        return new_w_A


    # kinematics handling ----------------------------------------------------------------------------------------------
    # linear
    @staticmethod
    # force is (magnitude, direction)
    def current_accel(force, mass):
        return force / mass

    @staticmethod
    def change_linear_velocity(acceleration: Vector2, time):
        # update acceleration according to the force supplied
        # changes only the position, velocity, and acceleration
        return acceleration * time

    @staticmethod
    def update_position(velocity, time):
        """Safely updates position based on velocity and delta time."""
        vel_vec = pg.math.Vector2(velocity)
        return vel_vec * time


    # rotational
    @staticmethod # calculates torque and angular acceleration
    def current_angular_accel(rota_obj, force: Vector2, point_of_force: Vector2):
        # the lever should be the vector difference between rota_obj.center and point of force
        lever = rota_obj.rect.center - point_of_force
        return force.cross(lever)/rota_obj.MoI

    @staticmethod
    def change_rota_velocity(angular_a, time):
        return angular_a * time

    @staticmethod
    def update_angle(angular_v, time):
        return angular_v * time
