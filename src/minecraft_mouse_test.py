import ctypes
import time


user32 = ctypes.windll.user32

INPUT_MOUSE = 0
MOUSEEVENTF_MOVE = 0x0001


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


class INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
    ]


class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)

    _fields_ = [
        ("type", ctypes.c_ulong),
        ("u", INPUT_UNION),
    ]


def move_mouse_relative(dx, dy):

    extra = ctypes.c_ulong(0)

    mouse_input = MOUSEINPUT(
        dx,
        dy,
        0,
        MOUSEEVENTF_MOVE,
        0,
        ctypes.pointer(extra)
    )

    input_event = INPUT(
        type=INPUT_MOUSE,
        mi=mouse_input
    )

    result = user32.SendInput(
        1,
        ctypes.byref(input_event),
        ctypes.sizeof(INPUT)
    )

    return result == 1


def main():

    print()
    print("========================================")
    print(" Minecraft Relative Mouse Test")
    print("========================================")
    print()

    print("1. Make sure Minecraft is running.")
    print("2. Enter a world.")
    print("3. Keep this CMD window visible for now.")
    print()

    input(
        "Press ENTER here, then IMMEDIATELY click Minecraft..."
    )

    print()
    print("You have 5 seconds to focus Minecraft.")
    print("Starting...")
    
    time.sleep(5)

    print("RIGHT")
    move_mouse_relative(100, 0)

    time.sleep(2)

    print("LEFT")
    move_mouse_relative(-100, 0)

    time.sleep(2)

    print("UP")
    move_mouse_relative(0, -100)

    time.sleep(2)

    print("DOWN")
    move_mouse_relative(0, 100)

    print()
    print("Test complete.")


if __name__ == "__main__":
    main()