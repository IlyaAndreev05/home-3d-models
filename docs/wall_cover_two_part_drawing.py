# -*- coding: utf-8 -*-
"""
Чертёж двухдетальной конструкции крышки (v20): пластина с рельефом +
рамка-«волна» с фактурой (R10 концентрично R5 пластины, полоса 10 мм) +
объединённая модель. Строится по фактической геометрии скрипта
models/wall_cover_lid.py (те же константы и профили).
Выход: wall_cover_two_part_drawing.pdf/.svg рядом с этим файлом.
"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
import wall_cover_lid as g  # noqa: E402

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
R_PLATE = g.CORNER_R                    # 5 (пластина)
R_FRAME = g.FRAME_R_OUT                 # 10 (рамка, концентрично)
PX0, PX1 = 0.6, 119.4
PY0, PY1 = 0.825, 164.175
FX0, FX1, FY0, FY1 = g.FRAME_X0, g.FRAME_X1, g.FRAME_Y0, g.FRAME_Y1
S_FOOT = g._frame_profile_sz()[-1][0]   # 10.0

plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(11.69, 8.27))  # A4 альбомный

# ---------------------------------------------------------------- план (вид сверху)
ax = fig.add_axes([0.035, 0.10, 0.36, 0.80])
ax.set_aspect("equal")
ax.axis("off")
ax.set_xlim(-18, 142)
ax.set_ylim(-20, 186)


def rect_pts(x0, x1, y0, y1, r, n=25):
    pts = [(x0, y0), (x1 - r, y0)]
    for a in np.linspace(-90, 0, n):
        pts.append((x1 - r + r * np.cos(np.radians(a)), y0 + r + r * np.sin(np.radians(a))))
    pts.append((x1, y1 - r))
    for a in np.linspace(0, 90, n):
        pts.append((x1 - r + r * np.cos(np.radians(a)), y1 - r + r * np.sin(np.radians(a))))
    pts.append((x0, y1))
    return np.array(pts)


# дырка 120x165 пунктиром
hole = [(0.0, 0.0), (120.0, 0.0), (120.0, 165.0), (0.0, 165.0), (0.0, 0.0)]
ax.plot(*zip(*hole), ls=(0, (4, 2)), lw=0.9, color="0.45")
ax.text(1.5, 160.0, "дырка 120×165 (пунктир)", ha="left", va="top", fontsize=9, color="0.35")
# пластина (заливка)
plate = rect_pts(PX0, PX1, PY0, PY1, R_PLATE)
ax.add_patch(MplPolygon(plate, closed=True, facecolor="tab:green", alpha=0.18,
                        edgecolor="tab:green", lw=1.4))
# рамка: внешняя граница R10 и подножие волны (s=10, сходится в точку C в углах)
frame_out = rect_pts(FX0, FX1, FY0, FY1, R_FRAME)
ax.plot(frame_out[:, 0], frame_out[:, 1], color="black", lw=1.6)
foot = g._frame_ring_pts(S_FOOT)
ax.plot(foot[:, 0], foot[:, 1], color="black", lw=1.1)
ax.plot(plate[:, 0], plate[:, 1], color="tab:green", lw=1.2, ls=(0, (5, 3)))
# гребень рамки (s=4, пунктир)
crest = g._frame_ring_pts(4.0)
ax.plot(crest[:, 0], crest[:, 1], color="0.45", lw=0.8, ls=(0, (2, 2)))
# центры углов C_TR/C_BR (концентричность R5/R10)
for (cx_, cy_) in [(114.4, 159.175), (114.4, 5.825)]:
    ax.plot(cx_, cy_, marker="+", color="tab:red", ms=9, mew=1.4)
ax.text(111.5, 162.5, "C", color="tab:red", fontsize=11, va="center", ha="center", fontweight="bold")
ax.text(119.4, 132, "рамка\n(полоса 10)", fontsize=9, va="center", ha="center")
ax.text(60, 82.5, "пластина с рельефом", fontsize=10, va="center", ha="center", color="0.2")
ax.text(2, 40, "левый край\nпрямой", fontsize=9, va="center")
ax.text(122.3, 40, "на стену", fontsize=9, va="center", ha="center", rotation=90, color="0.3")


def dim_h(ax_, x1, x2, y, text, dy=2.2, fs=10):
    ax_.annotate("", xy=(x1, y), xytext=(x2, y),
                 arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax_.text((x1 + x2) / 2, y + dy, text, ha="center", va="bottom", fontsize=fs)


def dim_v(ax_, y1, y2, x, text, dx=2.2, fs=10):
    ax_.annotate("", xy=(x, y1), xytext=(x, y2),
                 arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax_.text(x - dx, (y1 + y2) / 2, text, ha="right", va="center", fontsize=fs, rotation=90)


dim_h(ax, FX0, FX1, -14, "123,8 (рамка)")
dim_v(ax, FY0, FY1, -13, "173,35 (рамка)")
dim_h(ax, PX0, PX1, FY1 + 6, "118,8 (пластина)", dy=1.2, fs=9)
dim_h(ax, FX1 - g.FRAME_BAND, FX1, FY1 + 12, "10", dy=1.2, fs=9)
dim_h(ax, FX1 - g.FRAME_BAND, PX1, FY0 - 8, "5 нахлёст", dy=1.2, fs=9)
ax.annotate("R10", xy=(FX1 - R_FRAME + R_FRAME * np.cos(np.radians(45)),
                       FY1 - R_FRAME + R_FRAME * np.sin(np.radians(45))),
            xytext=(FX1 + 8, FY1 + 15), fontsize=11,
            arrowprops=dict(arrowstyle="->", lw=0.9))
ax.annotate("R5", xy=(PX1 - R_PLATE + R_PLATE * np.cos(np.radians(45)),
                      PY1 - R_PLATE + R_PLATE * np.sin(np.radians(45))),
            xytext=(PX1 + 8, PY1 - 6), fontsize=11,
            arrowprops=dict(arrowstyle="->", lw=0.9))
ax.set_title("Вид сверху (две детали)", fontsize=13, fontweight="bold", pad=6)

# ---------------------------------------------------------------- разрез А-А (профиль)
ax2 = fig.add_axes([0.47, 0.34, 0.50, 0.54])
ax2.set_aspect("equal")
ax2.axis("off")
SC = 6.0  # масштаб разреза
prof = np.array(g._frame_profile_sz(), dtype=float)  # (s, z) рамки, s от внешней кромки
# пластина в разрезе: её край при s=5 (124.4-119.4), внутрь до s=18, тыл z=-2, верх — рельеф
s_plate_edge = FX1 - PX1  # 5.0
plate_poly = np.array([(s_plate_edge, -2.0), (18.0, -2.0), (18.0, 0.0), (s_plate_edge, 0.0)])
ax2.add_patch(MplPolygon(plate_poly * SC, closed=True, facecolor="tab:green", alpha=0.15,
                         edgecolor="black", lw=1.4))
# рельеф пластины волнистой линией (схематично, амплитуда 1.0)
s_rel = np.linspace(s_plate_edge, 18.0, 220)
z_rel = -0.5 + 0.5 * np.sin((s_rel - s_plate_edge) * 2.2) * np.sin((s_rel - s_plate_edge) * 0.7)
ax2.plot(s_rel * SC, z_rel * SC, color="tab:green", lw=1.2)
# рамка: профиль волны, замкнутый по низу z=0
frame_poly = np.vstack([prof, [prof[-1][0], 0.0], [0.0, 0.0]])
ax2.add_patch(MplPolygon(frame_poly * SC, closed=True, facecolor="tab:blue", alpha=0.15,
                         edgecolor="black", lw=1.6))
# линия стены z=0
ax2.plot([-14, 116], [0, 0], ls=(0, (5, 3)), lw=1.0, color="tab:red")
ax2.text(-13, 1.5, "стена / пики рельефа z=0", color="tab:red", fontsize=10, ha="left")
ax2.text(0.4 * SC, -3.4 * SC, "пластина 2,0 = основание 1,0 + рельеф 1,0", fontsize=10, ha="left")


def dim_h2(x1, x2, y, text, dy=1.6, fs=10):
    ax2.annotate("", xy=(x1 * SC, y), xytext=(x2 * SC, y),
                 arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax2.text((x1 + x2) / 2 * SC, y + dy, text, ha="center", va="bottom", fontsize=fs)


def dim_v2(z1, z2, x, text, dx=1.6, fs=10):
    ax2.annotate("", xy=(x * SC, z1 * SC), xytext=(x * SC, z2 * SC),
                 arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax2.text(x * SC - dx, (z1 + z2) / 2 * SC, text, ha="right", va="center", fontsize=fs, rotation=90)


dim_v2(0, g.FRAME_HGT, -1.8, "2,0")                       # высота гребня
dim_h2(0, S_FOOT, 3.35 * SC, "10")                        # ширина полосы рамки
dim_h2(g.FRAME_HGT, g.FRAME_HGT + g.FRAME_CREST, 4.35 * SC, "4,54")  # плоский гребень
dim_v2(-2.0, 0, 17.2, "2,0")                              # толщина пластины
ax2.annotate("R2,0 (четверть)", xy=(0.6 * SC, 1.9 * SC), xytext=(-2.4 * SC, 4.6 * SC),
             fontsize=10, arrowprops=dict(arrowstyle="->", lw=0.9))
ax2.annotate("волна R2,0/R2,0 по 60°", xy=(7.5 * SC, 1.7 * SC), xytext=(9.0 * SC, 4.6 * SC),
             fontsize=10, arrowprops=dict(arrowstyle="->", lw=0.9))
ax2.annotate("подножие в точке C (R0)", xy=(S_FOOT * SC, 0.15 * SC), xytext=(11.5 * SC, 1.1 * SC),
             fontsize=10, arrowprops=dict(arrowstyle="->", lw=0.9))
ax2.set_title("Разрез А–А по правому краю (увеличено ×6)", fontsize=13, fontweight="bold", pad=6)
ax2.set_xlim(-16, 120)
ax2.set_ylim(-18, 38)

# ---------------------------------------------------------------- заголовок и примечания
fig.text(0.035, 0.955, "Крышка отверстия в стене 120×165 — двухдетальная конструкция",
         fontsize=16, fontweight="bold")
fig.text(0.035, 0.925, "Чертёж по фактической геометрии STL (wall_cover_plate / wall_cover_frame / wall_cover_combined), размеры в мм",
         fontsize=11, color="0.25")
notes = (
    "Детали (пластина по центру дырки 120×165; рамка концентрична пластине):\n"
    "1) Пластина 118,8×163,35 (дырка минус 1%), углы R5: толщина 2,0 = основание 1,0 +\n"
    "   рельеф 1,0; пики рельефа заподлицо со стеной (z=0), впадины z=−1,0, тыл z=−2,0.\n"
    "2) Рамка 123,8×173,35: внешний контур — углы R10 с теми же центрами, что у пластины\n"
    "   (R5), полосы справа/сверху/снизу до левого края пластины. Полоса 10 мм: 5 мм наружу\n"
    "   от кромки пластины (на стену вокруг дырки) + 5 мм нахлёст на пластину. Профиль:\n"
    "   четверть R2,0 → плоский гребень z=2,0 (4,54 мм) → волна R2,0/R2,0 по 60° к подножию\n"
    "   z=0 при s=10 (в углах подножие сходится в точку центра C). Лофт по контуру.\n"
    "3) Объединённая: union пластины и рамки, габарит 123,8×173,35×4,0.\n"
    "Фактура штукатурки — на всей модели (пластина и рамка), глубина 1,0 мм, та же карта\n"
    "высот; на рамке пики на номинальной поверхности волны, впадины на 1,0 ниже (у внешней\n"
    "кромки амплитуда гасится пропорционально высоте профиля). Через стык волна→пластина\n"
    "фактура непрерывна. Печать: пластина — тылом вниз; рамка — низом вниз; объединённая —\n"
    "тылом пластины вниз; поддержки не нужны."
)
fig.text(0.465, 0.275, notes, fontsize=8.5, va="top", ha="left",
         bbox=dict(boxstyle="round,pad=0.5", facecolor="0.96", edgecolor="0.7"))

for ext in ("pdf", "svg"):
    fig.savefig(os.path.join(OUT_DIR, f"wall_cover_two_part_drawing.{ext}"))
print("saved docs/wall_cover_two_part_drawing.pdf/.svg")
