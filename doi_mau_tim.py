# Doi phan long xanh duong cua con cu sang tim theo hinh mau. Mat, ma hong, mo, chan giu nguyen.
import bpy, numpy as np
XS = [0, 40, 75, 110, 140, 165, 200, 255]
RAMP = {
 'than':  [(38,18,62),(72,40,112),(104,66,150),(138,93,188),(161,116,209),(172,129,221),(196,160,239),(240,228,255)],
 'nhat':  [(48,28,82),(88,56,136),(132,97,182),(168,134,216),(196,166,240),(208,180,246),(222,197,252),(246,238,255)],
}
def lerp(L, k):
    c = np.array(RAMP[k]) / 255
    return np.stack([np.interp(L, XS, c[:, i]) for i in range(3)], -1)
def recolor(a, part):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); c = mx - a.min(-1)
    lo, hi = {'3': (.55, .7), '9': (.55, .7), '0': (.13, .2)}.get(part, (.06, .14))
    w = np.clip((b - r - .04) / .08, 0, 1) * np.clip((b - g + .02) / .05, 0, 1) * np.clip((c / np.maximum(mx, 1e-3) - lo) / (hi - lo), 0, 1)
    if part == '2': w = np.maximum(w, np.clip((g - r + .02) / .06, 0, 1) * np.clip((c - .05) / .08, 0, 1))
    L = (r * .299 + g * .587 + b * .114) * 255
    t = lerp(L, 'nhat' if part in ('6', '7') else 'than')
    if part == '4':   # bung nhat mau hon than: xanh ngả cyan
        k = (np.clip((g / np.maximum(b, 1e-3) - .60) / .05, 0, 1) * np.clip((L - 70) / 30, 0, 1))[..., None]
        t = t * (1 - k) + lerp(L, 'nhat') * k
    return a * (1 - w[..., None]) + t * w[..., None]
def run():
    todo = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or not (o.parent and o.parent.name.startswith('new')): continue
        for m in o.data.materials:
            for n in (m.node_tree.nodes if m and m.node_tree else []):
                if n.type == 'TEX_IMAGE' and n.image and 'tripo_part_' in n.image.name and not n.image.name.endswith('_tim'): todo.append(n)
    if not todo: return print('KQ: khong co gi de doi')
    bpy.ops.ed.undo_push(message='Truoc khi doi mau cu')
    for n in todo:
        im = n.image; W, H = im.size
        px = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(px); px = px.reshape(H, W, 4)
        part = im.name.split('tripo_part_')[1].split('_')[0]
        px[..., :3] = recolor(px[..., :3], part)
        new = bpy.data.images.new(im.name.replace('.jpg', '') + '_tim', W, H, alpha=False)
        new.colorspace_settings.name = 'sRGB'
        new.pixels.foreach_set(px.astype('f4').ravel()); new.update(); new.pack()
        n.image = new
    bpy.ops.ed.undo_push(message='Doi mau cu tim')
    print('KQ: XONG', len(todo), 'anh')
run()
