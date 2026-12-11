# -*- coding: utf-8 -*-
"""
Чертёж фланца (вариант 2 крышки отверстия в стене) с размерами.
Геометрия профиля берётся из генератора models/wall_cover_lid.py (_bend_profile_sz),
контур — по фактическим размерам STL (119.5x164, зазор 0.5 к дырке 120x165).
Выход: docs/wall_cover_flange_drawing.pdf и .svg (А4 альбомный, 1 лист).
Запуск: python3 docs/wall_cover_flange_drawing.py
"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, Rectangle, PathPatch
from matplotlib.path import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
import wall_cover_lid as g  # noqa: E402

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FW = g.LID_W - g.CLEARANCE          # 119.5
FY0, FY1 = g.CLEARANCE, g.LID_H - g.CLEARANCE  # 0.5 .. 164.5
R = g.CORNER_R                      # 5

plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(11.69, 8.27))  # A4 альбомный

# ---------------------------------------------------------------- план (вид сверху)
ax = fig.add_axes([0.035, 0.10, 0.36, 0.80])
ax.set_aspect("equal")
ax.axis("off")
ax.set_xlim(-16, 132)
ax.set_ylim(-14, 178)


def contour_points():
    pts = [(0.0, FY0), (FW - R, FY0)]
    for k in range(13):  # нижний правый угол R5, центр (FW-R, FY0+R)
        a = np.radians(-90 + 90 * k / 12)
        pts.append((FW - R + R * np.cos(a), FY0 + R + R * np.sin(a)))
    pts.append((FW, FY1 - R))
    for k in range(13):  # верхний правый угол R5, центр (FW-R, FY1-R)
        a = np.radians(90 * k / 12)
        pts.append((FW - R + R * np.cos(a), FY1 - R + R * np.sin(a)))
    pts.append((0.0, FY1))
    return np.array(pts)


cont = contour_points()
cont_patch = MplPolygon(cont, closed=True, fill=False, edgecolor="none")
ax.add_patch(cont_patch)
# дырка 120x165 пунктиром (номинал, зазор 0.5)
hole = [(0.0, 0.0), (120.0, 0.0), (120.0, 165.0), (0.0, 165.0), (0.0, 0.0)]
ax.plot(*zip(*hole), ls=(0, (4, 2)), lw=0.9, color="0.45")
# полоса каймы (заливка прямоугольниками с обрезкой по контуру)
for rect in [Rectangle((FW - g.RIM_W, FY0), g.RIM_W, FY1 - FY0),
             Rectangle((0.0, FY1 - g.RIM_W), FW, g.RIM_W),
             Rectangle((0.0, FY0), FW, g.RIM_W)]:
    rect.set_facecolor("tab:blue")
    rect.set_alpha(0.13)
    rect.set_edgecolor("none")
    rect.set_clip_path(cont_patch)
    ax.add_patch(rect)
# контур и внутренняя граница каймы (кайма на всю длину до левого торца x=0)
ax.plot(cont[:, 0], cont[:, 1], color="black", lw=1.6)
inner = [(0.0, FY0 + g.RIM_W), (FW - g.RIM_W, FY0 + g.RIM_W),
         (FW - g.RIM_W, FY1 - g.RIM_W), (0.0, FY1 - g.RIM_W)]
ax.plot(*zip(*inner), color="black", lw=1.1)
# стык скоса с пластиной (пунктир) при d=9.16, на всю длину; дуги внутреннего угла R3
SP = float(g._flange_junction_s())
ax.plot([FW - SP, FW - SP], [FY0 + SP, FY1 - SP], ls=(0, (3, 2)), lw=0.9, color="0.35")
ax.plot([0.0, FW - SP], [FY1 - SP, FY1 - SP], ls=(0, (3, 2)), lw=0.9, color="0.35")
ax.plot([0.0, FW - SP], [FY0 + SP, FY0 + SP], ls=(0, (3, 2)), lw=0.9, color="0.35")
for (ocx, ocy, a1, a2) in [(FW - g.RIM_W - 3, FY1 - g.RIM_W - 3, 0, 90),
                           (FW - g.RIM_W - 3, FY0 + g.RIM_W + 3, -90, 0)]:
    aa = np.radians(np.linspace(a1, a2, 25))
    ax.plot(ocx + 3 * np.cos(aa), ocy + 3 * np.sin(aa), color="black", lw=1.1)
ax.text(FW - g.RIM_W - 6.5, FY1 - g.RIM_W - 6.5, "R3", fontsize=9, va="center", ha="center")
# линия разреза А-А по правому краю на средней высоте
ax.plot([92, 126], [82.5, 82.5], ls="-.", lw=1.0, color="tab:red")
ax.annotate("", xy=(126, 82.5), xytext=(122, 82.5),
            arrowprops=dict(arrowstyle="-|>", color="tab:red", lw=1.2))
ax.text(127.5, 82.5, "А", color="tab:red", fontsize=13, va="center", fontweight="bold")


def dim_h(ax, x1, x2, y, text, dy=2.2, fs=10):
    ax.annotate("", xy=(x1, y), xytext=(x2, y),
                arrowprops=dict(arrowstyle="<->", lw=0.9, color="black"))
    ax.plot([x1, x1], [y - 1.2, y + 1.2], color="black", lw=0.7)
    ax.plot([x2, x2], [y - 1.2, y + 1.2], color="black", lw=0.7)
    ax.text((x1 + x2) / 2, y + dy, text, ha="center", va="bottom", fontsize=fs)


def dim_v(ax, y1, y2, x, text, dx=2.2, fs=10):
    ax.annotate("", xy=(x, y1), xytext=(x, y2),
                arrowprops=dict(arrowstyle="<->", lw=0.9, color="black"))
    ax.plot([x - 1.2, x + 1.2], [y1, y1], color="black", lw=0.7)
    ax.plot([x - 1.2, x + 1.2], [y2, y2], color="black", lw=0.7)
    ax.text(x - dx, (y1 + y2) / 2, text, ha="right", va="center", fontsize=fs, rotation=90)


dim_h(ax, 0, FW, -9, "119,5")
dim_v(ax, FY0, FY1, -11, "164")
dim_h(ax, FW - g.RIM_W, FW, FY1 + 4, "5", dy=1.2, fs=9)
# R5 выноска
ax.annotate("R5", xy=(FW - R + R * np.cos(np.radians(45)), FY1 - R + R * np.sin(np.radians(45))),
            xytext=(FW + 7, FY1 + 9), fontsize=11,
            arrowprops=dict(arrowstyle="->", lw=0.9))
ax.text(2, 82.5, "левый край\nпрямой", fontsize=9, va="center")
ax.text(108, 100, "кайма\n5 мм", fontsize=9, va="center", ha="center")
ax.set_title("Вид сверху (фланец)", fontsize=13, fontweight="bold", pad=6)

# ---------------------------------------------------------------- разрез А-А (профиль)
ax2 = fig.add_axes([0.47, 0.34, 0.50, 0.54])
ax2.set_aspect("equal")
ax2.axis("off")
SC = 6.0  # масштаб разреза
prof = np.array(g._bend_profile_sz(), dtype=float)
# профиль полосы уже обрезан при s=14 внутри призмы пластины — для чертежа как есть
prof_s = prof * SC
ax2.set_xlim(-16, 102)
ax2.set_ylim(-30, 34)
ax2.add_patch(MplPolygon(prof_s, closed=True, facecolor="tab:blue", alpha=0.13,
                         edgecolor="black", lw=1.6))
# линия стены z=0
ax2.plot([-14, 100], [0, 0], ls=(0, (5, 3)), lw=1.0, color="tab:red")
ax2.text(99, 1.5, "стена z=0", color="tab:red", fontsize=10, ha="right")
ax2.text(-15, 16.5, "кайма", fontsize=10, ha="left")
ax2.text(100, -24, "основная пластина (верх = низ каймы)", fontsize=10, ha="right")


def dim_h2(x1, x2, y, text, dy=1.6, fs=10):
    ax2.annotate("", xy=(x1 * SC, y), xytext=(x2 * SC, y),
                 arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax2.text((x1 + x2) / 2 * SC, y + dy, text, ha="center", va="bottom", fontsize=fs)


def dim_v2(z1, z2, x, text, dx=1.6, fs=10):
    ax2.annotate("", xy=(x * SC, z1 * SC), xytext=(x * SC, z2 * SC),
                 arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax2.text(x * SC - dx, (z1 + z2) / 2 * SC, text, ha="right", va="center", fontsize=fs, rotation=90)


_th = np.radians(45.0)
_c1s = g.RIM_W + g.BEND_R * np.tan(_th / 2.0)          # виртуальный угол кайма/скос (6.45)
_c2s = _c1s + g.RIM_T / np.tan(_th)                    # виртуальный угол скос/пластина (8.95)
_sp = float(g._flange_junction_s())                    # стык с пластиной (9.16)
dim_h2(0, g.RIM_W, (g.RIM_T + 1.7) * SC, "5")                    # ширина плоской каймы
dim_v2(0, g.RIM_T, -1.6, "2,5")                                  # толщина каймы
dim_h2(_c1s, _c2s, -3.4 * SC, "2,5")                             # прогон скоса (между виртуальными углами)
dim_v2(0, g.RIM_T, _c2s + 1.6, "2,5")                            # перепад скоса
dim_h2(0, _sp, -4.6 * SC, "9,16")                                # стык скоса с пластиной от края
dim_v2(-g.FLANGE_PLATE_T, 0, 12.5, "2,5")                        # толщина пластины
# угол 45° у виртуального угла кайма/скос
ax2.annotate("", xy=(_c1s * SC + 7, 2.5 * SC - 7), xytext=(_c1s * SC + 7, 2.5 * SC),
             arrowprops=dict(arrowstyle="-", lw=0.8))
ax2.text(_c1s * SC + 9, 2.5 * SC + 1.5, "45°", fontsize=11)
# выноски: радиус изгиба, толщина листа по нормали, радиус сопряжения с пластиной
ax2.annotate("R3,5", xy=(6.34 * SC, 2.24 * SC), xytext=(0.4 * SC, 4.9 * SC), fontsize=10,
             arrowprops=dict(arrowstyle="->", lw=0.9))
ax2.annotate("лист 2,5 по нормали", xy=(8.14 * SC, 0.81 * SC), xytext=(11.0 * SC, 3.6 * SC), fontsize=10,
             arrowprops=dict(arrowstyle="->", lw=0.9))
ax2.annotate("R0,5", xy=(8.97 * SC, 0.04 * SC), xytext=(10.5 * SC, -2.4 * SC), fontsize=10,
             arrowprops=dict(arrowstyle="->", lw=0.9))
ax2.set_title("Разрез А–А по правому краю (увеличено ×6)", fontsize=13, fontweight="bold", pad=6)

# ---------------------------------------------------------------- заголовок и примечания
fig.text(0.035, 0.955, "Крышка отверстия в стене 120×165 — фланец (вариант 2)",
         fontsize=16, fontweight="bold")
fig.text(0.035, 0.925, "Чертёж по фактической геометрии STL (stl/wall_cover_lid_flange.stl), размеры в мм",
         fontsize=11, color="0.25")
notes = (
    "Примечания:\n"
    "1. Контур 119,5×164 — зазор 0,5 к дырке 120×165 (пунктир); левый край x=0.\n"
    "2. Правые углы R5, левые прямые. Кайма до левого торца x=0; внутренний угол R3.\n"
    "3. Лист равномерный 2,5 по нормали: кайма 5×2,5 → изгиб R3,5 (внутр. R1,0) → скос 45°\n"
    "   → сопряжение R0,5 → пластина 2,5 (верх z=0, тыл −2,5). Под каймой/скосом пустота.\n"
    "4. Фактура по всей лицевой поверхности, глубина 1,5 мм; на разрезе не показана.\n"
    "5. Печать: фактурой вверх, тылом вниз на стол, без поддержек.\n"
    "6. Плоский вариант — wall_cover_lid.stl (120×165×8,13, язычок, зазор 0,5)."
)
fig.text(0.465, 0.245, notes, fontsize=9, va="top", ha="left",
         bbox=dict(boxstyle="round,pad=0.5", facecolor="0.96", edgecolor="0.7"))

for ext in ("pdf", "svg"):
    fig.savefig(os.path.join(OUT_DIR, f"wall_cover_flange_drawing.{ext}"))
print("saved docs/wall_cover_flange_drawing.pdf/.svg")
