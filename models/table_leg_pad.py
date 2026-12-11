# -*- coding: utf-8 -*-
"""
Модель 1: площадка на круглую ножку стола Ø55 мм для приклеивания
плоского сетевого фильтра.

Смысл: деталь притягивается кабельной стяжкой к круглой ножке Ø55,
плоская передняя грань — для приклеивания плоского сетевого фильтра.
Две одинаковые детали ставятся на разной высоте ножки.

Координаты модели (при использовании):
  X — поперёк ножки (ширина плоской грани)
  Y — радиально от центра ножки наружу
  Z — вдоль оси ножки (высота детали)
Ось ножки — ось Z в точке (0, 0).

Запуск (FreeCAD 1.1.4, flatpak):
  flatpak run --filesystem=/home/ilya/projects/github/IlyaAndreev05/home-3d-models \
      --command=freecadcmd org.freecad.FreeCAD \
      /home/ilya/projects/github/IlyaAndreev05/home-3d-models/models/table_leg_pad.py

Выход:
  stl/table_leg_pad.stl      — одна деталь, ориентация для печати:
                               плоская грань вниз на стол, вогнутая вверх
  stl/table_leg_pad_x2.stl   — две детали рядом, зазор ~10 мм, обе плоской гранью вниз

Все размеры в мм. Единицы STL — мм.
"""

import os

import FreeCAD
import Part
import Mesh

# ---------------------------------------------------------------------------
# Параметры (мм) — крутить здесь
# ---------------------------------------------------------------------------
LEG_D = 55.0        # диаметр круглой ножки стола
PAD_W = 35.0        # ширина плоской грани (X)
PAD_H = 20.0        # высота детали вдоль ножки (Z)
WALL_FRONT = 3.0     # толщина от поверхности ножки до плоской грани в центре (минимальная высота)
GROOVE_W = 5.0      # ширина паза под стяжку вдоль Z
GROOVE_D = 1.5      # глубина паза от наружных поверхностей
CLEARANCE = 0.4     # радиальный зазор на посадку/печать
FILLET_LONG = 2.0   # скругление продольных рёбер передней грани (передняя грань -> боковые торцы)
FILLET_CROSS = 1.5  # скругление верхнего/нижнего рёбер передней грани (передняя грань -> торцы Z)
GAP_X2 = 10.0       # зазор между деталями в x2-варианте
MESH_TOL = 0.05     # линейная девиация тесселяции для STL

R_LEG = LEG_D / 2.0                 # 27.5
R_BACK = R_LEG + CLEARANCE          # 27.9 — радиус вогнутой поверхности
Y_FRONT = R_BACK + WALL_FRONT       # 30.9 — плоскость передней грани от оси ножки
X_HALF = PAD_W / 2.0                # 17.5


def project_root():
    """Корень проекта: папка на уровень выше models/ (по __file__ или cwd)."""
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.getcwd()
    if os.path.basename(here) == "models":
        return os.path.dirname(here)
    return here


