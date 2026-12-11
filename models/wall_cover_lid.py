# -*- coding: utf-8 -*-
"""
Крышка отверстия в стене 165x120 мм с фактурой декоративной штукатурки.

Геометрия (все размеры в мм, STL в мм):
  - Лицевая пластина 120 (ширина X) x 165 (высота Y), толщина PLATE_T=1.6 —
    тонкая кайма заподлицо: лицевая поверхность с фактурой выступает над
    стеной максимум на 1.6 + 1.0 (фактура) ~= 2.6 мм.
  - Правые углы (верхний и нижний) скруглены R5, левые — прямые:
    левый край заходит под штукатурку/стену.
  - Сзади по правому, верхнему и нижнему краям — язычок: выступ каймы
    за язычок TONGUE_INSET=5 мм с трёх сторон, выступ назад
    TONGUE_DEPTH=6 мм от задней плоскости пластины, полоса TONGUE_W=3.
    Слева язычка нет (язычок — П-образная рамка, открытая влево).
    Углы язычка скруглены: внешний контур R5 (TONGUE_CORNER_R) с
    собственными центрами дуг (отступ 5 мм от краёв пластины),
    внутренний контур R2 концентрично внешнему.
  - Левый край: клиновидный сход на нет — толщина плавно (smoothstep)
    уменьшается от 1.6 мм до WEDGE_TIP_T=0.8 мм на последних
    LEFT_WEDGE_W=12 мм.
  - Лицевая сторона: фаска CHAMFER=1.2 мм под 45° по правому, верхнему
    и нижнему краям (у левого края фаску заменяет клин), фактура у краёв
    сходит на нет (полоса EDGE_FADE=4 мм поверх фаски).

Тело крышки собрано CSG на manifold3d: пластина — призма по точному
rounded-rect контуру (дуги с шагом ARC_STEP_DEG=1.5°, погрешность хорды
<0.001 мм), язычок — внешняя призма минус внутренняя, клин и фаска —
вычитанием призм-резов. Фактура — отдельной плитой-сеткой (верх с
высотами по карте, низ внутри пластины), union с телом.

Фактура штукатурки — настоящие бесшовные displacement-карты с Poly Haven
(CC0):
  - Grey Plaster 03 (основная, мягкие бугорки):
    https://polyhaven.com/a/grey_plaster_03
    файл: img/grey_plaster_03_disp_2k.jpg
    https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grey_plaster_03/grey_plaster_03_disp_2k.jpg
  - White Stucco 02 (мелкое зерно, 20% в бленде):
    https://polyhaven.com/a/white_stucco_02
    файл: img/white_stucco_02_disp_2k.jpg
    https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/white_stucco_02/white_stucco_02_disp_2k.jpg
Масштаб: тайл TEXTURE_TILE_MM=180 мм; бугорки основной карты ~15-20 мм,
зерно второй ~3-4 мм — как на фото пользователя. Кроп 120x165 мм по
центру тайла. Карта высот: grayscale -> гауссово сглаживание ->
нормализация по перцентилям 1-99 -> бленд 80/20 -> нормализация ->
глубина TEXTURE_DEPTH=1.0 мм. Амплитуда гасится у периметра и на фаске.
Использованная карта высот сохраняется в img/plaster_heightmap.png.

Вариант FLANGE (второй файл, stl/wall_cover_lid_flange.stl): та же база и
язычок, но по правому/верхнему/нижнему краям полоса ~12 мм изгибается
вперёд на RIM_RISE=6 мм: плоская площадка RIM_LAND=4 мм у края на высоте
+6 мм, плавный smoothstep-изгиб на RIM_BEND=7 мм, дальше пластина плоская.
У левых концов верхнего/нижнего выступа подъём сходит на нет за 14 мм от
левого края. Фактура — только на плоской центральной части (ноль при
расстоянии до трёх краёв <13 мм, полная от ~17 мм). Фаски в этом варианте
нет (выступ её перекрывает). Bbox ~120 x 165 x 13.6 мм.

Ориентация экспорта (печать): задняя сторона (язычок) вниз на стол
(z=0), фактура сверху. Плоский вариант: bbox ~120 x 165 x 8.6 мм
(6 язычок + 1.6 пластина + 1.0 фактура); вариант flange: ~120 x 165 x 13.6 мм.

Запуск (системный python3, нужны numpy, PIL, trimesh, manifold3d, scipy):
    python3 models/wall_cover_lid.py
Выход: stl/wall_cover_lid.stl, stl/wall_cover_lid_flange.stl,
img/plaster_heightmap.png
"""

