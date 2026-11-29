import glob, os, re, stat, threading, time

ids = {(0x046D, 0x0AD8): "G735", (0x046D, 0x0AD9): "G735"}
prefix = bytes.fromhex("f201051efa8240ce0000002000000000101b")
lock = threading.Lock()
last = {"colour": None}


class HeadsetError(Exception):
    pass


def find():
    denied = False
    for h in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
        try:
            with open(h + "/device/uevent") as f:
                m = re.search(r"HID_ID=\w+:0000([0-9A-F]{4}):0000([0-9A-F]{4})", f.read())
        except OSError:
            continue
        if not m or (int(m.group(1), 16), int(m.group(2), 16)) not in ids:
            continue
        dev = "/dev/" + os.path.basename(h)
        if not os.access(dev, os.W_OK):
            denied = True
            continue
        return dev, ids[(int(m.group(1), 16), int(m.group(2), 16))]
    raise HeadsetError("no access" if denied else "no headset")


def setColour(hexColour, onlyChanged=False):
    if onlyChanged and last["colour"] == hexColour:
        return
    r, g, b = (int(hexColour[i:i + 2], 16) for i in (1, 3, 5))
    dev, _ = find()
    with lock:
        try:
            fd = os.open(dev, os.O_WRONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
        except OSError:
            raise HeadsetError("no access")
        try:
            if not stat.S_ISCHR(os.fstat(fd).st_mode):
                raise HeadsetError("no headset")
            for zone in (0, 1):
                os.write(fd, (prefix + bytes([zone, 1, r, g, b, 2, 0, 0, 0, 0, 0, 0, 1])).ljust(47, b"\0"))
                time.sleep(0.03)
        except OSError:
            raise HeadsetError("no reply")
        finally:
            os.close(fd)
    last["colour"] = hexColour
