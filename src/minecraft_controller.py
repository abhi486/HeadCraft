import cv2
import json
import ctypes
import time

from head_pose_test import estimate_pose
from movement_processor import MovementProcessor


# ============================================================
# Windows Relative Mouse Input
# ============================================================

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
        int(dx),
        int(dy),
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


# ============================================================
# Configuration
# ============================================================

CALIBRATION_FILE = "models/calibration.json"

# Start LOW.
# We'll tune these after testing.
MOUSE_SENSITIVITY_X = 10.0
MOUSE_SENSITIVITY_Y = 8.0

ALPHA = 0.25
DEAD_ZONE = 0.08


# ============================================================
# Main
# ============================================================

def main():

    # --------------------------------------------------------
    # Load calibration
    # --------------------------------------------------------

    with open(CALIBRATION_FILE, "r") as f:
        calibration = json.load(f)

    processor = MovementProcessor(
        calibration,
        alpha=ALPHA,
        dead_zone=DEAD_ZONE
    )

    # --------------------------------------------------------
    # Webcam
    # --------------------------------------------------------

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("ERROR: Could not open webcam")
        return

    print()
    print("==========================================")
    print("        HEADCRAFT MINECRAFT CONTROL")
    print("==========================================")
    print()
    print("1. Start Minecraft Java Edition")
    print("2. Enter a world")
    print("3. Make sure Minecraft is visible")
    print("4. Click inside Minecraft")
    print()
    print("Head left/right  -> Camera left/right")
    print("Head up/down     -> Camera up/down")
    print()
    print("ESC -> Stop HeadCraft")
    print()
    
    input("Press ENTER when Minecraft is ready...")

    print()
    print("Click Minecraft now.")
    print("Starting in 5 seconds...")

    time.sleep(5)

    print("HEADCRAFT ACTIVE")

    # --------------------------------------------------------
    # Control loop
    # --------------------------------------------------------

    while True:

        ret, frame = cap.read()

        if not ret:
            continue

        pose = estimate_pose(frame)

        if pose is None:

            # IMPORTANT:
            # Do not send mouse input if face disappears.

            cv2.putText(
                frame,
                "FACE NOT DETECTED",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 0, 255),
                2
            )

        else:

            yaw, pitch, roll = pose

            x, y = processor.process(
                yaw,
                pitch
            )

            # ------------------------------------------------
            # Convert normalized movement → mouse delta
            # ------------------------------------------------

            dx = x * MOUSE_SENSITIVITY_X
            dy = y * MOUSE_SENSITIVITY_Y

            # Only send when there is meaningful movement.
            if abs(dx) >= 1 or abs(dy) >= 1:

                move_mouse_relative(
                    round(dx),
                    round(dy)
                )

            # ------------------------------------------------
            # Debug information
            # ------------------------------------------------

            cv2.putText(
                frame,
                f"X: {x:+.2f}",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Y: {y:+.2f}",
                (30, 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Mouse: {dx:+.1f}, {dy:+.1f}",
                (30, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

        cv2.imshow(
            "HeadCraft Controller",
            frame
        )

        # ESC stops controller
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

    print()
    print("HeadCraft stopped.")


if __name__ == "__main__":
    main()