import os
import sys
import json
import time
import subprocess
import imageio_ffmpeg
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw, ImageOps
from models import *

os.chdir(Path(__file__).resolve().parent)
sc = json.loads(Path("cache/scenes.json").read_text())
preview = "render" not in sys.argv
W = 960 if preview and "bench" not in sys.argv else 1920
H = W * 9 // 16
fps = 24
gl.init(W, H)

env = environment()
large, small = ribosome()
adapter = transfer()
pol = enzyme("5FLM", "a288d6")


def step(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def drawgroup(group, *args):
    for o in group:
        o.draw(*args)


def atom(p, r, c, g=0):
    if r > 0.001:
        atoms.append([*p, r, *c, g])


def link(a, b, r, c, g=0):
    p = np.array(a)
    q = np.array(b)
    gl.show(cloud(np.linspace(p, q, max(3, int(np.linalg.norm(p - q) * 1.6 / r) + 1)), r, c, g))


def ring(points, r, c):
    for i, p in enumerate(points):
        link(p, points[i - 1], r, c)
        atom(p, r * 1.72, c, 0.07)


def sugar(pos, size, t, rna=False, detail=False):
    R = gl.rot(0.3 * sin(0.79 * t), 0.23 * cos(0.51 * t), 0.04 * sin(t * 0.57))

    def pt(x, y, z=0):
        return pos + R @ np.array([x, y, z]) * size

    sites = [pt(sin(i * 2 * pi / 5), cos(i * 2 * pi / 5), 0.14 * sin(i * 2.5)) for i in range(5)]
    ring(sites, 0.12 * size, mint)
    atom(sites[0], 0.219 * size, red, 0.12)
    c5 = pt(-1.67, 0.95, 0.14)
    link(sites[4], c5, 0.115 * size, mint)
    atom(c5, 0.205 * size, mint)
    if detail:
        tip = pt(0.92, -1.55, 0.19)
        link(sites[2], tip, 0.085 * size, white)
        if rna:
            atom(tip, 0.238 * size, red, 0.22)
            h = pt(1.45, -1.7, 0.29)
            link(tip, h, 0.065 * size, white)
            atom(h, 0.16 * size, white, 0.28)
        else:
            atom(tip, 0.16 * size, white, 0.28)
        atom(sites[2], 0.24 * size, gold, 0.28)
    return c5, sites[1]


def base(pos, size, t, purine, tint):
    # Ring outlines only. A pentagon shares the left edge of a hexagon.
    R = gl.rot(0.36 * sin(t * 0.65), 0.22 * cos(0.68 * t), 0.06 * sin(t * 0.5))

    def pt(x, y):
        return pos + R @ np.array([x, y, 0]) * size

    pts = [pt(cos(pi / 6 + i * pi / 3), sin(pi / 6 + i * pi / 3)) for i in range(6)]
    ring(pts, 0.104 * size, tint)
    if purine:
        left = -0.8660254 - 0.5 / np.tan(pi / 5)
        pts2 = [
            pt(left + 0.85065 * cos((2 * i + 1) * pi / 5), 0.85065 * sin((2 * i + 1) * pi / 5))
            for i in range(5)
        ]
        ring(pts2, 0.104 * size, tint)
        return pts2[2]
    return pts[2]


def ladder(t, origin, angle, radius, twist=1, opening=0, center=0, single=False, extent=10):
    stride = 30 if extent < 6 else 15
    x = np.linspace(-extent, extent, 601)
    turn = (x * (1.09 if extent < 6 else 1.23) + 0.54 * t) * twist
    split = opening * np.exp(-(((x - center) / 2.1) ** 4))
    R = gl.rot(0.11 * twist * sin(0.21 * t), 0, angle)
    y = radius * (np.cos(turn) * (1 - split) + split * 1.48)
    z = radius * np.sin(turn) * (1 - split)
    for side, col in [(1, gold)] if single else [(1, blue), (-1, mint)]:
        p = origin + np.stack([x, side * y, side * z], 1) @ R.T
        gl.show(cloud(p, 0.089 * radius, col))
        gl.show(cloud(p[::stride], 0.179 * radius, col, 0.05))
        gl.show(cloud(p[stride // 2 :: stride], 0.154 * radius, gold, 0.05))
        for j in range(1, 10):
            a = (1 - j * 0.105) + split * j * 0.047
            q = origin + np.stack([x, side * y * a, side * z * a], 1)[::stride] @ R.T
            colors = np.array([color("ffab65"), color("bda6ff"), color("73dafa"), color("fc7780")])[
                (np.arange(len(q)) + (2 if side < 0 else 0)) % 4
            ]
            gl.show(cloud(q, 0.086 * radius, colors, 0.12))
        if not single:
            gl.show(
                cloud(
                    (origin + np.stack([x, y * 0.017, z * 0.017], 1) @ R.T)[::stride][
                        split[::stride] < 0.2
                    ],
                    0.056,
                    white,
                    0.43,
                )
            )


def hairpin(t, f):
    # Bend a single continuous backbone into a stem and loop.
    s = np.linspace(-7.2, 7.2, 481)
    a = np.clip(s / 1.04, -pi / 2, pi / 2)
    x = (1 - f) * s + f * (2.42 + 1.04 * np.cos(a) - np.maximum(abs(s) - 1.04 * pi / 2, 0))
    y = (1 - f) * 0.29 * np.sin(s * 1.68 + t * 0.55) + f * 1.04 * np.sin(a)
    z = (0.29 + 0.16 * f) * np.cos(s * 0.69 + t * 0.62)
    p = np.stack([x, y, z], 1)
    gl.show(cloud(p, 0.119, gold, 0.11))
    gl.show(cloud(p[::16], 0.192, gold, 0.1))
    for j in range(0, 181, 16):
        a, b = p[j], p[-1 - j]
        for v, d, col in [(a, 1, mint), (b, -1, blue)]:
            end = v + [0, d * (0.51 + 0.42 * f), 0]
            link(v, end, 0.089, col)
            atom(end, 0.12, col, 0.14)
        if f > 0.95:
            atom((a + b) * 0.5, 0.061, white, 0.42)


def ribbon(x, y, z, r, col):
    gl.show(cloud(np.column_stack(np.broadcast_arrays(x, y, z)), r, col, 0.14))


def frame(t):
    global atoms
    atoms = []
    k = next((i for i, c in enumerate(sc) if t < c["end"]), 8)
    c = sc[min(k, 7)]
    u = t - c["start"]
    v = u / (c["end"] - c["start"])
    line = sum(t >= l[0] for l in c["lines"][1:])

    def cue(i, a=0, b=1):
        x, y, _ = c["lines"][i]
        return step(((t - x) / (y - x) - a) / (b - a))

    gl.begin()
    dark = 0
    if k < 8:
        drift(t)
        drawgroup(
            env,
            (0.4 * sin(t * 0.25), 0.38 * cos(t * 0.28), 0),
            1,
            gl.rot(0.08 * sin(t * 0.18), 0.07 * cos(t * 0.25)),
        )
    if k == 0:
        dark = 0.88
        ladder(u, [1.76, 0, 0.1], 1.25, 1.01)
        ladder(u + 0.8, [4.86, -0.2, 0.3], 1.25, 0.91, single=True)
    if k == 1:
        spread = 1 - cue(2, 0, 0.71)
        five, one = sugar(np.array([-0.52, -0.16, 0]), 1.09, u)
        P = np.array([-3.78 - 0.96 * spread, 0.28, 0.12])
        atom(P, 0.47, gold, 0.18)
        O = P + [0.63, 0.31, 0.04]
        for v1 in [O, P + [-0.65, 0.24, 0], P + [0.02, -0.62, 0.3], P + [0, -0.1, -0.7]]:
            link(P, v1, 0.119, gold)
            atom(v1, 0.27, red)
        N = base(np.array([3.43 + 0.94 * spread, 0.05, 0.1]), 0.94, u, True, color("be9afa"))
        if spread < 1:
            link(O, O + (five - O) * (1 - spread), 0.092, white)
            link(one, one + (N - one) * (1 - spread), 0.092, white)
    if k == 2:
        for i in [-1, 1]:
            sugar(np.array([3.2 * i, 0.55, 0.1]), 1.15, u * 0.68, i == 1, True)
    if k == 3:
        for j, x in enumerate([-3.6, 3.6]):
            opening = cue(1, 0.05, 0.7)
            x += 1.6 * (1 - opening)
            shift = cue(3, 0.01, 0.42)
            if j == 1:
                x += 9 * shift
            else:
                x += 3.6 * shift
            y = 0.15 * sin(u * 0.51)
            base(np.array([x - 1.06, y, 0]), 0.91, u * 0.53, True, mint if not j else color("c19aff"))
            base(
                np.array([x + 1.14 + 12 * (1 - opening), y, 0]),
                0.91,
                u * 0.53,
                False,
                red if j else gold,
            )
            emerge = cue(2, 0, 0.25) if not j else cue(2, 0.43, 0.66)
            for h in range(2 + j):
                for dot in [-1, 0, 1]:
                    atom(
                        [x + 0.06 + 0.144 * dot, y + (h - (1 + j) * 0.5) * 0.295, 0.08],
                        0.05 * emerge,
                        white,
                        0.77,
                    )
    if k == 4:
        tw = cue(3, -0.05, 0.85)
        ladder(u, [0, 0.05, 0], tw * 0.11, 1.22, tw, extent=5.65)
    if k == 5:
        if line < 3:
            hairpin(u, cue(1, 0, 0.95))
        else:
            adapter.draw((0.59, -1.86, 0.03), 3.79, gl.rot(u * 0.52, 0.09, 0.12))
    if k == 6:
        x = -2.6 + 5.5 * v
        op = cue(0, 0.1, 0.65)
        ladder(u, [0, 0.24, 0], 0, 0.97, 1, op, x)
        pol.draw((x, 0.48 + 4 * (1 - op), -1.08), 0.029, gl.rot(0.54 + 0.22 * sin(u * 0.37), 0.22, 0.12))
        # Short local pairing with the lower template strand, then free RNA.
        n = 9 * cue(1, -0.4, 1.2)
        q = np.arange(0, n, 0.045)
        if len(q):
            depart = np.clip((q - 1.24) / 1.6, 0, 1)
            depart = depart**2 * (3 - 2 * depart)
            p = np.column_stack(
                [
                    x + 0.48 - q,
                    0.27 - 1.99 * depart + 0.20 * np.cos(q * 2 + u) * depart,
                    0.39 + 1.3 * depart,
                ]
            )
            gl.show(cloud(p, 0.104, gold, 0.18))
            gl.show(cloud(p[::8], 0.168, gold, 0.16))
            for pt in p[:31:9]:
                link(pt, pt + [0, -0.59, -0.09], 0.088, gold)
                atom(pt + [0, -0.68, -0.1], 0.056, white, 0.5)
    if k == 7:
        xx = np.linspace(-9, 9, 260)
        ribbon(xx, -1.05 + 0.16 * np.sin(xx + u * 0.46), 0.24 * np.cos(xx), 0.11, gold)
        gl.show(
            cloud(
                np.stack([xx, -1.05 + 0.16 * np.sin(xx + u * 0.46), 0.24 * np.cos(xx)], 1)[::6],
                0.186,
                gold,
                0.12,
            )
        )
        R = gl.rot(0.39 * sin(u * 0.26), 0.13, 0.07)
        small.draw((0.45, -1.63, -1.56), 0.021, R)
        large.draw((0.45, 1.45, -1.74), 0.023, R)
        for j in [0, 1]:
            arrival = cue(1, 0.04 + 0.27 * j, 0.47 + 0.29 * j)
            adapter.draw(
                (-0.49 + j * 1.54, -0.63 + 5 * (1 - arrival), 0.55),
                1.75,
                gl.rot(0.51 * sin(u * 0.5 + j)),
            )
            atom([-0.49 + j * 1.54, 1.37 + 5 * (1 - arrival), 0.66], 0.267, [gold, mint][j], 0.15)
        grow = cue(2, 0.13, 0.95)
        for j in range(1, 4):
            atom(
                [-0.49 + 0.385 * j, 1.37, 0.78],
                0.253 * step(grow * 8 - j + 1),
                [white, gold, mint][j - 1],
                0.1,
            )
        for j in range(1, 14):
            a = j * 0.36
            atom(
                [-0.49 - a, 1.35 + 0.32 * sin(a * 1.84) * grow, 0.84 + 0.22 * cos(a * 2.48)],
                0.275 * step(grow * 14 - j + 1),
                [white, gold, mint, red][j % 4],
                0.09,
            )
    gl.show(atoms)
    label(k, line)
    fade = (
        step(min(u, c["end"] - t) / 0.35) if k < 8 else step(min(t - c["end"], c["end"] + 4 - t) / 0.48)
    )
    return gl.end(0.25, 0.65, fade, dark)


last = None


def label(k, line):
    global last
    if last == (k, line):
        return
    last = k, line
    im = Image.new("RGBA", (1920, 1080))
    d = ImageDraw.Draw(im)

    def txt(x, y, s, size=46, col="#ffffff", bold=True, anchor="lm"):
        f = ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib" if bold else "segoeui") + ".ttf", size)
        d.text(
            (x + 2, y + 3),
            s,
            font=f,
            fill="#071827",
            anchor=anchor,
            stroke_width=3,
            stroke_fill="#071827",
        )
        d.text((x, y), s, font=f, fill=col, anchor=anchor)

    def tag(x, y, s, col="#ffffff", size=34):
        f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", size)
        width = d.textlength(s, font=f) + 44
        d.rounded_rectangle((x - width / 2, y - 33, x + width / 2, y + 33), 14, "#071827ed")
        txt(x, y - 2, s, size, col, True, "mm")

    teal = "#83f6de"
    tan = "#ffd288"
    if k == 8:
        im.paste("#05233e", (0, 0, 1920, 1080))
        logo = Image.open("../app/assets/lsc-north-harris.png").convert("RGBA")
        logo.thumbnail((290, 220))
        d.rectangle(
            (960 - logo.width // 2 - 52, 108, 960 + logo.width // 2 + 52, 212 + logo.height), "white"
        )
        im.alpha_composite(logo, (960 - logo.width // 2, 160))
        pic = ImageOps.fit(
            Image.open("../app/assets/author-victor-garcia.png").convert("RGB"),
            (161, 161),
            centering=(0.5, 0.25),
        )
        mask = Image.new("L", pic.size)
        ImageDraw.Draw(mask).ellipse((0, 0, 160, 160), 255)
        d.ellipse((389, 527, 561, 699), "#C7EAFB")
        im.paste(pic, (395, 533), mask)
        txt(590, 498, "CREATED BY", 30, tan)
        txt(590, 574, "Dr. Victor Garcia Martinez, MSN-FNP, RN", 50)
        txt(590, 651, "Associate Professor", 41, teal, False)
        txt(590, 710, "Lone Star College-North Harris", 41, "white", False)
        txt(
            960,
            926,
            "Narration   /   Kokoro · af_heart       •       Molecular models   /   RCSB PDB",
            31,
            "#C7EAFB",
            False,
            "mm",
        )
    elif k == 0:
        d.rectangle((108, 329, 196, 336), teal)
        txt(108, 391, "CELLULAR METABOLISM", 34, teal)
        txt(102, 511, "DNA versus RNA", 99)
        txt(108, 633, "Structure and function", 48, tan, False)
        tag(1137, 792, "DNA", teal)
        tag(1518, 792, "RNA", tan)
    else:
        txt(84, 77, f"0{k + 1}   /   " + sc[k]["loc"].upper(), 30, teal)
        txt(80, 148, sc[k]["title"], 61)
        caption = [
            [],
            [
                "Nucleotides are the units of DNA and RNA",
                "Phosphate   +   sugar   +   base",
                "The sugar links the base to phosphate",
                "Base order carries information",
            ],
            [
                "Two five-carbon sugars",
                "Gold marks the 2′ carbon",
                "DNA has H at this position    •    RNA has OH",
                "The 2′ hydroxyl makes RNA less stable in alkaline conditions",
            ],
            [
                "Purines   •   two fused rings",
                "Pyrimidines   •   one ring",
                "A–T   •   two hydrogen bonds       G–C   •   three hydrogen bonds",
                "RNA   •   adenine can pair with uracil",
            ],
            [
                "The sugar–phosphate backbone runs along the outside",
                "Covalent bonds along each strand   •   hydrogen bonds between bases",
                "Antiparallel strands run in opposite directions",
                "Two strands twist around a shared axis",
            ],
            [
                "One RNA strand",
                "Complementary regions approach each other",
                "The paired stem ends in an unpaired loop",
                "Folded transfer RNA   •   a three-dimensional example",
            ],
            [
                "RNA polymerase opens a short region of DNA",
                "DNA template   3′   T A C   5′      →      RNA   5′   A U G   3′",
                "A short DNA–RNA hybrid forms inside the enzyme",
                "RNA grows 5′ to 3′ as DNA closes behind the enzyme",
            ],
            [
                "Messenger RNA carries the instructions",
                "Transfer RNA brings an amino acid",
                "Ribosomal RNA catalyzes peptide bond formation",
                "The DNA stays in the nucleus while the cell uses its message",
            ],
        ][k][line]
        tag(960, 855, caption, tan, 36)
        if k == 1:
            for x, name in [(461, "Phosphate"), (899, "Sugar"), (1344, "Base")]:
                tag(x, 724, name, teal)
        if k == 2:
            for i, x in enumerate([576, 1344]):
                tag(x, 251, ["DNA   /   deoxyribose", "RNA   /   ribose"][i], teal)
                if line >= 1:
                    tag(x + 40, 765, ["2′   H", "2′   OH"][i], tan)
            tag(1612, 109, "Red   /   oxygen", size=29)
        if k == 3:
            if line < 3:
                for j, x in enumerate([528, 1392]):
                    tag(x - 145 if line else x, 327, ["Adenine", "Guanine"][j], teal)
                    if line:
                        tag(x + 144, 712, ["Thymine", "Cytosine"][j], tan)
            else:
                tag(756, 327, "Adenine", teal)
                tag(1105, 717, "Uracil", tan)
        if k == 4 and line < 3:
            for y, ends in [(382, ["5′", "3′"]), (680, ["3′", "5′"])]:
                for x, st in zip([182, 1738], ends):
                    tag(x, y, st, teal, 42)
        if k == 5 and line == 2:
            tag(882, 309, "Stem", teal)
            tag(1542, 529, "Loop", tan)
        if k == 6:
            tag(1600, 112, "RNA polymerase II", teal)
            if line > 0:
                tag(311, 729, "RNA   /   gold", tan)
        if k == 7:
            tag(1515, 674, "mRNA", tan)
            if line >= 1:
                tag(621, 536, "tRNA", teal)
            if line >= 2:
                tag(1521, 294, "Ribosome", teal)
    if W != 1920:
        im = im.resize((W, H), Image.Resampling.LANCZOS)
    gl.overlay.write(im.tobytes())


def still(t):
    im = (
        Image.frombytes("RGBA", (W, H), frame(t))
        .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        .convert("RGB")
    )
    im.save(f"cache/test{t}.jpg", quality=92)


if __name__ == "__main__":
    start = time.time()
    if preview:
        for i, c in enumerate(sc):
            for j, (a, b, _) in enumerate(c["lines"]):
                still(round(a + 0.72 * (b - a), 2))
        still(round(sc[-1]["end"] + 2, 2))
        if "bench" in sys.argv:
            for j in range(90):
                frame([2, 19, 99][j // 30] + (j % 30) / 24)
        print(time.time() - start)
    else:
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        total = round((sc[-1]["end"] + 4) * fps)
        pipe = subprocess.Popen(
            [
                exe,
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgba",
                "-s",
                f"{W}x{H}",
                "-r",
                str(fps),
                "-i",
                "-",
                "-vf",
                "vflip,format=yuv420p",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "16",
                "-threads",
                "5",
                "cache/clean.mp4",
            ],
            stdin=subprocess.PIPE,
        )
        for i in range(total):
            pipe.stdin.write(frame(i / fps))
            if i % 96 == 0:
                print(i, total, round(time.time() - start, 1), flush=True)
        pipe.stdin.close()
        assert pipe.wait() == 0