import os

import numpy as np
import trimesh
from PIL import Image, ImageFilter
from manifold3d import Manifold, Mesh
from scipy.spatial import Delaunay

# ---------------------------------------------------------------------------
# Параметры (мм) — крутить здесь
# ---------------------------------------------------------------------------
LID_H = 165.0        # высота лицевой пластины (Y)
LID_W = 120.0        # ширина лицевой пластины (X)
CORNER_R = 5.0       # радиус скругления правых углов пластины
PLATE_T = 1.6        # толщина пластины (тонкая кайма заподлицо)
TONGUE_INSET = 5.0   # выступ каймы за язычок с трёх сторон (прав/верх/низ)
TONGUE_DEPTH = 6.0   # выступ язычка назад от задней плоскости пластины
TONGUE_W = 3.0       # ширина полосы язычка
TONGUE_CORNER_R = 5.0                    # внешний контур углов язычка
TONGUE_CORNER_R_IN = TONGUE_CORNER_R - TONGUE_W   # внутренний контур: R2
TEXTURE_DEPTH = 1.0  # глубина фактуры штукатурки
TEXTURE_TILE_MM = 180.0  # размер тайла текстуры в мм (масштаб бугорков)
EDGE_FADE = 4.0      # полоса гашения фактуры у периметра (поверх фаски)

# Вариант FLANGE (изогнутый выступ по правому/верхнему/нижнему краям):
RIM_W = 12.0         # номинальная ширина полосы выступа от края (площадка+изгиб+запас)
RIM_RISE = 6.0       # подъём выступа над лицевой плоскостью пластины
RIM_LAND = 4.0       # ширина плоской площадки у края на высоте RIM_RISE
RIM_BEND = 7.0       # ширина зоны плавного изгиба (smoothstep)
RIM_END_FADE_X = 14.0  # подъём сходит на нет у левых концов за 14 мм от левого края
RIM_INSET = 0.3      # внешняя граница плиты выступа внутри контура пластины
CHAMFER = 1.2        # фаска лицевой стороны (правый/верх/низ), 45°
LEFT_WEDGE_W = 12.0  # ширина клиновидного схода у левого края
WEDGE_TIP_T = 0.8    # толщина пластины на самом левом крае (клин на нет)
GRID_STEP = 0.6      # шаг сетки плиты фактуры
ARC_STEP_DEG = 1.5   # шаг дуг контуров (погрешность хорды <0.001 мм)

# Дополнительные параметры:
TONGUE_END_X = 16.0  # левый конец верхнего/нижнего язычка (от левого края)
TEXTURE_BLEND_MAIN = 0.8   # вес основной карты (Grey Plaster 03) в бленде
BLUR_MAIN_MM = 0.8         # сглаживание основной карты
BLUR_GRAIN_MM = 0.5        # сглаживание зернистой карты

# Исходные displacement-карты (Poly Haven, CC0) в img/:
TEX_MAIN_PATH = "img/grey_plaster_03_disp_2k.jpg"    # Grey Plaster 03
TEX_GRAIN_PATH = "img/white_stucco_02_disp_2k.jpg"   # White Stucco 02

# Уровни Z в печатной ориентации: язычок вниз на стол.
Z_BACK = TONGUE_DEPTH              # задняя плоскость пластины (6)
Z_FRONT = Z_BACK + PLATE_T         # лицевая плоскость без фактуры (7.6)


def project_root():
    """Корень проекта: папка на уровень выше models/ (по __file__ или cwd)."""
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    if os.path.basename(root) == "models":
        root = os.path.dirname(root)
    if not os.path.isdir(os.path.join(root, "stl")):
        cwd = os.getcwd()
        if os.path.isdir(os.path.join(cwd, "stl")):
            return cwd
    return root


