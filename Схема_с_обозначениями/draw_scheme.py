# -*- coding: utf-8 -*-
"""
Рисует на готовом рисунке (зимний рендер) заголовок, значки объектов и легенду.

Запуск (из любой папки):
    python draw_scheme.py
        берёт new.jpg рядом со скриптом, пишет "Схема с обозначениями.jpg" туда же
    python draw_scheme.py <исходный рисунок> <куда сохранить>

Нужен Pillow:  pip install pillow
Шрифты Montserrat лежат в папке fonts рядом со скриптом.

Все размеры заданы в "условных" пикселях рисунка шириной 2336 px
и пересчитываются под любой размер картинки.
"""
import os
import sys
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIRS = (os.path.join(HERE, 'fonts'), r"C:\Windows\Fonts")   # сначала свои шрифты рядом со скриптом
DW = 2336.0          # эталонная ширина рисунка
DH = 1752.0          # эталонная высота рисунка

# ------------------------------------------------------------------ цвета
C_TITLE = (27, 72, 112)        # тёмно-синий: заголовок и линии
C_PANEL_EDGE = (120, 150, 185)
C_TEXT = (38, 44, 52)
C_RED = (198, 38, 58)
WHITE = (255, 255, 255)

ICONS = {
    'toilet':   (52, 67, 84),     # туалет
    'hotel':    (33, 59, 139),    # гостиница
    'sauna':    (196, 67, 16),    # сауна / котельная
    'med':      (183, 28, 29),    # медпункт
    'cafe1':    (145, 65, 16),    # кафе (1 этаж)
    'rent':     (110, 41, 217),   # прокат
    'rink':     (10, 145, 179),   # каток
    'sport':    (16, 119, 109),   # спортплощадка
    'football': (24, 164, 74),    # поле для мини-футбола
    'parking':  (30, 78, 215),    # парковка
    'church':   (162, 98, 8),     # храм
    'stadium':  (21, 84, 47),     # стадион
    'cafe':     (145, 65, 16),    # кафе
    'stage':    (189, 24, 92),    # сцена
    'angar':    (68, 82, 102),    # ангар
}

# ------------------------------------------------------------------ значки на рисунке
# (доля ширины, доля высоты, тип значка)
MARKERS = [
    (0.1940, 0.1350, 'toilet'),
    (0.2436, 0.2540, 'parking'),
    (0.3613, 0.2508, 'hotel'),
    (0.3883, 0.2509, 'sauna'),
    (0.4157, 0.2512, 'med'),
    (0.4433, 0.2512, 'cafe1'),
    (0.4703, 0.2513, 'rent'),
    (0.2420, 0.3917, 'sport'),
    (0.3099, 0.3928, 'stage'),
    (0.4155, 0.3922, 'rink'),
    (0.6336, 0.3991, 'church'),
    (0.2347, 0.7061, 'football'),
    (0.3940, 0.6890, 'stadium'),
    (0.0620, 0.7950, 'cafe'),
    (0.1250, 0.5450, 'angar'),
]

# ------------------------------------------------------------------ метка "Вы здесь"
HERE_PT = (0.3662, 0.3097)        # маленькая красная точка
HERE_TEXT_PT = (0.3665, 0.3390)   # подпись под точкой
HERE_TEXT = 'ВЫ ЗДЕСЬ'

# ------------------------------------------------------------------ легенда (5 столбцов)
LEGEND = [
    ('toilet', 'Туалет'),
    ('hotel', 'Гостиница (главное здание)'),
    ('sauna', 'Сауна (1 этаж)'),
    ('med', 'Медпункт (1 этаж)'),
    ('cafe1', 'Кафе (1 этаж)'),
    ('rent', 'Прокат (цокольный этаж)'),
    ('rink', 'Каток'),
    ('sport', 'Спортплощадка'),
    ('football', 'Поле для мини-футбола'),
    ('parking', 'Парковка'),
    ('church', 'Храм Рождества Христова'),
    ('stadium', 'Стадион'),
    ('cafe', 'Кафе'),
    ('stage', 'Сцена'),
    ('angar', 'Ангар'),
]

# ------------------------------------------------------------------ геометрия (в px эталона 2336x1752)
TITLE_BOX = (782, 27, 1559, 140)      # белая плашка заголовка
TITLE_RADIUS = 26
TITLE_SIZE = 53
TITLE_TEXT = 'Схема лыжного центра'

