"""Run by shrink-models.mjs inside Blender: every picture in a folder as WebP, full size and half size (_s).
Prints how close each full-size copy is to its original, in dB."""
import bpy, os, sys, numpy as np
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
QUALITY = dict(skin=88, cloth=86, skin_n=88, cloth_n=88, skin_r=80, cloth_r=80, hair=88)

def read(path):
    im = bpy.data.images.load(path); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)
def write(path, a, quality, alpha):
    h, w = a.shape[:2]; im = bpy.data.images.new('w', w, h, alpha=alpha); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
    im.pixels.foreach_set(a.astype(np.float32).ravel()); im.file_format = 'WEBP'; im.filepath_raw = path; im.save(quality=quality); bpy.data.images.remove(im)
def half(a, alpha):
    q = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 4); m = q.mean((1, 3))
    if alpha:   # clear pixels must not darken the edges of the hair
        w = q[..., 3:] + 1e-4; m[..., :3] = (q[..., :3] * w).sum((1, 3)) / w.sum((1, 3))
    return m

for f in sorted(os.listdir(src)):
    name, ext = os.path.splitext(f); kind = name.split('.')[1]; alpha = ext == '.png'; a = read(os.path.join(src, f)); to = os.path.join(out, name)
    write(to + '.webp', a, QUALITY[kind], alpha); write(to + '_s.webp', half(a, alpha), QUALITY[kind], alpha)
    b = read(to + '.webp'); seen = a[..., 3] > .3 if alpha else np.ones(a.shape[:2], bool); e = ((a - b)[seen][:, :3] ** 2).mean()
    print('PICTURE', name, os.path.getsize(os.path.join(src, f)) // 1024, '->', os.path.getsize(to + '.webp') // 1024, 'and', os.path.getsize(to + '_s.webp') // 1024, 'KB', round(float(-10 * np.log10(e + 1e-12)), 1), 'dB', flush=True)
