import shutil, subprocess

lin = [(v / 255 / 12.92 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in range(256)]


def grab(output=None):
    grim = shutil.which("grim")
    if not grim:
        raise RuntimeError("no grim")
    cmd = [grim, "-t", "ppm", "-s", "0.05"] + (["-o", output] if output else []) + ["-"]
    data = subprocess.run(cmd, capture_output=True, timeout=5, check=True).stdout
    parts, i = [], 0
    while len(parts) < 4:
        while data[i:i + 1].isspace():
            i += 1
        if data[i:i + 1] == b"#":
            i = data.index(b"\n", i)
            continue
        j = i
        while not data[j:j + 1].isspace():
            j += 1
        parts.append(data[i:j])
        i = j
    if parts[0] != b"P6" or parts[3] != b"255":
        raise RuntimeError("bad frame")
    px = data[i + 1:i + 1 + int(parts[1]) * int(parts[2]) * 3]
    n = len(px) // 3
    if not n:
        raise RuntimeError("bad frame")
    return tuple(round(sum(lin[v] for v in px[c::3]) / n * 255) for c in range(3))


def hexOf(rgb):
    return "#" + "".join(f"{v:02x}" for v in rgb)
