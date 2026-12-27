import bpy, sys, os, time
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if len(argv) > 0 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview.png")
rx = int(argv[1]) if len(argv) > 1 else 1400
ry = int(argv[2]) if len(argv) > 2 else 1000
spp = int(argv[3]) if len(argv) > 3 else 32

scene = bpy.context.scene
scene.render.resolution_x = rx
scene.render.resolution_y = ry
scene.render.resolution_percentage = 100
scene.cycles.samples = spp
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    print('denoiser', e)
scene.cycles.device = 'GPU'
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type != 'CPU')
    print('DEVICES', [(d.name, d.type, d.use) for d in prefs.devices])
except Exception as e:
    print('GPU ERR', e)
    scene.cycles.device = 'CPU'
scene.render.filepath = out
scene.render.image_settings.file_format = 'PNG'
t = time.time()
bpy.ops.render.render(write_still=True)
print('RENDER_DONE', out, '%.1fs' % (time.time() - t), os.path.getsize(out) if os.path.exists(out) else 'missing')
