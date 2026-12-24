# xuat video trung no: 1 ban nen trong suot, 1 ban nen tron. Khong luu gi vao file blend
import bpy,time
D_='/Users/vunguyen/Desktop/'
def quay():
    try:
        s=bpy.context.scene;r=s.render;r.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;t=time.time()
        r.image_settings.file_format='FFMPEG';f=r.ffmpeg;f.format='QUICKTIME';f.codec='QTRLE';f.audio_codec='NONE';r.image_settings.color_mode='RGBA';r.use_file_extension=False
        r.filepath=D_+'egg-hatching-nen-trong.mov';bpy.ops.render.render(animation=True)
        s.use_nodes=True;T=s.node_tree;T.nodes.clear();a=T.nodes.new('CompositorNodeRLayers');b=T.nodes.new('CompositorNodeAlphaOver');c=T.nodes.new('CompositorNodeComposite');b.inputs[1].default_value=(.515,.672,.552,1);T.links.new(a.outputs['Image'],b.inputs[2]);T.links.new(b.outputs[0],c.inputs[0])
        r.image_settings.color_mode='RGB';f.format='MPEG4';f.codec='H264';f.constant_rate_factor='HIGH';f.ffmpeg_preset='GOOD'
        r.filepath=D_+'egg-hatching.mp4';bpy.ops.render.render(animation=True);print('XONG',time.time()-t)
        bpy.ops.wm.open_mainfile(filepath=D_+'egg-hatching.blend')
    except Exception as e:
        import traceback;open(D_+'cu_loi.txt','w').write(traceback.format_exc())
bpy.app.timers.register(quay,first_interval=1.)