def build_pad():
    """Тело детали в координатах использования (X/Y/Z как в шапке)."""
    # Базовый блок: X -17.5..17.5, Y 0..30.9, Z 0..20
    body = Part.makeBox(PAD_W, Y_FRONT, PAD_H, FreeCAD.Vector(-X_HALF, 0, 0))

    # Вогнутая задняя поверхность: вычитаем цилиндр ножки (ось Z в начале координат)
    leg = Part.makeCylinder(R_BACK, PAD_H + 20.0, FreeCAD.Vector(0, 0, -10),
                            FreeCAD.Vector(0, 0, 1))
    body = body.cut(leg)

    # Скругление рёбер передней грани (плоскость Y = Y_FRONT).
    # Продольные рёбра (передняя грань -> боковые торцы, вдоль Z): R2.
    # Верхнее/нижнее рёбра (передняя грань -> торцы Z): R1.5.
    # Делаем до паза: передняя грань ещё цельный прямоугольник 35x20.
    # Если OCC не тянет радиус — уменьшаем ступенями до первого рабочего.
    def _front_edge_groups(shape):
        long_edges, cross_edges = [], []
        for edge in shape.Edges:
            c = edge.CenterOfMass
            if abs(c.y - Y_FRONT) > 1e-6:
                continue
            bb = edge.BoundBox
            if bb.ZLength > bb.XLength:
                long_edges.append(edge)
            else:
                cross_edges.append(edge)
        return long_edges, cross_edges

    def _try_fillet(shape, edges, radii):
        for r in radii:
            try:
                out = shape.makeFillet(r, edges)
            except Exception:
                continue
            if out.isValid() and out.isClosed():
                return out, r
        return shape, 0.0

    long_edges, _ = _front_edge_groups(body)
    body, r_long = _try_fillet(body, long_edges, [FILLET_LONG, 1.5, 1.0])
    _, cross_edges = _front_edge_groups(body)
    body, r_cross = _try_fillet(body, cross_edges,
                                [FILLET_CROSS, 1.2, 1.0, 0.8])
    print("fillet radii applied: longitudinal=%.2f cross=%.2f"
          % (r_long, r_cross))

    # Паз под кабельную стяжку: полоса по середине высоты (Z), глубина 1.5 мм
    # от передней грани и обоих боковых торцов. Стяжка ляжет в паз и
    # обхватит ножку; со стороны ножки паз не нужен (там сама ножка).
    z0 = (PAD_H - GROOVE_W) / 2.0   # 7.5
    y_groove = Y_FRONT - GROOVE_D   # 29.4 — дно паза на передней грани
    x_groove = X_HALF - GROOVE_D    # 16.0 — дно паза на боковых торцах
    over = 5.0  # запас за пределами детали, чтобы рез был чистым

    cut_front = Part.makeBox(PAD_W + 2 * over, GROOVE_D + over, GROOVE_W,
                             FreeCAD.Vector(-X_HALF - over, y_groove, z0))
    cut_right = Part.makeBox(GROOVE_D + over, Y_FRONT + over, GROOVE_W,
                             FreeCAD.Vector(x_groove, -over, z0))
    cut_left = Part.makeBox(GROOVE_D + over, Y_FRONT + over, GROOVE_W,
                            FreeCAD.Vector(-X_HALF - over, -over, z0))
    groove_tool = cut_front.fuse(cut_right).fuse(cut_left)
    body = body.cut(groove_tool)

    body = body.removeSplitter()
    return body


def to_print_orientation(shape):
    """
    Поворот для печати: плоская грань (Y = Y_FRONT) — вниз на стол (Z=0),
    вогнутая поверхность — вверх. Поворот на -90° вокруг X:
    Y -> -Z, Z -> Y. После поворота Z в диапазоне [-Y_FRONT, ...],
    сдвигаем вверх на Y_FRONT.
    """
    s = shape.copy()
    s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), -90)
    s.translate(FreeCAD.Vector(0, 0, Y_FRONT))
    return s


def export_stl(shape, path):
    verts, facets = shape.tessellate(MESH_TOL)
    mesh = Mesh.Mesh((verts, facets))
    mesh.write(path)
    return mesh


def main():
    root = project_root()
    stl_dir = os.path.join(root, "stl")
    os.makedirs(stl_dir, exist_ok=True)

    pad_use = build_pad()
    if not pad_use.isValid():
        raise RuntimeError("Тело детали невалидно после построения")
    print("use-coords: valid=%s closed=%s volume=%.2f mm^3"
          % (pad_use.isValid(), pad_use.isClosed(), pad_use.Volume))
    bb = pad_use.BoundBox
    print("use-coords bbox: X %.2f..%.2f  Y %.2f..%.2f  Z %.2f..%.2f"
          % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))

    pad_print = to_print_orientation(pad_use)

    # Одна деталь
    p1 = os.path.join(stl_dir, "table_leg_pad.stl")
    export_stl(pad_print, p1)
    print("wrote", p1)

    # Две детали рядом по X, зазор GAP_X2 между ними, обе плоской гранью вниз
    offset = PAD_W + GAP_X2
    second = pad_print.copy()
    second.translate(FreeCAD.Vector(offset, 0, 0))
    pair = pad_print.fuse(second)
    p2 = os.path.join(stl_dir, "table_leg_pad_x2.stl")
    export_stl(pair, p2)
    print("wrote", p2)


main()