def smoothstep(t):
    """Плавный переход 0->1 на t в [0,1] (smoothstep), вне — насыщение."""
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# ---------------------------------------------------------------------------
# Карта высот по бесшовным текстурам Poly Haven
# ---------------------------------------------------------------------------
def _tile_crop(img, blur_mm):
    """Кроп 120x165 мм по центру тайла TEXTURE_TILE_MM + гауссово сглаживание."""
    w, h = img.size
    px_per_mm = w / TEXTURE_TILE_MM
    cw = int(round(LID_W * px_per_mm))
    ch = int(round(LID_H * px_per_mm))
    x0 = (w - cw) // 2
    y0 = (h - ch) // 2
    crop = img.crop((x0, y0, x0 + cw, y0 + ch))
    if blur_mm > 0:
        crop = crop.filter(ImageFilter.GaussianBlur(blur_mm * px_per_mm))
    return crop


def _normalize01(arr):
    lo, hi = np.percentile(arr, [1.0, 99.0])
    return np.clip((arr - lo) / (hi - lo), 0.0, 1.0)


def build_heightmap(root, nx, ny):
    """
    Карта высот фактуры на сетке (ny, nx): j=0 — нижний край крышки.
    Возвращает (heightmap01, info).
    """
    paths = {}
    for key, rel in (("main", TEX_MAIN_PATH), ("grain", TEX_GRAIN_PATH)):
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            raise FileNotFoundError(f"карта текстуры не найдена: {p}")
        paths[key] = p

    def grid_of(path, blur_mm):
        img = Image.open(path).convert("L")
        crop = _tile_crop(img, blur_mm)
        crop = crop.resize((nx, ny), Image.LANCZOS)
        arr = np.asarray(crop, dtype=np.float64)
        return _normalize01(arr[::-1, :])  # j=0 — низ крышки

    main = grid_of(paths["main"], BLUR_MAIN_MM)
    grain = grid_of(paths["grain"], BLUR_GRAIN_MM)
    blend = TEXTURE_BLEND_MAIN * main + (1.0 - TEXTURE_BLEND_MAIN) * grain
    norm = _normalize01(blend)

    info = {
        "tile_mm": TEXTURE_TILE_MM,
        "main": TEX_MAIN_PATH,
        "grain": TEX_GRAIN_PATH,
        "blend_main": TEXTURE_BLEND_MAIN,
    }
    return norm, info


# ---------------------------------------------------------------------------
# SDF контура пластины (для плиты фактуры и фаски)
# ---------------------------------------------------------------------------
def contour_distance(xs, ys):
    """Расстояние до контура пластины (внутри > 0): правые углы R5, левые прямые."""
    X, Y = np.meshgrid(xs, ys)  # (ny, nx), j=0 — y=0 (низ)
    d = np.minimum(np.minimum(X, LID_W - X), np.minimum(Y, LID_H - Y))
    for cy in (CORNER_R, LID_H - CORNER_R):
        in_corner = (X >= LID_W - CORNER_R) & ((Y <= CORNER_R) if cy == CORNER_R
                                               else (Y >= LID_H - CORNER_R))
        d_arc = CORNER_R - np.hypot(X - (LID_W - CORNER_R), Y - cy)
        d = np.where(in_corner, d_arc, d)
    return d


def chamfer_distance(xs, ys):
    """
    Расстояние до краёв, где идёт фаска: правый, верхний, нижний
    (левый край исключён — там фаску заменяет клин).
    """
    X, Y = np.meshgrid(xs, ys)
    d = np.minimum(np.minimum(LID_W - X, Y), LID_H - Y)
    for cy in (CORNER_R, LID_H - CORNER_R):
        in_corner = (X >= LID_W - CORNER_R) & ((Y <= CORNER_R) if cy == CORNER_R
                                               else (Y >= LID_H - CORNER_R))
        d_arc = CORNER_R - np.hypot(X - (LID_W - CORNER_R), Y - cy)
        d = np.where(in_corner, d_arc, d)
    return d


def wedge_profile_z(X):
    """Z лицевой поверхности клина: толщина 0.8 -> 1.6 на LEFT_WEDGE_W."""
    return Z_BACK + WEDGE_TIP_T + (PLATE_T - WEDGE_TIP_T) * smoothstep(X / LEFT_WEDGE_W)