LEGEND_BOX = (38, 1482, 2298, 1728)   # белая плашка легенды
LEGEND_RADIUS = 22
LEG_HEAD_POS = (73, 1545)             # заголовок "УСЛОВНЫЕ ОБОЗНАЧЕНИЯ"
LEG_HEAD_SIZE = 26
LEG_LINE_Y = 1558
LEG_LINE_X = (72, 2264)
LEG_ICON_X = (92, 530, 968, 1406, 1844)
LEG_ICON_Y = (1589, 1641, 1693)
LEG_ICON_R = 17.5
LEG_TEXT_DX = 34
LEG_TEXT_SIZE = 22

MARKER_R = 26.5                       # радиус цветного кружка значка на рисунке
HERE_DOT_R = 8.0
HERE_TEXT_SIZE = 21

SS = 3                                # сглаживание значков (суперсэмплинг)


def font(weight, size):
    """Montserrat нужной жирности, иначе запасной шрифт."""
    size = max(6, int(round(size)))
    for fd in FONT_DIRS:
        for name in ("Montserrat-%s.ttf" % weight, "DejaVuSans.ttf", "arial.ttf"):
            p = os.path.join(fd, name)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except OSError:
                    pass
    return ImageFont.load_default()


# ================================================================== глифы (белые фигуры внутри кружка)
def _rr(d, c, r, x0, y0, x1, y1, rad, fill=WHITE):
    d.rounded_rectangle([c + x0 * r, c + y0 * r, c + x1 * r, c + y1 * r],
                        radius=max(1, rad * r), fill=fill)


def _line(d, c, r, pts, w, fill=WHITE):
    d.line([(c + x * r, c + y * r) for x, y in pts], fill=fill, width=max(1, int(round(w * r))), joint='curve')


def _steam(d, c, r, xs, y0, y1, w=0.085):
    n = 18
    for k, x in enumerate(xs):
        pts = []
        for i in range(n + 1):
            t = i / n
            yy = y0 + (y1 - y0) * t
            xx = x + 0.065 * math.sin(2 * math.pi * 1.15 * t + k * 1.2)
            pts.append((xx, yy))
        _line(d, c, r, pts, w)


