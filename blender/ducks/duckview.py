"""duckview.py: one duck from four sides, to check the model"""
import os, sys, math
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "checkpoint")]; import kit3d as kit
kit.setup(view="Standard", look=None, bloom=0, motion_blur=0)
import props as pr
col = pr.duck(pr.duck_mats()); ds = list(col.objects)
for i, (d, yaw, x, z) in enumerate(((0, -90, -.6, .55), (0, -45, .6, .55), (0, 0, -.6, -.6), (1, -45, .6, -.6), (2, -45, .6, -1.7), (0, 90, -.6, -1.7))): o = pr.link(bpy.data.objects.new("D%d" % i, ds[d].data)); o.location = (x, 0, z); o.rotation_euler = (0, 0, math.radians(yaw))
pr.slab((0, 1.5, 0), (6, .1, 6), pr.plain("Bg", "#2E7FB5")); kit.camera((0, -5, .6), look_at=(0, 0, -.25), lens=55); sd = bpy.data.lights.new("S", "SUN"); sd.energy = 3.2; so = pr.link(bpy.data.objects.new("S", sd)); so.rotation_euler = Vector((-2.9, -3.9, 5.2)).to_track_quat("Z", "Y").to_euler()
w = bpy.context.scene.world or bpy.data.worlds.new("W"); bpy.context.scene.world = w; kit.world("#BFDDF5")