# ---------------------------------------------------------------------------
# Призмы по точным полигонам (дуги) -> Manifold
# ---------------------------------------------------------------------------
def rounded_rect_right_corners(x0, x1, y0, y1, r):
    """CCW-полигон прямоугольника с правыми углами радиуса r (шаг дуги ARC_STEP_DEG)."""
    n = max(2, int(round(90.0 / ARC_STEP_DEG)))
    pts = [(x0, y0), (x1 - r, y0)]
    for k in range(n + 1):  # нижний правый угол: -90..0 градусов
        a = np.radians(-90.0 + 90.0 * k / n)
        pts.append((x1 - r + r * np.cos(a), y0 + r + r * np.sin(a)))
    pts.append((x1, y1 - r))
    for k in range(n + 1):  # верхний правый угол: 0..90 градусов
        a = np.radians(90.0 * k / n)
        pts.append((x1 - r + r * np.cos(a), y1 - r + r * np.sin(a)))
    pts.append((x1 - r, y1))
    pts.append((x0, y1))
    # Убрать соседние дубли (стыки дуг с прямыми участками).
    out = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - out[-1][0]) > 1e-9 or abs(p[1] - out[-1][1]) > 1e-9:
            out.append(p)
    return out


def prism_manifold(poly2d, u, v, w, w0, w1):
    """
    Призма: полигон в координатах (u,v), вытянутый вдоль w от w0 до w1.
    u, v, w — орты (numpy-массивы). Ориентация чинится по знаку объёма.
    """
    P = np.asarray(poly2d, dtype=np.float64)
    n = len(P)
    verts = []
    for ww in (w0, w1):
        for pu, pv in P:
            verts.append(pu * u + pv * v + ww * w)
    faces = []
    for k in range(1, n - 1):  # крышка w0 (нормаль -w)
        faces.append((0, k + 1, k))
    for k in range(1, n - 1):  # крышка w1 (нормаль +w)
        faces.append((n, n + k, n + k + 1))
    for k in range(n):         # боковые стенки
        k2 = (k + 1) % n
        faces.append((k, k2, n + k2))
        faces.append((k, n + k2, n + k))
    tm = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces),
                         process=False)
    if tm.volume < 0:
        tm.invert()
    return Manifold(Mesh(vert_properties=tm.vertices.astype(np.float32),
                         tri_verts=tm.faces.astype(np.uint32)))


EX, EY, EZ = (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))


def build_body(with_chamfer=True):
    """Тело крышки CSG: пластина - клин - фаски (если with_chamfer) + язычок-рамка."""
    # Пластина: призма по контуру 120x165, правые углы R5.
    plate_poly = rounded_rect_right_corners(0.0, LID_W, 0.0, LID_H, CORNER_R)
    body = prism_manifold(plate_poly, EX, EY, EZ, Z_BACK, Z_FRONT)

    # Левый клин: вычесть призму над smoothstep-профилем (x: 0..12).
    xs_w = np.arange(0.0, LEFT_WEDGE_W + 0.25, 0.5)
    wedge_poly = [(float(x), float(wedge_profile_z(np.array([x]))[0])) for x in xs_w]
    wedge_poly += [(LEFT_WEDGE_W, Z_FRONT + 2.0), (0.0, Z_FRONT + 2.0)]
    wedge_cut = prism_manifold(wedge_poly, EX, EZ, EY, -1.0, LID_H + 1.0)
    body = body - wedge_cut

    if with_chamfer:
        # Фаски 1.2 мм/45° по передним правому, верхнему, нижнему рёбрам.
        # В варианте flange фаски нет — выступ перекрывает передние рёбра.
        z_top_cut = Z_FRONT + 2.0
        top_poly = [(LID_H - CHAMFER, Z_FRONT), (LID_H, Z_FRONT - CHAMFER),
                    (LID_H, z_top_cut), (LID_H - CHAMFER, z_top_cut)]
        body = body - prism_manifold(top_poly, EY, EZ, EX, -1.0, LID_W + 1.0)
        bot_poly = [(0.0, Z_FRONT - CHAMFER), (CHAMFER, Z_FRONT),
                    (CHAMFER, z_top_cut), (0.0, z_top_cut)]
        body = body - prism_manifold(bot_poly, EY, EZ, EX, -1.0, LID_W + 1.0)
        right_poly = [(LID_W - CHAMFER, Z_FRONT), (LID_W, Z_FRONT - CHAMFER),
                      (LID_W, z_top_cut), (LID_W - CHAMFER, z_top_cut)]
        body = body - prism_manifold(right_poly, EX, EZ, EY, -1.0, LID_H + 1.0)

    # Язычок: внешняя призма (отступ 5, углы R5) минус внутренняя (R2).
    x_out = LID_W - TONGUE_INSET                    # 115
    y_lo, y_hi = TONGUE_INSET, LID_H - TONGUE_INSET  # 5..160
    x_in = x_out - TONGUE_W                          # 112
    outer_poly = rounded_rect_right_corners(TONGUE_END_X, x_out, y_lo, y_hi,
                                            TONGUE_CORNER_R)
    inner_poly = rounded_rect_right_corners(TONGUE_END_X, x_in,
                                            y_lo + TONGUE_W, y_hi - TONGUE_W,
                                            TONGUE_CORNER_R_IN)
    tongue_outer = prism_manifold(outer_poly, EX, EY, EZ, 0.0, Z_BACK + 0.5)
    tongue_inner = prism_manifold(inner_poly, EX, EY, EZ, -1.0, Z_BACK + 1.0)
    body = body + (tongue_outer - tongue_inner)
    return body


