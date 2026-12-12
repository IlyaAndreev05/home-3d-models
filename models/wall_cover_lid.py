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
    собственными центрами дуг (отступ 5 мм + зазор CLEARANCE=0.5 мм от краёв
    пластины: внешний контур x<=114.5, y 5.5..159.5), внутренний контур R2
    концентрично прежнему (без зазора).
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

Вариант FLANGE (второй файл, stl/wall_cover_lid_flange.stl): гнутый лист
равномерной толщины 2.5 мм по нормали по всему сечению, контур с зазором
CLEARANCE=0.5 мм справа/сверху/снизу от номинальных 120x165 (119.5x164,
правые углы R5, слева прямой край без клина). Профиль от края (стена z=0):
плоская кайма шириной RIM_W=5 мм (низ z=0 на стене, верх z=+2.5); изгиб
наружным радиусом BEND_R=3.5 мм (внутренний 1.0) к скосу 45°; прямой скос
с перепадом 2.5 мм на прогоне 2.5 мм; сопряжение R0.5 (тыльное R3.0) к
основной пластине толщиной 2.5 мм с верхом z=0 — строго на уровне низа
каймы (стена), тыл z=-2.5. Тыльная линия — нормальное смещение лицевой на
2.5 мм: толщина листа 2.5 по нормали везде (кайма, изгиб, скос, пластина).
Под каймой и скосом — пустота. Полосы каймы сверху/снизу идут на всю длину
до левого торца x=0 (встык с торцом пластины; вертикальной каймы вдоль левого края нет).
Внутренний угол каймы в правых углах (где сходятся полосы) скруглён R3 в плане.
Фактура — по всей лицевой поверхности (кайма, изгиб, скос, пластина; гашение
только у кромки 1.5 мм). Язычка нет. Реализация: CSG на manifold3d —
пластина-призма по нижней кривой лофта (z -2.5..0) + лофт скоса (одна непрерывная
поверхность по контуру: кольца — смещения внутреннего контура каймы, в углах конические
поверхности без пересечений) + рамка каймы (призма z 0..2.5 с внутренним контуром R3),
всё обрезанное пересечением с призмой контура с зазором; плита фактуры шагом 0.3 мм по гладкой базе — верху тела по параметризации лофта (низ базы −0.05, верх +фактура +0.05).
Bbox 119.5x164x~6.5.

Новая конструкция (v17, две детали + объединённая):
 - Деталь 1 (wall_cover_plate.stl): пластина 118.8x163.35 по центру дырки 120x165,
   толщина 2.0 (тыл z=-2.0, пики рельефа z=0, впадины z=-1.0), та же карта высот,
   глубина рельефа 1.0 мм. Правые углы R5, левый край прямой.
 - Деталь 2 (wall_cover_frame.stl): рамка-«волна» 123.8x173.35 (x 0.6..124.4, y -4.175..169.175):
   внешний контур — углы R10 с теми же центрами C_TR/C_BR, что у пластины (R5), концентрично;
   полосы справа/сверху/снизу до левого края пластины (x=0.6). Полоса 10 мм: 5 мм наружу от
   кромки пластины (на стену вокруг дырки) + 5 мм нахлёст на пластину. Профиль: внешняя
   четверть R2.0, плоский гребень z=2.0 (4.54 мм, s 2.0..6.536), волна R2.0/R2.0 по 60° к
   подножию z=0 при s=10 (в углах подножие сходится в точку центра C). Лофт по контуру
   (кольца R10-s до s=9.5, дальше R0.5 с уходящими центрами) без пересечений. Фактура —
   та же карта высот, глубина 1.0 мм (пики на номинале волны, впадины на 1.0 ниже; у внешней
   кромки амплитуда гасится пропорционально высоте профиля; в объединённой — непрерывна
   через стык с пластиной).
 - Деталь 3 (wall_cover_combined.stl): union деталей 1+2, bbox 123.8x173.35x4.0.

Ориентация экспорта (печать): задняя сторона вниз на стол (z=0),
фактура сверху. Плоский вариант: bbox ~120 x 165 x 8.1 мм; flange: ~119.5 x 164 x 6.5 мм.
Пластина: тылом вниз; рамка: низом вниз; объединённая: тылом пластины вниз.

Запуск (системный python3, нужны numpy, PIL, trimesh, manifold3d, scipy):
    python3 models/wall_cover_lid.py
