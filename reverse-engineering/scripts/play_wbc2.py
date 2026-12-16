"""Play WBC2 from a script in a private, invisible display.

    play_wbc2.py start                       # boot the game, about 20 s
    play_wbc2.py do key Escape wait 2 key Escape wait 2 shot menu
    play_wbc2.py stop

Actions for `do`, run in order:
    move X Y | click X Y | rclick X Y | drag X1 Y1 X2 Y2
    key NAME (X11 name, with modifiers as in ctrl+c) | wait SECONDS | shot NAME

Coordinates are window pixels: 800x600 in the menus, 1024x768 in a match.
Screenshots, the Wine prefix, saves and logs stay in extracted/play/ (ignored
by git). The owner's desktop, install and saves are never used.
Needs wine, gamescope, python-xlib and Pillow.
"""
import os
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GAME = Path(os.environ.get("WBC2_GAME", ROOT / "game-files" / "wbc2"))
PLAY = ROOT / "reverse-engineering" / "extracted" / "play"
PREFIX, SHOTS = PLAY / "prefix", PLAY / "shots"
DISPLAY_FILE, PID_FILE = PLAY / "display.txt", PLAY / "gamescope.pid"
TITLE = "Warlords Battlecry II"


def count(text):
    value = float(text)
    if not 0 <= value <= 600:
        raise ValueError(f"Expected 0 to 600 seconds, got {text}")
    return value


def name(text):
    if not re.fullmatch(r"[\w-]+", text):
        raise ValueError(f"Use letters, digits, - and _ in a screenshot name, got {text}")
    return text


ACTIONS = {
    "move": (int, int), "click": (int, int), "rclick": (int, int), "drag": (int,) * 4,
    "key": (str,), "wait": (count,), "shot": (name,),
}


def parse(words):
    """Check the whole sequence first, so a typo never leaves it half played."""
    steps, words = [], list(words)
    while words:
        action = words.pop(0)
        if action not in ACTIONS:
            raise ValueError(f"Unknown action {action}")
        kinds = ACTIONS[action]
        if len(words) < len(kinds):
            raise ValueError(f"{action} needs {len(kinds)} values")
        steps.append((action, tuple(kind(words.pop(0)) for kind in kinds)))
    return steps


def isolate(prefix):
    """Remove external mappings without descending through a link."""
    if prefix.is_symlink():
        raise RuntimeError("Wine prefix cannot be a symbolic link")
    base = prefix.resolve()
    def abort(error):
        raise error

    for directory, dirs, files in os.walk(prefix, followlinks=False, onerror=abort):
        for item in dirs + files:
            path = Path(directory) / item
            if not path.is_symlink():
                continue
            if path.resolve().is_relative_to(base):
                continue
            path.unlink()
            if item in dirs and path.parent != prefix / "dosdevices":
                path.mkdir()
            elif item in dirs:
                dirs.remove(item)


def private_display(text, owner):
    values = dict(line.split("=", 1) for line in text.splitlines() if "=" in line)
    display = values.get("DISPLAY")
    # Screen also verifies the peer of the connected socket.
    if not re.fullmatch(r":\d+", display or "") or "GAMESCOPE_WAYLAND_DISPLAY" not in values or display == owner:
        raise RuntimeError("No private display. Run start first.")
    return display


def environment():
    env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
    # The game quits without a sound device, so give it a silent one.
    return env | {"WINEPREFIX": str(PREFIX), "WINEDLLOVERRIDES": "mscoree,mshtml=;winemenubuilder.exe=d",
                  "WINEDEBUG": "-all", "ALSA_CONFIG_PATH": str(PLAY / "asound.conf")}


def identity(pid):
    """Linux process ID, process group, session and start tick."""
    fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    return (pid, int(fields[2]), int(fields[3]), int(fields[19]))


def launch_command():
    launch = 'env | grep -E "^(DISPLAY|GAMESCOPE_WAYLAND_DISPLAY)=" > "$1"; exec wine "Battlecry II.exe"'
    return ["gamescope", "--backend", "headless", "-W", "1024", "-H", "768", "-w", "1024", "-h", "768",
             "--", "bash", "-c", launch, "play", str(DISPLAY_FILE)]


def running():
    try:
        saved = tuple(map(int, PID_FILE.read_text().split()))
        pid, group, session, _ = saved
        if pid <= 1 or group != pid or session != pid or identity(pid) != saved:
            return None
        if Path(f"/proc/{pid}/exe").resolve().name != "gamescope":
            return None
        args = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
        if args != [os.fsencode(arg) for arg in launch_command()] + [b""]:
            return None
        if Path(f"/proc/{pid}/cwd").resolve() != PREFIX / "drive_c/WBC2":
            return None
        return pid
    except (OSError, ValueError):
        return None