# ---------------------------------------------------------------------------
# Плита фактуры (heightfield-solid, низ внутри пластины)
# ---------------------------------------------------------------------------
def build_texture_slab(tex01, flange=False):
    """Плита с высотами фактуры; возвращает (Manifold, max_height_above_plate)."""
    nx = int(round(LID_W / GRID_STEP)) + 1
    ny = int(round(LID_H / GRID_STEP)) + 1
    xs = np.linspace(0.0, LID_W, nx)
    ys = np.linspace(0.0, LID_H, ny)
    X, Y = np.meshgrid(xs, ys)

    d = contour_distance(xs, ys)
    inside = d >= 0.0
    d_ch = chamfer_distance(xs, ys)
    if flange:
        # Вариант с выступом: фаски на теле нет; фактура только на плоской
        # центральной части — ноль при d_ch<13 мм, полная от ~17 мм.
        base = np.minimum(Z_FRONT, wedge_profile_z(X))
        fade = smoothstep((d - CHAMFER) / EDGE_FADE) * smoothstep((d_ch - 13.0) / 4.0)
    else:
        chamfer_drop = np.clip(CHAMFER - d_ch, 0.0, CHAMFER)
        base = np.minimum(Z_FRONT - chamfer_drop, wedge_profile_z(X))
        fade = smoothstep((d - CHAMFER) / EDGE_FADE)
    # Верх плиты: над пластиной только где фактура; у краёв на 0.1 ниже
    # лицевой плоскости пластины (без копланарных граней при union).
    z_top = base - 0.1 * (1.0 - fade) + tex01 * TEXTURE_DEPTH * fade
    z_bot = np.maximum(base - 0.5, Z_BACK + 0.15)
    max_above = float(np.max(z_top - base))

    top_id = -np.ones((ny, nx), dtype=np.int64)
    bot_id = -np.ones((ny, nx), dtype=np.int64)
    verts = []
    for j in range(ny):
        for i in range(nx):
            if inside[j, i]:
                top_id[j, i] = len(verts)
                verts.append((xs[i], ys[j], z_top[j, i]))
                bot_id[j, i] = len(verts)
                verts.append((xs[i], ys[j], z_bot[j, i]))
    faces = []
    edge_count = {}
    edge_dir = {}
    for j in range(ny - 1):
        for i in range(nx - 1):
            if not (inside[j, i] and inside[j, i + 1]
                    and inside[j + 1, i + 1] and inside[j + 1, i]):
                continue
            a, b, c, dd = (top_id[j, i], top_id[j, i + 1],
                           top_id[j + 1, i + 1], top_id[j + 1, i])
            faces.append((a, b, c))
            faces.append((a, c, dd))
            ba, bb, bc, bd = (bot_id[j, i], bot_id[j, i + 1],
                              bot_id[j + 1, i + 1], bot_id[j + 1, i])
            faces.append((ba, bc, bb))
            faces.append((ba, bd, bc))
            for p, q in ((a, b), (b, c), (c, dd), (dd, a)):
                key = (min(p, q), max(p, q))
                edge_count[key] = edge_count.get(key, 0) + 1
                edge_dir[key] = (p, q)
    for key, cnt in edge_count.items():
        if cnt != 1:
            continue
        p, q = edge_dir[key]
        bp, bq = p + 1, q + 1  # bot-вершина той же (x,y) — по построению выше
        faces.append((p, bp, bq))
        faces.append((p, bq, q))

    tm = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces),
                         process=False)
    if tm.volume < 0:
        tm.invert()
    slab = Manifold(Mesh(vert_properties=tm.vertices.astype(np.float32),
                         tri_verts=tm.faces.astype(np.uint32)))
    return slab, max_above

