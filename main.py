"""КГ ЛР4 — візуалізація тривимірних об'єктів: куб, обертання, проєкції."""

from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw, ImageFont

FONT = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 18)
W = H = 800
SIZE = 90
CX, CY = 400, 400
FOCAL = 4.0

VERTICES = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
FACES = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4),
         (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4)]
FACE_COLORS = [(59, 130, 246), (37, 99, 235), (16, 185, 129),
               (5, 150, 105), (139, 92, 246), (109, 40, 217)]
EDGES = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4),
         (0, 4), (1, 5), (2, 6), (3, 7)]


def rot_x(p, deg):
    a = math.radians(deg)
    x, y, z = p
    return x, y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)


def rot_y(p, deg):
    a = math.radians(deg)
    x, y, z = p
    return x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a)


def project_ortho(p):
    x, y, _ = p
    return CX + x * SIZE, CY - y * SIZE


def project_persp(p):
    x, y, z = p
    k = FOCAL / (FOCAL - z)
    return CX + x * SIZE * k, CY - y * SIZE * k


def render(d, vertices, project, title, offset=(0, 0)):
    ox, oy = offset
    projected = [project(v) for v in vertices]
    order = sorted(range(len(FACES)), key=lambda i: sum(vertices[j][2] for j in FACES[i]) / 4)
    for idx in order:
        face = FACES[idx]
        pts = [(projected[j][0] + ox, projected[j][1] + oy) for j in face]
        d.polygon(pts, fill=FACE_COLORS[idx] + (90,), outline=(226, 232, 240))
    for a, b in EDGES:
        d.line((projected[a][0] + ox, projected[a][1] + oy,
                projected[b][0] + ox, projected[b][1] + oy), fill=(241, 245, 249), width=2)
    d.text((20 + ox, 20 + oy), title, font=FONT, fill=(203, 213, 225))


def main() -> None:
    os.makedirs("results", exist_ok=True)
    img = Image.new("RGB", (W * 2, H * 2), (15, 23, 42))
    d = ImageDraw.Draw(img, "RGBA")

    base = VERTICES
    rot_y35 = [rot_y(v, 35) for v in base]
    rot_xy = [rot_x(rot_y(v, 35), 25) for v in base]
    persp = [rot_x(rot_y(v, 45), 20) for v in base]

    render(d, base, project_ortho, "1. Ортографічна проєкція", (0, 0))
    render(d, rot_y35, project_ortho, "2. Обертання навколо Y (35°)", (W, 0))
    render(d, rot_xy, project_ortho, "3. Обертання X (25°) + Y (35°)", (0, H))
    render(d, persp, project_persp, "4. Перспективна проєкція", (W, H))

    img.save("results/cube_3d.png")

    # Анімація обертання
    frames = []
    for angle in range(0, 360, 15):
        frame = Image.new("RGB", (520, 520), (15, 23, 42))
        fd = ImageDraw.Draw(frame, "RGBA")
        verts = [rot_x(rot_y(v, angle), 20) for v in base]
        projected = [project_persp(v) for v in verts]
        order = sorted(range(len(FACES)), key=lambda i: sum(verts[j][2] for j in FACES[i]) / 4)
        for idx in order:
            pts = [(projected[j][0] - 140, projected[j][1] - 140) for j in FACES[idx]]
            fd.polygon(pts, fill=FACE_COLORS[idx] + (110,), outline=(226, 232, 240))
        frames.append(frame)
    frames[0].save("results/cube_rotation.gif", save_all=True, append_images=frames[1:],
                   duration=90, loop=0)

    print("Вершини куба:", base)
    print("Проєкція 1 (ортографічна):", [(round(x), round(y)) for x, y in map(project_ortho, base)])
    print("saved results/cube_3d.png, results/cube_rotation.gif")


if __name__ == "__main__":
    main()
