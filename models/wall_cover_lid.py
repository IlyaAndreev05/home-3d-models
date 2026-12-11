# -*- coding: utf-8 -*-
"""
Крышка отверстия в стене 165x120 мм с фактурой декоративной штукатурки.

Геометрия (все размеры в мм, STL в мм):
  - Лицевая пластина 120 (ширина X) x 165 (высота Y), толщина PLATE_T=4.
  - Правые углы (верхний и нижний) скруглены R5, левые — прямые:
    левый край заходит под штукатурку/стену.
  - Сзади по правому, верхнему и нижнему краям — язычок: отступ от краёв
    TONGUE_INSET=8, выступ назад TONGUE_DEPTH=6 от задней плоскости
    пластины. Слева язычка нет (язычок — П-образная рамка, открытая влево).
  - Левый край: клиновидный сход на нет — толщина плавно (smoothstep)
    уменьшается от 4 мм до WEDGE_TIP_T=1.2 мм на последних LEFT_WEDGE_W=12 мм.
  - Лицевая сторона: фаска CHAMFER=2 мм под 45° по периметру, фактура
    у краёв сходит на нет (полоса EDGE_FADE=4 мм поверх фаски).

Фактура штукатурки — по фотографии с линейкой (PHOTO_PATH):
  Калибровка: на фото линейка 0-16 см вдоль левого края. Детект всех
  миллиметровых меток дал 160 последовательных меток на строках
  y=656..2147 px (фото 1920x2560): среднее расстояние 1491/159 = 9.38 px/мм.
  Локальный масштаб из-за перспективы меняется ~9.8 (верх) -> ~9.0 (низ),
  для кропа использовано среднее 9.38 px/мм.
  Кроп без линейки: 120x165 мм при этом масштабе = 1126x1548 px,
  левый верхний угол кропа (600, 800) — правее линейки (её правый край
  x~412-424), фактура 1:1 с фото.
  Карта высот: grayscale -> гауссово сглаживание sigma~1.5 мм ->
  вычитание крупномасштабного фона (sigma~20 мм, чтобы градиент освещения
  фото не превращался в купол) -> нормализация по перцентилям 1-99 ->
  глубина TEXTURE_DEPTH=0.8 мм. Амплитуда гасится у периметра и на фаске.

Меш: heightfield-solid на numpy/trimesh. Лицевая поверхность — сетка
с шагом GRID_STEP=0.6 мм с высотами по карте; нижняя поверхность —
плоскость с уступом язычка; боковые стенки по контуру со скруглёнными
углами. Тело замкнутое (watertight).

Ориентация экспорта (печать): задняя сторона (язычок) вниз на стол
(z=0), фактура сверху. Итоговый bbox ~120 x 165 x 10.8 мм.

Запуск (системный python3, нужны numpy, PIL, trimesh):
    python3 models/wall_cover_lid.py
Выход: stl/wall_cover_lid.stl, img/plaster_heightmap.png
"""

import os

import numpy as np
import trimesh
from PIL import Image, ImageFilter

# ---------------------------------------------------------------------------
# Параметры (мм) — крутить здесь
# ---------------------------------------------------------------------------
LID_H = 165.0        # высота лицевой пластины (Y)
LID_W = 120.0        # ширина лицевой пластины (X)
CORNER_R = 5.0       # радиус скругления правых углов
PLATE_T = 4.0        # толщина пластины
TONGUE_INSET = 8.0   # отступ язычка от краёв пластины
TONGUE_DEPTH = 6.0   # выступ язычка назад от задней плоскости пластины
TEXTURE_DEPTH = 0.8  # глубина фактуры штукатурки
EDGE_FADE = 4.0      # полоса гашения фактуры у периметра (поверх фаски)
CHAMFER = 2.0        # фаска лицевой стороны по периметру, 45°
LEFT_WEDGE_W = 12.0  # ширина клиновидного схода у левого края
GRID_STEP = 0.6      # шаг сетки лицевой поверхности

# Дополнительные параметры (в задании не нормированы — выбраны здесь):
TONGUE_W = 4.0       # ширина полосы язычка
TONGUE_END_X = 16.0  # левый конец верхнего/нижнего язычка (от левого края)
WEDGE_TIP_T = 1.2    # толщина пластины на самом левом крае (клин на нет)

# Фото штукатурки с линейкой (исходник фактуры):
PHOTO_PATH = "/home/ilya/.omp/agent/blobs/027ea816bcfcdc16b9b37f1d4b097082e4e7529967ac68a1278d8b8cb1c910e5.png"

# Калибровка по линейке на фото (см. шапку): метки 0..16 см, детект
# миллиметровых меток y=656..2147 px на фото 1920x2560.
TICK_FIRST_Y = 656.0    # первая миллиметровая метка, px
TICK_LAST_Y = 2147.0    # последняя миллиметровая метка, px
TICK_INTERVALS = 159    # интервалов между 160 детектированными метками
PX_PER_MM = (TICK_LAST_Y - TICK_FIRST_Y) / TICK_INTERVALS  # ~9.38 px/мм