def draw_glyph(d, kind, c, r):
    """Белый значок внутри кружка: c — центр, r — радиус цветного круга (в px)."""
    if kind == 'toilet':
        d.text((c, c + 0.02 * r), 'WC', font=font('Bold', r * 0.74), fill=WHITE, anchor='mm')
    elif kind == 'parking':
        d.text((c, c + 0.02 * r), 'P', font=font('Bold', r * 1.34), fill=WHITE, anchor='mm')
    elif kind == 'hotel':
        _rr(d, c, r, -0.66, -0.44, -0.50, 0.36, 0.06)     # спинка
        _rr(d, c, r, -0.60, 0.06, 0.64, 0.30, 0.07)       # матрас
        _rr(d, c, r, -0.42, -0.18, -0.12, -0.04, 0.06)    # подушка
        _rr(d, c, r, 0.48, 0.30, 0.62, 0.44, 0.03)        # ножка
    elif kind == 'sauna':
        _steam(d, c, r, (-0.30, 0.0, 0.30), -0.58, -0.14, 0.095)
        _rr(d, c, r, -0.60, 0.02, 0.60, 0.12, 0.05)       # обод чаши
        d.pieslice([c - 0.55 * r, c - 0.34 * r, c + 0.55 * r, c + 0.52 * r],
                   start=0, end=180, fill=WHITE)
    elif kind == 'med':
        _rr(d, c, r, -0.54, -0.17, 0.54, 0.17, 0.08)
        _rr(d, c, r, -0.17, -0.54, 0.17, 0.54, 0.08)
    elif kind in ('cafe1', 'cafe'):
        _steam(d, c, r, (-0.26, -0.02), -0.60, -0.26, 0.085)
        _rr(d, c, r, -0.46, -0.10, 0.22, 0.34, 0.11)      # кружка
        d.arc([c + 0.02 * r, c - 0.06 * r, c + 0.46 * r, c + 0.28 * r],
              start=-80, end=80, fill=WHITE, width=max(1, int(round(0.11 * r))))
        _rr(d, c, r, -0.54, 0.42, 0.44, 0.50, 0.04)       # блюдце
    elif kind == 'rent':
        _line(d, c, r, [(-0.44, 0.44), (0.28, -0.44)], 0.17)
        d.ellipse([c + 0.18 * r, c - 0.56 * r, c + 0.44 * r, c - 0.30 * r], fill=WHITE)
        _line(d, c, r, [(-0.52, 0.46), (-0.24, 0.46)], 0.15)
    elif kind == 'rink':
        d.polygon([(c - 0.22 * r, c - 0.50 * r), (c + 0.12 * r, c - 0.50 * r), (c + 0.12 * r, c - 0.04 * r),
                   (c + 0.46 * r, c + 0.04 * r), (c + 0.54 * r, c + 0.16 * r), (c + 0.54 * r, c + 0.28 * r),
                   (c - 0.22 * r, c + 0.28 * r)], fill=WHITE)              # ботинок конька
        _rr(d, c, r, -0.10, 0.28, 0.00, 0.38, 0.02)
        _rr(d, c, r, 0.24, 0.28, 0.34, 0.38, 0.02)
        _rr(d, c, r, -0.28, 0.38, 0.60, 0.48, 0.05)            # лезвие
    elif kind == 'sport':
        _rr(d, c, r, -0.60, -0.12, 0.60, 0.12, 0.06)      # гриф
        _rr(d, c, r, -0.68, -0.36, -0.44, 0.36, 0.08)     # левый блин
        _rr(d, c, r, 0.44, -0.36, 0.68, 0.36, 0.08)       # правый блин
    elif kind == 'football':
        d.ellipse([c - 0.50 * r, c - 0.50 * r, c + 0.50 * r, c + 0.50 * r],
                  outline=WHITE, width=max(1, int(round(0.11 * r))))
        for ang in (0, 60, 120):
            a = math.radians(ang)
            _line(d, c, r, [(-0.44 * math.cos(a), -0.44 * math.sin(a)),
                            (0.44 * math.cos(a), 0.44 * math.sin(a))], 0.075)
    elif kind == 'stadium':
        d.ellipse([c - 0.52 * r, c - 0.52 * r, c + 0.52 * r, c + 0.52 * r],
                  outline=WHITE, width=max(1, int(round(0.11 * r))))
        d.ellipse([c - 0.27 * r, c - 0.27 * r, c + 0.27 * r, c + 0.27 * r],
                  outline=WHITE, width=max(1, int(round(0.09 * r))))
    elif kind == 'church':
        bulb = [(0.0, -0.20), (0.14, -0.05), (0.30, 0.10), (0.36, 0.26), (0.28, 0.42), (0.12, 0.50),
                (0.0, 0.50), (-0.12, 0.50), (-0.28, 0.42), (-0.36, 0.26), (-0.30, 0.10), (-0.14, -0.05)]
        d.polygon([(c + x * r, c + y * r) for x, y in bulb], fill=WHITE)
        _rr(d, c, r, -0.22, 0.46, 0.22, 0.56, 0.03)
        _line(d, c, r, [(0.0, -0.62), (0.0, -0.16)], 0.10)     # крест
        _line(d, c, r, [(-0.18, -0.44), (0.18, -0.44)], 0.09)
    elif kind == 'stage':
        _rr(d, c, r, -0.19, -0.56, 0.19, 0.04, 0.19)      # капсула
        d.arc([c - 0.34 * r, c + 0.00 * r, c + 0.34 * r, c + 0.40 * r],
              start=0, end=180, fill=WHITE, width=max(1, int(round(0.10 * r))))
        _line(d, c, r, [(0.0, 0.38), (0.0, 0.58)], 0.10)
        _rr(d, c, r, -0.24, 0.56, 0.24, 0.64, 0.03)
    elif kind == 'angar':
        d.pieslice([c - 0.56 * r, c - 0.26 * r, c + 0.56 * r, c + 0.62 * r], start=180, end=360, fill=WHITE)
        _rr(d, c, r, -0.62, 0.14, 0.62, 0.28, 0.04)


