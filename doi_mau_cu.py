# Doi phan long xanh duong cua con cu sang xanh ngoc. Mat, ma hong, mo, chan giu nguyen.
import bpy, numpy as np
# do sang goc (0-255) -> mau xanh ngoc (sRGB)
RAMP = {
 'than':   ([0, 40, 75, 110, 140, 165, 200, 255], [(0,22,25),(0,66,69),(0,116,117),(14,160,160),(42,195,193),(84,221,219),(150,244,242),(232,255,254)]),
 'chanmay':([0, 40, 75, 110, 140, 165, 200, 255], [(0,30,32),(0,92,94),(18,152,151),(66,204,201),(108,232,229),(140,245,242),(178,252,249),(240,255,254)]),
}
def recolor(a, kind, full, lo, hi):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1); c = mx - mn
    # muc do "xanh duong" cua tung diem anh
    w = np.clip((b - r - .04) / .08, 0, 1) * np.clip((b - g + .02) / .05, 0, 1) * np.clip((c / np.maximum(mx, 1e-3) - lo) / (hi - lo), 0, 1)
    if full: w = np.maximum(w, np.clip((g - r + .02) / .06, 0, 1) * np.clip((c - .05) / .08, 0, 1))
    L = (r * .299 + g * .587 + b * .114) * 255
    xs, cs = RAMP[kind]; cs = np.array(cs) / 255
    t = np.stack([np.interp(L, xs, cs[:, k]) for k in range(3)], -1)
    return a * (1 - w[..., None]) + t * w[..., None]
def run():
    todo = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or not (o.parent and o.parent.name.startswith('new')): continue
        for m in o.data.materials:
            for n in (m.node_tree.nodes if m and m.node_tree else []):
                if n.type == 'TEX_IMAGE' and n.image and 'tripo_part_' in n.image.name and '_xanhngoc' not in n.image.name: todo.append(n)
    if not todo: return print('KQ: khong co gi de doi')
    bpy.ops.ed.undo_push(message='Truoc khi doi mau cu')
    for n in todo:
        im = n.image; W, H = im.size
        px = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(px); px = px.reshape(H, W, 4)
        part = im.name.split('tripo_part_')[1].split('_')[0]
        px[..., :3] = recolor(px[..., :3], 'chanmay' if part in ('6', '7') else 'than', part == '2',
                              *{'3': (.55, .7), '9': (.55, .7), '0': (.13, .2)}.get(part, (.06, .14)))
        new = bpy.data.images.new(im.name.replace('.jpg', '') + '_xanhngoc', W, H, alpha=False)
        new.colorspace_settings.name = 'sRGB'
        new.pixels.foreach_set(px.astype('f4').ravel()); new.update(); new.pack()
        n.image = new
    bpy.ops.ed.undo_push(message='Doi mau cu xanh ngoc')
    print('KQ: XONG', len(todo), 'anh')
run()
