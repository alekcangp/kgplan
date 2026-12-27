"""Build the 3D territory map (14 x 10 m, banner 280 x 200 cm) from the reference photo."""
import bpy, bmesh, math, random, os, sys, time
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from map_lib import *

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.dirname(SCRIPT_DIR)
REF_IMG = os.path.join(SRC_DIR, "image_7cf206fe.jpg")
BLEND_OUT = os.path.join(SCRIPT_DIR, "map.blend")
T0 = time.time()

# ============================================================ cleanup
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
for blk in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.images,
            bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
    for d in list(blk):
        try:
            blk.remove(d)
        except Exception:
            pass

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

def new_coll(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

C_GND = new_coll('01_Ground')
C_ROAD = new_coll('02_Roads')
C_BLD = new_coll('03_Buildings')
C_SPORT = new_coll('04_Sport')
C_TEMPLE = new_coll('05_Temple_Garden')
C_VEG = new_coll('06_Vegetation')
C_CAR = new_coll('07_Vehicles')
C_LIGHT = new_coll('08_Light_Camera')

# ============================================================ materials
mat_simple('curb', (0.60, 0.60, 0.58), rough=0.8)
mat_noise('grass_ground', (0.050, 0.095, 0.030), (0.155, 0.205, 0.062), scale=1.4, detail=9, rough=0.95, bump=0.35, bump_scale=2.5, ramp=(0.32, 0.72))
mat_noise('asphalt', (0.075, 0.078, 0.085), (0.150, 0.150, 0.155), scale=7, detail=10, rough=0.9, bump=0.22, bump_scale=40)
mat_noise('asphalt_apron', (0.150, 0.150, 0.150), (0.235, 0.235, 0.230), scale=5, detail=10, rough=0.9, bump=0.18, bump_scale=40)
mat_noise('gravel', (0.30, 0.265, 0.22), (0.42, 0.38, 0.31), scale=14, detail=10, rough=0.95, bump=0.4, bump_scale=45)
mat_noise('dirt', (0.29, 0.24, 0.17), (0.41, 0.35, 0.26), scale=10, detail=9, rough=0.95, bump=0.3, bump_scale=30)
mat_noise('paving', (0.46, 0.45, 0.42), (0.58, 0.57, 0.53), scale=22, detail=8, rough=0.88, bump=0.2, bump_scale=35)
mat_ribbed('roof_silver_x', (0.46, 0.50, 0.55), metal=0.85, rough=0.36, period=0.024, axis='X')
mat_ribbed('roof_silver_y', (0.46, 0.50, 0.55), metal=0.85, rough=0.36, period=0.024, axis='Y')
mat_ribbed('roof_white_x', (0.72, 0.74, 0.76), metal=0.5, rough=0.42, period=0.022, axis='X')
mat_ribbed('roof_white_y', (0.72, 0.74, 0.76), metal=0.5, rough=0.42, period=0.022, axis='Y')
mat_ribbed('roof_red_x', (0.55, 0.095, 0.050), metal=0.35, rough=0.42, period=0.030, strength=0.4, axis='X')
mat_ribbed('roof_red_y', (0.55, 0.095, 0.050), metal=0.35, rough=0.42, period=0.030, strength=0.4, axis='Y')
mat_ribbed('roof_dgreen_x', (0.022, 0.150, 0.070), metal=0.3, rough=0.45, period=0.030, strength=0.35, axis='X')
mat_ribbed('roof_dgreen_y', (0.022, 0.150, 0.070), metal=0.3, rough=0.45, period=0.030, strength=0.35, axis='Y')
mat_ribbed('roof_graphite_x', (0.055, 0.060, 0.068), metal=0.55, rough=0.5, period=0.030, strength=0.4, axis='X')
mat_ribbed('roof_graphite_y', (0.055, 0.060, 0.068), metal=0.55, rough=0.5, period=0.030, strength=0.4, axis='Y')
mat_ribbed('roof_bluegrey_x', (0.36, 0.44, 0.51), metal=0.8, rough=0.36, period=0.040, strength=0.45, axis='X')
mat_ribbed('roof_bluegrey_y', (0.36, 0.44, 0.51), metal=0.8, rough=0.36, period=0.040, strength=0.45, axis='Y')
mat_ribbed('roof_brown_x', (0.22, 0.125, 0.075), metal=0.2, rough=0.6, period=0.035, axis='X')
mat_ribbed('roof_brown_y', (0.22, 0.125, 0.075), metal=0.2, rough=0.6, period=0.035, axis='Y')
mat_noise('roof_stage', (0.38, 0.14, 0.085), (0.50, 0.20, 0.12), scale=18, detail=5, rough=0.5, metal=0.2)
mat_noise('wall_cream', (0.74, 0.70, 0.62), (0.86, 0.83, 0.75), scale=3, detail=4, rough=0.9, bump=0.06, bump_scale=6)
mat_noise('wall_white', (0.82, 0.81, 0.78), (0.92, 0.91, 0.88), scale=3, detail=4, rough=0.9, bump=0.05, bump_scale=6)
mat_noise('wall_grey', (0.56, 0.56, 0.54), (0.70, 0.70, 0.68), scale=3, detail=4, rough=0.9, bump=0.06, bump_scale=6)
mat_noise('wall_brick', (0.38, 0.13, 0.08), (0.52, 0.20, 0.12), scale=20, detail=5, rough=0.85, bump=0.3, bump_scale=35)
mat_simple('glass', (0.020, 0.036, 0.055), rough=0.08, metal=0.4, spec=0.8)
mat_simple('frame_white', (0.86, 0.86, 0.83), rough=0.5)
mat_simple('gold', (0.98, 0.66, 0.16), rough=0.16, metal=1.0)
mat_simple('metal_grey', (0.30, 0.31, 0.32), rough=0.4, metal=0.8)
mat_simple('rim_orange', (0.72, 0.20, 0.05), rough=0.4, metal=0.5)
mat_simple('court_border', (0.050, 0.11, 0.145), rough=0.75)
mat_noise('court_red', (0.36, 0.095, 0.065), (0.46, 0.145, 0.10), scale=25, detail=8, rough=0.82, bump=0.15, bump_scale=50)
mat_simple('court_blue', (0.060, 0.225, 0.42), rough=0.65)
mat_simple('line_white', (0.89, 0.89, 0.87), rough=0.6)
mat_noise('grass_pitch', (0.045, 0.165, 0.035), (0.085, 0.245, 0.055), scale=22, detail=8, rough=0.9, bump=0.2, bump_scale=50)
mat_noise('grass_pitch2', (0.040, 0.155, 0.030), (0.080, 0.230, 0.050), scale=26, detail=8, rough=0.9, bump=0.2, bump_scale=55)
mat_noise('grass_oval', (0.085, 0.155, 0.050), (0.175, 0.235, 0.085), scale=1.9, detail=9, rough=0.95, bump=0.18, bump_scale=3)
mat_noise('grass_worn', (0.17, 0.21, 0.095), (0.30, 0.26, 0.14), scale=7, detail=8, rough=0.95, bump=0.12, bump_scale=20)
mat_planks('wood_deck', (0.28, 0.165, 0.085), (0.50, 0.33, 0.17), period=0.04, axis='X')
mat_simple('wood_post', (0.25, 0.16, 0.09), rough=0.7)
mat_noise('sand', (0.62, 0.52, 0.35), (0.75, 0.66, 0.47), scale=25, detail=8, rough=0.95, bump=0.25, bump_scale=60)
mat_noise('soil', (0.060, 0.040, 0.026), (0.115, 0.078, 0.048), scale=6, detail=9, rough=0.95, bump=0.45, bump_scale=25)
mat_noise('crop_green', (0.055, 0.14, 0.035), (0.11, 0.235, 0.055), scale=35, detail=8, rough=0.85, bump=0.4, bump_scale=70)
mat_simple('net', (0.90, 0.90, 0.88), rough=0.8, alpha=0.38)
mat_simple('battery_black', (0.010, 0.010, 0.012), rough=0.35, metal=0.45, spec=0.6)
mat_simple('battery_copper', (0.82, 0.36, 0.10), rough=0.20, metal=1.0)
mat_simple('battery_contact', (0.85, 0.78, 0.62), rough=0.3, metal=1.0)
mat_simple('fence_dark', (0.045, 0.055, 0.07), rough=0.5, metal=0.6)
mat_simple('fence_green', (0.06, 0.16, 0.09), rough=0.5, metal=0.4)
mat_noise('trunk', (0.085, 0.058, 0.038), (0.155, 0.105, 0.068), scale=22, detail=6, rough=0.9, bump=0.35, bump_scale=40, ramp=(0.35, 0.65))
mat_noise('fol_dark', (0.018, 0.060, 0.016), (0.042, 0.098, 0.026), scale=7, detail=8, rough=0.85, bump=0.4, bump_scale=30, ramp=(0.32, 0.68))
mat_noise('fol_mid', (0.032, 0.095, 0.022), (0.075, 0.160, 0.038), scale=7, detail=8, rough=0.85, bump=0.4, bump_scale=30, ramp=(0.32, 0.68))
mat_noise('fol_light', (0.070, 0.150, 0.034), (0.135, 0.215, 0.055), scale=7, detail=8, rough=0.85, bump=0.4, bump_scale=30, ramp=(0.32, 0.68))
mat_noise('fol_conifer', (0.016, 0.058, 0.024), (0.034, 0.092, 0.036), scale=18, detail=6, rough=0.88, bump=0.4, bump_scale=45)
mat_simple('carpaint_white', (0.72, 0.72, 0.72), rough=0.25, metal=0.25)
mat_simple('carpaint_silver', (0.46, 0.48, 0.50), rough=0.30, metal=0.85)
mat_simple('carpaint_black', (0.016, 0.016, 0.018), rough=0.25, metal=0.5)
mat_simple('carpaint_blue', (0.028, 0.075, 0.25), rough=0.25, metal=0.5)
mat_simple('carpaint_red', (0.36, 0.028, 0.022), rough=0.28, metal=0.4)
mat_simple('carpaint_yellow', (0.62, 0.44, 0.06), rough=0.30, metal=0.4)
mat_simple('car_glass', (0.02, 0.032, 0.042), rough=0.06, metal=0.6)
mat_simple('tire', (0.014, 0.014, 0.015), rough=0.9)
mat_simple('car_trim', (0.05, 0.05, 0.055), rough=0.5)
mat_simple('flower_pink', (0.72, 0.22, 0.38), rough=0.7)
mat_simple('flower_yellow', (0.85, 0.68, 0.10), rough=0.7)
mat_simple('flower_red', (0.70, 0.09, 0.07), rough=0.7)
mat_simple('flower_white', (0.88, 0.87, 0.82), rough=0.7)
mat_simple('slide_blue', (0.08, 0.30, 0.62), rough=0.4)
mat_simple('slide_red', (0.62, 0.10, 0.08), rough=0.45)

print('materials:', len(MATS), '%.1fs' % (time.time() - T0))

# ============================================================ ground (only 3D, no photo underlay)
def build_ground():
    mb = MB('Ground_Grass')
    flat_poly(mb, [(-12.2, -10.2), (12.2, -10.2), (12.2, 10.2), (-12.2, 10.2)], -0.014, 'grass_ground')
    realize(mb, C_GND)

build_ground()

# ============================================================ roads
def build_roads():
    # ---- dirt tracks (below asphalt)
    mb = MB('DirtTracks')
    dirt = [
        ([(0.0, 0.672), (0.04, 0.682), (0.075, 0.668), (0.105, 0.648), (0.135, 0.628), (0.165, 0.612), (0.183, 0.596), (0.190, 0.565), (0.188, 0.50), (0.186, 0.45)], 0.085),
        ([(0.186, 0.45), (0.186, 0.50), (0.190, 0.56), (0.180, 0.60), (0.178, 0.63), (0.182, 0.68), (0.184, 0.73), (0.186, 0.775), (0.198, 0.805), (0.222, 0.83), (0.252, 0.86), (0.272, 0.895), (0.285, 0.93), (0.31, 0.95), (0.35, 0.95), (0.40, 0.94), (0.45, 0.93), (0.50, 0.92), (0.55, 0.913), (0.60, 0.908), (0.64, 0.92), (0.68, 0.938)], 0.085),
        ([(0.075, 0.045), (0.085, 0.075), (0.100, 0.12), (0.112, 0.18), (0.122, 0.25), (0.128, 0.32), (0.128, 0.39), (0.14, 0.43), (0.165, 0.445), (0.186, 0.45)], 0.075),
        ([(0.52, 0.918), (0.57, 0.908), (0.61, 0.903), (0.66, 0.918), (0.71, 0.934), (0.76, 0.93), (0.80, 0.915), (0.84, 0.895), (0.87, 0.885), (0.897, 0.868)], 0.075),
        ([(0.915, 0.628), (0.917, 0.70), (0.917, 0.80), (0.915, 0.868), (0.917, 0.94), (0.92, 1.0)], 0.085),
        ([(0.0, 0.49), (0.03, 0.495), (0.055, 0.52), (0.07, 0.56)], 0.06),
    ]
    for pts, w in dirt:
        strip(mb, pts, w, 0.006, 'dirt')
    realize(mb, C_ROAD)

    # ---- gravel areas
    mb = MB('Gravel')
    flat_rect(mb, 0.185, 0.185, 0.290, 0.448, 0.012, 'gravel')     # parking + apron
    strip(mb, [(0.256, 0.047), (0.262, 0.10), (0.26, 0.14), (0.252, 0.185)], 0.11, 0.011, 'gravel')  # drive from top road
    flat_rect(mb, 0.245, 0.335, 0.29, 0.40, 0.0125, 'gravel')
    realize(mb, C_ROAD)

    # ---- asphalt
    mb = MB('Asphalt')
    strip(mb, [(0.148, 0.000), (0.158, 0.020), (0.178, 0.036), (0.215, 0.045), (0.27, 0.049), (0.33, 0.052),
               (0.40, 0.058), (0.47, 0.066), (0.55, 0.072), (0.63, 0.076), (0.71, 0.077), (0.79, 0.074),
               (0.86, 0.068), (0.91, 0.058), (0.945, 0.047), (1.00, 0.042)], 0.235, 0.015, 'asphalt')
    strip(mb, [(0.332, 0.170), (0.40, 0.171), (0.50, 0.171), (0.60, 0.169), (0.716, 0.166)], 0.165, 0.015, 'asphalt')
    strip(mb, [(0.722, 0.076), (0.720, 0.12), (0.716, 0.166)], 0.135, 0.015, 'asphalt')
    strip(mb, [(0.716, 0.166), (0.729, 0.20), (0.734, 0.25), (0.731, 0.30), (0.722, 0.328)], 0.165, 0.015, 'asphalt')
    strip(mb, [(0.330, 0.052), (0.332, 0.10), (0.332, 0.170), (0.332, 0.24), (0.330, 0.30), (0.330, 0.326)], 0.175, 0.015, 'asphalt')
    strip(mb, [(0.245, 0.343), (0.27, 0.335), (0.33, 0.328), (0.40, 0.328), (0.50, 0.329), (0.60, 0.330),
               (0.68, 0.330), (0.715, 0.328), (0.729, 0.31), (0.732, 0.28), (0.729, 0.22), (0.724, 0.185), (0.722, 0.175)], 0.255, 0.015, 'asphalt')
    realize(mb, C_ROAD)

    mb = MB('AsphaltAprons')
    flat_rect(mb, 0.3155, 0.335, 0.474, 0.4435, 0.015, 'asphalt_apron')   # sports apron
    realize(mb, C_ROAD)

    # ---- light paving: paths in temple territory, sidewalks, plaza
    mb = MB('Paving')
    strip(mb, [(0.7165, 0.343), (0.7165, 0.45), (0.716, 0.565)], 0.20, 0.013, 'paving')
    strip(mb, [(0.487, 0.648), (0.497, 0.643), (0.52, 0.622), (0.55, 0.612), (0.60, 0.608), (0.66, 0.607), (0.695, 0.607)], 0.15, 0.013, 'paving')
    strip(mb, [(0.735, 0.607), (0.80, 0.613), (0.86, 0.621), (0.887, 0.628)], 0.15, 0.013, 'paving')
    strip(mb, [(0.735, 0.622), (0.765, 0.66), (0.80, 0.695), (0.835, 0.735)], 0.13, 0.013, 'paving')
    flat_rect(mb, 0.487, 0.292, 0.686, 0.317, 0.013, 'paving')  # sidewalk in front of main corpus
    # temple terrace
    flat_rect(mb, 0.570, 0.374, 0.690, 0.431, 0.0135, 'paving')
    # path to playground & flowerbed
    strip(mb, [(0.634, 0.512), (0.662, 0.498), (0.70, 0.47), (0.712, 0.44)], 0.10, 0.0125, 'paving')
    strip(mb, [(0.607, 0.48), (0.607, 0.52), (0.63, 0.55), (0.68, 0.567), (0.712, 0.575)], 0.09, 0.0125, 'paving')
    realize(mb, C_ROAD)

    # plaza octagon (r = 0.36 m)
    mb = MB('TemplePlaza')
    pcx, pcy = X(0.7145), Y(0.614)
    pts = [(pcx + 0.36 * math.cos(math.radians(22.5 + 45 * i)), pcy + 0.36 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    flat_poly(mb, pts, 0.0155, 'paving')
    pts2 = [(pcx + 0.39 * math.cos(math.radians(22.5 + 45 * i)), pcy + 0.39 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    flat_poly(mb, pts2, 0.0145, 'curb')
    realize(mb, C_ROAD)

    # ---- curbs along the main street and top road (raised strips)
    mb = MB('Curbs')
    strip_prism(mb, [(0.27, 0.335 - 0.0125), (0.33, 0.328 - 0.0125), (0.50, 0.329 - 0.0125), (0.68, 0.330 - 0.0125), (0.715, 0.328 - 0.0125)], 0.024, 0.012, 0.034, 'curb')
    strip_prism(mb, [(0.27, 0.335 + 0.0125), (0.33, 0.328 + 0.0125), (0.50, 0.329 + 0.0125), (0.68, 0.330 + 0.0125), (0.715, 0.328 + 0.0125)], 0.024, 0.012, 0.034, 'curb')
    strip_prism(mb, [(0.3155, 0.4435 + 0.002), (0.474, 0.4435 + 0.002)], 0.03, 0.012, 0.034, 'curb')
    realize(mb, C_ROAD)

build_roads()
print('roads %.1fs' % (time.time() - T0))

# ============================================================ windows helper
def add_window(mb, x, y, zc, w, h, side, sill=True):
    t = 0.012
    if side == 'S':
        mb.box(x, y - 0.003, zc - h / 2, w, t, h, 'glass')
        if sill:
            mb.box(x, y - 0.005, zc - h / 2 - 0.007, w + 0.010, 0.016, 0.007, 'frame_white')
    elif side == 'N':
        mb.box(x, y + 0.003, zc - h / 2, w, t, h, 'glass')
        if sill:
            mb.box(x, y + 0.005, zc - h / 2 - 0.007, w + 0.010, 0.016, 0.007, 'frame_white')
    elif side == 'W':
        mb.box(x - 0.003, y, zc - h / 2, t, w, h, 'glass')
        if sill:
            mb.box(x - 0.005, y, zc - h / 2 - 0.007, 0.016, w + 0.010, 0.007, 'frame_white')
    else:  # E
        mb.box(x + 0.003, y, zc - h / 2, t, w, h, 'glass')
        if sill:
            mb.box(x + 0.005, y, zc - h / 2 - 0.007, 0.016, w + 0.010, 0.007, 'frame_white')

def uspan(u0, u1, n):
    if n == 1:
        return [(u0 + u1) / 2]
    return [u0 + (u1 - u0) * i / (n - 1) for i in range(n)]

# ============================================================ buildings
Z0 = 0.015

def build_main_corpus():
    mb = MB('MainCorpus')
    blocks = [(0.357, 0.217, 0.483, 0.286, 0.34, 0.20, 0.11),
              (0.483, 0.215, 0.548, 0.288, 0.41, 0.24, 0.15),
              (0.548, 0.217, 0.682, 0.286, 0.34, 0.20, 0.11)]
    for (u0, v0, u1, v1, wh, rh, ins) in blocks:
        cx, cy, sx, sy = R(u0, v0, u1, v1)
        mb.box(cx, cy, Z0, sx, sy, wh, 'wall_cream')
        hip_roof(mb, cx, cy, Z0 + wh, sx + 0.07, sy + 0.07, rh, 'roof_silver_x', axis='x', inset=ins, bottom=True)
        # thin eave fascia
        mb.box(cx, cy, Z0 + wh - 0.010, sx + 0.072, sy + 0.072, 0.011, 'metal_grey')
    # windows: wing A
    ys, yn = Y(0.286), Y(0.217)
    for side, yf in (('S', ys), ('N', yn)):
        for zc in (0.145, 0.255):
            for u in uspan(0.366, 0.474, 9):
                add_window(mb, X(u), yf, zc, 0.030, 0.052, side)
    for side, xf in (('W', X(0.357)), ('E', X(0.682))):
        for zc in (0.145, 0.255):
            for v in (0.238, 0.265):
                add_window(mb, xf, Y(v), zc, 0.030, 0.052, side)
    # wing C
    ysC, ynC = Y(0.286), Y(0.217)
    for side, yf in (('S', ysC), ('N', ynC)):
        for zc in (0.145, 0.255):
            for u in uspan(0.559, 0.672, 9):
                add_window(mb, X(u), yf, zc, 0.030, 0.052, side)
    # central block B
    ysB, ynB = Y(0.288), Y(0.215)
    for side, yf in (('S', ysB), ('N', ynB)):
        for zc in (0.14, 0.255, 0.36):
            for u in uspan(0.492, 0.539, 4):
                add_window(mb, X(u), yf, zc, 0.030, 0.05, side)
    # roof vents on wings
    for u in (0.575, 0.605, 0.640, 0.666):
        mb.box(X(u), Y(0.2515), Z0 + 0.34 + 0.20 - 0.026, 0.030, 0.026, 0.030, 'frame_white')
    for u in (0.385, 0.415, 0.445):
        mb.box(X(u), Y(0.2515), Z0 + 0.34 + 0.20 - 0.024, 0.026, 0.022, 0.026, 'frame_white')

    # --- entrance 1 (green canopy, central block, south)
    cx = X(0.497)
    yfac = Y(0.288)
    cy = yfac - 0.145
    mb.box(cx, cy, Z0 + 0.005, 0.30, 0.24, 0.028, 'paving')       # landing
    mb.box(cx, cy - 0.17, Z0, 0.30, 0.10, 0.034, 'paving')
    mb.box(cx, cy - 0.245, Z0, 0.32, 0.08, 0.020, 'paving')
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            tube(mb, (cx + sx_ * 0.19, cy + sy_ * 0.135, Z0 + 0.03), (cx + sx_ * 0.19, cy + sy_ * 0.135, Z0 + 0.33), 0.010, 0.009, 'metal_grey', seg=8)
    gable_roof(mb, cx, cy - 0.02, Z0 + 0.33, 0.46, 0.36, 0.06, 'roof_dgreen_x', mat_gable='frame_white', axis='x')
    mb.box(cx, yfac - 0.008, Z0 + 0.03, 0.24, 0.016, 0.22, 'glass')
    mb.box(cx, yfac - 0.012, Z0 + 0.02, 0.30, 0.02, 0.26, 'frame_white')

    # --- entrances 2,3 (white flat canopies, right wing south)
    for u in (0.585, 0.625):
        cx = X(u)
        yfac = Y(0.286)
        mb.box(cx, yfac - 0.075, Z0, 0.20, 0.14, 0.022, 'paving')
        mb.box(cx, yfac - 0.15, Z0, 0.16, 0.07, 0.030, 'paving')
        for sx_ in (-1, 1):
            tube(mb, (cx + sx_ * 0.085, yfac - 0.125, Z0 + 0.02), (cx + sx_ * 0.085, yfac - 0.125, Z0 + 0.27), 0.008, 0.008, 'metal_grey', seg=8)
        mb.box(cx, yfac - 0.07, Z0 + 0.27, 0.20, 0.20, 0.016, 'frame_white')
        mb.box(cx, yfac - 0.008, Z0 + 0.02, 0.13, 0.016, 0.20, 'glass')
    realize(mb, C_BLD)

def simple_building(mb, u0, v0, u1, v1, wall_h, roof_h, wall_mat, roof_mat, hip=True, axis='x', inset=None, over=0.02, gable_mat=None):
    cx, cy, sx, sy = R(u0, v0, u1, v1)
    mb.box(cx, cy, Z0, sx, sy, wall_h, wall_mat)
    if hip:
        hip_roof(mb, cx, cy, Z0 + wall_h, sx + 2 * over, sy + 2 * over, roof_h, roof_mat, axis=axis, inset=inset, bottom=True)
    else:
        gable_roof(mb, cx, cy, Z0 + wall_h, sx + 2 * over, sy + 2 * over, roof_h, roof_mat, mat_gable=gable_mat or wall_mat, axis=axis)
    return cx, cy, sx, sy

def build_other_buildings():
    # ---- utility shed right of the hotel: red west section + silver main + white east annex
    mb = MB('ShedRight')
    u0, ur, u1 = 0.7486, 0.7615, 0.8135
    v0, v1 = 0.1235, 0.1725
    x0, x1, xr = X(u0), X(u1), X(ur)
    yN, yS = Y(v0), Y(v1)
    cx, cy = (x0 + x1) / 2, (yN + yS) / 2
    wall_h, roof_h, e = 0.165, 0.095, 0.020
    mb.box(cx, cy, Z0, (x1 - x0), (yN - yS), wall_h, 'wall_cream')
    zr = Z0 + wall_h
    zt = zr + roof_h
    A, B = (x0 - e, yS + e, zr), (x1 + e, yS + e, zr)
    D, C = (x0 - e, cy, zt), (x1 + e, cy, zt)
    mb.add([A, (xr, yS + e, zr), (xr, cy, zt), D], [(0, 1, 2, 3)], 'roof_red_x')
    mb.add([(xr, yS + e, zr), B, C, (xr, cy, zt)], [(0, 1, 2, 3)], 'roof_silver_x')
    A2, B2 = (x0 - e, yN - e, zr), (x1 + e, yN - e, zr)
    mb.add([A2, (xr, yN - e, zr), (xr, cy, zt), D], [(0, 1, 2, 3)], 'roof_red_x')
    mb.add([(xr, yN - e, zr), B2, C, (xr, cy, zt)], [(0, 1, 2, 3)], 'roof_silver_x')
    # gable ends
    mb.add([(x0 - e, yS + e, zr), (x0 - e, yN - e, zr), (x0 - e, cy, zt)], [(0, 1, 2)], 'wall_cream')
    mb.add([(x1 + e, yS + e, zr), (x1 + e, yN - e, zr), (x1 + e, cy, zt)], [(0, 1, 2)], 'wall_white')
    # white block annex at the east end
    ax, ay = X(0.8200), Y(0.1480)
    mb.box(ax, ay, Z0, 0.195, 0.50, 0.210, 'wall_white')
    mb.box(ax, ay, Z0 + 0.210, 0.215, 0.52, 0.016, 'roof_white_x')
    mb.box(ax, ay + 0.02, Z0 + 0.226, 0.034, 0.034, 0.012, 'wall_brick')
    realize(mb, C_BLD)

    # ---- terracotta hipped building (NE): short ridge along X, as on the photo
    mb = MB('TerracottaHip')
    cx, cy, sx, sy = simple_building(mb, 0.822, 0.232, 0.885, 0.291, 0.20, 0.21, 'wall_cream', 'roof_red_x', hip=True, axis='x', inset=0.29, over=0.028)
    for side, yf in (('S', Y(0.291)), ('N', Y(0.232))):
        for u in uspan(0.830, 0.877, 4):
            add_window(mb, X(u), yf, 0.115, 0.030, 0.052, side)
    for side, xf in (('W', X(0.822)), ('E', X(0.885))):
        for v in (0.248, 0.275):
            add_window(mb, xf, Y(v), 0.115, 0.030, 0.052, side)
    # brick porch + grey annex
    mb.box(X(0.860), Y(0.295), Z0, 0.12, 0.075, 0.11, 'wall_brick')
    mb.box(X(0.860), Y(0.295) - 0.040, Z0, 0.14, 0.05, 0.10, 'wall_brick')
    mb.box(X(0.8905), Y(0.262), Z0, 0.05, 0.19, 0.10, 'wall_grey')
    realize(mb, C_BLD)

    # ---- dark green roofed small building right of the basketball court
    mb = MB('GreenHouseRight')
    simple_building(mb, 0.507, 0.367, 0.541, 0.416, 0.17, 0.14, 'wall_cream', 'roof_dgreen_x', hip=True, axis='x', inset=0.20, over=0.028)
    add_window(mb, X(0.524), Y(0.416), 0.10, 0.050, 0.060, 'S')
    realize(mb, C_BLD)

    # ---- small green roof house on the stadium oval (top)
    mb = MB('OvalHouse')
    simple_building(mb, 0.378, 0.540, 0.399, 0.566, 0.10, 0.080, 'wall_grey', 'roof_dgreen_x', hip=True, axis='x', inset=0.10, over=0.022)
    realize(mb, C_BLD)

    # ---- pavilions (green roofs) in the lower right sector
    mb = MB('PavilionA')
    simple_building(mb, 0.688, 0.690, 0.730, 0.716, 0.085, 0.075, 'wall_white', 'roof_dgreen_x', hip=True, axis='x', inset=0.10, over=0.022)
    realize(mb, C_BLD)
    mb = MB('PavilionB')
    simple_building(mb, 0.663, 0.810, 0.693, 0.840, 0.080, 0.070, 'wall_white', 'roof_dgreen_x', hip=True, axis='x', inset=0.11, over=0.022)
    realize(mb, C_BLD)
    mb = MB('PavilionBig')
    cx, cy, sx, sy = simple_building(mb, 0.827, 0.754, 0.856, 0.818, 0.18, 0.17, 'wall_white', 'roof_dgreen_y', hip=True, axis='y', inset=0.15, over=0.030)
    # finial
    tube(mb, (cx, cy, Z0 + 0.35 - 0.02), (cx, cy, Z0 + 0.35 + 0.05), 0.008, 0.004, 'gold', seg=8)
    add_window(mb, cx, Y(0.754), 0.10, 0.050, 0.06, 'S')
    add_window(mb, X(0.827), cy, 0.10, 0.060, 0.06, 'W')
    realize(mb, C_BLD)

    # ---- top-left silver shed + white annex
    mb = MB('SilverShedTopLeft')
    cx, cy, sx, sy = simple_building(mb, 0.208, 0.126, 0.313, 0.161, 0.15, 0.085, 'wall_grey', 'roof_silver_x', hip=False, axis='x', over=0.020)
    mb.box(X(0.213), Y(0.174), Z0, 0.19, 0.24, 0.125, 'wall_white')
    mb.box(X(0.213), Y(0.174), Z0 + 0.125, 0.21, 0.26, 0.016, 'roof_white_y')
    realize(mb, C_BLD)

    # ---- small silver building right of it
    mb = MB('SilverSmall')
    simple_building(mb, 0.356, 0.130, 0.375, 0.181, 0.14, 0.080, 'wall_grey', 'roof_silver_y', hip=False, axis='y', over=0.022)
    realize(mb, C_BLD)

    # ---- dark garages column (left)
    mb = MB('GaragesLeft')
    for (v0, v1) in ((0.217, 0.297), (0.300, 0.406)):
        simple_building(mb, 0.152, v0, 0.183, v1, 0.10, 0.058, 'wall_grey', 'roof_graphite_y', hip=False, axis='y', over=0.022)
    realize(mb, C_BLD)
    mb = MB('ShedLeftSmall')
    simple_building(mb, 0.150, 0.162, 0.170, 0.196, 0.10, 0.055, 'wall_grey', 'roof_silver_y', hip=False, axis='y', over=0.02)
    realize(mb, C_BLD)

    # ---- house with blue-grey hip roof + red annex (left, above garages)
    mb = MB('HouseBlueGrey')
    simple_building(mb, 0.221, 0.447, 0.254, 0.497, 0.13, 0.10, 'wall_cream', 'roof_bluegrey_x', hip=True, axis='x', inset=0.16, over=0.026)
    simple_building(mb, 0.216, 0.465, 0.231, 0.498, 0.10, 0.05, 'wall_cream', 'roof_red_y', hip=False, axis='y', over=0.018)
    realize(mb, C_BLD)

    # ---- long dark garage (left of mini-football field)
    mb = MB('GarageLong')
    simple_building(mb, 0.215, 0.508, 0.251, 0.619, 0.09, 0.058, 'wall_grey', 'roof_graphite_y', hip=False, axis='y', over=0.022)
    realize(mb, C_BLD)

    # ---- blue roof shed near green pitch
    mb = MB('BlueShed')
    mb.box(X(0.243), Y(0.3975), Z0, 0.26, 0.24, 0.085, 'wall_grey')
    mb.box(X(0.243), Y(0.3975), Z0 + 0.085, 0.31, 0.29, 0.022, 'slide_blue')
    realize(mb, C_BLD)

    # ---- village cottages along the top edge
    tops = [(0.345, 'roof_graphite_x', 'wall_grey'), (0.425, 'roof_brown_x', 'wall_cream'), (0.500, 'roof_dgreen_x', 'wall_white'),
            (0.585, 'roof_graphite_x', 'wall_cream'), (0.660, 'roof_brown_x', 'wall_white'), (0.745, 'roof_red_x', 'wall_cream')]
    mb = MB('CottagesTop')
    for u, rm, wm in tops:
        cx, cy = X(u), Y(0.0125)
        mb.box(cx, cy, Z0, 0.30, 0.13, 0.085, wm)
        gable_roof(mb, cx, cy, Z0 + 0.085, 0.34, 0.17, 0.06, rm, mat_gable=wm, axis='x')
    realize(mb, C_BLD)

    # ---- village houses on the right side (beyond the fence)
    mb = MB('VillageRight')
    houses = [(0.955, 0.605, 0.30, 0.40, 'roof_graphite_y', 'wall_white', 0.14, 0.07, 'y'),
              (0.955, 0.662, 0.24, 0.16, 'roof_silver_y', 'wall_cream', 0.10, 0.06, 'x'),
              (0.962, 0.715, 0.24, 0.26, 'roof_silver_y', 'wall_white', 0.12, 0.065, 'y'),
              (0.952, 0.805, 0.22, 0.24, 'roof_brown_y', 'wall_cream', 0.10, 0.06, 'y'),
              (0.958, 0.852, 0.20, 0.18, 'roof_red_y', 'wall_white', 0.09, 0.055, 'x'),
              (0.955, 0.745, 0.22, 0.20, 'roof_graphite_y', 'wall_grey', 0.10, 0.055, 'x')]
    for u, v, sx, sy, rm, wm, wh, rh, ax in houses:
        cx, cy = X(u), Y(v)
        mb.box(cx, cy, Z0, sx, sy, wh, wm)
        gable_roof(mb, cx, cy, Z0 + wh, sx + 0.05, sy + 0.05, rh, rm, mat_gable=wm, axis=ax)
    realize(mb, C_BLD)

def build_hangar():
    # quonset hut: barrel along X (west-east), arched end faces west, as on the photo and plan
    mb = MB('HangarQuonset')
    cx, cy = X(0.1130), Y(0.5505)
    Rr = 0.425
    Hh = 0.400
    L = 1.26
    n = 18
    x0, x1 = cx - L / 2, cx + L / 2
    arch_v = []
    for i in range(n + 1):
        th = math.pi * i / n
        arch_v.append((cy + Rr * math.cos(th), Z0 + Hh * math.sin(th)))
    vs = []
    for (py, pz) in arch_v:
        vs.append((x0, py, pz))
    for (py, pz) in arch_v:
        vs.append((x1, py, pz))
    faces = []
    for i in range(n):
        faces.append((i, i + 1, n + 1 + i + 1, n + 1 + i))
    mb.add(vs, faces, 'roof_bluegrey_x', smooth=True)
    # end walls (semicircle)
    mb.add(vs, [tuple(range(0, n + 1))], 'wall_grey')
    mb.add(vs, [tuple(range(n + 1, 2 * n + 2))], 'wall_grey')
    # front door on the west end
    mb.box(x0 - 0.004, cy, Z0, 0.012, 0.26, 0.19, 'glass')
    realize(mb, C_BLD)

def build_temple():
    mb = MB('TempleMain')
    # blocks: (walls u0,v0,u1,v1, wall_h, roof rect u0,v0,u1,v1, roof_h, inset)
    blocks = [
        (0.573, 0.376, 0.612, 0.430, 0.22, 0.569, 0.372, 0.616, 0.434, 0.15, 0.25),
        (0.612, 0.380, 0.645, 0.426, 0.17, 0.609, 0.376, 0.648, 0.430, 0.11, 0.22),
        (0.645, 0.370, 0.690, 0.432, 0.28, 0.642, 0.366, 0.693, 0.436, 0.18, 0.27),
    ]
    for (wu0, wv0, wu1, wv1, wh, ru0, rv0, ru1, rv1, rh, ins) in blocks:
        cx, cy, sx, sy = R(wu0, wv0, wu1, wv1)
        mb.box(cx, cy, Z0 + 0.015, sx, sy, wh, 'wall_white')
        rcx, rcy, rsx, rsy = R(ru0, rv0, ru1, rv1)
        hip_roof(mb, rcx, rcy, Z0 + 0.015 + wh, rsx, rsy, rh, 'roof_silver_x', axis='x', inset=min(ins, rsx * 0.45), bottom=True)
        mb.box(rcx, rcy, Z0 + 0.015 + wh - 0.012, rsx + 0.01, rsy + 0.01, 0.016, 'frame_white')
    # plinth
    mb.box(X(0.6315), Y(0.401), Z0, 1.64, 0.66, 0.018, 'paving')

    def dome(cx, cy, z_base, drum_r, drum_h, R_on, H_on):
        cyl(mb, cx, cy, z_base - 0.02, drum_r, drum_h + 0.02, 'wall_white', seg=24)
        # drum windows
        for k in range(8):
            a = 2 * math.pi * k / 8
            wx_, wy_ = cx + drum_r * math.cos(a), cy + drum_r * math.sin(a)
            mb.box(wx_, wy_, z_base + drum_h * 0.25, 0.022, 0.022, drum_h * 0.5, 'glass', rotz=a)
        zt = z_base + drum_h
        prof = [(0.0, 0.0, 'gold'), (R_on * 0.50, 0.0, 'gold'), (R_on * 0.74, H_on * 0.09, 'gold'),
                (R_on * 0.95, H_on * 0.24, 'gold'), (R_on * 1.00, H_on * 0.38, 'gold'), (R_on * 0.93, H_on * 0.52, 'gold'),
                (R_on * 0.74, H_on * 0.66, 'gold'), (R_on * 0.50, H_on * 0.80, 'gold'), (R_on * 0.27, H_on * 0.91, 'gold'),
                (R_on * 0.10, H_on * 1.0, 'gold'), (R_on * 0.045, H_on * 1.07, 'gold'), (R_on * 0.055, H_on * 1.10, 'gold')]
        lathe(mb, prof, 28, loc=(cx, cy, zt), cap_start=False, smooth=True)
        ztop = zt + H_on * 1.10
        # finial (маковка + cross)
        blob(mb, (cx, cy, ztop + 0.008), (0.012, 0.012, 0.014), 'gold', subdiv=1)
        tube(mb, (cx, cy, ztop + 0.012), (cx, cy, ztop + 0.068), 0.0042, 0.0030, 'gold', seg=6)
        tube(mb, (cx - 0.017, cy, ztop + 0.045), (cx + 0.017, cy, ztop + 0.045), 0.0034, 0.0034, 'gold', seg=6, caps=False)
        tube(mb, (cx, cy - 0.012, ztop + 0.052), (cx, cy + 0.012, ztop + 0.052), 0.0028, 0.0028, 'gold', seg=6, caps=False)

    # main dome (right block) & left dome
    dome(X(0.6675), Y(0.401), Z0 + 0.015 + 0.28 + 0.18 - 0.05, 0.066, 0.075, 0.088, 0.135)
    dome(X(0.5925), Y(0.402), Z0 + 0.015 + 0.22 + 0.15 - 0.045, 0.050, 0.060, 0.066, 0.102)

    # windows on south facade
    ys = Y(0.432)
    for u in (0.655, 0.6675, 0.680):
        mb.box(X(u), ys - 0.004, Z0 + 0.06, 0.030, 0.014, 0.12, 'glass')
        mb.box(X(u), ys - 0.002, Z0 + 0.045, 0.044, 0.020, 0.020, 'frame_white')
    ysL = Y(0.430)
    for u in (0.583, 0.601):
        mb.box(X(u), ysL - 0.004, Z0 + 0.06, 0.028, 0.014, 0.11, 'glass')
    # north facade
    yn = Y(0.370)
    for u in (0.655, 0.6675, 0.680):
        mb.box(X(u), yn + 0.004, Z0 + 0.06, 0.030, 0.014, 0.12, 'glass')
    realize(mb, C_TEMPLE)

    # ---- bell tower: round, gold dome, about 5x the height of the hotel (on the plaza)
    mb = MB('BellTower')
    cx, cy = X(0.7140), Y(0.6140)
    R1b = 0.170
    ZB = 0.045
    # round stylobate steps
    lathe(mb, [(0.255, 0.016, 'paving'), (0.255, 0.040, 'paving'), (0.208, 0.040, 'paving'), (0.208, ZB, 'paving')],
          36, loc=(cx, cy, 0), cap_start=True, cap_end=True, smooth=True)
    # lower shaft with cornice rings
    lathe(mb, [(R1b, ZB, 'wall_white'), (R1b, 0.60, 'wall_white'),
               (R1b + 0.012, 0.60, 'frame_white'), (R1b + 0.012, 0.64, 'frame_white'), (R1b, 0.64, 'wall_white'),
               (R1b, 1.48, 'wall_white'),
               (R1b + 0.020, 1.48, 'frame_white'), (R1b + 0.020, 1.53, 'frame_white'), (R1b, 1.53, 'wall_white')],
          36, loc=(cx, cy, 0), smooth=True)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        wx_, wy_ = cx + (R1b - 0.002) * math.cos(a), cy + (R1b - 0.002) * math.sin(a)
        mb.box(wx_, wy_, 0.78, 0.018, 0.050, 0.26, 'glass', rotz=a)
        mb.box(wx_, wy_, 0.76, 0.022, 0.066, 0.018, 'frame_white', rotz=a)
        mb.box(wx_, wy_, 1.06, 0.022, 0.066, 0.018, 'frame_white', rotz=a)
        mb.box(wx_, wy_, 0.22, 0.018, 0.038, 0.15, 'glass', rotz=a)
    # belfry tier: round drum, 8 big dark openings, white pilasters between them
    R2b, Z2b, Z3b = 0.155, 1.53, 2.30
    cyl(mb, cx, cy, Z2b, R2b, Z3b - Z2b, 'wall_white', seg=36)
    for k in range(8):
        a = 2 * math.pi * k / 8
        wx_, wy_ = cx + (R2b - 0.002) * math.cos(a), cy + (R2b - 0.002) * math.sin(a)
        mb.box(wx_, wy_, 1.66, 0.020, 0.100, 0.48, 'glass', rotz=a)
        mb.box(wx_, wy_, 2.12, 0.022, 0.122, 0.020, 'frame_white', rotz=a)
        a2 = a + math.pi / 8
        px_, py_ = cx + (R2b + 0.008) * math.cos(a2), cy + (R2b + 0.008) * math.sin(a2)
        mb.box(px_, py_, Z2b + 0.01, 0.036, 0.032, Z3b - Z2b - 0.04, 'frame_white', rotz=a2)
    # cornice, upper drum (neck) with slit windows
    cyl(mb, cx, cy, Z3b, 0.196, 0.055, 'frame_white', seg=36)
    cyl(mb, cx, cy, Z3b + 0.055, 0.160, 0.035, 'frame_white', seg=36)
    cyl(mb, cx, cy, Z3b + 0.090, 0.118, 0.505, 'wall_white', seg=32)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        wx_, wy_ = cx + 0.115 * math.cos(a), cy + 0.115 * math.sin(a)
        mb.box(wx_, wy_, 2.52, 0.016, 0.028, 0.20, 'glass', rotz=a)
    cyl(mb, cx, cy, Z3b + 0.565, 0.136, 0.036, 'frame_white', seg=32)
    # gold onion dome
    zt = Z3b + 0.601
    R_on, H_on = 0.158, 0.262
    prof = [(0.0, 0.0, 'gold'), (R_on * 0.46, 0.0, 'gold'), (R_on * 0.70, H_on * 0.055, 'gold'),
            (R_on * 0.90, H_on * 0.18, 'gold'), (R_on * 1.00, H_on * 0.33, 'gold'), (R_on * 0.99, H_on * 0.46, 'gold'),
            (R_on * 0.86, H_on * 0.60, 'gold'), (R_on * 0.64, H_on * 0.74, 'gold'), (R_on * 0.40, H_on * 0.86, 'gold'),
            (R_on * 0.19, H_on * 0.95, 'gold'), (R_on * 0.085, H_on * 1.02, 'gold'), (R_on * 0.075, H_on * 1.07, 'gold'),
            (R_on * 0.10, H_on * 1.11, 'gold')]
    lathe(mb, prof, 32, loc=(cx, cy, zt), smooth=True)
    ztop = zt + H_on * 1.11
    blob(mb, (cx, cy, ztop + 0.010), (0.016, 0.016, 0.018), 'gold', subdiv=1)
    tube(mb, (cx, cy, ztop + 0.016), (cx, cy, ztop + 0.115), 0.0052, 0.0034, 'gold', seg=6)
    tube(mb, (cx - 0.030, cy, ztop + 0.078), (cx + 0.030, cy, ztop + 0.078), 0.0040, 0.0040, 'gold', seg=6, caps=False)
    tube(mb, (cx, cy - 0.017, ztop + 0.050), (cx, cy + 0.017, ztop + 0.082), 0.0034, 0.0034, 'gold', seg=6, caps=False)
    realize(mb, C_TEMPLE)

def build_battery():
    mb = MB('CafeDuracellBattery')
    cx, cy = X(0.0683), Y(0.7878)
    ang = math.radians(-22.5)
    L = 0.62
    Rr = 0.112
    dx, dy = math.cos(ang), math.sin(ang)
    Lc = L / 3.0
    prof = [
        (0.038, -0.038, 'battery_contact'),
        (0.038, 0.000, 'battery_contact'),
        (Rr - 0.028, 0.000, 'battery_copper'),
        (Rr - 0.006, 0.005, 'battery_copper'),
        (Rr, 0.014, 'battery_copper'),
        (Rr, Lc - 0.006, 'battery_copper'),
        (Rr + 0.006, Lc - 0.003, 'battery_black'),
        (Rr + 0.006, Lc + 0.008, 'battery_black'),
        (Rr, Lc + 0.011, 'battery_black'),
        (Rr, L - 0.012, 'battery_black'),
        (Rr + 0.005, L - 0.009, 'battery_black'),
        (Rr + 0.005, L - 0.001, 'battery_black'),
        (Rr - 0.008, L + 0.002, 'battery_black'),
        (Rr - 0.055, L + 0.009, 'battery_black'),
        (0.000, L + 0.014, 'battery_black'),
    ]
    rot = rot_from_z((dx, dy, 0))
    start = (cx - dx * L / 2, cy - dy * L / 2, Rr + 0.024)
    lathe(mb, prof, 36, loc=start, rot=rot, cap_start=True, smooth=True)
    # ground pad
    flat_rect_rot(mb, cx, cy, L + 0.16, 0.34, 0.010, 'dirt', rotz=ang)
    realize(mb, C_BLD)

build_main_corpus()
build_other_buildings()
build_hangar()
build_temple()
build_battery()
print('buildings %.1fs' % (time.time() - T0))

# ============================================================ sport
def line_rect(mb, u0, v0, u1, v1, z, mat, t=0.007):
    x0, y0, x1, y1 = rect_xy(u0, v0, u1, v1)
    flat_poly(mb, [(x0, y0), (x1, y0), (x1, y0 + t), (x0, y0 + t)], z, mat)
    flat_poly(mb, [(x0, y1 - t), (x1, y1 - t), (x1, y1), (x0, y1)], z, mat)
    flat_poly(mb, [(x0, y0), (x0 + t, y0), (x0 + t, y1), (x0, y1)], z, mat)
    flat_poly(mb, [(x1 - t, y0), (x1, y0), (x1, y1), (x1 - t, y1)], z, mat)

def round_rect(mb, cx, cy, sx, sy, r, z, mat, seg=6):
    pts = []
    hx, hy = sx / 2 - r, sy / 2 - r
    for (ox, oy, a0) in ((hx, hy, 0), (-hx, hy, 90), (-hx, -hy, 180), (hx, -hy, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((cx + ox + r * math.cos(a), cy + oy + r * math.sin(a)))
    flat_poly(mb, pts, z, mat)

def build_basketball():
    mb = MB('BasketballCourt')
    x0, y0, x1, y1 = rect_xy(0.4021, 0.3483, 0.4738, 0.4333)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = x1 - x0, y1 - y0
    zc = 0.020
    # concrete base
    round_rect(mb, cx, cy, w + 0.06, h + 0.06, 0.07, zc, 'curb')
    round_rect(mb, cx, cy, w, h, 0.062, zc + 0.004, 'court_border')
    round_rect(mb, cx, cy, w - 0.085, h - 0.085, 0.032, zc + 0.006, 'court_red')
    zl = zc + 0.0085
    # inner rect coords
    iu0, iu1, iv0, iv1 = 0.4088, 0.4686, 0.3528, 0.4278
    # keys (blue)
    flat_rect(mb, iu0, 0.3805, 0.4268, 0.4012, zc + 0.0075, 'court_blue')
    flat_rect(mb, 0.4506, 0.3805, iu1, 0.4012, zc + 0.0075, 'court_blue')
    # white lines
    T = 0.008
    line_rect(mb, iu0, iv0, iu1, iv1, zl, 'line_white', T)
    # center line
    xc = X(0.4387)
    flat_poly(mb, [(xc - T / 2, Y(iv1)), (xc + T / 2, Y(iv1)), (xc + T / 2, Y(iv0)), (xc - T / 2, Y(iv0))], zl, 'line_white')
    # center circle
    ccy = Y(0.3903)
    ring_flat(mb, xc, ccy, zl, 0.066, 0.066 - T, 'line_white', seg=36)
    # key outlines
    for (a, b) in ((iu0, 0.4268), (0.4506, iu1)):
        for vv in (0.3805, 0.4012):
            flat_poly(mb, [(X(a), Y(vv) - T / 2), (X(b), Y(vv) - T / 2), (X(b), Y(vv) + T / 2), (X(a), Y(vv) + T / 2)], zl, 'line_white')
    for uu in (0.4268, 0.4506):
        flat_poly(mb, [(X(uu) - T / 2, Y(0.3805)), (X(uu) + T / 2, Y(0.3805)), (X(uu) + T / 2, Y(0.4012)), (X(uu) - T / 2, Y(0.4012))], zl, 'line_white')
    # free throw circles
    ring_flat(mb, X(0.4268), ccy, zl, 0.055, 0.055 - T, 'line_white', seg=32)
    ring_flat(mb, X(0.4506), ccy, zl, 0.055, 0.055 - T, 'line_white', seg=32)
    # three point arcs
    for (uc, sgn) in ((0.4178, -1), (0.4596, 1)):
        ax = X(uc)
        R3 = 0.335
        prev = None
        for k in range(25):
            a = math.radians(-90 + 180.0 * k / 24)
            px = ax + sgn * R3 * math.cos(a) * 0.0 + sgn * R3 * 0.0  # placeholder
        # simple straight-ish 3pt line: vertical line at 0.30m from baseline
        u3 = 0.4088 + 0.30 / 14.0 if sgn < 0 else 0.4686 - 0.30 / 14.0
        flat_poly(mb, [(X(u3) - T / 2, Y(iv0)), (X(u3) + T / 2, Y(iv0)), (X(u3) + T / 2, Y(iv1)), (X(u3) - T / 2, Y(iv1))], zl, 'line_white')
    # hoops
    for usign, bb_u in ((1, 0.4092), (-1, 0.4682)):
        bx, by = X(bb_u), ccy
        px_ = X(0.4003 if usign > 0 else 0.4776)
        tube(mb, (px_, by, 0.030), (px_, by, 0.245), 0.013, 0.011, 'metal_grey', seg=10)
        mb.box(px_, by, 0.030, 0.09, 0.09, 0.028, 'metal_grey')   # base plate
        tube(mb, (px_, by, 0.225), (bx, by, 0.222), 0.008, 0.008, 'metal_grey', seg=8)
        mb.box(bx, by, 0.172, 0.010, 0.12, 0.078, 'frame_white')
        mb.box(bx - usign * 0.006, by, 0.190, 0.004, 0.052, 0.040, 'rim_orange')
        rimx = bx - usign * 0.040
        torus(mb, rimx, by, 0.172, 0.026, 0.005, 'rim_orange', seg=20, rseg=6)
        # net (frustum)
        lathe(mb, [(0.025, 0.170, 'net'), (0.016, 0.125, 'net')], 14, loc=(rimx, by, 0.0), smooth=True)
    realize(mb, C_SPORT)

def build_green_pitch():
    mb = MB('GreenPitch')
    z = 0.0255
    flat_rect(mb, 0.2815, 0.3435, 0.3171, 0.4382, z - 0.004, 'curb')
    flat_rect(mb, 0.284, 0.3456, 0.3146, 0.4361, z, 'grass_pitch')
    zl = z + 0.0015
    T = 0.007
    line_rect(mb, 0.2858, 0.3472, 0.3128, 0.4345, zl, 'line_white', T)
    # middle line
    flat_poly(mb, [(X(0.2858), Y(0.3908) - T / 2), (X(0.3128), Y(0.3908) - T / 2), (X(0.3128), Y(0.3908) + T / 2), (X(0.2858), Y(0.3908) + T / 2)], zl, 'line_white')
    ring_flat(mb, X(0.2993), Y(0.3908), zl, 0.060, 0.060 - T, 'line_white', seg=30)
    # end boxes (top and bottom)
    for (va, vb) in ((0.3472, 0.3605), (0.4212, 0.4345)):
        for uu in (0.2930, 0.3056):
            flat_poly(mb, [(X(uu) - T / 2, Y(va)), (X(uu) + T / 2, Y(va)), (X(uu) + T / 2, Y(vb)), (X(uu) - T / 2, Y(vb))], zl, 'line_white')
        flat_poly(mb, [(X(0.2930), Y(vb) - T / 2), (X(0.3056), Y(vb) - T / 2), (X(0.3056), Y(vb) + T / 2), (X(0.2930), Y(vb) + T / 2)], zl, 'line_white')
    realize(mb, C_SPORT)

def build_mini_football():
    mb = MB('MiniFootball')
    z = 0.0255
    flat_rect(mb, 0.2032, 0.6200, 0.2689, 0.7966, z - 0.004, 'curb')
    flat_rect(mb, 0.2054, 0.6222, 0.2667, 0.7944, z, 'grass_pitch2')
    zl = z + 0.0015
    T = 0.007
    iu0, iu1, iv0, iv1 = 0.2072, 0.2649, 0.6240, 0.7926
    line_rect(mb, iu0, iv0, iu1, iv1, zl, 'line_white', T)
    # middle line
    flat_poly(mb, [(X(iu0), Y(0.7083) - T / 2), (X(iu1), Y(0.7083) - T / 2), (X(iu1), Y(0.7083) + T / 2), (X(iu0), Y(0.7083) + T / 2)], zl, 'line_white')
    ring_flat(mb, X(0.236), Y(0.7083), zl, 0.078, 0.078 - T, 'line_white', seg=36)
    # penalty boxes
    for (va, vb) in ((iv0, iv0 + 0.026), (iv1 - 0.026, iv1)):
        for uu in (0.2230, 0.2490):
            flat_poly(mb, [(X(uu) - T / 2, Y(va)), (X(uu) + T / 2, Y(va)), (X(uu) + T / 2, Y(vb)), (X(uu) - T / 2, Y(vb))], zl, 'line_white')
        flat_poly(mb, [(X(0.2230), Y(vb) - T / 2), (X(0.2490), Y(vb) - T / 2), (X(0.2490), Y(vb) + T / 2), (X(0.2230), Y(vb) + T / 2)], zl, 'line_white')
    # goal boxes
    for (va, vb) in ((iv0, iv0 + 0.012), (iv1 - 0.012, iv1)):
        for uu in (0.2288, 0.2432):
            flat_poly(mb, [(X(uu) - T / 2, Y(va)), (X(uu) + T / 2, Y(va)), (X(uu) + T / 2, Y(vb)), (X(uu) - T / 2, Y(vb))], zl, 'line_white')
        flat_poly(mb, [(X(0.2288), Y(vb) - T / 2), (X(0.2432), Y(vb) - T / 2), (X(0.2432), Y(vb) + T / 2), (X(0.2288), Y(vb) + T / 2)], zl, 'line_white')
    # penalty spots
    for vv in (iv0 + 0.019, iv1 - 0.019):
        flat_poly(mb, [(X(0.236) + 0.010 * math.cos(2 * math.pi * k / 12), Y(vv) + 0.010 * math.sin(2 * math.pi * k / 12)) for k in range(12)], zl + 0.0005, 'line_white')
    # goals (north & south)
    for gv, sy in ((0.6222, 1.0), (0.7944, -1.0)):
        gy = Y(gv)
        gx = X(0.236)
        w, h, d = 0.205, 0.082, 0.060
        zg = 0.026
        for xx in (gx - w / 2, gx + w / 2):
            tube(mb, (xx, gy, zg), (xx, gy, zg + h), 0.0065, 0.0065, 'frame_white', seg=8)
            tube(mb, (xx, gy, zg + h), (xx, gy + sy * d, zg + 0.004), 0.0050, 0.0050, 'frame_white', seg=8)
            tube(mb, (xx, gy, zg + 0.002), (xx, gy + sy * d, zg + 0.002), 0.0050, 0.0050, 'frame_white', seg=8)
        tube(mb, (gx - w / 2, gy, zg + h), (gx + w / 2, gy, zg + h), 0.0065, 0.0065, 'frame_white', seg=8)
        tube(mb, (gx - w / 2, gy + sy * d, zg + 0.003), (gx + w / 2, gy + sy * d, zg + 0.003), 0.0050, 0.0050, 'frame_white', seg=8)
        gyb = gy + sy * d
        zb, zt = zg + 0.004, zg + h - 0.004
        mb.add([(gx - w / 2, gyb, zb), (gx + w / 2, gyb, zb), (gx + w / 2, gyb, zt), (gx - w / 2, gyb, zt)], [(0, 1, 2, 3)], 'net')
        mb.add([(gx - w / 2, gyb, zt), (gx + w / 2, gyb, zt), (gx + w / 2, gy + sy * 0.012, zt), (gx - w / 2, gy + sy * 0.012, zt)], [(0, 1, 2, 3)], 'net')
        mb.add([(gx - w / 2, gyb, zb), (gx - w / 2, gy, zb), (gx - w / 2, gy, zt), (gx - w / 2, gyb, zt)], [(0, 1, 2, 3)], 'net')
        mb.add([(gx + w / 2, gy, zb), (gx + w / 2, gyb, zb), (gx + w / 2, gyb, zt), (gx + w / 2, gy, zt)], [(0, 1, 2, 3)], 'net')
        # net grid lines
        for k in range(1, 8):
            xx = gx - w / 2 + w * k / 8
            mb.box(xx, gy + sy * d / 2, zb, 0.0025, abs(d), 0.0025, 'frame_white') if False else None
            tube(mb, (xx, gy + sy * 0.012, zt), (xx, gyb, zb), 0.0018, 0.0018, 'frame_white', seg=4, caps=False)
    realize(mb, C_SPORT)

def build_stage():
    mb = MB('Stage')
    cx, cy = X(0.378), Y(0.3917)
    dx, dy = 0.52, 0.38
    ztop = Z0 + 0.052
    mb.box(cx, cy, Z0, dx + 0.02, dy + 0.02, 0.018, 'metal_grey')
    mb.box(cx, cy, Z0 + 0.018, dx, dy, 0.034, 'wood_deck')
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            px_, py_ = cx + sx_ * (dx / 2 - 0.025), cy + sy_ * (dy / 2 - 0.025)
            tube(mb, (px_, py_, ztop), (px_, py_, Z0 + 0.315), 0.010, 0.009, 'metal_grey', seg=8)
    # diagonal braces at back
    tube(mb, (cx - dx / 2 + 0.025, cy + dy / 2 - 0.025, ztop), (cx - dx / 2 + 0.025, cy + dy / 2 - 0.025, Z0 + 0.315), 0.008, 0.008, 'metal_grey', seg=6)
    tube(mb, (cx + dx / 2 - 0.025, cy + dy / 2 - 0.025, ztop), (cx + dx / 2 - 0.025, cy + dy / 2 - 0.025, Z0 + 0.315), 0.008, 0.008, 'metal_grey', seg=6)
    # beam frame under canopy
    for sy_ in (-1, 1):
        tube(mb, (cx - dx / 2 - 0.02, cy + sy_ * (dy / 2 - 0.025), Z0 + 0.315), (cx + dx / 2 + 0.02, cy + sy_ * (dy / 2 - 0.025), Z0 + 0.315), 0.008, 0.008, 'metal_grey', seg=6)
    # canopy
    gable_roof(mb, cx, cy, Z0 + 0.325, dx + 0.12, dy + 0.12, 0.095, 'roof_stage', mat_gable='roof_stage', axis='x')
    # white valance on south & north eaves
    for sy_ in (-1, 1):
        mb.box(cx, cy + sy_ * (dy / 2 + 0.06), Z0 + 0.305, dx + 0.12, 0.012, 0.030, 'frame_white')
    # steps (south)
    mb.box(cx, cy - dy / 2 - 0.050, Z0, 0.26, 0.100, 0.034, 'wood_deck')
    mb.box(cx, cy - dy / 2 - 0.115, Z0, 0.30, 0.070, 0.017, 'paving')
    # small speaker boxes
    for sx_ in (-1, 1):
        mb.box(cx + sx_ * (dx / 2 + 0.015), cy, Z0 + 0.06, 0.035, 0.09, 0.11, 'car_trim')
    realize(mb, C_SPORT)

def build_stadium():
    mb = MB('Stadium')
    cx, cy = X(0.385), Y(0.710)
    a, b = 1.04, 2.04
    ellipse_disc(mb, cx, cy, a, b, 0.0055, 'grass_oval', seg=96)
    ellipse_ring(mb, cx, cy, a * 0.965, b * 0.965, 0.075, 0.0075, 'grass_worn', seg=96)
    ellipse_ring(mb, cx, cy, a * 0.855, b * 0.855, 0.050, 0.0072, 'grass_worn', seg=96)
    realize(mb, C_SPORT)

build_basketball()
build_green_pitch()
build_mini_football()
build_stage()
build_stadium()
print('sport %.1fs' % (time.time() - T0))

# ============================================================ temple surroundings: garden, orchard, flowerbed, playground, fences
def build_garden():
    # ---- plowed garden plot
    mb = MB('GardenPlot')
    flat_rect(mb, 0.506, 0.620, 0.633, 0.838, 0.010, 'curb')
    flat_rect(mb, 0.508, 0.622, 0.631, 0.836, 0.016, 'soil')
    # green crop rows (lower part)
    for v in (0.748, 0.772, 0.796, 0.820):
        flat_rect(mb, 0.517, v - 0.006, 0.622, v + 0.006, 0.027, 'crop_green')
    # short rows left of the tree
    for v in (0.640, 0.664, 0.690):
        flat_rect(mb, 0.512, v - 0.006, 0.545, v + 0.006, 0.027, 'crop_green')
    # a few rows right-bottom
    for v in (0.712, 0.730):
        flat_rect(mb, 0.575, v - 0.005, 0.625, v + 0.005, 0.024, 'crop_green')
    realize(mb, C_TEMPLE)

    # ---- orchard rows (small trees)
    mb = MB('Orchard')
    rnd = random.Random(77)
    for v in (0.735, 0.752, 0.769, 0.786, 0.803, 0.820):
        for i in range(12):
            u = 0.648 + i * 0.0145
            x, y = X(u), Y(v)
            r = rnd.uniform(0.030, 0.040)
            tube(mb, (x, y, 0.016), (x, y, 0.045), 0.006, 0.005, 'trunk', seg=5, caps=False)
            blob(mb, (x, y, 0.045 + r * 0.6), (r, r, r * 0.95), ('fol_mid', 'fol_light', 'fol_dark')[rnd.randrange(3)], rnd=rnd, jitter=0.2, subdiv=1, rotz=rnd.uniform(0, 3))
    realize(mb, C_VEG)

    # ---- flowerbed near the temple
    mb = MB('Flowerbed')
    fx, fy = X(0.607), Y(0.455)
    half = 0.25
    for (ox, oy, sx_, sy_) in ((0, -half, 2 * half + 0.03, 0.03), (0, half, 2 * half + 0.03, 0.03), (-half, 0, 0.03, 2 * half + 0.03), (half, 0, 0.03, 2 * half + 0.03)):
        mb.box(fx + ox, fy + oy, 0.016, sx_, sy_, 0.036, 'wood_post')
    mb.box(fx, fy, 0.016, 2 * half - 0.02, 2 * half - 0.02, 0.020, 'soil')
    rnd = random.Random(5)
    for i in range(34):
        px_, py_ = fx + rnd.uniform(-0.2, 0.2), fy + rnd.uniform(-0.2, 0.2)
        r = rnd.uniform(0.030, 0.045)
        blob(mb, (px_, py_, 0.046), (r, r, r * 0.7), 'fol_mid' if rnd.random() < 0.6 else 'fol_dark', rnd=rnd, jitter=0.2, subdiv=1)
        if rnd.random() < 0.8:
            fm = ('flower_pink', 'flower_yellow', 'flower_red', 'flower_white')[rnd.randrange(4)]
            blob(mb, (px_ + rnd.uniform(-0.02, 0.02), py_ + rnd.uniform(-0.02, 0.02), 0.046 + r * 0.62), (0.022, 0.022, 0.018), fm, rnd=rnd, jitter=0.2, subdiv=1)
    realize(mb, C_TEMPLE)

    # ---- playground with sandbox
    mb = MB('Playground')
    pu0, pv0, pu1, pv1 = 0.638, 0.494, 0.688, 0.542
    x0, y0, x1, y1 = rect_xy(pu0, pv0, pu1, pv1)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sx_, sy_ = x1 - x0, y1 - y0
    # timber border
    for (ox, oy, a, b) in ((0, -sy_ / 2, sx_ + 0.04, 0.035), (0, sy_ / 2, sx_ + 0.04, 0.035), (-sx_ / 2, 0, 0.035, sy_ + 0.04), (sx_ / 2, 0, 0.035, sy_ + 0.04)):
        mb.box(cx + ox, cy + oy, 0.015, a, b, 0.040, 'wood_post')
    mb.box(cx, cy, 0.015, sx_ - 0.045, sy_ - 0.045, 0.022, 'sand')
    zs = 0.039
    # playhouse (left)
    hx, hy = cx - sx_ * 0.22, cy + sy_ * 0.10
    for ox in (-0.07, 0.07):
        for oy in (-0.065, 0.065):
            mb.box(hx + ox, hy + oy, zs, 0.016, 0.016, 0.105, 'wood_post')
    mb.box(hx, hy, zs + 0.065, 0.18, 0.16, 0.012, 'wood_deck')   # platform
    gable_roof(mb, hx, hy, zs + 0.115, 0.22, 0.20, 0.055, 'slide_red', mat_gable='slide_red', axis='x')
    # slide from platform to the right-front
    p1 = (hx + 0.09, hy - 0.03, zs + 0.072)
    p2 = (hx + 0.30, hy - 0.08, zs + 0.006)
    mb.add([(p1[0], p1[1] - 0.035, p1[2]), (p1[0], p1[1] + 0.035, p1[2]), (p2[0], p2[1] + 0.035, p2[2]), (p2[0], p2[1] - 0.035, p2[2])], [(0, 1, 2, 3)], 'slide_blue')
    tube(mb, (p2[0], p2[1] - 0.035, p2[2]), (p2[0], p2[1] - 0.035, zs), 0.006, 0.006, 'metal_grey', seg=6)
    tube(mb, (p2[0], p2[1] + 0.035, p2[2]), (p2[0], p2[1] + 0.035, zs), 0.006, 0.006, 'metal_grey', seg=6)
    # swing (right)
    wx_, wy_ = cx + sx_ * 0.24, cy - sy_ * 0.09
    for oy in (-0.13, 0.13):
        tube(mb, (wx_ - 0.085, wy_ + oy, zs), (wx_, wy_ + oy, zs + 0.125), 0.007, 0.006, 'metal_grey', seg=6)
        tube(mb, (wx_ + 0.085, wy_ + oy, zs), (wx_, wy_ + oy, zs + 0.125), 0.007, 0.006, 'metal_grey', seg=6)
    tube(mb, (wx_, wy_ - 0.13, zs + 0.125), (wx_, wy_ + 0.13, zs + 0.125), 0.006, 0.006, 'metal_grey', seg=6)
    for k, oy in enumerate((-0.055, 0.05)):
        tube(mb, (wx_ - 0.022, wy_ + oy, zs + 0.125), (wx_ - 0.022, wy_ + oy, zs + 0.045), 0.0022, 0.0022, 'metal_grey', seg=4, caps=False)
        tube(mb, (wx_ + 0.022, wy_ + oy, zs + 0.125), (wx_ + 0.022, wy_ + oy, zs + 0.045), 0.0022, 0.0022, 'metal_grey', seg=4, caps=False)
        mb.box(wx_, wy_ + oy, zs + 0.040, 0.060, 0.022, 0.007, 'slide_red')
    realize(mb, C_TEMPLE)

def build_fences():
    def fence(name, pts_uv, height, mat, post_every=0.11, rail_r=0.006, post_r=0.008, base=0.010):
        mb = MB(name)
        pts = [(X(u), Y(v)) for u, v in pts_uv]
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            seglen = math.hypot(q[0] - p[0], q[1] - p[1])
            for zz in (base + height * 0.30, base + height * 0.78):
                tube(mb, (p[0], p[1], zz), (q[0], q[1], zz), rail_r, rail_r, mat, seg=6, caps=True)
            nposts = max(2, int(round(seglen / post_every)) + 1)
            for k in range(nposts):
                t = k / (nposts - 1)
                px_ = p[0] + (q[0] - p[0]) * t
                py_ = p[1] + (q[1] - p[1]) * t
                tube(mb, (px_, py_, base), (px_, py_, base + height), post_r, post_r, mat, seg=6, caps=False)
        realize(mb, C_TEMPLE)

    fence('Fence_Mid', [(0.4785, 0.338), (0.4785, 0.862)], 0.20, 'fence_dark')
    fence('Fence_South', [(0.4785, 0.862), (0.886, 0.860)], 0.19, 'fence_dark')
    fence('Fence_Right', [(0.886, 0.860), (0.886, 0.21)], 0.19, 'fence_dark')
    fence('Fence_GardenNorth', [(0.504, 0.617), (0.636, 0.617)], 0.06, 'fence_green', post_every=0.14, rail_r=0.004, post_r=0.005)
    fence('Fence_GardenWest', [(0.504, 0.617), (0.504, 0.866)], 0.06, 'fence_green', post_every=0.14, rail_r=0.004, post_r=0.005)
    fence('Fence_GardenEast', [(0.636, 0.617), (0.636, 0.866)], 0.06, 'fence_green', post_every=0.14, rail_r=0.004, post_r=0.005)

def build_poles_small():
    # plastic/white utility boxes / small details near temple garden (utility shed)
    mb = MB('GardenShed')
    mb.box(X(0.6375), Y(0.672), Z0, 0.085, 0.30, 0.085, 'wall_white')
    mb.box(X(0.6375), Y(0.672), Z0 + 0.085, 0.10, 0.32, 0.014, 'roof_dgreen_y')
    realize(mb, C_TEMPLE)

build_garden()
build_fences()
build_poles_small()
print('garden %.1fs' % (time.time() - T0))

# ============================================================ vegetation
def build_vegetation():
    trees = [
        # grove north of main corpus
        (0.422, 0.112, 0.95), (0.447, 0.132, 1.05), (0.470, 0.115, 0.88), (0.492, 0.138, 0.95), (0.458, 0.150, 0.82),
        (0.405, 0.128, 0.85),
        # grove south of the utility shed and around the terracotta hip building
        (0.722, 0.203, 0.86), (0.757, 0.198, 0.82), (0.792, 0.196, 0.90), (0.830, 0.202, 0.80), (0.866, 0.190, 0.80),
        (0.880, 0.212, 0.86), (0.745, 0.228, 0.82), (0.802, 0.226, 0.80),
        # grove south of the terracotta hip building
        (0.756, 0.322, 0.98), (0.792, 0.336, 1.02), (0.830, 0.346, 0.92), (0.864, 0.332, 0.86), (0.800, 0.306, 0.78),
        (0.842, 0.312, 0.76),
        # trees near fence corner (west of garden)
        (0.492, 0.468, 0.72), (0.500, 0.502, 0.78), (0.488, 0.528, 0.68),
        # right side, beyond fence
        (0.930, 0.500, 0.62), (0.945, 0.720, 0.70), (0.905, 0.745, 0.92), (0.925, 0.790, 0.82), (0.902, 0.835, 0.86),
        (0.925, 0.865, 0.80), (0.975, 0.870, 0.86),
        # bottom belt (south edge, inside and outside the fence)
        (0.475, 0.900, 0.92), (0.510, 0.886, 0.86), (0.545, 0.880, 0.82), (0.585, 0.874, 0.92), (0.625, 0.884, 0.96),
        (0.660, 0.878, 0.86), (0.700, 0.874, 0.92), (0.745, 0.880, 0.96), (0.780, 0.868, 0.86), (0.830, 0.874, 0.92),
        (0.860, 0.898, 0.86), (0.898, 0.912, 0.92), (0.940, 0.930, 0.92), (0.980, 0.950, 0.86),
        (0.500, 0.958, 0.82), (0.560, 0.985, 0.92), (0.620, 0.955, 0.96), (0.680, 0.975, 0.92), (0.740, 0.965, 0.96),
        (0.790, 0.985, 0.92), (0.850, 0.975, 0.96), (0.910, 0.985, 0.92), (0.960, 0.990, 0.86), (0.452, 0.975, 0.82),
        # bottom-left sparse
        (0.270, 0.975, 0.75), (0.340, 0.985, 0.82), (0.410, 0.962, 0.72), (0.150, 0.985, 0.75),
        # left rough meadow
        (0.030, 0.930, 0.82), (0.055, 0.985, 0.90), (0.100, 0.965, 0.76), (0.030, 0.055, 0.72), (0.100, 0.075, 0.66),
        (0.052, 0.555, 0.58), (0.036, 0.620, 0.52), (0.072, 0.502, 0.60),
        # near main corpus NW / NE
        (0.345, 0.202, 0.62), (0.420, 0.200, 0.66),
        # garden tree island
        (0.560, 0.682, 1.05),
        # small trees near paths / chapel lawn
        (0.630, 0.600, 0.55), (0.668, 0.648, 0.52), (0.775, 0.590, 0.55), (0.800, 0.655, 0.50), (0.700, 0.470, 0.50),
        (0.575, 0.520, 0.52), (0.545, 0.450, 0.58), (0.660, 0.430, 0.55),
        # top edge of the map (behind the top road)
        (0.300, 0.015, 0.70), (0.385, 0.018, 0.62), (0.470, 0.014, 0.66), (0.545, 0.016, 0.70), (0.620, 0.015, 0.64),
        (0.705, 0.014, 0.68), (0.820, 0.016, 0.72), (0.880, 0.015, 0.70), (0.955, 0.014, 0.75),
    ]
    for i, (u, v, s) in enumerate(trees):
        make_tree(C_VEG, 'Tree_%02d' % i, u, v, s, seed=100 + i * 7)

    # row of small conifers along the south wall of the main corpus (left wing)
    for i, u in enumerate(uspan(0.386, 0.472, 9)):
        make_conifer(C_VEG, 'Conifer_%02d' % i, u, 0.3015, 1.0, seed=i)
    # couple of conifers by the right wing entrance
    for i, u in enumerate((0.566, 0.648)):
        make_conifer(C_VEG, 'ConiferR_%02d' % i, u, 0.300, 0.9, seed=50 + i)

    # bushes
    bushes = [(0.03, 0.75, 0.9), (0.055, 0.86, 1.0), (0.02, 0.67, 0.8), (0.115, 0.99, 1.0), (0.20, 0.965, 0.9),
              (0.88, 0.30, 0.8), (0.90, 0.37, 0.8), (0.895, 0.44, 0.75), (0.89, 0.56, 0.7), (0.90, 0.68, 0.8),
              (0.52, 0.575, 0.7), (0.66, 0.57, 0.65), (0.86, 0.70, 0.7), (0.70, 0.86, 0.7),
              (0.045, 0.42, 0.85), (0.028, 0.33, 0.8), (0.19, 0.46, 0.7), (0.30, 0.94, 0.7)]
    for i, (u, v, s) in enumerate(bushes):
        make_bush(C_VEG, 'Bush_%02d' % i, u, v, s, seed=300 + i)

build_vegetation()
print('vegetation %.1fs' % (time.time() - T0))

# ============================================================ vehicles
CAR_PAINTS = {'white': 'carpaint_white', 'silver': 'carpaint_silver', 'black': 'carpaint_black',
              'blue': 'carpaint_blue', 'red': 'carpaint_red', 'yellow': 'carpaint_yellow'}

def make_car(collection, name, u, v, ang_deg, paint, kind='sedan'):
    mb = MB(name)
    pm = CAR_PAINTS[paint]
    gz = 0.017
    if kind == 'sedan':
        L, W, H1, H2 = 0.33, 0.140, 0.038, 0.093
        wr = 0.026
        cxs = (-0.100, 0.100)
        cab = (-0.096, 0.077, -0.046, 0.042)
    else:
        L, W, H1, H2 = 0.385, 0.152, 0.040, 0.140
        wr = 0.027
        cxs = (-0.115, 0.115)
        cab = (-0.165, 0.123, -0.135, 0.085)
    zb = gz + 0.012
    # lower body
    mb.box(0, 0, zb, L, W, H1, pm)
    # cabin (tapered), local z relative
    zc0 = zb + H1
    zc1 = gz + H2
    hx0, hx1, t0, t1 = cab
    wb, wt = W / 2 - 0.006, W / 2 - 0.024
    vs = [(-hx0, -wb, zc0), (hx1, -wb, zc0), (hx1, wb, zc0), (-hx0, wb, zc0),
          (t0, -wt, zc1), (t1, -wt, zc1), (t1, wt, zc1), (t0, wt, zc1)]
    mb.add(vs, [(4, 5, 6, 7)], pm)          # roof
    mb.add(vs, [(0, 1, 5, 4)], 'car_glass')  # side -Y
    mb.add(vs, [(1, 2, 6, 5)], 'car_glass')  # front (+X)
    mb.add(vs, [(3, 0, 4, 7)], 'car_glass')  # rear (-X)
    mb.add(vs, [(2, 3, 7, 6)], 'car_glass')  # side +Y
    # bumpers
    mb.box(L / 2 - 0.004, 0, zb - 0.002, 0.018, W * 0.96, 0.030, 'car_trim')
    mb.box(-L / 2 + 0.004, 0, zb - 0.002, 0.018, W * 0.96, 0.030, 'car_trim')
    # wheels
    for sx_ in cxs:
        for sy_ in (-(W / 2 - 0.010), (W / 2 - 0.010)):
            p0 = (sx_, sy_ - 0.022, gz + wr)
            p1 = (sx_, sy_ + 0.022, gz + wr)
            tube(mb, p0, p1, wr, wr, 'tire', seg=16, caps=True)
            tube(mb, (sx_, sy_ + (0.0225 if sy_ > 0 else -0.0245), gz + wr), (sx_, sy_ + (0.0245 if sy_ > 0 else -0.0225), gz + wr), wr * 0.55, wr * 0.55, 'car_trim', seg=12, caps=True)
    # headlights / tail lights
    mb.box(L / 2 + 0.003, -W * 0.32, zb + H1 * 0.55, 0.006, 0.034, 0.015, 'frame_white')
    mb.box(L / 2 + 0.003, W * 0.32, zb + H1 * 0.55, 0.006, 0.034, 0.015, 'frame_white')
    return realize(mb, collection, loc=(X(u), Y(v), 0.0), rotz=math.radians(ang_deg))

def build_vehicles():
    cars = [
        # left parking P1 - left column
        (0.2167, 0.252, 0, 'silver', 'sedan'), (0.2167, 0.267, 0, 'black', 'sedan'), (0.2285, 0.285, 4, 'blue', 'sedan'),
        (0.2167, 0.303, 0, 'white', 'sedan'),
        # left parking P1 - right column
        (0.2717, 0.207, 180, 'black', 'sedan'), (0.271, 0.224, 180, 'silver', 'sedan'), (0.273, 0.240, 180, 'white', 'sedan'),
        (0.271, 0.253, 180, 'red', 'sedan'), (0.2717, 0.267, 180, 'yellow', 'van'), (0.273, 0.283, 180, 'yellow', 'van'),
        (0.2717, 0.3055, 180, 'red', 'sedan'),
        # street in front of the main corpus
        (0.520, 0.3385, 0, 'white', 'sedan'), (0.552, 0.3385, 0, 'white', 'sedan'), (0.574, 0.3385, 0, 'silver', 'sedan'),
        (0.600, 0.339, 0, 'black', 'van'), (0.676, 0.3385, 0, 'black', 'sedan'),
        # right side parking strip
        (0.958, 0.500, 0, 'white', 'sedan'), (0.966, 0.545, 0, 'silver', 'sedan'), (0.955, 0.600, 0, 'red', 'sedan'),
        (0.962, 0.652, 0, 'blue', 'sedan'), (0.967, 0.700, 0, 'white', 'van'), (0.955, 0.250, 0, 'black', 'sedan'),
        (0.965, 0.290, 0, 'silver', 'sedan'), (0.955, 0.330, 0, 'white', 'sedan'), (0.965, 0.375, 0, 'red', 'sedan'),
    ]
    for i, (u, v, a, col, kind) in enumerate(cars):
        make_car(C_CAR, 'Car_%02d_%s' % (i, kind), u, v, a, col, kind)

build_vehicles()
print('vehicles %.1fs' % (time.time() - T0))

# ============================================================ world, light, camera, render settings
def build_world_light_camera():
    # --- sun
    sd = bpy.data.lights.new('Sun', 'SUN')
    sd.energy = 5.2
    sd.angle = math.radians(1.6)
    sd.color = (1.0, 0.955, 0.88)
    sun = bpy.data.objects.new('Sun', sd)
    C_LIGHT.objects.link(sun)
    sun.rotation_euler = (math.radians(45.0), 0.0, math.radians(-35.0))

    # --- world: Nishita sky (no disc) + background
    w = bpy.data.worlds.new('DaySky')
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    sky = nt.nodes.new('ShaderNodeTexSky')
    try:
        sky.sky_type = 'NISHITA'
    except Exception:
        pass
    try:
        sky.sun_disc = False
        sky.sun_elevation = math.radians(45.0)
        sky.sun_rotation = math.radians(35.0)
        sky.altitude = 150.0
        sky.air_density = 1.0
        sky.dust_density = 1.5
        sky.ozone_density = 1.0
    except Exception as e:
        print('sky params:', e)
    nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.22

    # --- camera (elevation ~62 deg, panoramic view from the south)
    cd = bpy.data.cameras.new('MapCamera')
    cd.lens = 50.0
    cd.sensor_width = 36.0
    cd.sensor_fit = 'HORIZONTAL'
    cd.clip_start = 0.5
    cd.clip_end = 300.0
    cam = bpy.data.objects.new('MapCamera', cd)
    C_LIGHT.objects.link(cam)
    el = math.radians(62.5)
    dist = 19.7
    target = Vector((0.0, -0.10, 0.10))
    dirv = Vector((0.0, -math.cos(el), math.sin(el)))
    cam.location = target + dirv * dist
    look = target - cam.location
    cam.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam

    # --- render
    scene.render.engine = 'CYCLES'
    scene.render.resolution_x = 7000
    scene.render.resolution_y = 5000
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    cy = scene.cycles
    cy.samples = 96
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    cy.max_bounces = 6
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 3
    cy.transmission_bounces = 4
    cy.transparent_max_bounces = 8
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    try:
        cy.device = 'GPU'
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type != 'CPU')
    except Exception as e:
        print('GPU setup:', e)
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

build_world_light_camera()

# ============================================================ save
try:
    bpy.ops.file.pack_all()
except Exception as e:
    print('pack:', e)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
stat = {}
for c in scene.collection.children:
    stat[c.name] = len(c.objects)
print('OBJECTS', len(bpy.data.objects), stat)
tri = 0
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        tri += sum(len(p.vertices) - 2 for p in ob.data.polygons)
print('TRIS ~', tri, 'MATERIALS', len(bpy.data.materials), 'TIME %.1fs' % (time.time() - T0))
print('SAVED', BLEND_OUT, os.path.getsize(BLEND_OUT))
print('BUILD_OK')
