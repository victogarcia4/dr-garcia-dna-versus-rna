import numpy as np
import gemmi
import requests
from pathlib import Path
import optics as gl
from math import pi, sin, cos

rng = np.random.default_rng(27)


def color(h):
    return np.array(list(bytes.fromhex(h))) / 255


gold = color("ffae39")
red = color("fd5141")
white = color("d4ecff")
blue = color("339ec9")
mint = color("39edc4")


def cloud(p, r, c, g=0):
    n = len(p)
    return np.column_stack((p, np.broadcast_to(r, n), np.broadcast_to(c, (n, 3)), np.broadcast_to(g, n)))


def sheet(p, c):
    a, b = p.shape[:2]
    n = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
    n /= np.maximum(1e-7, np.linalg.norm(n, axis=2)[:, :, None])
    ids = np.arange(a * b).reshape(a, b)[:-1, :-1].ravel()[:, None] + np.array([0, 1, b, b, 1, b + 1])
    return gl.Object(
        np.column_stack(
            (p.reshape(-1, 3), n.reshape(-1, 3), np.broadcast_to(c, p.shape).reshape(-1, 3))
        ),
        ids,
    )


def structure(code):
    path = Path("cache/" + code + ".cif.gz")
    if not path.exists():
        res = requests.get("https://files.rcsb.org/download/" + code + ".cif.gz", timeout=60)
        res.raise_for_status()
        path.write_bytes(res.content)
    s = gemmi.read_structure(str(path))
    return [
        (c.name, np.array([list(r["CA"][0].pos) for r in c if "CA" in r]))
        for c in s[0]
        if any("CA" in r for r in c)
    ]


def enzyme(id, c):
    p = np.concatenate([a for n, a in structure(id)])
    return gl.Object(cloud(p - p.mean(0), 4.3, color(c) * rng.uniform(0.71, 1.22, (len(p), 1))))


def environment():
    objs = []
    # distant tangled cytoskeletal filaments and granular protein aggregates
    for i in range(32):
        t, a = np.meshgrid(np.linspace(-19, 19, 180), np.linspace(0, 2 * pi, 14))
        r = rng.uniform(0.05, 0.56)
        y = rng.uniform(-8, 8) + np.sin(t * 0.68 + i) * 0.5 + t * rng.normal() * 0.32
        z = rng.uniform(-13, -6) + np.cos(t * 0.5) * 0.57
        p = np.stack((t, y + np.sin(a) * r, z + np.cos(a) * r), -1)
        objs.append(sheet(p, color(["427381", "a05b58", "56b8ac"][i % 3])))
    arr = []
    for i in range(190):
        p = rng.normal(0, rng.uniform(0.12, 0.61), (80, 3)) + rng.uniform([-16, -9, -14], [16, 9, -5])
        arr.append(
            cloud(
                p,
                rng.uniform(0.045, 0.24, len(p)),
                color(["40899f", "6cabaf", "977ba9", "a67650"][i % 4]),
            )
        )
    objs.append(gl.Object(np.concatenate(arr)))
    return objs


dust = rng.uniform([-11, -6, -8], [11, 6, 8], (1550, 3))
dustdata = cloud(
    dust,
    rng.lognormal(-4.18, 0.51, len(dust)).clip(0, 0.047),
    rng.uniform(0.22, 0.85, (len(dust), 1)) * white,
    0.29,
)


def drift(t):
    dustdata[:, :3] = dust + 0.32 * np.sin(dust * 3 + t * 0.44) + 0.04 * np.cos(t * 1.6 + dust * 4)
    gl.show(dustdata)


def unit(v):
    return v / np.linalg.norm(v)


def orient(axis, guide):
    y = unit(axis)
    z = unit(np.cross(guide, y))
    return np.array([np.cross(y, z), y, z])


def coords(code):
    structure(code)
    return gemmi.read_structure("cache/" + code + ".cif.gz")[0]


def ribosome():
    # Orient the intersubunit axis vertically and keep both halves movable.
    layers = []
    for prefix, tint, accent in [("L", "926db6", "d399c4"), ("S", "337ba9", "53bfc6")]:
        chunks = []
        for chain in coords("4UG0"):
            if not chain.name.startswith(prefix):
                continue
            for key, radius, h in [("CA", 4.3, tint), ("C4'", 5.4, accent)]:
                xyz = np.array([list(r[key][0].pos) for r in chain if key in r])
                if len(xyz):
                    chunks.append(cloud(xyz, radius, color(h) * rng.uniform(0.76, 1.1, (len(xyz), 1))))
        layers.append(np.concatenate(chunks))
    a, b = [layer[:, :3].mean(0) for layer in layers]
    R = orient(a - b, [1, 0, 0])
    for layer in layers:
        layer[:, :3] = (layer[:, :3] - (a + b) / 2) @ R.T
    return [gl.Object(layer) for layer in layers]


def transfer():
    # Position anticodon loop below acceptor stem. This model illustrates shape only.
    strand = coords("1EHZ")[0]
    p = np.array([list(r["C4'"][0].pos) for r in strand if "C4'" in r])
    origin = p[33:36].mean(0)
    y = p[-1] - origin
    R = orient(y, origin - p[54])
    p = (p - origin) @ R.T / np.linalg.norm(y)
    return gl.Object(
        np.concatenate(
            [
                cloud(p, 0.052, color("4dc9c6") * rng.uniform(0.71, 1.2, (len(p), 1))),
                cloud((p[:-1] + p[1:]) / 2, 0.036, color("95fff1")),
                cloud(p[33:36], 0.058, gold, 0.52),
            ]
        )
    )
