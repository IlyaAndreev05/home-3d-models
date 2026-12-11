# -*- coding: utf-8 -*-
"""
Крышка отверстия в стене 165x120 мм с фактурой декоративной штукатурки.

Геометрия (все размеры в мм, STL в мм):
  - Лицевая пластина 120 (ширина X) x 165 (высота Y), толщина PLATE_T=1.6 —
    тонкая кайма заподлицо: лицевая поверхность с фактурой выступает над
    стеной максимум на 1.6 + 1.5 (фактура) ~= 3.1 мм.
  - Правые углы (верхний и нижний) скруглены R5, левые — прямые:
    левый край заходит под штукатурку/стену.
  - Сзади по правому, верхнему и нижнему краям — язычок (плоский вариант):
    выступ каймы за язычок TONGUE_INSET=5 мм с трёх сторон, выступ назад
    TONGUE_DEPTH=5 мм от задней плоскости пластины, полоса TONGUE_W=3.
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

Фактура штукатурки — по фотографии пользователя с двумя линейками
(вертикальная слева 0-16 см, горизонтальная внизу 0-16 см), строго 1:1:
  - калибровка: горизонтальная линейка — 160 миллиметровых меток на
    x=35..1049 px -> 6.377 px/мм по X; вертикальная — период меток
    6.360 px/мм по Y (разница 0.3%, кроп режется раздельно по осям);
  - кроп без линеек: (280,260)-(1045,1309) px = 765x1049 px = 120x165 мм,
    сохранён в img/plaster_photo_crop.png;
  - карта высот: grayscale -> медиана 3x3 px -> лёгкий гаусс sigma~0.12 мм ->
    unsharp (0.5 x деталь sigma~0.35 мм; крутые стенки ямок, узкое дно) ->
    мягкое выравнивание фона (sigma~25 мм) -> нормализация по перцентилям
    0.01-99.99 -> глубина TEXTURE_DEPTH=1.5 мм. Тёмные трещины = впадины,
    светлое = бугорки (прямое отображение). Использованная карта высот
    сохраняется в img/plaster_heightmap.png. Глубина 1.5 мм: онлайн-
    источники по глубине рельефа таких штукатурок через curl были
    недоступны (поисковики не отдали данных), принято середину типичного
    диапазона фактурных декоративных штукатурок 1-2 мм.

Вариант FLANGE (второй файл, stl/wall_cover_lid_flange.stl): тонкий гнутый
лист толщиной 1.6 мм везде (как гнутый металл), контур 120x165 (правые углы
R5, слева прямой край без клина). Центр: лицевая плоскость z=1.6 (уровень
стены), тыл z=0. По правому/верхнему/нижнему краям лист круто отгибается
вперёд на 5 мм: лицевая поверхность каймы z=6.6, тыл каймы z=5.0, основание
изгиба на уровне стены. Изгиб скруглённый (внутренний радиус FLANGE_BEND_R_IN=1.5 мм)
с прямолинейным участком под ~80° к плоскости пластины (без длинного пологого скоса),
полоса каймы FLANGE_LAND=5 мм у края. У левых концов верхнего/нижнего отгиба
подъём обрывается вертикальной торцевой стенкой на x=FLANGE_END_X=14 мм
(без fade). Под изгибом — пустота (сечение листа не заполнено ниже внутренней
линии изгиба). Фактура — по всей наружной поверхности, включая стенку изгиба
и полосу каймы (гашение только у самой кромки, 1.5 мм). Язычка нет.
Реализация: CSG на manifold3d — центральная пластина-призма (z 0..1.6, контур
отступлён до подошвы изгиба: под изгибом и каймой пустота до z=0) + полосы
изгиба по трём краям (сечение гнутого листа толщиной 1.6 по нормали) + рамка
каймы, всё обрезанное пересечением с призмой полного контура; плита фактуры
шагом 0.3 мм утоплена в лист на 0.8 мм. Bbox ~120x165x8.1 (6.6 + фактура 1.5).

Ориентация экспорта (печать): задняя сторона вниз на стол (z=0),
фактура сверху. Плоский вариант: bbox ~120 x 165 x 8.1 мм; flange: ~120 x 165 x 8.1 мм.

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
from scipy.ndimage import gaussian_filter, median_filter, zoom
from scipy.spatial import Delaunay

# ---------------------------------------------------------------------------
# Параметры (мм) — крутить здесь
# ---------------------------------------------------------------------------
LID_H = 165.0        # высота лицевой пластины (Y)
LID_W = 120.0        # ширина лицевой пластины (X)
CORNER_R = 5.0       # радиус скругления правых углов пластины
PLATE_T = 1.6        # толщина пластины (тонкая кайма заподлицо)
TONGUE_INSET = 5.0   # выступ каймы за язычок с трёх сторон (прав/верх/низ)
TONGUE_DEPTH = 5.0   # выступ язычка назад от задней плоскости пластины
TONGUE_W = 3.0       # ширина полосы язычка
TONGUE_CORNER_R = 5.0                    # внешний контур углов язычка
TONGUE_CORNER_R_IN = TONGUE_CORNER_R - TONGUE_W   # внутренний контур: R2
TEXTURE_DEPTH = 1.5  # глубина фактуры штукатурки (см. шапку: онлайн-источники недоступны, середина диапазона 1-2 мм)
TEXTURE_GRID_STEP = 0.25  # шаг сетки фактуры плоского варианта и карты высот
# Калибровка фото пользователя (две линейки, см. шапку):
PX_PER_MM_X = 6.377   # горизонтальная линейка: 160 меток, x=35..1049 px
PX_PER_MM_Y = 6.360   # вертикальная линейка: период меток (поиск по фазе)
EDGE_FADE = 4.0      # полоса гашения фактуры у периметра плоского варианта (поверх фаски)
FLANGE_EDGE_FADE = 1.5  # гашение фактуры flange только у самой кромки
TEX_LIFT = 0.03  # подъём фактуры плоского варианта над плоскостью пластины (анти-копланарность при union)

# Вариант FLANGE (тонкий гнутый лист, крутой отгиб вперёд по трём краям, без язычка):
FLANGE_RISE = 5.0    # подъём отгиба вперёд над плоскостью центра (лицевая кайма z=6.6, тыл каймы z=5.0)
FLANGE_LAND = 5.0    # ширина плоской полосы у края на высоте подъёма
FLANGE_END_X = 14.0  # левый конец верхнего/нижнего отгиба: вертикальная торцевая стенка на x=14 (без fade)
FLANGE_BEND_ANGLE = 80.0  # угол прямолинейного участка изгиба к плоскости пластины, градусы
FLANGE_BEND_RUN = FLANGE_RISE / np.tan(np.radians(FLANGE_BEND_ANGLE))  # прогон прямолинейного участка ~0.88 мм на подъём 5 мм
FLANGE_BEND_R_IN = 1.5  # внутренний радиус скруглённого изгиба (наружный = R_IN + толщина листа)
FLANGE_GRID_STEP = 0.3    # шаг сетки плиты фактуры варианта flange
CHAMFER = 1.2        # фаска лицевой стороны (правый/верх/низ), 45°
LEFT_WEDGE_W = 12.0  # ширина клиновидного схода у левого края
WEDGE_TIP_T = 0.8    # толщина пластины на самом левом крае (клин на нет)
GRID_STEP = TEXTURE_GRID_STEP  # шаг сетки плиты фактуры (алиас)
ARC_STEP_DEG = 1.5   # шаг дуг контуров (погрешность хорды <0.001 мм)

# Дополнительные параметры:
TONGUE_END_X = 16.0  # левый конец верхнего/нижнего язычка (от левого края)
PHOTO_CROP_PATH = "img/plaster_photo_crop.png"  # кроп фото 120x165 мм без линеек
BLUR_SIGMA_MM = 0.12  # лёгкое гауссово сглаживание после медианы (острые ямки)
MEDIAN_SIZE = 3       # медианный фильтр по фото (убирает шум, не округляет ямки)
UNSHARP_AMOUNT = 0.5  # unsharp: усиление крутизны стенок ямок
UNSHARP_SIGMA_MM = 0.35  # масштаб детали для unsharp
BG_SIGMA_MM = 25.0   # масштаб фона для мягкого выравнивания

# Уровни Z в печатной ориентации: язычок вниз на стол.
Z_BACK = TONGUE_DEPTH              # задняя плоскость пластины (5)
Z_FRONT = Z_BACK + PLATE_T         # лицевая плоскость без фактуры (6.6)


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
# Карта высот по фото пользователя (кроп 1:1 в img/plaster_photo_crop.png)
# ---------------------------------------------------------------------------


def _normalize01(arr):
    lo, hi = np.percentile(arr, [0.01, 99.99])
    return np.clip((arr - lo) / (hi - lo), 0.0, 1.0)


def build_heightmap(root, nx, ny):
    """
    Карта высот фактуры по фото-кропу 1:1 (вся обработка в float, без
    квантования в uint8 — иначе дно ямок плоское на 2+ точки сетки):
    grayscale -> медиана 3x3 px -> лёгкий гаусс (sigma ~0.12 мм) ->
    unsharp (крутые стенки ямок, узкое дно) -> мягкое выравнивание фона
    (вычитание сильно размытой копии, sigma ~25 мм; трещины сохраняются) ->
    кубический zoom на сетку -> нормализация по перцентилям 0.01-99.99.
    Тёмные трещины = впадины, светлое = бугорки (прямое отображение).
    Возвращает (heightmap01, info); j=0 — нижний край крышки.
    """
    p = os.path.join(root, PHOTO_CROP_PATH)
    if not os.path.isfile(p):
        raise FileNotFoundError(f"кроп фото не найден: {p}")
    img = Image.open(p).convert("L")
    px_per_mm = 0.5 * (PX_PER_MM_X + PX_PER_MM_Y)
    arr = np.asarray(img, dtype=np.float64)
    med = median_filter(arr, size=MEDIAN_SIZE, mode="nearest")
    smooth = gaussian_filter(med, BLUR_SIGMA_MM * px_per_mm, mode="nearest")
    detail = smooth - gaussian_filter(smooth, UNSHARP_SIGMA_MM * px_per_mm,
                                      mode="nearest")
    sharp = smooth + UNSHARP_AMOUNT * detail
    bg = gaussian_filter(sharp, BG_SIGMA_MM * px_per_mm, mode="nearest",
                         truncate=2.0)
    tex = sharp - bg
    grid = zoom(tex, (ny / tex.shape[0], nx / tex.shape[1]), order=3)
    if grid.shape != (ny, nx):  # zoom округляет размер; подгоняем к сетке
        pad = [(0, max(0, ny - grid.shape[0])), (0, max(0, nx - grid.shape[1]))]
        grid = np.pad(grid, pad, mode="edge")[:ny, :nx]
    grid = grid[::-1, :]  # j=0 — низ крышки
    norm = _normalize01(grid)
    info = {
        "px_per_mm_x": PX_PER_MM_X,
        "px_per_mm_y": PX_PER_MM_Y,
        "crop": PHOTO_CROP_PATH,
        "blur_sigma_mm": BLUR_SIGMA_MM,
        "median_size": MEDIAN_SIZE,
        "unsharp_amount": UNSHARP_AMOUNT,
        "unsharp_sigma_mm": UNSHARP_SIGMA_MM,
        "bg_sigma_mm": BG_SIGMA_MM,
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
def build_texture_slab(tex01):
    """Плита с высотами фактуры (плоский вариант); возвращает (Manifold, max_height_above_plate)."""
    nx = int(round(LID_W / GRID_STEP)) + 1
    ny = int(round(LID_H / GRID_STEP)) + 1
    xs = np.linspace(0.0, LID_W, nx)
    ys = np.linspace(0.0, LID_H, ny)
    X, Y = np.meshgrid(xs, ys)

    d = contour_distance(xs, ys)
    inside = d >= 0.0
    d_ch = chamfer_distance(xs, ys)
    chamfer_drop = np.clip(CHAMFER - d_ch, 0.0, CHAMFER)
    base = np.minimum(Z_FRONT - chamfer_drop, wedge_profile_z(X))
    fade = smoothstep((d - CHAMFER) / EDGE_FADE)
    # Верх плиты: над пластиной только где фактура; у краёв на 0.1 ниже
    # лицевой плоскости пластины (без копланарных граней при union).
    # Подъём TEX_LIFT: при tex01=0 верх плиты не должен быть копланарен
    # лицевой плоскости пластины, иначе union даёт вырожденные осколки
    # на z=Z_FRONT. Диапазон высот фактуры остаётся ровно TEXTURE_DEPTH.
    tex_h = TEX_LIFT + tex01 * TEXTURE_DEPTH
    z_top = base - 0.1 * (1.0 - fade) + tex_h * fade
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
# Вариант flange: тонкий гнутый лист, крутой отгиб вперёд (CSG: пластина + полосы изгиба + кайма)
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


def _bend_profile_sz():
    """
    Сечение гнутого листа в координатах (s, z): s — расстояние от края внутрь,
    z — высота. Наружная линия: кайма z=6.6 при s<=FLANGE_LAND, далее дуга
    наружного радиуса R_OUT=FLANGE_BEND_R_IN+PLATE_T с центром в точке касания
    с каймой (s=FLANGE_LAND, z=6.6-R_OUT), затем прямолинейный участок под
    FLANGE_BEND_ANGLE (~80°) до плоскости центра z=1.6. Внутренняя линия —
    концентричная дуга R_IN и параллельный прямолинейный участок (толщина
    листа по нормали везде PLATE_T), кайма z=5.0, центр z=0. Скругление нужно,
    чтобы под каймой была пустота со всех трёх сторон: при остром изломе
    вертикальное сечение у внутреннего края каймы (s=FLANGE_LAND) сплошное.
    """
    t = PLATE_T
    land = FLANGE_LAND
    z_face = t + FLANGE_RISE
    z_back = FLANGE_RISE
    r_in = FLANGE_BEND_R_IN
    r_out = r_in + t
    cz = z_face - r_out  # центр дуг на вертикали точки касания с каймой
    ang = np.radians(90.0 - FLANGE_BEND_ANGLE)  # нормаль прямолинейного участка: 10° от оси s
    n_s, n_z = float(np.cos(ang)), float(np.sin(ang))
    d_s, d_z = float(np.sin(ang)), float(-np.cos(ang))  # направление изгиба edge -> центр
    t_out_s, t_out_z = land + r_out * n_s, cz + r_out * n_z
    t_in_s, t_in_z = land + r_in * n_s, cz + r_in * n_z
    e_out_s = t_out_s + (t - t_out_z) * d_s / d_z  # выход наружной линии на z=PLATE_T
    e_in_s = t_in_s + (0.0 - t_in_z) * d_s / d_z   # выход внутренней линии на z=0
    s_max = 12.0  # полоса уходит в пластину с запасом перекрытия
    pts = [(0.0, z_back), (0.0, z_face), (land, z_face)]
    n_arc = max(2, int(round((90.0 - np.degrees(ang)) / 5.0)))
    for k in range(1, n_arc + 1):  # наружная дуга: 90° -> 10° (k=0 — точка касания, уже есть)
        th = np.radians(90.0 - (90.0 - np.degrees(ang)) * k / n_arc)
        pts.append((land + r_out * float(np.cos(th)), cz + r_out * float(np.sin(th))))
    pts += [(float(e_out_s), t), (s_max, t), (s_max, 0.0), (float(e_in_s), 0.0),
            (float(t_in_s), float(t_in_z))]
    for k in range(1, n_arc):  # внутренняя дуга обратно: 15°..85° (10° — T_in выше, 90° — точка касания ниже)
        th = np.radians(np.degrees(ang) + (90.0 - np.degrees(ang)) * k / n_arc)
        pts.append((land + r_in * float(np.cos(th)), cz + r_in * float(np.sin(th))))
    pts.append((land, z_back))
    return pts


def _flange_outer_z(px, py):
    """Высота наружной (лицевой) поверхности листа без фактуры в точке (px, py)."""
    land = FLANGE_LAND
    r_out = FLANGE_BEND_R_IN + PLATE_T
    cz = PLATE_T + FLANGE_RISE - r_out
    ang = np.radians(90.0 - FLANGE_BEND_ANGLE)
    n_s, n_z = float(np.cos(ang)), float(np.sin(ang))
    d_s, d_z = float(np.sin(ang)), float(-np.cos(ang))
    t_out_s, t_out_z = land + r_out * n_s, cz + r_out * n_z
    e_out_s = t_out_s + (PLATE_T - t_out_z) * d_s / d_z

    def rise_of(s):
        s = np.asarray(s, dtype=np.float64)
        z = np.full(s.shape, PLATE_T + FLANGE_RISE)  # кайма
        arc = (s > land) & (s < t_out_s)
        z = np.where(arc, cz + np.sqrt(np.maximum(r_out ** 2 - (s - land) ** 2, 0.0)), z)
        straight = (s >= t_out_s) & (s < e_out_s)
        z = np.where(straight, t_out_z + (s - t_out_s) * d_s / d_z, z)
        z = np.where(s >= e_out_s, PLATE_T, z)
        return z - PLATE_T

    # У левых концов верхнего/нижнего отгиба плита фактуры переходит на подъём левее
    # торцевой стенки тела (x=FLANGE_END_X-0.6..-0.3): иначе её поверхности касаются
    # стенки/внутренней поверхности изгиба почти по касательной и union даёт
    # дубли вершин (не-manifold после округления STL). Стенка тела — вертикальная на x=FLANGE_END_X.
    end_factor = smoothstep((px - (FLANGE_END_X - 0.6)) / 0.3)
    r_right = rise_of(LID_W - px)
    r_top = rise_of(LID_H - py) * end_factor
    r_bot = rise_of(py) * end_factor
    return PLATE_T + np.maximum(r_right, np.maximum(r_top, r_bot))


def build_flange_body():
    """Тело flange CSG: центральная пластина + полосы крутого изгиба по трём краям + рамка каймы, обрезанные контуром."""
    prof = _bend_profile_sz()
    d_in = min(s for s, z in prof if abs(z) < 1e-9 and s < 11.9)  # подошва внутренней линии изгиба на z=0
    # Центральная пластина: контур, отступлённый на d_in от правого/верхнего/нижнего
    # краёв (под изгибом и каймой — пустота до z=0); у левых концов верхнего/нижнего
    # отгиба (x<FLANGE_END_X) пластина доходит до краёв. При d_in>=CORNER_R углы
    # отступа острые (пересечение отступлённых прямых), иначе — концентричные дуги.
    if d_in >= CORNER_R:
        plate_poly = [(0.0, 0.0), (FLANGE_END_X, 0.0), (FLANGE_END_X, d_in),
                      (LID_W - d_in, d_in), (LID_W - d_in, LID_H - d_in),
                      (FLANGE_END_X, LID_H - d_in), (FLANGE_END_X, LID_H), (0.0, LID_H)]
    else:
        r_in = CORNER_R - d_in
        n_arc = max(2, int(round(90.0 / ARC_STEP_DEG)))
        plate_poly = [(0.0, 0.0), (FLANGE_END_X, 0.0), (FLANGE_END_X, d_in),
                      (LID_W - CORNER_R, d_in)]
        for k in range(n_arc + 1):  # нижний правый угол пластины
            a = np.radians(-90.0 + 90.0 * k / n_arc)
            plate_poly.append((LID_W - CORNER_R + r_in * np.cos(a),
                               CORNER_R + r_in * np.sin(a)))
        plate_poly.append((LID_W - d_in, LID_H - CORNER_R))
        for k in range(n_arc + 1):  # верхний правый угол пластины
            a = np.radians(90.0 * k / n_arc)
            plate_poly.append((LID_W - CORNER_R + r_in * np.cos(a),
                               LID_H - CORNER_R + r_in * np.sin(a)))
        plate_poly += [(LID_W - CORNER_R, LID_H - d_in), (FLANGE_END_X, LID_H - d_in),
                       (FLANGE_END_X, LID_H), (0.0, LID_H)]
    body = prism_manifold(plate_poly, EX, EY, EZ, 0.0, PLATE_T)
    # Правый край: сечение в (x, z), s = LID_W - x; вытяжка вдоль Y с запасом.
    right_poly = [(LID_W - s, z) for s, z in prof]
    body = body + prism_manifold(right_poly, EX, EZ, EY, -1.0, LID_H + 1.0)
    # Верхний край: сечение в (y, z), s = LID_H - y; левый конец — стенка на x=FLANGE_END_X.
    top_poly = [(LID_H - s, z) for s, z in prof]
    body = body + prism_manifold(top_poly, EY, EZ, EX, FLANGE_END_X, LID_W + 1.0)
    # Нижний край: сечение в (y, z), s = y; левый конец — стенка на x=FLANGE_END_X.
    bot_poly = [(s, z) for s, z in prof]
    body = body + prism_manifold(bot_poly, EY, EZ, EX, FLANGE_END_X, LID_W + 1.0)
    # Рамка каймы: полосы z=5.0..6.6 у правого/верхнего/нижнего краёв (верх/низ от x=14).
    z0, z1 = FLANGE_RISE, PLATE_T + FLANGE_RISE
    frame_specs = [
        ([(LID_W - FLANGE_LAND, -1.0), (LID_W + 1.0, -1.0),
          (LID_W + 1.0, LID_H + 1.0), (LID_W - FLANGE_LAND, LID_H + 1.0)], EX, EY),
        ([(FLANGE_END_X, LID_H - FLANGE_LAND), (LID_W + 1.0, LID_H - FLANGE_LAND),
          (LID_W + 1.0, LID_H + 1.0), (FLANGE_END_X, LID_H + 1.0)], EX, EY),
        ([(FLANGE_END_X, -1.0), (LID_W + 1.0, -1.0),
          (LID_W + 1.0, FLANGE_LAND), (FLANGE_END_X, FLANGE_LAND)], EX, EY),
    ]
    for poly, u, v in frame_specs:
        body = body + prism_manifold(poly, u, v, EZ, z0, z1)
    # Обрезка призмой полного контура пластины: углы R5 не вылезают квадратом.
    contour_poly = rounded_rect_right_corners(0.0, LID_W, 0.0, LID_H, CORNER_R)
    clip = prism_manifold(contour_poly, EX, EY, EZ, -1.0, PLATE_T + FLANGE_RISE + 2.0)
    return body ^ clip


def build_flange_solid(tex01):
    """
    Вариант flange: CSG-тело (гнутый лист) + плита фактуры по наружной поверхности.
    Плита — heightfield-solid с шагом FLANGE_GRID_STEP: верх — наружная поверхность
    (центр + крутой изгиб + кайма) плюс фактура, низ — наружная поверхность минус
    0.8 мм по вертикали (утоплена в лист >=0.5 мм везде, под изгибом не выступает:
    вертикальная толщина листа на изгибе >=1.6 мм). Гашение фактуры только у кромки
    (FLANGE_EDGE_FADE мм); на стенке изгиба амплитуда полная.
    Возвращает (trimesh, max_height_above_plate).
    """
    body = build_flange_body()
    step = FLANGE_GRID_STEP
    nx = int(round(LID_W / step)) + 1
    ny = int(round(LID_H / step)) + 1
    xs = np.linspace(0.0, LID_W, nx)
    ys = np.linspace(0.0, LID_H, ny)
    X, Y = np.meshgrid(xs, ys)
    dgrid = contour_distance(xs, ys)
    gpts = np.column_stack([X[dgrid >= 0.0], Y[dgrid >= 0.0]])

    bpoly = rounded_rect_right_corners(0.0, LID_W, 0.0, LID_H, CORNER_R)
    bpts = []
    nb = len(bpoly)
    for k in range(nb):
        p = np.array(bpoly[k], dtype=np.float64)
        q = np.array(bpoly[(k + 1) % nb], dtype=np.float64)
        seg = float(np.hypot(*(q - p)))
        m = max(1, int(np.ceil(seg / 0.75)))
        for i in range(m):
            bpts.append(p + (q - p) * (i / m))
    bpts = np.array(bpts)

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
    keep = (_sdf_points(cent) >= -0.05) & (np.abs(area2) > 1e-9)
    simp = simp[keep]

    def sample_tex(px, py):
        """Билинейный сэмпл карты высот tex01 (сетка GRID_STEP) в точке (px,py) мм."""
        fx = np.clip(px / LID_W * (tex01.shape[1] - 1), 0, tex01.shape[1] - 1)
        fy = np.clip(py / LID_H * (tex01.shape[0] - 1), 0, tex01.shape[0] - 1)
        ix = np.floor(fx).astype(int)
        iy = np.floor(fy).astype(int)
        ix1 = np.minimum(ix + 1, tex01.shape[1] - 1)
        iy1 = np.minimum(iy + 1, tex01.shape[0] - 1)
        tx = fx - ix
        ty = fy - iy
        return ((tex01[iy, ix] * (1 - tx) + tex01[iy, ix1] * tx) * (1 - ty)
                + (tex01[iy1, ix] * (1 - tx) + tex01[iy1, ix1] * tx) * ty)

    d_all = _sdf_points(pts)
    outer = _flange_outer_z(pts[:, 0], pts[:, 1])
    fade = smoothstep(d_all / FLANGE_EDGE_FADE)
    tex_h = sample_tex(pts[:, 0], pts[:, 1]) * TEXTURE_DEPTH * fade
    z_top = outer + tex_h + 0.05  # подъём 0.05 — анти-копланарность с телом при union
    z_bot = outer - 0.8
    max_above = float(np.max(tex_h)) + 0.05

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

    slab_tm = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=False)
    if slab_tm.volume < 0:
        slab_tm.invert()
    slab = Manifold(Mesh(vert_properties=slab_tm.vertices.astype(np.float32),
                         tri_verts=slab_tm.faces.astype(np.uint32)))
    result = body + slab
    mesh = result.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                         faces=np.asarray(mesh.tri_verts), process=False)
    return tm, max_above


def build_solid(root, flange=False):
    """Плоский вариант: CSG-тело + плита фактуры. Flange: гнутый лист (CSG) + плита фактуры."""
    nx = int(round(LID_W / GRID_STEP)) + 1
    ny = int(round(LID_H / GRID_STEP)) + 1
    tex01, info = build_heightmap(root, nx, ny)
    if flange:
        tm, max_above = build_flange_solid(tex01)
        info["max_texture_above_plate"] = max_above
        return tm, tex01, info
    body = build_body(with_chamfer=True)
    slab, max_above = build_texture_slab(tex01)
    info["max_texture_above_plate"] = max_above
    result = body + slab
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
        label = "flange (тонкий лист, отгиб вперёд)" if flange else "плоская"
        print(f"[{label}] STL: bbox {ext[0]:.2f} x {ext[1]:.2f} x {ext[2]:.2f} мм, "
              f"watertight={check.is_watertight}, объём={check.volume:.1f} мм^3, "
              f"треугольников={len(check.faces)}, "
              f"размер файла={os.path.getsize(stl_path)} байт")
        print(f"wrote {stl_path}")

    # Использованная карта высот (строка 0 PNG = верхний край крышки).
    hm_path = os.path.join(img_dir, "plaster_heightmap.png")
    hm_img = Image.fromarray((tex01[::-1, :] * 255.0).round().astype(np.uint8), mode="L")
    hm_img.save(hm_path)

    print(f"текстура: фото пользователя 1:1, калибровка "
          f"{info['px_per_mm_x']:.3f} px/мм по X, {info['px_per_mm_y']:.3f} по Y, "
          f"кроп {info['crop']}")
    print(f"фактура: глубина {TEXTURE_DEPTH} мм, макс. высота над пластиной "
          f"{info['max_texture_above_plate']:.3f} мм")
    print(f"wrote {hm_path}")
    print("печать: задней стороной (язычок) вниз на стол, фактура сверху")


if __name__ == "__main__":
    main()
