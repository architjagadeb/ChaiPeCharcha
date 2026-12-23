"""Quick pictures of a city from the auto: blender -b --factory-startup -P look.py -- delhi out_folder [samples] [y or y:turn left ...]"""
import sys, os, time, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cities'))
from kit import *; import kit
def world(c):
    bpy.ops.wm.read_factory_settings(use_empty=True); m._cache.clear(); group.clear(); people.RIG.clear(); R.seed(7); street.MODE = 'night'
    w = bpy.data.worlds.new('w'); sc = bpy.context.scene; sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*c.SKY[0], 1); b.inputs[1].default_value = c.SKY[1]
    if c.SUN: to, power, col, size = c.SUN; o, d = street.light('SUN', (0, 0, 9), power, col); d.angle = size; o.rotation_euler = (-to).to_track_quat('-Z', 'Y').to_euler()
    c.build(); finish(); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = getattr(c, 'LOOK', 'None'); sc.view_settings.exposure = c.EXPOSURE; return sc
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; t0 = time.time(); c = importlib.import_module(a[0]); sc = world(c); print('LOOK built', round(time.time() - t0), {k: sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in v) for k, v in group.items()}, flush=True)
    street.camera(); cam = sc.camera; street.cycles(int(a[2]) if len(a) > 2 else 24); cam.data.angle = math.radians(56); cam.data.clip_end = 900; sc.render.resolution_x, sc.render.resolution_y = 1100, 600
    for y, yaw in ([(*map(float, q.split(':')), 0.)[:2] for q in a[3:]] or ((-60, 0), (-25, 0), (0, 0))): cam.location = (-1.16, y, 1.62 + (c.fall(y) if hasattr(c, 'fall') else 0)); cam.rotation_euler = (pi / 2 + .06, 0, yaw); sc.render.filepath = f'{a[1]}/{a[0]}_{y:.0f}{'_l' if yaw else ''}.png'; bpy.ops.render.render(write_still=True); print('LOOK', y, round(time.time() - t0), flush=True)