def verify_peer(connection, leader):
    """Check the connected X socket, even if the display number was reused."""
    peer, uid, _ = struct.unpack("3i", connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
    if uid != os.getuid() or identity(peer)[2] != leader or running() != leader:
        raise RuntimeError("X server does not belong to this gamescope session")


def check_output(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    if path.is_symlink() or info.st_nlink != 1:
        raise RuntimeError("Refusing redirected output")


def check_workspace():
    for path in (PLAY, PREFIX, SHOTS, DISPLAY_FILE, PID_FILE, PLAY / "asound.conf", PLAY / "log.txt"):
        if path.resolve() != path or not path.is_relative_to(ROOT / "reverse-engineering/extracted/play"):
            raise RuntimeError("Refusing redirected play workspace")
    for path in (DISPLAY_FILE, PID_FILE, PLAY / "asound.conf", PLAY / "log.txt"):
        check_output(path)


def start():
    check_workspace()
    if running():
        raise RuntimeError("Already running. Use stop first.")
    if not (GAME / "Battlecry II.exe").is_file():
        raise RuntimeError(f"No game copy in {GAME}")
    SHOTS.mkdir(parents=True, exist_ok=True)
    (PLAY / "asound.conf").write_text("pcm.!default { type null }\nctl.!default { type null }\n")
    env = environment()
    PREFIX.mkdir(exist_ok=True)
    isolate(PREFIX)
    if not (PREFIX / "system.reg").is_file():
        subprocess.run(["wineboot", "-i"], env=env, check=True, capture_output=True)
        subprocess.run(["wine", "reg", "add", r"HKCU\Software\Wine\Drivers", "/v", "Audio", "/d", "alsa", "/f"],
                       env=env, check=True, capture_output=True)
        subprocess.run(["wineserver", "-w"], env=env, check=True)
    isolate(PREFIX)
    private_game = PREFIX / "drive_c" / "WBC2"
    if not private_game.exists():
        shutil.copytree(GAME, private_game, symlinks=True)
        isolate(PREFIX)
    DISPLAY_FILE.unlink(missing_ok=True)
    with open(PLAY / "log.txt", "w") as log:
        process = subprocess.Popen(
            launch_command(),
            cwd=private_game, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    PID_FILE.write_text(" ".join(map(str, identity(process.pid))))
    for _ in range(60):
        time.sleep(1)
        if process.poll() is not None:
            break
        try:
            if Screen().window():
                return
        except Exception:  # The display or the window is not up yet
            pass
    stop()
    raise RuntimeError(f"The game did not open. See {PLAY / 'log.txt'}")


def stop():
    check_workspace()
    pid = running()
    if pid:
        descriptor = os.pidfd_open(pid)
        try:
            if running() == pid:
                signal.pidfd_send_signal(descriptor, signal.SIGTERM)
        finally:
            os.close(descriptor)
    PID_FILE.unlink(missing_ok=True)
    DISPLAY_FILE.unlink(missing_ok=True)


class Screen:
    def __init__(self):
        from Xlib import XK, X, display
        from Xlib.ext import xtest
        self.X, self.XK, self.xtest = X, XK, xtest
        check_workspace()
        leader = running()
        if not leader:
            raise RuntimeError("No live private gamescope session")
        text = DISPLAY_FILE.read_text() if DISPLAY_FILE.is_file() else ""
        self.display = display.Display(private_display(text, os.environ.get("DISPLAY")))

        verify_peer(self.display.display.socket, leader)

    def window(self):
        for child in self.display.screen().root.query_tree().children:
            if child.get_wm_name() == TITLE and child.get_attributes().map_state == self.X.IsViewable:
                return child
        return None

    def send(self, kind, detail=0, pause=0.1, **at):
        self.xtest.fake_input(self.display, kind, detail, **at)
        self.display.sync()
        time.sleep(pause)

    def move(self, x, y):
        self.send(self.X.MotionNotify, x=round(x), y=round(y))

    def click(self, x, y, button=1):
        self.move(x, y)
        self.send(self.X.ButtonPress, button)
        self.send(self.X.ButtonRelease, button)

    def rclick(self, x, y):
        self.click(x, y, 3)

    def drag(self, x1, y1, x2, y2):
        self.move(x1, y1)
        self.send(self.X.ButtonPress, 1)
        for i in range(1, 11):
            self.move(x1 + (x2 - x1) * i / 10, y1 + (y2 - y1) * i / 10)
        self.send(self.X.ButtonRelease, 1)

    def key(self, chord):
        names = {"ctrl": "Control_L", "shift": "Shift_L", "alt": "Alt_L"}
        codes = []
        for part in chord.split("+"):
            symbol = self.XK.string_to_keysym(names.get(part, part))
            if not symbol:
                raise ValueError(f"Unknown key {part}")
            codes.append(self.display.keysym_to_keycode(symbol))
        for code in codes:
            self.send(self.X.KeyPress, code)
        for code in reversed(codes):
            self.send(self.X.KeyRelease, code)

    def wait(self, seconds):
        time.sleep(seconds)

    def shot(self, label):
        from PIL import Image
        window = self.window()
        if not window:
            raise RuntimeError("The game window is closed")
        size = window.get_geometry()
        pixels = window.get_image(0, 0, size.width, size.height, self.X.ZPixmap, 0xFFFFFFFF)
        path = SHOTS / f"{label}.png"
        check_output(path)
        Image.frombytes("RGB", (size.width, size.height), pixels.data, "raw", "BGRX").save(path)
        print(path)


def main(words):
    if words[:1] == ["do"]:
        steps = parse(words[1:])
        screen = Screen()
        for action, values in steps:
            getattr(screen, action)(*values)
    elif words in (["start"], ["stop"]):
        {"start": start, "stop": stop}[words[0]]()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (RuntimeError, ValueError) as error:
        raise SystemExit(f"play_wbc2: {error}")