# Кроп фактуры без линейки: левый верхний угол в px фото и размер в px.
CROP_X0 = 600
CROP_Y0 = 800
CROP_W_PX = int(round(LID_W * PX_PER_MM))   # 1126 px
CROP_H_PX = int(round(LID_H * PX_PER_MM))   # 1548 px

BLUR_SIGMA_MM = 1.5     # гауссово сглаживание карты высот
BG_SIGMA_MM = 20.0      # масштаб крупномасштабного фона (вычитается)

# Уровни Z в печатной ориентации: язычок вниз на стол.
Z_BACK = TONGUE_DEPTH              # задняя плоскость пластины (6)
Z_FRONT = Z_BACK + PLATE_T         # лицевая плоскость без фактуры (10)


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
# Карта высот по фото
# ---------------------------------------------------------------------------
def build_heightmap(nx, ny):
    """
    Карта высот фактуры на сетке (ny, nx): j=0 — нижний край крышки.
    Возвращает (heightmap01, info) — нормализованную карту 0..1 и справку.
    """
    if not os.path.isfile(PHOTO_PATH):
        raise FileNotFoundError(f"фото штукатурки не найдено: {PHOTO_PATH}")
    photo = Image.open(PHOTO_PATH).convert("L")
    pw, ph = photo.size
    x1, y1 = CROP_X0 + CROP_W_PX, CROP_Y0 + CROP_H_PX
    if x1 > pw or y1 > ph:
        raise ValueError(f"кроп ({CROP_X0},{CROP_Y0})-({x1},{y1}) вне фото {pw}x{ph}")
    crop = photo.crop((CROP_X0, CROP_Y0, x1, y1))

    # Гауссово сглаживание ~BLUR_SIGMA_MM в пикселях фото.
    blur_px = BLUR_SIGMA_MM * PX_PER_MM
    smooth = crop.filter(ImageFilter.GaussianBlur(blur_px))

    # Крупномасштабный фон (градиент освещения): сильный даунскейл и обратно.
    bg_px = BG_SIGMA_MM * PX_PER_MM
    down = max(8, int(round(bg_px)))
    bg = (smooth.resize((max(1, smooth.width // down), max(1, smooth.height // down)),
                         Image.BILINEAR)
                .resize(smooth.size, Image.BILINEAR))

    tex = (np.asarray(smooth, dtype=np.float64)
           - np.asarray(bg, dtype=np.float64))

    # Ресемпл на сетку крышки: строка 0 изображения = верхний край (y=LID_H).
    tex_img = Image.fromarray(np.clip(tex + 128.0, 0, 255).astype(np.uint8))
    tex_img = tex_img.resize((nx, ny), Image.LANCZOS)
    grid = np.asarray(tex_img, dtype=np.float64) - 128.0
    grid = grid[::-1, :]  # j=0 — низ крышки

    # Нормализация по перцентилям 1-99 в [0,1].
    lo, hi = np.percentile(grid, [1.0, 99.0])
    norm = np.clip((grid - lo) / (hi - lo), 0.0, 1.0)

    info = {
        "px_per_mm": PX_PER_MM,
        "crop": (CROP_X0, CROP_Y0, x1, y1),
        "crop_px": (CROP_W_PX, CROP_H_PX),
        "blur_sigma_mm": BLUR_SIGMA_MM,
        "bg_sigma_mm": BG_SIGMA_MM,
        "percentiles": (float(lo), float(hi)),
    }
    return norm, info


# ---------------------------------------------------------------------------
# Геометрия: SDF контура, верх/низ
# ---------------------------------------------------------------------------
def contour_distance(xs, ys):
    """
    Расстояние от точек сетки до контура пластины (внутри > 0) и маска
    «точка внутри контура». Контур: прямоугольник 120x165, правые углы
    скруглены R5, левые прямые.
    """
    X, Y = np.meshgrid(xs, ys)  # (ny, nx), j=0 — y=0 (низ)
    d = np.minimum(np.minimum(X, LID_W - X), np.minimum(Y, LID_H - Y))
    # Правые углы: внутри угловых квадратов границу задаёт дуга.
    for cy in (CORNER_R, LID_H - CORNER_R):
        in_corner = (X >= LID_W - CORNER_R) & ((Y <= CORNER_R) if cy == CORNER_R
                                               else (Y >= LID_H - CORNER_R))
        d_arc = CORNER_R - np.hypot(X - (LID_W - CORNER_R), Y - cy)
        d = np.where(in_corner, d_arc, d)
    return d


def tongue_mask(X, Y):
    """Маска язычка на задней стороне: П-образная рамка (справа/верх/низ)."""
    x_out = LID_W - TONGUE_INSET            # внешняя граница язычка справа
    x_in = x_out - TONGUE_W                 # внутренняя граница
    right = (X >= x_in) & (X <= x_out) & (Y >= TONGUE_INSET) & (Y <= LID_H - TONGUE_INSET)
    top = (Y >= LID_H - TONGUE_INSET - TONGUE_W) & (Y <= LID_H - TONGUE_INSET) \
        & (X >= TONGUE_END_X) & (X <= x_out)
    bottom = (Y >= TONGUE_INSET) & (Y <= TONGUE_INSET + TONGUE_W) \
        & (X >= TONGUE_END_X) & (X <= x_out)
    return right | top | bottom


def build_solid():
    """Собирает замкнутый меш крышки. Возвращает (mesh, heightmap01, info)."""
    nx = int(round(LID_W / GRID_STEP)) + 1
    ny = int(round(LID_H / GRID_STEP)) + 1
    xs = np.linspace(0.0, LID_W, nx)
    ys = np.linspace(0.0, LID_H, ny)
    X, Y = np.meshgrid(xs, ys)

    tex01, info = build_heightmap(nx, ny)

    d = contour_distance(xs, ys)
    inside = d >= 0.0

    # --- Верх (лицевая сторона) ---
    chamfer_drop = np.clip(CHAMFER - d, 0.0, CHAMFER)
    # Клин у левого края: толщина 1.2 -> 4.0 на LEFT_WEDGE_W (smoothstep).
    wedge_t = Z_BACK + WEDGE_TIP_T + (PLATE_T - WEDGE_TIP_T) * smoothstep(X / LEFT_WEDGE_W)
    z_top = np.minimum(Z_FRONT - chamfer_drop, wedge_t)
    # Фактура: гасится на фаске и в полосе EDGE_FADE у периметра.
    fade = smoothstep((d - CHAMFER) / EDGE_FADE)
    z_top = z_top + tex01 * TEXTURE_DEPTH * fade

    # --- Низ (задняя сторона с язычком) ---
    z_bot = np.where(tongue_mask(X, Y), Z_BACK - TONGUE_DEPTH, Z_BACK)

    # --- Вершины ---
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
    verts = np.array(verts, dtype=np.float64)

    # --- Грани: верх и низ по ячейкам, где все 4 угла внутри ---
    faces = []
    edge_count = {}   # undirected edge -> число использований в верхней поверхности
    edge_dir = {}     # undirected edge -> направленное ребро (p, q)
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

    # --- Боковые стенки по граничным рёбрам верхней поверхности ---
    # Граничное ребро: undirected-ключ встретился ровно 1 раз; направление
    # хранится в словаре. Стенка: (top_p, bot_p, bot_q), (top_p, bot_q, top_q)
    # — нормаль наружу при CCW-обходе верха.
    for key, cnt in edge_count.items():
        if cnt != 1:
            continue  # ребро использовано дважды — не граница
        p, q = edge_dir[key]
        # bot-вершина той же (x,y): bot_id = top_id + 1 по построению выше.
        bp, bq = p + 1, q + 1
        faces.append((p, bp, bq))
        faces.append((p, bq, q))

    mesh = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=False)
    if mesh.volume < 0:
        mesh.invert()
    return mesh, tex01, info


def main():
    root = project_root()
    stl_dir = os.path.join(root, "stl")
    img_dir = os.path.join(root, "img")
    os.makedirs(stl_dir, exist_ok=True)
    os.makedirs(img_dir, exist_ok=True)

    mesh, tex01, info = build_solid()

    stl_path = os.path.join(stl_dir, "wall_cover_lid.stl")
    mesh.export(stl_path, file_type="stl")

    # Использованная карта высот (строка 0 PNG = верхний край крышки).
    hm_path = os.path.join(img_dir, "plaster_heightmap.png")
    hm_img = Image.fromarray((tex01[::-1, :] * 255.0).round().astype(np.uint8), mode="L")
    hm_img.save(hm_path)

    # Проверка загруженного меша.
    check = trimesh.load(stl_path, process=True)
    ext = check.extents
    print(f"px/mm калибровки: {info['px_per_mm']:.3f} "
          f"(метки y={TICK_FIRST_Y:.0f}..{TICK_LAST_Y:.0f} px, "
          f"{TICK_INTERVALS} интервалов)")
    print(f"кроп фото: x0={info['crop'][0]} y0={info['crop'][1]} "
          f"x1={info['crop'][2]} y1={info['crop'][3]} "
          f"({info['crop_px'][0]}x{info['crop_px'][1]} px = "
          f"{info['crop_px'][0] / info['px_per_mm']:.1f}x"
          f"{info['crop_px'][1] / info['px_per_mm']:.1f} мм)")
    print(f"фактура: глубина {TEXTURE_DEPTH} мм, сглаживание "
          f"sigma={info['blur_sigma_mm']} мм, фон sigma={info['bg_sigma_mm']} мм, "
          f"перцентили 1-99: {info['percentiles'][0]:.1f}..{info['percentiles'][1]:.1f}")
    print(f"STL: bbox {ext[0]:.2f} x {ext[1]:.2f} x {ext[2]:.2f} мм, "
          f"watertight={check.is_watertight}, объём={check.volume:.1f} мм^3, "
          f"треугольников={len(check.faces)}, "
          f"размер файла={os.path.getsize(stl_path)} байт")
    print(f"wrote {stl_path}")
    print(f"wrote {hm_path}")
    print("печать: задней стороной (язычок) вниз на стол, фактура сверху")


if __name__ == "__main__":
    main()
