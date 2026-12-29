"""stack pictures: blender --background --python sheet.py -- out.png a.png b.png ..."""
import bpy, sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from px import save_png
a = sys.argv[sys.argv.index('--') + 1:]; ims = []
for f in a[1:]: i = bpy.data.images.load(os.path.abspath(f)); w, h = i.size; b = np.empty(w * h * 4, 'f'); i.pixels.foreach_get(b); ims.append(b.reshape(h, w, 4)[::-1, :, :3])
W = max(i.shape[1] for i in ims); ims = [np.pad(i, ((0, 0), (0, W - i.shape[1]), (0, 0))) for i in ims]; save_png(a[0], np.concatenate(ims, 0)[::2, ::2] if len(ims) > 3 else np.concatenate(ims, 0))