# ---------------------------------------------------------------------------
# Плита изогнутого выступа (вариант flange)
# ---------------------------------------------------------------------------
def _sdf_points(P, three_edges=False):
    """SDF контура для произвольных точек P (N,2). three_edges=True — без левого края."""
    x, y = P[:, 0], P[:, 1]
    if three_edges:
        d = np.minimum(np.minimum(LID_W - x, y), LID_H - y)
    else:
        d = np.minimum(np.minimum(x, LID_W - x), np.minimum(y, LID_H - y))
    for cy in (CORNER_R, LID_H - CORNER_R):
        in_corner = (x >= LID_W - CORNER_R) & ((y <= CORNER_R) if cy == CORNER_R
                                               else (y >= LID_H - CORNER_R))
        d_arc = CORNER_R - np.hypot(x - (LID_W - CORNER_R), y - cy)
        d = np.where(in_corner, d_arc, d)
    return d


def rim_rise(d3, X):
    """
    Подъём выступа над лицевой плоскостью: площадка RIM_LAND на RIM_RISE,
    smoothstep-изгиб на RIM_BEND, у левых концов сходит на нет за
    RIM_END_FADE_X мм от левого края. d3 — расстояние до трёх краёв.
    """
    rise = RIM_RISE * (1.0 - smoothstep((d3 - RIM_LAND) / RIM_BEND))
    return rise * smoothstep(X / RIM_END_FADE_X)


def build_rim_slab():
    """
    Плита выступа: верх — функция подъёма, низ утоплен в пластину на 0.5 мм.
    Внешняя граница — точный контур пластины, уменьшенный на RIM_INSET
    (дуги 1.5°), триангуляция Делоне по сетке + граничным точкам.
    """
    inset = RIM_INSET
    bpoly = rounded_rect_right_corners(inset, LID_W - inset, inset,
                                       LID_H - inset, CORNER_R - inset)
    bpts = []
    nb = len(bpoly)
    for k in range(nb):
        p = np.array(bpoly[k], dtype=np.float64)
        q = np.array(bpoly[(k + 1) % nb], dtype=np.float64)
        seg = float(np.hypot(*(q - p)))
        m = max(1, int(np.ceil(seg / 1.0)))
        for i in range(m):
            bpts.append(p + (q - p) * (i / m))
    bpts = np.array(bpts)

    nx = int(round(LID_W / GRID_STEP)) + 1
    ny = int(round(LID_H / GRID_STEP)) + 1
    xs = np.linspace(0.0, LID_W, nx)
    ys = np.linspace(0.0, LID_H, ny)
    X, Y = np.meshgrid(xs, ys)
    dgrid = contour_distance(xs, ys)
    gpts = np.column_stack([X[dgrid >= inset], Y[dgrid >= inset]])

    pts = np.vstack([gpts, bpts])
    _, idx = np.unique(np.round(pts, 4), axis=0, return_index=True)
    pts = pts[np.sort(idx)]

    simp = Delaunay(pts).simplices.copy()
    p0, p1, p2 = pts[simp[:, 0]], pts[simp[:, 1]], pts[simp[:, 2]]
    area2 = ((p1[:, 0] - p0[:, 0]) * (p2[:, 1] - p0[:, 1])
             - (p1[:, 1] - p0[:, 1]) * (p2[:, 0] - p0[:, 0]))
    flip = area2 < 0
    simp[flip] = simp[flip][:, [0, 2, 1]]
    cent = pts[simp].mean(axis=1)
    keep = (_sdf_points(cent) >= inset - 0.05) & (np.abs(area2) > 1e-9)
    simp = simp[keep]

    d3 = _sdf_points(pts, three_edges=True)
    base = np.minimum(Z_FRONT, wedge_profile_z(pts[:, 0]))
    rise = rim_rise(d3, pts[:, 0])
    z_top = base + rise - 0.1 * (1.0 - rise / RIM_RISE)
    z_bot = np.maximum(base - 0.5, Z_BACK + 0.15)

    npts = len(pts)
    verts = np.vstack([np.column_stack([pts, z_top]),
                       np.column_stack([pts, z_bot])])
    faces = [tuple(t) for t in simp]
    faces += [(a + npts, c + npts, b + npts) for a, b, c in simp]
    edge_count, edge_dir = {}, {}
    for a, b, c in simp:
        for p, q in ((a, b), (b, c), (c, a)):
            key = (min(p, q), max(p, q))
            edge_count[key] = edge_count.get(key, 0) + 1
            edge_dir[key] = (p, q)
    for key, cnt in edge_count.items():
        if cnt != 1:
            continue
        p, q = edge_dir[key]
        faces.append((p, p + npts, q + npts))
        faces.append((p, q + npts, q))

    tm = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=False)
    if tm.volume < 0:
        tm.invert()
    return Manifold(Mesh(vert_properties=tm.vertices.astype(np.float32),
                         tri_verts=tm.faces.astype(np.uint32)))