Выход: stl/wall_cover_lid.stl, stl/wall_cover_lid_flange.stl,
stl/wall_cover_plate.stl, stl/wall_cover_frame.stl, stl/wall_cover_combined.stl,
img/plaster_heightmap.png
"""

import os

import numpy as np
import trimesh
from PIL import Image, ImageFilter
from manifold3d import Manifold, Mesh
from scipy.ndimage import gaussian_filter, median_filter, zoom, label, binary_fill_holes, find_objects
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

# Вариант FLANGE (гнутый лист равномерной толщины 2.5 по нормали: кайма на стене,
# изгиб, скос 45° к пластине вровень с низом каймы; без язычка и без ребра):
CLEARANCE = 0.5      # зазор по контуру: flange минус 0.5 справа/сверху/снизу; язычок плоского — внешний контур минус 0.5
RIM_W = 5.0          # ширина плоской каймы у края (касание изгиба при s=5): низ z=0 на стене, верх z=+RIM_T
RIM_T = 2.5          # толщина каймы (= толщина листа по нормали везде)
FLANGE_PLATE_T = 2.5 # толщина основной пластины: верх z=0 (= низ каймы, уровень стены), тыл z=-2.5
BEND_R = 3.5         # наружный радиус изгиба кайма->скос (внутренний = BEND_R-2.5 = 1.0)
BEND2_R = 0.5        # радиус сопряжения скос->пластина на лицевой стороне (тыльный = 0.5+2.5 = 3.0)
INNER_CORNER_R = 3.0 # внутренний угол каймы в плане (где полосы сходятся у пластины): R3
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

    # Язычок: внешняя призма (отступ 5 + зазор CLEARANCE, углы R5) минус внутренняя (R2, без зазора).
    x_out = LID_W - TONGUE_INSET - CLEARANCE                    # 114.5
    y_lo = TONGUE_INSET + CLEARANCE                            # 5.5
    y_hi = LID_H - TONGUE_INSET - CLEARANCE                    # 159.5
    x_in = LID_W - TONGUE_INSET - TONGUE_W                     # 112 (внутренний контур без зазора)
    outer_poly = rounded_rect_right_corners(TONGUE_END_X, x_out, y_lo, y_hi,
                                            TONGUE_CORNER_R)
    inner_poly = rounded_rect_right_corners(TONGUE_END_X, x_in,
                                            TONGUE_INSET + TONGUE_W,
                                            LID_H - TONGUE_INSET - TONGUE_W,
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
def _flange_sdf_points(P):
    """SDF контура flange (с зазором CLEARANCE справа/сверху/снизу) для точек P (N,2)."""
    x, y = P[:, 0], P[:, 1]
    fw = LID_W - CLEARANCE
    fy0, fy1 = CLEARANCE, LID_H - CLEARANCE
    d = np.minimum(np.minimum(x, fw - x), np.minimum(y - fy0, fy1 - y))
    for cy in (fy0 + CORNER_R, fy1 - CORNER_R):
        in_corner = (x >= fw - CORNER_R) & ((y <= fy0 + CORNER_R) if cy == fy0 + CORNER_R
                                            else (y >= fy1 - CORNER_R))
        d_arc = CORNER_R - np.hypot(x - (fw - CORNER_R), y - cy)
        d = np.where(in_corner, d_arc, d)
    return d


def _flange_junction_s():
    """s, где скос сопрягается с пластиной (начало плоского верха пластины z=0)."""
    th = np.radians(45.0)
    return (RIM_W + BEND_R * np.tan(th / 2.0) + RIM_T / np.tan(th)
            + BEND2_R * np.tan(th / 2.0))


def _bend_profile_sz():
    """
    Сечение гнутого листа в координатах (s, z): s — от края внутрь, стена z=0.
    Лист равномерный: толщина по нормали FLANGE_PLATE_T=2.5 по всему сечению
    (тыльная линия — нормальное смещение лицевой на 2.5 внутрь).
    Лицевая линия: плоская кайма z=+2.5 при s<=5; изгиб R3.5 (центр (5,-1),
    внутренний радиус 1.0) к скосу 45°; прямой скос до сопряжения R0.5
    (центр (s_стыка, 0.5), тыльный радиус 3.0); пластина z=0 при s>=s_стыка.
    Полоса обрезана при s=14 (внутри призмы пластины). Под каймой/скосом пустота.
    """
    th = np.radians(45.0)
    t = FLANGE_PLATE_T
    a = RIM_W
    r1, r2 = BEND_R, BEND2_R
    T1 = r1 * np.tan(th / 2.0)
    T2 = r2 * np.tan(th / 2.0)
    c1s = a + T1                    # виртуальный угол кайма/скос (6.45, 2.5)
    c2s = c1s + RIM_T / np.tan(th)  # виртуальный угол скос/пластина (8.95, 0)
    C1 = (a, RIM_T - r1)            # центр изгиба 1: (5, -1)
    C2 = (c2s + T2, r2)             # центр сопряжения 2: (9.157, 0.5)
    pts = [(0.0, 0.0), (0.0, RIM_T), (a, RIM_T)]
    n_arc = 8
    for k in range(1, n_arc + 1):  # лицевая дуга изгиба 1: 90° -> 45°
        phi = np.radians(90.0 - 45.0 * k / n_arc)
        pts.append((C1[0] + r1 * float(np.cos(phi)), C1[1] + r1 * float(np.sin(phi))))
    pts.append((c2s - T2 * float(np.cos(th)), T2 * float(np.sin(th))))  # прямой скос до касания дуги 2
    for k in range(1, n_arc + 1):  # лицевая дуга сопряжения 2: -135° -> -90°
        phi = np.radians(-135.0 + 45.0 * k / n_arc)
        pts.append((C2[0] + r2 * float(np.cos(phi)), C2[1] + r2 * float(np.sin(phi))))
    pts += [(14.0, 0.0), (14.0, -t), (C2[0], -t)]
    for k in range(1, n_arc + 1):  # тыльная дуга сопряжения 2 (R3.0): -90° -> -135°
        phi = np.radians(-90.0 - 45.0 * k / n_arc)
        pts.append((C2[0] + (r2 + t) * float(np.cos(phi)), C2[1] + (r2 + t) * float(np.sin(phi))))
    pts.append((C1[0] + (r1 - t) * float(np.cos(th)), C1[1] + (r1 - t) * float(np.sin(th))))  # прямой тыльный скос
    for k in range(1, n_arc + 1):  # тыльная дуга изгиба 1 (R1.0): 45° -> 90°
        phi = np.radians(45.0 + 45.0 * k / n_arc)
        pts.append((C1[0] + (r1 - t) * float(np.cos(phi)), C1[1] + (r1 - t) * float(np.sin(phi))))
    pts.append((0.0, 0.0))
    return pts


def _flange_face_z(s):
    """Лицевая линия профиля равномерного листа как функция s (расстояние от внешнего
    контура): кайма +2.5, изгиб R3.5, скос 45°, сопряжение R0.5, пластина z=0."""
    th = np.radians(45.0)
    a, r1, r2 = RIM_W, BEND_R, BEND2_R
    T1 = r1 * np.tan(th / 2.0)
    T2 = r2 * np.tan(th / 2.0)
    c1s = a + T1
    c2s = c1s + RIM_T / np.tan(th)
    sp = c2s + T2
    t1s = a + r1 * np.sin(th)          # касание изгиба 1 со скосом (s=7.475)
    t2s = c2s - T2 * np.cos(th)        # касание скоса с дугой 2 (s=8.803)
    s = np.asarray(s, dtype=np.float64)
    z = np.full(s.shape, RIM_T)  # плоская кайма
    arc1 = (s > a) & (s < t1s)
    z = np.where(arc1, (RIM_T - r1) + np.sqrt(np.maximum(r1 ** 2 - (s - a) ** 2, 0.0)), z)
    slope = (s >= t1s) & (s < t2s)
    z = np.where(slope, RIM_T - (s - c1s) * np.tan(th), z)
    arc2 = (s >= t2s) & (s < sp)
    z = np.where(arc2, r2 - np.sqrt(np.maximum(r2 ** 2 - (s - sp) ** 2, 0.0)), z)
    z = np.where(s >= sp, 0.0, z)  # основная пластина z=0
    return z


def _flange_outer_z(px, py):
    """Запасная (аналитическая) высота лицевой поверхности: max() плоскостей трёх сторон.
    Используется только для точек, где луч по телу не дал пересечения."""
    fw = LID_W - CLEARANCE
    fy0, fy1 = CLEARANCE, LID_H - CLEARANCE
    z_right = _flange_face_z(fw - px)
    z_top = _flange_face_z(fy1 - py)
    z_bot = _flange_face_z(py - fy0)
    return np.maximum(z_right, np.maximum(z_top, z_bot))


def _flange_base_z(px, py):
    """Гладкая база плиты фактуры = верх тела по параметризации лофта: расстояние точки
    до внутреннего контура каймы (прямые + дуги R3) даёт s_eff=5+dist, высота —
    лицевая линия профиля. В углах: конические кольца (d=3-rho при rho>=0.5) и кольца
    R0.5 с центрами, уходящими по биссектрисе (квадратное уравнение |P-C(d)|=0.5) —
    поверхность без фасеточных изломов и без max()-складки. Над каймой — 2.5."""
    px = np.asarray(px, dtype=np.float64)
    py = np.asarray(py, dtype=np.float64)
    fw = LID_W - CLEARANCE
    fy0, fy1 = CLEARANCE, LID_H - CLEARANCE
    R3 = INNER_CORNER_R
    xr = fw - RIM_W                    # 114.5
    yt = fy1 - RIM_W                   # 159.5
    yb = fy0 + RIM_W                   # 5.5
    Ot = (fw - RIM_W - R3, fy1 - RIM_W - R3)   # (111.5, 156.5)
    Ob = (fw - RIM_W - R3, fy0 + RIM_W + R3)   # (111.5, 8.5)

    def seg_dist(ax, ay, bx, by):
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy
        t = np.clip(((px - ax) * vx + (py - ay) * vy) / L2, 0.0, 1.0)
        return np.hypot(px - (ax + t * vx), py - (ay + t * vy))

    d = seg_dist(xr, Ob[1], xr, Ot[1])          # правая прямая
    d = np.minimum(d, seg_dist(0.0, yt, Ot[0], yt))   # верхняя прямая
    d = np.minimum(d, seg_dist(0.0, yb, Ob[0], yb))   # нижняя прямая
    # Углы: конические кольца (d=3-rho) и кольца R0.5 с уходящими центрами C(d)=O+a*(1,sgn),
    # a=2.5-d: |P-C(d)|=0.5 — квадратное уравнение, корень с углом в секторе дуги.
    for (ox, oy), sgn, a1, a2 in ((Ot, 1.0, 0.0, 90.0), (Ob, -1.0, -90.0, 0.0)):
        wx, wy = px - ox, py - oy
        rho = np.hypot(wx, wy)
        phi = np.degrees(np.arctan2(wy, wx))
        in_sec = (phi >= a1) & (phi <= a2)
        d = np.minimum(d, np.where(in_sec & (rho >= 0.5), R3 - rho, np.inf))
        ssum = wx + sgn * wy
        disc = ssum ** 2 - 2.0 * (rho ** 2 - 0.25)
        sq = np.sqrt(np.maximum(disc, 0.0))
        for s2 in (1.0, -1.0):
            a = (ssum + s2 * sq) / 2.0
            dd = 2.5 - a
            phic = np.degrees(np.arctan2(wy - sgn * a, wx - a))
            valid = (disc >= 0.0) & (dd > 2.5) & (phic >= a1) & (phic <= a2)
            d = np.minimum(d, np.where(valid, dd, np.inf))
    # Сторона каймы (NE от внутреннего контура): верх рамки 2.5
    rim = ((px >= xr) & (py >= yb) & (py <= yt)
           | (py >= yt) & (px <= xr)
           | (py <= yb) & (px <= xr))
    for (ox, oy), a1, a2 in ((Ot, 0.0, 90.0), (Ob, -90.0, 0.0)):
        dx, dy = px - ox, py - oy
        rho = np.hypot(dx, dy)
        phi = np.degrees(np.arctan2(dy, dx))
        rim |= (phi >= a1) & (phi <= a2) & (rho > R3)
    z = _flange_face_z(RIM_W + d)
    return np.where(rim, RIM_T, z)


def build_flange_body():
    """Тело flange CSG: пластина-призма по нижней кривой лофта + лофт скоса (одна непрерывная
    поверхность по контуру, без полос/miter) + рамка каймы с внутренним контуром R3."""
    fw = LID_W - CLEARANCE
    fy0, fy1 = CLEARANCE, LID_H - CLEARANCE
    prof = _bend_profile_sz()
    sp = float(_flange_junction_s())  # стык скоса с пластиной (s=9.157)
    # --- Лофт скоса: одна непрерывная поверхность по всему контуру (без полос и miter).
    # Кольца — смещения внутреннего контура каймы внутрь на (s-5) с радиусом углов
    # max(3-(s-5), 0.5) концентрично; станции — профиль v14 (лицевая и тыльная линии).
    idx14 = next(i for i, p in enumerate(prof) if abs(p[0] - 14.0) < 1e-9 and abs(p[1]) < 1e-9)
    face_full, back_full = prof[1:idx14 + 1], prof[idx14 + 1:]
    face_st = [(4.5, RIM_T - 0.01)] + [(s, z) for s, z in face_full if RIM_W - 1e-9 <= s <= sp + 1e-9]
    back_st = ([(4.5, -0.01)]
               + [(s, z) for s, z in reversed(back_full) if RIM_W - 1e-9 <= s <= sp + 1e-9]
               + [(sp + 0.5, -FLANGE_PLATE_T)])
    R3 = INNER_CORNER_R
    Of_t = (fw - RIM_W - R3, fy1 - RIM_W - R3)   # (111.5, 156.5)
    Of_b = (fw - RIM_W - R3, fy0 + RIM_W + R3)   # (111.5, 8.5)

    def _ring_pts(s_off):
        """Кольцо лофта на смещении s_off от внешнего контура: открытая ломаная от левого
        конца верхней кромки (0, fy1-s_off) по трём сторонам к (0, fy0+s_off). Параметризация
        по сегментам (прямые/дуги с фиксированным числом точек) — соответствие точек между
        кольцами без скручивания в углах. Дуга угла: при смещении d=s_off-5 <= 2.5 —
        концентричная R3-d; дальше R0.5 с центром, уходящим по биссектрисе."""
        d = s_off - RIM_W
        if d <= 2.5:
            r = R3 - d
            oc_t = (fw - RIM_W - R3, fy1 - RIM_W - R3)
            oc_b = (fw - RIM_W - R3, fy0 + RIM_W + R3)
        else:
            r = 0.5
            oc_t = (fw - RIM_W - d - r, fy1 - RIM_W - d - r)
            oc_b = (fw - RIM_W - d - r, fy0 + RIM_W + d + r)
        yt, yb, xr = fy1 - s_off, fy0 + s_off, fw - s_off
        pts = []

        def _seg(p, q, n):
            for i in range(n):
                pts.append((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n))

        def _arc(oc, a1, a2, n):
            for i in range(n):
                a = np.radians(a1 + (a2 - a1) * i / n)
                pts.append((oc[0] + r * float(np.cos(a)), oc[1] + r * float(np.sin(a))))

        _seg((0.0, yt), (oc_t[0], yt), 90)
        _arc(oc_t, 90.0, 0.0, 18)
        _seg((xr, oc_t[1]), (xr, oc_b[1]), 120)
        _arc(oc_b, 0.0, -90.0, 18)
        _seg((oc_b[0], yb), (0.0, yb), 90)
        pts.append((0.0, yb))
        return np.array(pts, dtype=np.float64)

    def _earclip(poly):
        """Триагуляция простого полигона (y,z) ушным отсечением; индексы в исходный список."""
        n = len(poly)
        idx = list(range(n))
        area2 = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        if area2 < 0:
            idx.reverse()

        def _cross(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

        def _in_tri(p, a, b, c):
            return _cross(a, b, p) > 1e-12 and _cross(b, c, p) > 1e-12 and _cross(c, a, p) > 1e-12

        tris = []
        guard = 0
        while len(idx) > 3 and guard < 10000:
            guard += 1
            clipped = False
            for t in range(len(idx)):
                i0, i1, i2 = idx[t - 1], idx[t], idx[(t + 1) % len(idx)]
                a, b, c = poly[i0], poly[i1], poly[i2]
                if _cross(a, b, c) <= 1e-12:
                    continue
                if any(_in_tri(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                    continue
                tris.append((i0, i1, i2))
                del idx[t]
                clipped = True
                break
            if not clipped:
                break
        if len(idx) == 3:
            tris.append(tuple(idx))
        return tris

    verts, faces = [], []

    def _add_rings(stations):
        grid = []
        for s_off, z in stations:
            row = []
            for x, y in _ring_pts(s_off):
                row.append(len(verts))
                verts.append((float(x), float(y), float(z)))
            grid.append(row)
        return grid

    fidx = _add_rings(face_st)
    bidx = _add_rings(back_st)
    N = len(fidx[0])

    def _quad(a, b, c, d):
        faces.append((a, b, c))
        faces.append((a, c, d))

    for i in range(len(face_st) - 1):  # лицевая поверхность (нормаль наружу вверх)
        for k in range(N - 1):
            _quad(fidx[i][k], fidx[i + 1][k], fidx[i + 1][k + 1], fidx[i][k + 1])
    for j in range(len(back_st) - 1):  # тыльная поверхность (нормаль наружу вниз)
        for k in range(N - 1):
            _quad(bidx[j][k], bidx[j][k + 1], bidx[j + 1][k + 1], bidx[j + 1][k])
    for k in range(N - 1):  # верхняя стенка лофта (внутри рамки каймы)
        _quad(fidx[0][k], fidx[0][k + 1], bidx[0][k + 1], bidx[0][k])
    for k in range(N - 1):  # нижняя стенка лофта (внутри призмы пластины)
        _quad(fidx[-1][k], bidx[-1][k], bidx[-1][k + 1], fidx[-1][k + 1])
    # Торцы лофта на левом крае (x=0): профиль-сечение, ear-clipping, нормаль -x.
    cap_t = [bidx[j][0] for j in range(len(back_st))] + [fidx[i][0] for i in reversed(range(len(face_st)))]
    cap_b = [fidx[i][-1] for i in range(len(face_st))] + [bidx[j][-1] for j in reversed(range(len(back_st)))]
    for cap in (cap_t, cap_b):
        poly2d = [(verts[g][1], verts[g][2]) for g in cap]
        for a, b, c in _earclip(poly2d):
            faces.append((cap[a], cap[c], cap[b]))
    loft_tm = trimesh.Trimesh(vertices=np.array(verts, dtype=np.float64),
                              faces=np.array(faces, dtype=np.int64), process=False)
    if loft_tm.volume < 0:
        loft_tm.invert()
    loft = Manifold(Mesh(vert_properties=loft_tm.vertices.astype(np.float32),
                         tri_verts=loft_tm.faces.astype(np.uint32)))
    # Пластина: призма по нижней кривой лофта (общие точки кольца), верх z=0, низ z=-2.5.
    plate_poly = [(float(x), float(y)) for x, y in _ring_pts(sp)][::-1]
    body = prism_manifold(plate_poly, EX, EY, EZ, -FLANGE_PLATE_T, 0.0) + loft
    # Рамка каймы: призма z=0..RIM_T по контуру минус внутренний контур (отступ RIM_W,
    # внутренние углы скруглены R3 в плане). Внутренний контур — те же точки кольца лофта
    # на s=5 (общие вершины с лофтом, без щелевых граней на стыке).
    contour_poly = rounded_rect_right_corners(0.0, fw, fy0, fy1, CORNER_R)
    inner_poly = [(float(x), float(y)) for x, y in _ring_pts(RIM_W)][::-1]
    frame = (prism_manifold(contour_poly, EX, EY, EZ, 0.0, RIM_T)
             - prism_manifold(inner_poly, EX, EY, EZ, -1.0, RIM_T + 1.0))
    body = body + frame
    # Обрезка призмой контура flange: углы R5 не вылезают квадратом.
    clip = prism_manifold(contour_poly, EX, EY, EZ, -FLANGE_PLATE_T - 1.0, RIM_T + 2.0)
    return body ^ clip


def build_flange_solid(tex01):
    """
    Вариант flange: CSG-тело (гнутый лист) + плита фактуры по наружной поверхности.
    База плиты — гладкий верх тела по параметризации лофта (_flange_base_z: расстояние
    до внутреннего контура каймы -> лицевая линия профиля, в углах — конические кольца
    и кольца R0.5 с уходящими центрами; совпадение с верхом тела по лучу ≤0.008 мм).
    Плита — heightfield-solid с шагом FLANGE_GRID_STEP: верх — база + фактура + 0.05
    (анти-копланарность), низ — база минус 0.05 (перекрытие с телом для чистого union).
    Гашение фактуры только у кромки (FLANGE_EDGE_FADE мм); на стенке изгиба амплитуда полная.
    Возвращает (trimesh, max_height_above_plate).
    """
    body = build_flange_body()
    fw = LID_W - CLEARANCE
    fy0, fy1 = CLEARANCE, LID_H - CLEARANCE
    step = FLANGE_GRID_STEP
    nx = int(round(fw / step)) + 1
    ny = int(round((fy1 - fy0) / step)) + 1
    xs = np.linspace(0.0, fw, nx)
    ys = np.linspace(fy0, fy1, ny)
    X, Y = np.meshgrid(xs, ys)
    dgrid = _flange_sdf_points(np.column_stack([X.ravel(), Y.ravel()])).reshape(X.shape)
    gpts = np.column_stack([X[dgrid >= 0.0], Y[dgrid >= 0.0]])

    bpoly = rounded_rect_right_corners(0.0, fw, fy0, fy1, CORNER_R)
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
    keep = (_flange_sdf_points(cent) >= -0.05) & (np.abs(area2) > 1e-9)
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

    d_all = _flange_sdf_points(pts)
    # База плиты: гладкий верх тела по параметризации лофта (см. _flange_base_z).
    base = _flange_base_z(pts[:, 0], pts[:, 1])
    fade = smoothstep(d_all / FLANGE_EDGE_FADE)
    tex_h = sample_tex(pts[:, 0], pts[:, 1]) * TEXTURE_DEPTH * fade
    z_top = base + tex_h + 0.05  # подъём 0.05 — анти-копланарность с телом при union
    z_bot = base - 0.05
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


# ---------------------------------------------------------------------------
# Новая конструкция (v17): деталь 1 — пластина с рельефом, деталь 2 — рамка-«волна»
# ---------------------------------------------------------------------------
PLATE_W = 118.8        # пластина: дырка 120x165 минус 1%
PLATE_H = 163.35
DETAIL_PLATE_T = 2.0   # толщина пластины детали 1: основание 1.0 + рельеф 1.0
PLATE_RELIEF = 1.0     # глубина рельефа: пики z=0, впадины z=-1.0
TEXTURE_THR = 0.55       # v22: порог бинаризации фактуры (единицы tex01 после блюра): ниже — ямка
TEXTURE_BLUR_MM = 0.5   # v22: гаусс по карте высот перед порогом, мм
TEXTURE_MIN_PIT_MM2 = 1.0  # v22: ямки мельче 1 мм² отбрасывать
FRAME_W = 123.8        # рамка v20: x от 0.6 (левый край пластины) до 124.4
FRAME_H = 173.35       # y от -4.175 до 169.175 (выход на стену вокруг дырки)
FRAME_X0, FRAME_X1 = 0.6, 124.4
FRAME_Y0, FRAME_Y1 = -4.175, 169.175
FRAME_R_OUT = 10.0     # внешний угол рамки R10, концентрично пластине R5 (центры C_TR/C_BR)
FRAME_BAND = 10.0      # ширина полосы: внешняя кромка -> подножие волны (s=10)
FRAME_HGT = 2.0        # высота гребня рамки над z=0 (толщина рамки 2.0 мм)
WAVE_R = 2.0           # радиусы дуг волны и внешней четверти
WAVE_ANG = 60.0        # угол каждой дуги волны, градусы
_wave_run = (WAVE_R * np.sin(np.radians(WAVE_ANG))
             + np.sqrt(WAVE_R ** 2 - (FRAME_HGT - WAVE_R * np.cos(np.radians(WAVE_ANG))) ** 2))
FRAME_CREST = FRAME_BAND - FRAME_HGT - _wave_run  # плоский гребень: s от 2.0 до 6.536 (4.54 мм)


def _rect_sdf_points(P, x0, x1, y0, y1, r):
    """SDF прямоугольника с правыми углами радиуса r (левые углы прямые)."""
    x, y = P[:, 0], P[:, 1]
    d = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y))
    for cy in (y0 + r, y1 - r):
        in_corner = (x >= x1 - r) & ((y <= y0 + r) if cy == y0 + r else (y >= y1 - r))
        d_arc = r - np.hypot(x - (x1 - r), y - cy)
        d = np.where(in_corner, d_arc, d)
    return d


def _sample_tex01(tex01, px, py):
    """Билинейный сэмпл карты высот tex01 в точке (px,py) мм (координаты дырки 120x165)."""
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


def _earclip_poly(poly):
    """Триагуляция простого полигона ушным отсечением; индексы в исходный список."""
    n = len(poly)
    idx = list(range(n))
    area2 = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    if area2 < 0:
        idx.reverse()

    def _cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def _in_tri(p, a, b, c):
        return _cross(a, b, p) > 1e-12 and _cross(b, c, p) > 1e-12 and _cross(c, a, p) > 1e-12

    tris = []
    guard = 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        clipped = False
        for t in range(len(idx)):
            i0, i1, i2 = idx[t - 1], idx[t], idx[(t + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if _cross(a, b, c) <= 1e-12:
                continue
            if any(_in_tri(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            del idx[t]
            clipped = True
            break
        if not clipped:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def _blurred_tex01(tex01):
    """Карта высот после гаусса TEXTURE_BLUR_MM (шаг сетки tex01 — TEXTURE_GRID_STEP)."""
    return gaussian_filter(tex01, TEXTURE_BLUR_MM / TEXTURE_GRID_STEP, mode="nearest")


def _marching_squares_loops(mask):
    """Контуры бинарной маски marching squares по центрам текселей (шаг 1 в индексах).
    Точки пересечений — середины рёбер ячеек, в удвоенных целочисленных координатах.
    Седловые ячейки: центр внутри (связность 8) — контур срезает нулевые углы."""
    ny, nx = mask.shape
    segs = {}

    def _add(p, q):
        segs.setdefault(p, []).append(q)
        segs.setdefault(q, []).append(p)

    for j in range(ny - 1):
        row0, row1 = mask[j], mask[j + 1]
        for i in range(nx - 1):
            code = (int(row0[i]) + 2 * int(row0[i + 1]) + 4 * int(row1[i + 1])
                    + 8 * int(row1[i]))
            if code == 0 or code == 15:
                continue
            B = (2 * i + 1, 2 * j)
            R = (2 * i + 2, 2 * j + 1)
            T = (2 * i + 1, 2 * j + 2)
            L = (2 * i, 2 * j + 1)
            if code in (1, 14):
                _add(B, L)
            elif code in (2, 13):
                _add(B, R)
            elif code in (3, 12):
                _add(L, R)
            elif code in (4, 11):
                _add(R, T)
            elif code in (6, 9):
                _add(B, T)
            elif code in (7, 8):
                _add(L, T)
            elif code == 5:   # BL+TR: срезать углы BR и TL
                _add(B, R)
                _add(L, T)
            elif code == 10:  # BR+TL: срезать углы BL и TR
                _add(B, L)
                _add(R, T)
    loops = []
    used = set()
    for p in list(segs.keys()):
        for q in segs[p]:
            key = (p, q) if p < q else (q, p)
            if key in used:
                continue
            loop = [p, q]
            used.add(key)
            prev, cur = p, q
            while cur != loop[0]:
                nxt = None
                for nb in segs[cur]:
                    k2 = (cur, nb) if cur < nb else (nb, cur)
                    if k2 not in used and nb != prev:
                        nxt = nb
                        used.add(k2)
                        break
                if nxt is None:
                    break
                loop.append(nxt)
                prev, cur = cur, nxt
            if len(loop) >= 4 and loop[-1] == loop[0]:
                loops.append(loop[:-1])
    return loops


def _simplify_closed(poly, eps):
    """Упрощение замкнутого контура Дугласом–Пекером (eps, мм); стартовая точка закреплена."""
    n = len(poly)
    if n <= 4:
        return list(poly)
    P = np.asarray(list(poly) + [poly[0]], dtype=np.float64)
    keep = np.zeros(len(P), dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(P) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        pa, pb = P[a], P[b]
        ab = pb - pa
        L = float(np.hypot(ab[0], ab[1]))
        seg = P[a + 1:b]
        if L < 1e-12:
            d = np.hypot(seg[:, 0] - pa[0], seg[:, 1] - pa[1])
        else:
            d = np.abs((seg[:, 0] - pa[0]) * ab[1] - (seg[:, 1] - pa[1]) * ab[0]) / L
        k = int(np.argmax(d))
        if d[k] > eps:
            m = a + 1 + k
            keep[m] = True
            stack.append((a, m))
            stack.append((m, b))
    out = [tuple(P[i]) for i in np.where(keep)[0][:-1]]
    return out if len(out) >= 3 else list(poly)


def _pit_polygons(tex01):
    """v22: контуры ямок пластины. Блюр -> порог TEXTURE_THR -> компоненты (8-связность) ->
    фильтр: площадь >= TEXTURE_MIN_PIT_MM2, целиком вне полосы рамки (s_ring >= 11.5)
    и >= 0.5 мм от кромки пластины -> marching squares -> упрощение до ~0.5 мм шага.
    Возвращает список полигонов (мм, координаты дырки)."""
    blur = _blurred_tex01(tex01)
    mask = blur < TEXTURE_THR
    lab, ncomp = label(mask, structure=np.ones((3, 3), dtype=int))
    ny, nx = tex01.shape
    xs = np.arange(nx) * TEXTURE_GRID_STEP
    ys = np.arange(ny) * TEXTURE_GRID_STEP
    X, Y = np.meshgrid(xs, ys)
    P = np.column_stack([X.ravel(), Y.ravel()])
    s_ring = _frame_ring_d(P).reshape(ny, nx)
    cx, cy = LID_W / 2.0, LID_H / 2.0
    sdf = _rect_sdf_points(P, cx - PLATE_W / 2.0, cx + PLATE_W / 2.0,
                           cy - PLATE_H / 2.0, cy + PLATE_H / 2.0, CORNER_R).reshape(ny, nx)
    min_tex = int(np.ceil(TEXTURE_MIN_PIT_MM2 / TEXTURE_GRID_STEP ** 2))
    objs = find_objects(lab)
    polys = []
    for cid in range(1, ncomp + 1):
        sl = objs[cid - 1]
        if sl is None:
            continue
        sub_lab = lab[sl]
        sel = sub_lab == cid
        if int(sel.sum()) < min_tex:
            continue
        if float(s_ring[sl][sel].min()) < 11.5:
            continue
        if float(sdf[sl][sel].min()) < 0.5:
            continue
        comp = np.pad(binary_fill_holes(sel), 1)
        loops = _marching_squares_loops(comp)
        best, best_a = None, -1.0
        for lp in loops:
            pts2 = [((sl[1].start - 1) * TEXTURE_GRID_STEP + ix2 * 0.5 * TEXTURE_GRID_STEP,
                     (sl[0].start - 1) * TEXTURE_GRID_STEP + iy2 * 0.5 * TEXTURE_GRID_STEP)
                    for (ix2, iy2) in lp]
            a2 = 0.0
            for k in range(len(pts2)):
                x1, y1 = pts2[k]
                x2, y2 = pts2[(k + 1) % len(pts2)]
                a2 += x1 * y2 - x2 * y1
            if abs(a2) > best_a:
                best_a, best = abs(a2), pts2
        if best is None or len(best) < 3:
            continue
        simp = _simplify_closed(best, 0.2)
        if len(simp) >= 3:
            polys.append(simp)
    return polys


def _pit_prism_manifold(poly_xy, z0=-PLATE_RELIEF, z1=0.5):
    """Призма ямки: полигон (мм) × z0..z1, капы — earcut (_earclip_poly), стенки вертикальные."""
    P = [(float(x), float(y)) for x, y in poly_xy]
    _a2 = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1]
              for i in range(len(P)))
    if _a2 < 0:
        P.reverse()  # стенки ниже построены для CCW-обхода
    n = len(P)
    verts = [(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P]
    faces = []
    for a, b, c in _earclip_poly(P):
        faces.append((a + n, b + n, c + n))  # верх, нормаль +z
        faces.append((a, c, b))              # низ, нормаль -z
    for k in range(n):
        k2 = (k + 1) % n
        faces.append((k, k2, n + k2))
        faces.append((k, n + k2, n + k))
    tm = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=False)
    if tm.volume < 0:
        tm.invert()
    return Manifold(Mesh(vert_properties=tm.vertices.astype(np.float32),
                         tri_verts=tm.faces.astype(np.uint32)))

def build_plate_solid(tex01):
    """Деталь 1 (v22, два уровня): база-призма 118.8x163.35 (z -2..0) минус union призм ямок
    (контуры _pit_polygons: блюр, порог TEXTURE_THR, фильтр площади/рамки/кромки; призмы
    z -1.0..+0.5, капы earcut). Уровни ровно два: фон/пики z=0, дно ямок z=-1.0.
    Дно (z=-2) — fan-кап призмы по контуру (~130 tris вместо сетки)."""
    cx, cy = LID_W / 2.0, LID_H / 2.0
    x0, x1 = cx - PLATE_W / 2.0, cx + PLATE_W / 2.0
    y0, y1 = cy - PLATE_H / 2.0, cy + PLATE_H / 2.0
    bpoly = rounded_rect_right_corners(x0, x1, y0, y1, CORNER_R)
    base = prism_manifold(bpoly, EX, EY, EZ, -DETAIL_PLATE_T, 0.0)
    polys = _pit_polygons(tex01)
    print(f"v22: ямок после фильтра: {len(polys)}")
    if polys:
        pits = None
        skipped = 0
        for poly in polys:
            pm = _pit_prism_manifold(poly)
            _tm = _manifold_to_tm(pm)
            if not _tm.is_watertight or not (_tm.volume > 0):
                skipped += 1  # вырожденный контур (earcut не сошёлся) — ямку пропускаем
                continue
            pits = pm if pits is None else pits + pm
        if skipped:
            print(f"v22: пропущено вырожденных ямок: {skipped}")
        if pits is not None:
            base = base - pits
    return _manifold_to_tm(base)


def build_plate_combined_solid(tex01):
    """Пластина для объединённой модели (v22): та же двух-уровневая пластина — ямки под
    рамкой уже отброшены фильтром s_ring < 11.5 в _pit_polygons, поэтому под пятном рамки
    плоскость z=0, а ближайшая ямка не ближе 1.5 мм от линии подножия (s=10): стык чистый."""
    return build_plate_solid(tex01)


def _frame_profile_sz():
    """Поперечный профиль рамки (s внутрь от внешнего края, z вверх от z=0):
    четверть R2.0 -> плоский гребень z=2.0 (4.54 мм) -> волна R2.0/R2.0 по 60°
    (выпуклая, затем вогнутая) -> подножие z=0. Касательная непрерывность везде."""
    R = FRAME_HGT
    prof = []
    for k in range(61):  # внешняя кромка: четверть-окружность, центр (2.0, 0), шаг 1.5° (v22: разрежено)
        phi = np.radians(90.0 * k / 60.0)
        prof.append((R - R * float(np.cos(phi)), R * float(np.sin(phi))))
    s_crest = FRAME_BAND - _wave_run  # конец плоского гребня (s=5.67), подножие при s=10
    prof.append((s_crest, R))
    th = np.radians(WAVE_ANG)
    s_inf = s_crest + WAVE_R * float(np.sin(th))
    z_inf = R - WAVE_R * float(np.cos(th))
    for k in range(1, 11):  # выпуклая дуга: центр (s_crest, 0), точка (s_crest+R sin a, R cos a), шаг 6° (v22)
        a = th * k / 10.0
        prof.append((s_crest + WAVE_R * float(np.sin(a)), WAVE_R * float(np.cos(a))))
    s_foot = s_inf + float(np.sqrt(max(WAVE_R ** 2 - (R - z_inf) ** 2, 0.0)))
    psi_inf = np.degrees(np.arctan2(z_inf - R, s_inf - s_foot))  # угол точки перегиба от центра вогнутой дуги
    for k in range(1, 11):  # вогнутая дуга: центр (s_foot, R), угол psi_inf -> -90, шаг 6° (v22)
        psi = np.radians(psi_inf + (-90.0 - psi_inf) * k / 10.0)
        prof.append((s_foot + WAVE_R * float(np.cos(psi)), R + WAVE_R * float(np.sin(psi))))
    return prof


def _frame_ring_pts(s_off):
    """Кольцо рамки на смещении s_off от внешнего контура: открытая ломаная от левого
    конца верхней полосы (x0, y1-s_off) по трём сторонам к (x0, y0+s_off). Сегментная
    параметризация (как в v15): прямые/дуги с фиксированным числом точек. Дуга угла:
    при s_off<=9.5 концентричная R10-s_off (центры C_TR/C_BR — те же, что у пластины R5);
    дальше R0.5 с центром, уходящим по биссектрисе, до подножия s=10 у точки C."""
    x0, x1, y0, y1 = FRAME_X0, FRAME_X1, FRAME_Y0, FRAME_Y1
    R = FRAME_R_OUT
    if s_off <= R - 0.5:
        r = R - s_off
        oc_t = (x1 - R, y1 - R)
        oc_b = (x1 - R, y0 + R)
    else:
        r = 0.5
        oc_t = (x1 - s_off - r, y1 - s_off - r)
        oc_b = (x1 - s_off - r, y0 + s_off + r)
    yt, yb, xr = y1 - s_off, y0 + s_off, x1 - s_off
    pts = []

    def _seg(p, q, n):
        for i in range(n):
            pts.append((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n))

    def _arc(oc, a1, a2, n):
        for i in range(n):
            a = np.radians(a1 + (a2 - a1) * i / n)
            pts.append((oc[0] + r * float(np.cos(a)), oc[1] + r * float(np.sin(a))))

    _seg((x0, yt), (oc_t[0], yt), 45)  # v22: кольца разрежены вдвое (45/36/60/36/45)
    _arc(oc_t, 90.0, 0.0, 36)
    _seg((xr, oc_t[1]), (xr, oc_b[1]), 60)
    _arc(oc_b, 0.0, -90.0, 36)
    _seg((oc_b[0], yb), (x0, yb), 45)
    pts.append((x0, yb))
    return np.array(pts, dtype=np.float64)


def build_frame_manifold(dz=0.0, bottom_z=None):
    """Деталь 2: рамка-«волна» лофтом по контуру (верх — профиль волны, низ плоский z=dz).
    Полосы справа/сверху/снизу; верхняя и нижняя идут до левого края (x=x0).
    bottom_z ниже dz — тело продлено вниз до bottom_z (стенки по внешнему контуру и
    подножию, низ на bottom_z): для объединённой модели (склейка с пластиной)."""
    if bottom_z is None:
        bottom_z = dz
    prof = _frame_profile_sz()
    nst = len(prof)
    rings = [_frame_ring_pts(s) for s, _ in prof]
    nring = len(rings[0])
    verts = []
    for i, (s, z) in enumerate(prof):
        for (x, y) in rings[i]:
            verts.append((x, y, z + dz))
    faces = []
    for i in range(nst - 1):
        for k in range(nring - 1):
            a = i * nring + k
            b = a + 1
            c = (i + 1) * nring + k + 1
            d = (i + 1) * nring + k
            faces.append((a, c, b))
            faces.append((a, d, c))
    last = (nst - 1) * nring
    if bottom_z < dz - 1e-12:
        # Продление вниз: нижние кольца на bottom_z, стенки по внешнему контуру и
        # подножию, низ — полоса между нижними кольцами.
        bot0 = len(verts)
        for (x, y) in rings[0]:
            verts.append((x, y, bottom_z))
        botM = len(verts)
        for (x, y) in rings[-1]:
            verts.append((x, y, bottom_z))
        for k in range(nring - 1):  # внешняя стенка: нижнее кольцо -> станция 0
            a, b, c, d = bot0 + k, bot0 + k + 1, k + 1, k
            faces.append((a, c, b))
            faces.append((a, d, c))
        for k in range(nring - 1):  # внутренняя стенка: последняя станция -> нижнее кольцо
            a, b, c, d = last + k, last + k + 1, botM + k + 1, botM + k
            faces.append((a, c, b))
            faces.append((a, d, c))
        for k in range(nring - 1):  # низ на bottom_z
            a, b = bot0 + k, bot0 + k + 1
            c, d = botM + k + 1, botM + k
            faces.append((a, b, c))
            faces.append((a, c, d))
        for kk in (0, nring - 1):  # торцы с нижними углами
            cap = [i * nring + kk for i in range(nst)] + [botM + kk, bot0 + kk]
            poly2d = [(verts[g][1], verts[g][2]) for g in cap]
            for a, b, c in _earclip_poly(poly2d):
                faces.append((cap[a], cap[c], cap[b]))
    else:
        # Низ: плоский z=dz — полоса квадов между внешним кольцом (станция 0) и внутренним
        # (последняя станция), та же параметризация колец (watertight по построению).
        for k in range(nring - 1):
            a, b = k, k + 1
            c, d = last + k + 1, last + k
            faces.append((a, b, c))
            faces.append((a, c, d))
        # Торцы у левых концов верхней/нижней полос (плоскость x=x0, профиль в (y,z)).
        for kk in (0, nring - 1):
            cap = [i * nring + kk for i in range(nst)]
            poly2d = [(verts[g][1], verts[g][2]) for g in cap]
            for a, b, c in _earclip_poly(poly2d):
                faces.append((cap[a], cap[c], cap[b]))
    tm = trimesh.Trimesh(vertices=np.array(verts, dtype=np.float64),
                         faces=np.array(faces, dtype=np.int64), process=False)
    if tm.volume < 0:
        tm.invert()
    return Manifold(Mesh(vert_properties=tm.vertices.astype(np.float32),
                         tri_verts=tm.faces.astype(np.uint32)))


def _frame_ring_d(P):
    """Координата точки вдоль колец лофта рамки (d внутрь от внешнего контура):
    прямые участки — расстояние до прямых внешнего контура; углы — концентричные
    дуги R10-d до d=9.5, дальше дуги R0.5 с центрами, уходящими по биссектрисе
    (квадратное уравнение |P-C(d)|=0.5, как _flange_base_z в v16)."""
    x0, x1, y0, y1 = FRAME_X0, FRAME_X1, FRAME_Y0, FRAME_Y1
    R = FRAME_R_OUT
    px, py = P[:, 0], P[:, 1]

    def seg_dist(ax, ay, bx, by):
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy
        t = np.clip(((px - ax) * vx + (py - ay) * vy) / L2, 0.0, 1.0)
        return np.hypot(px - (ax + t * vx), py - (ay + t * vy))

    d = seg_dist(x1, y0 + R, x1, y1 - R)
    d = np.minimum(d, seg_dist(x0, y1, x1 - R, y1))
    d = np.minimum(d, seg_dist(x0, y0, x1 - R, y0))
    for (ox, oy), sgn, a1, a2 in (((x1 - R, y1 - R), 1.0, 0.0, 90.0),
                                  ((x1 - R, y0 + R), -1.0, -90.0, 0.0)):
        wx, wy = px - ox, py - oy
        rho = np.hypot(wx, wy)
        phi = np.degrees(np.arctan2(wy, wx))
        in_sec = (phi >= a1) & (phi <= a2)
        d = np.minimum(d, np.where(in_sec & (rho >= 0.5), R - rho, np.inf))
        ssum = wx + sgn * wy
        disc = ssum ** 2 - 2.0 * (rho ** 2 - 0.25)
        sq = np.sqrt(np.maximum(disc, 0.0))
        for s2 in (1.0, -1.0):
            a = (ssum + s2 * sq) / 2.0  # a = 9.5-d, центр C(d) = O + a*(1, sgn)
            dd = 9.5 - a
            phic = np.degrees(np.arctan2(wy - sgn * a, wx - a))
            valid = (disc >= 0.0) & (dd > 9.5) & (phic >= a1) & (phic <= a2)
            d = np.minimum(d, np.where(valid, dd, np.inf))
    return d


def _frame_base_z(s):
    """Высота верха тела рамки по профилю волны как функция s (расстояния от внешнего края):
    четверть R2.0 -> гребень 2.0 -> волна R2.0/R2.0 по 60° -> подножие 0 при s>=10."""
    s = np.asarray(s, dtype=np.float64)
    R = FRAME_HGT
    s_crest = FRAME_BAND - _wave_run
    th = np.radians(WAVE_ANG)
    s_inf = s_crest + WAVE_R * float(np.sin(th))
    z_inf = R - WAVE_R * float(np.cos(th))
    s_foot = s_inf + float(np.sqrt(max(WAVE_R ** 2 - (R - z_inf) ** 2, 0.0)))
    z = np.zeros(s.shape)
    m1 = s < R
    z = np.where(m1, np.sqrt(np.maximum(R ** 2 - (R - s) ** 2, 0.0)), z)
    z = np.where((s >= R) & (s <= s_crest), R, z)
    m2 = (s > s_crest) & (s <= s_inf)
    z = np.where(m2, np.sqrt(np.maximum(WAVE_R ** 2 - (s - s_crest) ** 2, 0.0)), z)
    m3 = (s > s_inf) & (s <= s_foot)
    z = np.where(m3, R - np.sqrt(np.maximum(WAVE_R ** 2 - (s - s_foot) ** 2, 0.0)), z)
    return z


def _frame_clip_manifold(tex01, extended):
    """Клип фактуры рамки: heightfield-solid (верх — текстурированная поверхность
    база−(1−h)·амплитуда, низ z=-0.1); пересечение с телом рамки вырезает впадины
    (пики на номинале). Та же карта высот и глубина 1.0 мм, что на пластине.
    Амплитуда min(1, база) в обоих вариантах — гашение у внешней кромки и у подножия,
    верх не ниже z=0. Объединённая (extended=True): низ клипа z=-1.1 (тело рамки
    продлено до z=-1.0, пересечение не срезает продление)."""
    prof = _frame_profile_sz()
    s_foot = prof[-1][0]
    s_max = s_foot
    x0, x1, y0, y1 = FRAME_X0, FRAME_X1, FRAME_Y0, FRAME_Y1
    step = 0.5  # v22: шаг клипа фактуры рамки 0.5 мм (было FLANGE_GRID_STEP=0.3)
    nx = int(round(FRAME_W / step)) + 1
    ny = int(round(FRAME_H / step)) + 1
    xs = np.arange(x0 + 0.25, x1, step)  # v22: сетка сдвинута на полшага — пересечения
    ys = np.arange(y0 + 0.25, y1, step)  # клипа не ложатся на вершины тела (без касаний)
    X, Y = np.meshgrid(xs, ys)
    Pgrid = np.column_stack([X.ravel(), Y.ravel()])
    keep_g = ((_rect_sdf_points(Pgrid, x0, x1, y0, y1, FRAME_R_OUT) >= 0.0)
              & (_frame_ring_d(Pgrid) <= s_max))
    gpts = Pgrid[keep_g]
    ring0 = _frame_ring_pts(0.0)
    ringM = _frame_ring_pts(s_max)
    poly = np.vstack([ring0, ringM[::-1]])
    bpts = []
    npoly = len(poly)
    for k in range(npoly):
        p = poly[k]
        q = poly[(k + 1) % npoly]
        seg = float(np.hypot(*(q - p)))
        m = max(1, int(np.ceil(seg / 0.5)))
        for i in range(m):
            bpts.append(p + (q - p) * (i / m))
    pts = np.vstack([gpts, np.array(bpts)])
    _, idx = np.unique(np.round(pts, 4), axis=0, return_index=True)
    pts = pts[np.sort(idx)]
    simp = Delaunay(pts).simplices.copy()
    p0, p1, p2 = pts[simp[:, 0]], pts[simp[:, 1]], pts[simp[:, 2]]
    area2 = ((p1[:, 0] - p0[:, 0]) * (p2[:, 1] - p0[:, 1])
             - (p1[:, 1] - p0[:, 1]) * (p2[:, 0] - p0[:, 0]))
    flip = area2 < 0
    simp[flip] = simp[flip][:, [0, 2, 1]]
    cent = pts[simp].mean(axis=1)
    keep = ((_rect_sdf_points(cent, x0, x1, y0, y1, FRAME_R_OUT) >= -0.05)
            & (_frame_ring_d(cent) <= s_max + 0.05) & (np.abs(area2) > 1e-9))
    simp = simp[keep]
    s_pts = _frame_ring_d(pts)
    base = _frame_base_z(s_pts)
    h_raw = _sample_tex01(_blurred_tex01(tex01), pts[:, 0], pts[:, 1])
    h = (h_raw >= TEXTURE_THR).astype(np.float64)  # v22: два уровня {0,1}, тот же порог/блюр, что на пластине
    # Пик на гребне: максимальная точка плоского гребня — ровно на номинале (zmax=2.0).
    crest = base >= FRAME_HGT - 1e-9
    if np.any(crest):
        h[int(np.argmax(np.where(crest, h, -1.0)))] = 1.0
    amp = np.minimum(1.0, base)
    z_top = base - (1.0 - h) * amp * PLATE_RELIEF + 0.02  # +0.02: без совпадающих граней с телом на пиках
    z_bot = np.full(len(pts), -1.1 if extended else -0.1)
    npts = len(pts)
    verts = np.vstack([np.column_stack([pts, z_top]), np.column_stack([pts, z_bot])])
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


def build_frame_solid(tex01):
    """Деталь 2 с фактурой: тело рамки (волна), пересечённое клипом фактуры."""
    return _manifold_to_tm(build_frame_manifold() ^ _frame_clip_manifold(tex01, extended=False))


def _manifold_to_tm(man):
    mesh = man.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                           faces=np.asarray(mesh.tri_verts), process=False)


def build_combined_solid(tex01, frame_dz=0.0):
    """Деталь 3: union пластины со срезанным под рамкой рельефом и продлённой вниз
    до z=-1.0 рамки (перекрытие 1.0 мм с пластиной) — сплошная склейка без пустот
    и без рельефа под рамкой. Видимая геометрия рамки сверху — как в отдельной детали."""
    plate_tm = build_plate_combined_solid(tex01)
    plate = Manifold(Mesh(vert_properties=plate_tm.vertices.astype(np.float32),
                          tri_verts=plate_tm.faces.astype(np.uint32)))
    frame = (build_frame_manifold(dz=frame_dz, bottom_z=frame_dz - 1.0)
             ^ _frame_clip_manifold(tex01, extended=True))
    return _manifold_to_tm(plate + frame)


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

    # Новая конструкция (v17): деталь 1 — пластина, деталь 2 — рамка, деталь 3 — объединённая.
    for label, mesh, fname in (
            ("пластина (деталь 1)", build_plate_solid(tex01), "wall_cover_plate.stl"),
            ("рамка-волна (деталь 2)", build_frame_solid(tex01), "wall_cover_frame.stl"),
            ("объединённая (деталь 3)", build_combined_solid(tex01), "wall_cover_combined.stl")):
        stl_path = os.path.join(stl_dir, fname)
        mesh.export(stl_path, file_type="stl")
        check = trimesh.load(stl_path, process=True)
        ext = check.extents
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
