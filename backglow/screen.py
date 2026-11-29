import shutil, subprocess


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
    return tuple(round(sum(px[c::3]) / n) for c in range(3))


def boost(rgb):
    m = max(rgb)
    if m < 6:
        return (0, 0, 0)
    return tuple(round(v * 255 / m) for v in rgb)


def hexOf(rgb):
    return "#" + "".join(f"{v:02x}" for v in rgb)
