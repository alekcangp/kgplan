# -*- coding: utf-8 -*-
"""
Рисует на готовом рисунке (летний рендер) заголовок, значки объектов и легенду.
Результат повторяет зимнюю схему, но каток заменён на баскетбольную площадку.

Запуск (из любой папки):
    python draw_scheme_s.py
        берёт source_s.jpg рядом со скриптом, пишет "plan_s.jpg" туда же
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
C_TITLE = (23, 62, 101)        # тёмно-синий: заголовок, шапка легенды, линия
C_PANEL_EDGE = (120, 150, 185)
C_RING = (96, 106, 124)        # тонкая обводка значков
C_TEXT = (38, 44, 52)
C_RED = (220, 38, 37)
WHITE = (255, 255, 255)

ICONS = {
    'toilet':   (50, 65, 84),     # туалет
    'hotel':    (30, 59, 139),    # гостиница
    'sauna':    (195, 65, 13),    # сауна
    'med':      (184, 28, 29),    # медпункт
    'cafe1':    (146, 64, 14),    # кафе (1 этаж)
    'rent':     (109, 40, 217),   # прокат
    'basket':   (194, 89, 24),    # баскетбольная площадка
    'sport':    (14, 118, 109),   # спортплощадка
    'football': (23, 163, 74),    # поле для мини-футбола
    'parking':  (29, 78, 215),    # парковка
    'church':   (161, 97, 7),     # храм
    'stadium':  (21, 83, 46),     # стадион
    'cafe':     (146, 64, 14),    # кафе
    'stage':    (189, 24, 92),    # сцена
    'angar':    (220, 38, 37),    # ангар
}

# ------------------------------------------------------------------ значки на рисунке
# (доля ширины, доля высоты, тип значка) — как на plan.jpg
MARKERS = [
    (0.19906, 0.14041, 'toilet'),
    (0.24340, 0.25377, 'parking'),
    (0.36109, 0.25051, 'hotel'),
    (0.38810, 0.25068, 'sauna'),
    (0.41554, 0.25097, 'med'),
    (0.44306, 0.25080, 'cafe1'),
    (0.47012, 0.25103, 'rent'),
    (0.29953, 0.38910, 'sport'),
    (0.36075, 0.38967, 'stage'),
    (0.43754, 0.39070, 'basket'),
    (0.63339, 0.39880, 'church'),
    (0.23788, 0.70759, 'football'),
    (0.38592, 0.67894, 'stadium'),
    (0.07491, 0.73938, 'cafe'),
    (0.12269, 0.54772, 'angar'),
]

# ------------------------------------------------------------------ метка "Вы здесь" (в px эталона 2336x1752)
HERE_DOT = (853.5, 547.5)            # центр красной точки
HERE_DOT_R = 12.0                    # радиус красного круга
HERE_TEXT = 'Вы здесь'
HERE_TEXT_BOX = (885, 537, 1031, 567)   # видимые буквы надписи: x0, y0, x1, y1
HERE_TEXT_HALO = 5.0                 # белая обводка букв

# ------------------------------------------------------------------ легенда (5 столбцов по 3 строки)
LEGEND = [
    ('toilet', 'Туалет'),
    ('hotel', 'Гостиница (главное здание)'),
    ('sauna', 'Сауна (1 этаж)'),
    ('med', 'Медпункт (1 этаж)'),
    ('cafe1', 'Кафе (1 этаж)'),
    ('rent', 'Прокат (цокольный этаж)'),
    ('basket', 'Баскетбольная площадка'),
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
TITLE_BOX = (776, 26, 1559, 130)         # белая плашка заголовка
TITLE_RADIUS = 22
TITLE_TEXT = 'Схема лыжного центра'
TITLE_TEXT_BOX = (848, 60, 1487, 113)    # видимые буквы заголовка: x0, y0, x1, y1

LEGEND_BOX = (36, 1492, 2299, 1733)      # белая плашка легенды
LEGEND_RADIUS = 20
LEG_HEAD_TEXT = 'УСЛОВНЫЕ ОБОЗНАЧЕНИЯ'
LEG_HEAD_BOX = (73, 1520, 407, 1537)     # видимые буквы шапки легенды
LEG_LINE_Y = 1557
LEG_LINE_X = (72, 2263)
LEG_ICON_X = (92, 530, 968, 1406, 1844)
LEG_ICON_Y = (1587, 1639, 1691)
LEG_ICON_R = 17.0
LEG_TEXT_DX = 29
LEG_TEXT_DY = 3.5
LEG_TEXT_SIZE = 20.8
LEG_TEXT_STRETCH = 1.17                  # буквы в plan.jpg чуть выше и уже, чем у Montserrat

MARKER_R = 27.0                          # радиус цветного кружка значка на рисунке

SS = 3                                   # сглаживание значков (суперсэмплинг)


def font(weight, size):
    """Montserrat нужной жирности, иначе запасной шрифт."""
    size = max(6, float(size))
    for d in FONT_DIRS:
        for name in ("Montserrat-%s.ttf" % weight, "DejaVuSans.ttf", "arial.ttf"):
            p = os.path.join(d, name)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except OSError:
                    pass
    return ImageFont.load_default()


def text_image(text, weight, size_px, fill):
    """Картинка RGBA, обрезанная точно по видимым буквам."""
    f = font(weight, size_px)
    tmp = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    x0, y0, x1, y1 = tmp.textbbox((0, 0), text, font=f)
    w, h = int(math.ceil(x1 - x0)) + 4, int(math.ceil(y1 - y0)) + 4
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - x0, 2 - y0), text, font=f, fill=fill + (255,))
    return im


def paste_text_box(im, text, weight, box, fill, halo=0.0, halo_fill=(250, 250, 248)):
    """Текст, вписанный точно в прямоугольник видимых букв (px эталона).
    halo — ширина светлой обводки вокруг букв (px эталона)."""
    W, H = im.size
    S = W / DW
    x0, y0, x1, y1 = box
    tw, th = int(round((x1 - x0) * S)), int(round((y1 - y0) * S))
    px, py = int(round(x0 * S)), int(round(y0 * S))
    if halo > 0:
        # рисуем буквы с обводкой на увеличенной копии, потом подгоняем по размеру букв
        F = th * 3.0
        f = font(weight, F)
        tmp = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
        ix0, iy0, ix1, iy1 = tmp.textbbox((0, 0), text, font=f)
        ink_w, ink_h = float(ix1 - ix0), float(iy1 - iy0)
        sx, sy = tw / ink_w, th / ink_h
        sw = max(1, int(round(halo * S / min(sx, sy))))
        M = sw + 4
        W0, H0 = int(math.ceil(ink_w)) + 2 * M, int(math.ceil(ink_h)) + 2 * M
        layer = Image.new('RGBA', (W0, H0), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((M - ix0, M - iy0), text, font=f, fill=fill + (255,),
                                   stroke_width=sw, stroke_fill=halo_fill + (255,))
        W1, H1 = max(1, int(round(W0 * sx))), max(1, int(round(H0 * sy)))
        layer = layer.resize((W1, H1), Image.LANCZOS)
        im.paste(layer, (px - int(round(M * sx)), py - int(round(M * sy))), layer)
    else:
        img = text_image(text, weight, th * 3.0, fill)
        img = img.resize((tw, th), Image.LANCZOS)
        im.paste(img, (px, py), img)


def paste_text_left(im, x_left, y_center, text, weight, size, fill, stretch=1.0):
    """Текст: левый край букв в x_left, середина по высоте в y_center (px эталона)."""
    W, H = im.size
    S = W / DW
    img = text_image(text, weight, size * S, fill)
    if abs(stretch - 1.0) > 1e-3:
        img = img.resize((img.size[0], max(1, int(round(img.size[1] * stretch)))), Image.LANCZOS)
    im.paste(img, (int(round(x_left * S)), int(round(y_center * S - img.size[1] / 2.0))), img)


# ================================================================== глифы (белые фигуры внутри кружка)
def _rr(d, c, r, x0, y0, x1, y1, rad, fill=WHITE):
    d.rounded_rectangle([c + x0 * r, c + y0 * r, c + x1 * r, c + y1 * r],
                        radius=max(1, rad * r), fill=fill)


def _line(d, c, r, pts, w, fill=WHITE):
    d.line([(c + x * r, c + y * r) for x, y in pts], fill=fill, width=max(1, int(round(w * r))), joint='curve')


def _steam(d, c, r, xs, y0, y1, w=0.10):
    n = 18
    for k, x in enumerate(xs):
        pts = []
        for i in range(n + 1):
            t = i / n
            yy = y0 + (y1 - y0) * t
            xx = x + 0.055 * math.sin(2 * math.pi * 1.15 * t + k * 1.1)
            pts.append((xx, yy))
        _line(d, c, r, pts, w)


def _poly(d, c, r, pts, fill=WHITE):
    d.polygon([(c + x * r, c + y * r) for x, y in pts], fill=fill)


def draw_glyph(d, kind, c, r):
    """Белый значок внутри кружка: c — центр, r — радиус цветного круга (в px)."""
    col = ICONS.get(kind, (0, 0, 0))
    if kind == 'toilet':
        d.text((c, c + 0.02 * r), 'WC', font=font('Bold', r * 0.62), fill=WHITE, anchor='mm')
    elif kind == 'parking':
        d.text((c, c + 0.02 * r), 'P', font=font('Bold', r * 1.14), fill=WHITE, anchor='mm')
    elif kind == 'hotel':
        _rr(d, c, r, -0.66, -0.44, -0.50, 0.36, 0.06)     # спинка
        _rr(d, c, r, -0.60, 0.06, 0.64, 0.30, 0.07)       # матрас
        _rr(d, c, r, -0.42, -0.18, -0.12, -0.04, 0.06)    # подушка
        _rr(d, c, r, 0.48, 0.30, 0.62, 0.44, 0.03)        # ножка
    elif kind == 'sauna':
        # чаша с паром: три волнистые струйки и полукруглая чаша
        _steam(d, c, r, (-0.29, 0.0, 0.29), -0.66, -0.10, 0.115)
        d.pieslice([c - 0.54 * r, c - 0.26 * r, c + 0.54 * r, c + 0.66 * r], start=0, end=180, fill=WHITE)
    elif kind == 'med':
        _rr(d, c, r, -0.52, -0.15, 0.52, 0.15, 0.07)
        _rr(d, c, r, -0.15, -0.52, 0.15, 0.52, 0.07)
    elif kind in ('cafe1', 'cafe'):
        _steam(d, c, r, (-0.30, -0.02), -0.70, -0.30, 0.11)
        _rr(d, c, r, -0.52, -0.12, 0.22, 0.34, 0.12)      # кружка
        d.arc([c + 0.00 * r, c - 0.08 * r, c + 0.48 * r, c + 0.28 * r],
              start=-80, end=80, fill=WHITE, width=max(1, int(round(0.12 * r))))
        _rr(d, c, r, -0.58, 0.42, 0.42, 0.52, 0.05)       # блюдце
    elif kind == 'rent':
        _line(d, c, r, [(-0.46, 0.40), (0.14, -0.24)], 0.18)
        _line(d, c, r, [(-0.18, 0.46), (0.32, -0.08)], 0.11)
        d.ellipse([c + 0.24 * r, c - 0.54 * r, c + 0.50 * r, c - 0.28 * r], fill=WHITE)
    elif kind == 'basket':
        # баскетбольный мяч: белый круг и цветные швы
        d.ellipse([c - 0.50 * r, c - 0.50 * r, c + 0.50 * r, c + 0.50 * r], fill=WHITE)
        w = max(1, int(round(0.085 * r)))
        d.line([(c, c - 0.50 * r), (c, c + 0.50 * r)], fill=col, width=w)
        d.line([(c - 0.50 * r, c), (c + 0.50 * r, c)], fill=col, width=w)
        d.arc([c - 0.86 * r, c - 0.30 * r, c - 0.14 * r, c + 0.30 * r],
              start=-70, end=70, fill=col, width=w)
        d.arc([c + 0.14 * r, c - 0.30 * r, c + 0.86 * r, c + 0.30 * r],
              start=110, end=250, fill=col, width=w)
    elif kind == 'sport':
        _rr(d, c, r, -0.60, -0.12, 0.60, 0.12, 0.06)      # гриф
        _rr(d, c, r, -0.68, -0.34, -0.46, 0.34, 0.08)     # левый блин
        _rr(d, c, r, 0.46, -0.34, 0.68, 0.34, 0.08)       # правый блин
    elif kind == 'football':
        # белый мяч с цветными швами
        d.ellipse([c - 0.50 * r, c - 0.50 * r, c + 0.50 * r, c + 0.50 * r], fill=WHITE)
        w = max(1, int(round(0.075 * r)))
        verts = []
        for i in range(5):
            a = math.radians(-90 + 72 * i)
            verts.append((c + 0.19 * r * math.cos(a), c + 0.19 * r * math.sin(a)))
        d.line(verts + [verts[0]], fill=col, width=w, joint='curve')
        for i in range(5):
            a = math.radians(-90 + 72 * i)
            d.line([verts[i], (c + 0.50 * r * math.cos(a), c + 0.50 * r * math.sin(a))], fill=col, width=w)
    elif kind == 'stadium':
        d.ellipse([c - 0.50 * r, c - 0.50 * r, c + 0.50 * r, c + 0.50 * r],
                  outline=WHITE, width=max(1, int(round(0.13 * r))))
        d.ellipse([c - 0.22 * r, c - 0.22 * r, c + 0.22 * r, c + 0.22 * r],
                  outline=WHITE, width=max(1, int(round(0.10 * r))))
    elif kind == 'church':
        # купол-луковица на основании и крест
        _poly(d, c, r, [(-0.15, 0.16), (0.15, 0.16), (0.36, 0.52), (-0.36, 0.52)])
        bulb = [(0.0, -0.26), (0.09, -0.10), (0.22, 0.06), (0.27, 0.20), (0.20, 0.34), (0.09, 0.44),
                (0.0, 0.46), (-0.09, 0.44), (-0.20, 0.34), (-0.27, 0.20), (-0.22, 0.06), (-0.09, -0.10)]
        _poly(d, c, r, bulb)
        _line(d, c, r, [(0.0, -0.66), (0.0, -0.20)], 0.10)     # крест
        _line(d, c, r, [(-0.20, -0.48), (0.20, -0.48)], 0.09)
    elif kind == 'stage':
        _rr(d, c, r, -0.18, -0.56, 0.18, 0.04, 0.18)      # капсула
        d.arc([c - 0.33 * r, c + 0.00 * r, c + 0.33 * r, c + 0.40 * r],
              start=0, end=180, fill=WHITE, width=max(1, int(round(0.10 * r))))
        _line(d, c, r, [(0.0, 0.38), (0.0, 0.58)], 0.10)
        _rr(d, c, r, -0.24, 0.56, 0.24, 0.64, 0.03)
    elif kind == 'angar':
        # ангар: широкий купол с арочным проёмом внизу
        d.pieslice([c - 0.56 * r, c - 0.30 * r, c + 0.56 * r, c + 0.62 * r], start=180, end=360, fill=WHITE)
        _rr(d, c, r, -0.56, 0.14, 0.56, 0.50, 0.02)
        d.pieslice([c - 0.19 * r, c + 0.12 * r, c + 0.19 * r, c + 0.50 * r], start=180, end=360, fill=col)
        d.rectangle([c - 0.19 * r, c + 0.31 * r, c + 0.19 * r, c + 0.52 * r], fill=col)


# ================================================================== рисование
def paste_panel(im, box, radius, fill, edge, width):
    """Белая полупрозрачная плашка со скруглёнными углами."""
    S = im.size[0] / DW
    x0, y0, x1, y1 = [int(round(v * S)) for v in box]
    w, h = x1 - x0, y1 - y0
    ss = 2
    t = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=int(radius * S * ss),
                         fill=fill, outline=edge, width=max(1, int(round(width * S * ss))))
    t = t.resize((w, h), Image.LANCZOS)
    im.paste(t, (x0, y0), t)


def paste_icon(im, cx, cy, R, kind):
    """Круглый значок: мягкая тень, тонкая обводка, белое кольцо, цвет, белый глиф."""
    pad = R * 1.72
    side = int(math.ceil(pad * 2))
    big = side * SS
    tile = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    c = big / 2.0
    r = R * SS
    # тень
    sh = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([c - r * 1.20, c - r * 1.18 + r * 0.10, c + r * 1.20, c + r * 1.24 + r * 0.10],
                               fill=(8, 18, 32, 60))
    tile = Image.alpha_composite(tile, sh.filter(ImageFilter.GaussianBlur(r * 0.09)))
    d = ImageDraw.Draw(tile)
    d.ellipse([c - r * 1.14, c - r * 1.14, c + r * 1.14, c + r * 1.14], fill=C_RING + (255,))
    d.ellipse([c - r * 1.065, c - r * 1.065, c + r * 1.065, c + r * 1.065], fill=(250, 250, 248, 255))
    col = ICONS[kind]
    d.ellipse([c - r, c - r, c + r, c + r], fill=col + (255,))
    draw_glyph(d, kind, c, r)
    tile = tile.resize((side, side), Image.LANCZOS)
    im.paste(tile, (int(round(cx - pad)), int(round(cy - pad))), tile)


def draw_here(im, S):
    """Красная точка (тёмная обводка, белое кольцо) и подпись 'Вы здесь' с белой обводкой."""
    cx, cy = HERE_DOT[0] * S, HERE_DOT[1] * S
    R = HERE_DOT_R * S
    pad = R * 1.72 + 2 * S
    side = int(math.ceil(pad * 2))
    ss = 3
    r = R * ss
    t = Image.new('RGBA', (side * ss, side * ss), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    cc = side * ss / 2.0
    td.ellipse([cc - r * 1.72, cc - r * 1.72, cc + r * 1.72, cc + r * 1.72], fill=(18, 38, 62, 255))
    td.ellipse([cc - r * 1.47, cc - r * 1.47, cc + r * 1.47, cc + r * 1.47], fill=(252, 252, 250, 255))
    td.ellipse([cc - r, cc - r, cc + r, cc + r], fill=C_RED + (255,))
    t = t.resize((side, side), Image.LANCZOS)
    im.paste(t, (int(round(cx - side / 2.0)), int(round(cy - side / 2.0))), t)
    paste_text_box(im, HERE_TEXT, 'ExtraBold', HERE_TEXT_BOX, C_RED, halo=HERE_TEXT_HALO)


def draw_all(im):
    W, H = im.size
    S = W / DW
    d = ImageDraw.Draw(im)

    # --- заголовок
    paste_panel(im, TITLE_BOX, TITLE_RADIUS, fill=(246, 248, 251, 236), edge=C_PANEL_EDGE, width=2)
    paste_text_box(im, TITLE_TEXT, 'ExtraBold', TITLE_TEXT_BOX, C_TITLE)

    # --- легенда
    paste_panel(im, LEGEND_BOX, LEGEND_RADIUS, fill=(246, 248, 251, 232), edge=C_PANEL_EDGE, width=2)
    paste_text_box(im, LEG_HEAD_TEXT, 'ExtraBold', LEG_HEAD_BOX, C_TITLE)
    d.line([(LEG_LINE_X[0] * S, LEG_LINE_Y * S), (LEG_LINE_X[1] * S, LEG_LINE_Y * S)],
           fill=C_TITLE, width=max(1, int(round(2 * S))))
    for i, (kind, label) in enumerate(LEGEND):
        col, row = i % 5, i // 5
        if col >= len(LEG_ICON_X) or row >= len(LEG_ICON_Y):
            continue
        x, y = LEG_ICON_X[col] * S, LEG_ICON_Y[row] * S
        paste_icon(im, x, y, LEG_ICON_R * S, kind)
        paste_text_left(im, LEG_ICON_X[col] + LEG_TEXT_DX, LEG_ICON_Y[row] + LEG_TEXT_DY,
                        label, 'Medium', LEG_TEXT_SIZE, C_TEXT, stretch=LEG_TEXT_STRETCH)

    # --- значки на рисунке
    for (u, v, kind) in MARKERS:
        paste_icon(im, u * W, v * H, MARKER_R * S, kind)

    # --- "Вы здесь"
    draw_here(im, S)
    return im


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'source_s.jpg')
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'plan_s.jpg')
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
