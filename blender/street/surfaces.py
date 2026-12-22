"""Seamless grey wear maps for the stall, tinted by its colours in the web scene. Run: blender -b --factory-startup -P surfaces.py"""
import bpy, os, numpy as np
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../web/public/street')); S = 512; rng = np.random.default_rng(4)
def noise(fx, fy, p=1.6):
    """Repeating noise. Bigger fx or fy means finer detail that way."""
    k = np.fft.fftfreq(S) * S; X, Y = np.meshgrid(k, k); a = 1 / (1 + (X / fx) ** 2 + (Y / fy) ** 2) ** p; a[0, 0] = 0
    n = np.fft.ifft2(np.fft.fft2(rng.normal(size=(S, S))) * a).real; return (n - n.mean()) / n.std()
def save(v, name):
    v = np.clip(v, 0, 1); im = bpy.data.images.new(name, S, S, float_buffer=True, is_data=True); im.pixels.foreach_set(np.dstack([v, v, v, np.ones_like(v)]).astype(np.float32).ravel()); st = bpy.context.scene.render.image_settings; st.file_format = 'WEBP'; st.quality = 85; st.color_mode = 'RGB'
    bpy.context.scene.view_settings.view_transform = 'Raw'; im.save_render(f'{OUT}/{name}.webp')
y = np.arange(S)[:, None] / S; seam = np.minimum((y * 4) % 1, 1 - (y * 4) % 1); plank = np.repeat(rng.uniform(-.07, .07, 4), S // 4)[:, None]
grain = noise(2.5, 60, 1.1); rings = np.sin(noise(1.2, 5) * 5 + noise(3, 40) * .8)
save(.76 + plank + grain * .075 + rings * .06 - (noise(9, 9) > 2.1) * .2 - np.clip(1 - seam / .02, 0, 1) * .5, 'wood')
chips = np.clip((noise(22, 22, 1.2) - 1.75) * 5, 0, 1); streaks = np.clip(noise(26, 1.6, 1.3) - .5, 0, 2)
save(.86 + noise(4, 4) * .05 + noise(70, 70, .9) * .025 - chips * .42 - streaks * .1, 'paint')