def build_solid(root, flange=False):
    """Тело + плита фактуры (+ плита выступа) через union. Возвращает (trimesh, tex01, info)."""
    nx = int(round(LID_W / GRID_STEP)) + 1
    ny = int(round(LID_H / GRID_STEP)) + 1
    tex01, info = build_heightmap(root, nx, ny)
    body = build_body(with_chamfer=not flange)
    slab, max_above = build_texture_slab(tex01, flange=flange)
    info["max_texture_above_plate"] = max_above
    result = body + slab
    if flange:
        result = result + build_rim_slab()
    mesh = result.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                         faces=np.asarray(mesh.tri_verts), process=False)
    return tm, tex01, info


def main():
    root = project_root()
    stl_dir = os.path.join(root, "stl")
    img_dir = os.path.join(root, "img")
    os.makedirs(stl_dir, exist_ok=True)
    os.makedirs(img_dir, exist_ok=True)

    tex01 = None
    info = None
    for flange, fname in ((False, "wall_cover_lid.stl"),
                          (True, "wall_cover_lid_flange.stl")):
        mesh, tex01, info = build_solid(root, flange=flange)
        stl_path = os.path.join(stl_dir, fname)
        mesh.export(stl_path, file_type="stl")
        check = trimesh.load(stl_path, process=True)
        ext = check.extents
        label = "flange (изогнутый выступ)" if flange else "плоская"
        print(f"[{label}] STL: bbox {ext[0]:.2f} x {ext[1]:.2f} x {ext[2]:.2f} мм, "
              f"watertight={check.is_watertight}, объём={check.volume:.1f} мм^3, "
              f"треугольников={len(check.faces)}, "
              f"размер файла={os.path.getsize(stl_path)} байт")
        print(f"wrote {stl_path}")

    # Использованная карта высот (строка 0 PNG = верхний край крышки).
    hm_path = os.path.join(img_dir, "plaster_heightmap.png")
    hm_img = Image.fromarray((tex01[::-1, :] * 255.0).round().astype(np.uint8), mode="L")
    hm_img.save(hm_path)

    print(f"текстура: Poly Haven CC0, тайл {info['tile_mm']:.0f} мм "
          f"(бугорки ~15-20 мм), бленд main={info['blend_main']}")
    print(f"  main: {info['main']}")
    print(f"  grain: {info['grain']}")
    print(f"фактура: глубина {TEXTURE_DEPTH} мм, макс. высота над пластиной "
          f"{info['max_texture_above_plate']:.3f} мм")
    print(f"wrote {hm_path}")
    print("печать: задней стороной (язычок) вниз на стол, фактура сверху")


if __name__ == "__main__":
    main()
