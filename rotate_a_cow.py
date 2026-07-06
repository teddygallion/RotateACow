import math
import os
import shutil
import sys
import time


def rotate_y(x, y, z, a):
    ca, sa = math.cos(a), math.sin(a)
    return x * ca + z * sa, y, -x * sa + z * ca


def rotate_x(x, y, z, a):
    ca, sa = math.cos(a), math.sin(a)
    return x, y * ca - z * sa, y * sa + z * ca


def ellipsoid(a, b, c, cx, cy, cz, nu=30, nv=15):
    pts = []
    for iu in range(nu):
        u = iu / nu * 2 * math.pi
        for iv in range(nv):
            v = -math.pi / 2 + iv / (nv - 1) * math.pi
            x = a * math.cos(v) * math.cos(u)
            y = b * math.sin(v)
            z = c * math.cos(v) * math.sin(u)
            nx, ny, nz = x / a**2, y / b**2, z / c**2
            n = math.sqrt(nx * nx + ny * ny + nz * nz)
            pts.append((x + cx, y + cy, z + cz, nx / n, ny / n, nz / n))
    return pts


def cylinder(r, h, cx, cy, cz, nu=16, nh=12):
    pts = []
    for iu in range(nu):
        u = iu / nu * 2 * math.pi
        for ih in range(nh):
            t = ih / (nh - 1)
            x = r * math.cos(u)
            z = r * math.sin(u)
            y = -t * h
            pts.append((x + cx, y + cy, z + cz, math.cos(u), 0, math.sin(u)))
    return pts


def build_cow():
    pts = []
    pts += ellipsoid(1.6, 1.0, 1.0, 0, 0, 0, 60, 30)  # body
    pts += ellipsoid(0.55, 0.55, 0.5, 1.9, 0.3, 0, 36, 18)  # head
    pts += ellipsoid(0.3, 0.25, 0.3, 2.4, 0.1, 0, 24, 12)  # snout
    for side in (-1, 1):
        pts += ellipsoid(0.35, 0.2, 0.15, 1.7, 0.9, side * 0.65, 16, 8)  # ears
    leg_positions = [
        (-1.0, -0.9, -0.7),
        (-1.0, -0.9, 0.7),
        (0.9, -0.9, -0.7),
        (0.9, -0.9, 0.7),
    ]
    for lx, ly, lz in leg_positions:
        pts += cylinder(0.18, 1.1, lx, ly, lz, 16, 10)
    pts += ellipsoid(0.12, 0.5, 0.12, -1.7, -0.2, 0, 14, 8)  # tail
    return pts


def main():
    pts = build_cow()
    term = shutil.get_terminal_size((80, 40))
    WIDTH = min(term.columns, 100)
    HEIGHT = min(term.lines - 1, 45)
    K1 = WIDTH * 3.2
    distance = 6.0
    chars = " .,-~:;=!*#$@"
    light = (0, 1, -1)
    ln = math.sqrt(sum(d * d for d in light))
    light = tuple(d / ln for d in light)

    sys.stdout.write("\x1b[?25l\x1b[2J")
    angle = 0.0
    try:
        while True:
            buf = [" "] * (WIDTH * HEIGHT)
            zbuf = [0.0] * (WIDTH * HEIGHT)
            for x, y, z, nx, ny, nz in pts:
                xr, yr, zr = rotate_y(x, y, z, angle)
                xr, yr, zr = rotate_x(xr, yr, zr, 0.3)
                nxr, nyr, nzr = rotate_y(nx, ny, nz, angle)
                nxr, nyr, nzr = rotate_x(nxr, nyr, nzr, 0.3)
                zp = zr + distance
                if zp <= 0.1:
                    continue
                ooz = 1 / zp
                xp = int(WIDTH / 2 + K1 * xr * ooz * 0.5)
                yp = int(HEIGHT / 2 - K1 * yr * ooz * 0.25)
                if 0 <= xp < WIDTH and 0 <= yp < HEIGHT:
                    idx = xp + yp * WIDTH
                    if ooz > zbuf[idx]:
                        zbuf[idx] = ooz
                        lum = max(0.0, nxr * light[0] + nyr * light[1] + nzr * light[2])
                        buf[idx] = chars[int(lum * (len(chars) - 1))]
            sys.stdout.write("\x1b[H")
            out = "\n".join(
                "".join(buf[r * WIDTH : (r + 1) * WIDTH]) for r in range(HEIGHT)
            )
            sys.stdout.write(out)
            sys.stdout.flush()
            angle += 0.08
            time.sleep(0.03)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[?25h\n")


if __name__ == "__main__":
    main()