# ================================================================== рисование
def paste_panel(im, box, radius, fill, edge, width):
    """Белая полупрозрачная плашка со скруглёнными углами."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    w, h = x1 - x0, y1 - y0
    ss = 2
    t = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=int(radius * ss),
                         fill=fill, outline=edge, width=max(1, int(round(width * ss))))
    t = t.resize((w, h), Image.LANCZOS)
    im.paste(t, (x0, y0), t)


def paste_icon(im, cx, cy, R, kind):
    """Круглый значок: тень, тёмный ободок, белое кольцо, цвет, белый глиф."""
    pad = R * 1.78
    side = int(math.ceil(pad * 2))
    big = side * SS
    tile = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    c = big / 2.0
    r = R * SS
    # тень
    sh = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([c - r * 1.30, c - r * 1.24 + r * 0.16, c + r * 1.30, c + r * 1.36 + r * 0.16],
                               fill=(8, 18, 32, 95))
    tile = Image.alpha_composite(tile, sh.filter(ImageFilter.GaussianBlur(r * 0.13)))
    d = ImageDraw.Draw(tile)
    d.ellipse([c - r * 1.17, c - r * 1.17, c + r * 1.17, c + r * 1.17], fill=(24, 40, 58, 255))
    d.ellipse([c - r * 1.09, c - r * 1.09, c + r * 1.09, c + r * 1.09], fill=(250, 250, 248, 255))
    col = ICONS[kind]
    d.ellipse([c - r, c - r, c + r, c + r], fill=col + (255,))
    draw_glyph(d, kind, c, r)
    tile = tile.resize((side, side), Image.LANCZOS)
    im.paste(tile, (int(round(cx - pad)), int(round(cy - pad))), tile)


def draw_here(im, S):
    """Красная точка и подпись 'ВЫ ЗДЕСЬ'."""
    W, H = im.size
    d = ImageDraw.Draw(im)
    cx, cy = HERE_PT[0] * W, HERE_PT[1] * H
    r = HERE_DOT_R * S
    # точка с белой серединкой
    ss = 3
    side = int(math.ceil(r * 4))
    t = Image.new('RGBA', (side * ss, side * ss), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    cc = side * ss / 2.0
    td.ellipse([cc - r * 1.35, cc - r * 1.35, cc + r * 1.35, cc + r * 1.35], fill=(250, 250, 250, 255))
    td.ellipse([cc - r * 1.10, cc - r * 1.10, cc + r * 1.10, cc + r * 1.10], fill=C_RED + (255,))
    td.ellipse([cc - r * 0.40, cc - r * 0.40, cc + r * 0.40, cc + r * 0.40], fill=(250, 250, 250, 255))
    t = t.resize((side, side), Image.LANCZOS)
    im.paste(t, (int(round(cx - side / 2.0)), int(round(cy - side / 2.0))), t)
    d.text((HERE_TEXT_PT[0] * W, HERE_TEXT_PT[1] * H), HERE_TEXT,
           font=font('Bold', HERE_TEXT_SIZE * S), fill=C_RED, anchor='mm')


def draw_all(im):
    W, H = im.size
    S = W / DW
    d = ImageDraw.Draw(im)

    # --- заголовок
    paste_panel(im, [v * S for v in TITLE_BOX], TITLE_RADIUS * S,
                fill=(246, 248, 251, 236), edge=C_PANEL_EDGE, width=2 * S)
    tx = (TITLE_BOX[0] + TITLE_BOX[2]) / 2.0 * S
    ty = (TITLE_BOX[1] + TITLE_BOX[3]) / 2.0 * S
    d.text((tx, ty - 1.0 * S), TITLE_TEXT, font=font('Bold', TITLE_SIZE * S), fill=C_TITLE, anchor='mm')

    # --- легенда
    paste_panel(im, [v * S for v in LEGEND_BOX], LEGEND_RADIUS * S,
                fill=(246, 248, 251, 232), edge=C_PANEL_EDGE, width=2 * S)
    d.text((LEG_HEAD_POS[0] * S, LEG_HEAD_POS[1] * S), 'УСЛОВНЫЕ ОБОЗНАЧЕНИЯ',
           font=font('Bold', LEG_HEAD_SIZE * S), fill=C_TITLE, anchor='lm')
    d.line([(LEG_LINE_X[0] * S, LEG_LINE_Y * S), (LEG_LINE_X[1] * S, LEG_LINE_Y * S)],
           fill=C_TITLE, width=max(1, int(round(2 * S))))
    f_item = font('Regular', LEG_TEXT_SIZE * S)
    for i, (kind, label) in enumerate(LEGEND):
        col, row = i % 5, i // 5
        if col >= len(LEG_ICON_X) or row >= len(LEG_ICON_Y):
            continue
        x, y = LEG_ICON_X[col] * S, LEG_ICON_Y[row] * S
        paste_icon(im, x, y, LEG_ICON_R * S, kind)
        d.text((x + LEG_TEXT_DX * S, y + 0.5 * S), label, font=f_item, fill=C_TEXT, anchor='lm')

    # --- значки на рисунке
    for (u, v, kind) in MARKERS:
        paste_icon(im, u * W, v * H, MARKER_R * S, kind)

    # --- "Вы здесь"
    draw_here(im, S)
    return im


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'new.jpg')
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'Схема с обозначениями.jpg')
    if not os.path.exists(base):
        raise SystemExit('Нет файла: %s' % base)
    im = Image.open(base).convert('RGB')
    draw_all(im)
    if out.lower().endswith(('.jpg', '.jpeg')):
        im.save(out, quality=92, subsampling=0)
    else:
        im.save(out)
    print('OK', out, im.size)


if __name__ == '__main__':
    main()
