import cv2
import ctypes
import json
import os
from datetime import datetime

from head_pose_test import estimate_pose
from movement_processor import MovementProcessor
from nod_detector import NodDetector
from movement_controller import MovementController
from interaction_controller import InteractionController
from interaction_gesture_test import InteractionGestureDetector


# ============================================================
# Configuration
# ============================================================

CALIBRATION_FILE = "models/calibration.json"

MOUSE_SENSITIVITY_X = 10.0
MOUSE_SENSITIVITY_Y = 8.0

WINDOW_NAME = "HeadCraft"

# Compact size for side-by-side Minecraft + HeadCraft demo.
HALF_SCREEN_WIDTH = 640
HALF_SCREEN_HEIGHT = 480

# Camera control button
CAMERA_BUTTON_X1 = 20
CAMERA_BUTTON_Y1 = 330
CAMERA_BUTTON_X2 = 230
CAMERA_BUTTON_Y2 = 375

# Recording button
RECORD_BUTTON_X1 = 20
RECORD_BUTTON_Y1 = 390
RECORD_BUTTON_X2 = 230
RECORD_BUTTON_Y2 = 435

RECORDINGS_DIR = "src/recordings"
RECORDING_FPS = 30.0


# ============================================================
# Windows SendInput - Relative Mouse Movement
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
        ctypes.pointer(extra),
    )

    input_event = INPUT(
        type=INPUT_MOUSE,
        mi=mouse_input,
    )

    result = user32.SendInput(
        1,
        ctypes.byref(input_event),
        ctypes.sizeof(INPUT),
    )

    return result == 1


# ============================================================
# Load Calibration
# ============================================================

def load_calibration():

    with open(CALIBRATION_FILE, "r") as file:
        calibration = json.load(file)

    print("Loaded calibration:")
    print(json.dumps(calibration, indent=4))

    return calibration


# ============================================================
# UI Button Callbacks
# ============================================================

def mouse_callback(event, x, y, flags, param):

    if event != cv2.EVENT_LBUTTONDOWN:
        return

    # Camera control button
    if (
        CAMERA_BUTTON_X1 <= x <= CAMERA_BUTTON_X2
        and CAMERA_BUTTON_Y1 <= y <= CAMERA_BUTTON_Y2
    ):
        param["camera_enabled"] = not param["camera_enabled"]

        state = (
            "ON"
            if param["camera_enabled"]
            else "OFF"
        )

        if not param["camera_enabled"]:
            param["controls_off_stop"] = True

        print(f"All controls: {state}")
        return

    # Recording button
    if (
        RECORD_BUTTON_X1 <= x <= RECORD_BUTTON_X2
        and RECORD_BUTTON_Y1 <= y <= RECORD_BUTTON_Y2
    ):
        param["recording_toggle"] = True


# ============================================================
# UI Helpers
# ============================================================

def draw_button(
    frame,
    x1,
    y1,
    x2,
    y2,
    text,
):

    cv2.rectangle(
        frame,
        (x1, y1),
        (x2, y2),
        (255, 255, 255),
        2,
    )

    text_size = cv2.getTextSize(
        text,
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        1,
    )[0]

    text_x = x1 + (x2 - x1 - text_size[0]) // 2
    text_y = y1 + (y2 - y1 + text_size[1]) // 2

    cv2.putText(
        frame,
        text,
        (text_x, text_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1,
    )


def draw_ui(
    frame,
    yaw,
    pitch,
    movement_status,
    camera_enabled,
    face_detected,
    recording,
):

    # --------------------------------------------------------
    # Header
    # --------------------------------------------------------

    cv2.putText(
        frame,
        "HEADCRAFT",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 255, 0),
        2,
    )

    cv2.putText(
        frame,
        "PLAY BEYOND PHYSICAL LIMITATIONS",
        (20, 62),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (200, 200, 200),
        1,
    )

    # --------------------------------------------------------
    # Status
    # --------------------------------------------------------

    if face_detected:

        cv2.putText(
            frame,
            "STATUS: READY",
            (20, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2,
        )

    else:

        cv2.putText(
            frame,
            "STATUS: FACE NOT DETECTED",
            (20, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2,
        )

    # --------------------------------------------------------
    # Movement
    # --------------------------------------------------------

    cv2.putText(
        frame,
        f"Movement: {movement_status}",
        (20, 135),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 0),
        1,
    )

    # --------------------------------------------------------
    # Camera
    # --------------------------------------------------------

    camera_status = (
        "ON"
        if camera_enabled
        else "OFF"
    )

    cv2.putText(
        frame,
        f"All Controls: {camera_status}",
        (20, 165),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1,
    )

    # --------------------------------------------------------
    # Debug pose
    # --------------------------------------------------------

    if face_detected:

        cv2.putText(
            frame,
            f"Yaw: {yaw:.1f}",
            (20, 195),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (180, 180, 180),
            1,
        )

        cv2.putText(
            frame,
            f"Pitch: {pitch:.1f}",
            (20, 218),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (180, 180, 180),
            1,
        )

    # --------------------------------------------------------
    # Gesture instructions
    # --------------------------------------------------------

    cv2.putText(
        frame,
        "GESTURES (WHEN CONTROLS ON)",
        (20, 255),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1,
    )

    cv2.putText(
        frame,
        "Double DOWN  ->  MOVE",
        (20, 280),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (255, 255, 255),
        1,
    )

    cv2.putText(
        frame,
        "Single DOWN  ->  STOP",
        (20, 303),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (255, 255, 255),
        1,
    )

    cv2.putText(
        frame,
        "<->  ->  INTERACT",
        (20, 326),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (255, 255, 255),
        1,
    )

    # --------------------------------------------------------
    # Camera control button
    # --------------------------------------------------------

    button_text = (
        "CONTROLS: ON"
        if camera_enabled
        else "CONTROLS: OFF"
    )

    draw_button(
        frame,
        CAMERA_BUTTON_X1,
        CAMERA_BUTTON_Y1,
        CAMERA_BUTTON_X2,
        CAMERA_BUTTON_Y2,
        button_text,
    )

    # --------------------------------------------------------
    # Recording button
    # --------------------------------------------------------

    record_button_text = (
        "STOP RECORDING"
        if recording
        else "START RECORDING"
    )

    draw_button(
        frame,
        RECORD_BUTTON_X1,
        RECORD_BUTTON_Y1,
        RECORD_BUTTON_X2,
        RECORD_BUTTON_Y2,
        record_button_text,
    )

    if recording:
        cv2.putText(
            frame,
            "● RECORDING",
            (250, 420),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 0, 255),
            2,
        )

    # --------------------------------------------------------
    # Exit instruction
    # --------------------------------------------------------

    cv2.putText(
        frame,
        "ESC  ->  EXIT",
        (20, 465),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (180, 180, 180),
        1,
    )


# ============================================================
# Main Controller
# ============================================================

def main():

    print("=" * 60)
    print("                 HEADCRAFT CONTROLLER")
    print("=" * 60)

    # --------------------------------------------------------
    # Load calibration
    # --------------------------------------------------------

    calibration = load_calibration()

    # --------------------------------------------------------
    # Webcam
    # --------------------------------------------------------

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError("Could not open webcam.")

    # --------------------------------------------------------
    # Controllers
    # --------------------------------------------------------

    movement_processor = MovementProcessor(
        calibration=calibration,
        alpha=0.25,
        dead_zone=0.08,
    )

    nod_detector = NodDetector(
        threshold=8.0,
        double_window=0.55,
        cooldown=0.25,
    )

    interaction_gesture_detector = InteractionGestureDetector(
        threshold=15.0,
        max_gap=0.5,
        cooldown=0.8,
    )

    movement_controller = MovementController()

    interaction_controller = InteractionController()

    # --------------------------------------------------------
    # State
    # --------------------------------------------------------

    state = {
        "camera_enabled": True,
        "recording_toggle": False,
        "controls_off_stop": False,
    }

    recording = False
    video_writer = None
    recording_path = None

    cv2.namedWindow(
        WINDOW_NAME,
        cv2.WINDOW_NORMAL,
    )

    cv2.resizeWindow(
        WINDOW_NAME,
        HALF_SCREEN_WIDTH,
        HALF_SCREEN_HEIGHT,
    )

    cv2.setMouseCallback(
        WINDOW_NAME,
        mouse_callback,
        state,
    )

    print()
    print("Controls:")
    print("  Double DOWN nod  -> FORWARD")
    print("  Single DOWN nod  -> STOP")
    print("  LEFT -> RIGHT    -> INTERACT")
    print("  RIGHT -> LEFT    -> INTERACT")
    print("  Click controls   -> ALL CONTROLS ON/OFF")
    print("  Click recording  -> START/STOP RECORDING")
    print("  ESC              -> EXIT")
    print()
    print("HeadCraft started.")
    print()

    # ========================================================
    # Main loop
    # ========================================================

    try:

        while True:

            # ------------------------------------------------
            # Read frame
            # ------------------------------------------------

            ret, frame = camera.read()

            if not ret:

                print(
                    "WARNING: Could not read webcam frame."
                )

                continue

            # ------------------------------------------------
            # Mirror camera
            # ------------------------------------------------

            frame = cv2.flip(frame, 1)

            # Keep HeadCraft compact so it can sit beside Minecraft.
            frame = cv2.resize(
                frame,
                (HALF_SCREEN_WIDTH, HALF_SCREEN_HEIGHT),
                interpolation=cv2.INTER_AREA,
            )

            # ------------------------------------------------
            # Keyboard
            # ------------------------------------------------

            key = cv2.waitKey(1) & 0xFF

            if key == 27:

                print("ESC pressed.")

                movement_controller.emergency_stop()

                break

            # ------------------------------------------------
            # Recording toggle
            # ------------------------------------------------

            if state["controls_off_stop"]:
                state["controls_off_stop"] = False
                movement_controller.emergency_stop()

            if state["recording_toggle"]:
                state["recording_toggle"] = False

                if not recording:
                    os.makedirs(RECORDINGS_DIR, exist_ok=True)

                    timestamp = datetime.now().strftime(
                        "%Y%m%d_%H%M%S"
                    )

                    recording_path = os.path.join(
                        RECORDINGS_DIR,
                        f"headcraft_{timestamp}.mp4"
                    )

                    height, width = frame.shape[:2]

                    fourcc = cv2.VideoWriter_fourcc(
                        *"mp4v"
                    )

                    video_writer = cv2.VideoWriter(
                        recording_path,
                        fourcc,
                        RECORDING_FPS,
                        (width, height),
                    )

                    if not video_writer.isOpened():
                        print(
                            "ERROR: Could not start video recording."
                        )
                        video_writer.release()
                        video_writer = None
                        recording_path = None
                    else:
                        recording = True
                        print(
                            f"Recording started: {recording_path}"
                        )

                else:
                    recording = False

                    if video_writer is not None:
                        video_writer.release()
                        video_writer = None

                    print(
                        f"Recording saved: {recording_path}"
                    )

            # ------------------------------------------------
            # Estimate head pose
            # ------------------------------------------------

            pose = estimate_pose(frame)

            # ------------------------------------------------
            # Face lost
            # ------------------------------------------------

            if pose is None:

                movement_controller.emergency_stop()

                draw_ui(
                    frame,
                    0.0,
                    0.0,
                    "STOPPED",
                    state["camera_enabled"],
                    False,
                    recording,
                )

                cv2.putText(
                    frame,
                    "MOVEMENT STOPPED FOR SAFETY",
                    (20, 505),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 0, 255),
                    2,
                )

                # Record the fully rendered HeadCraft feed.
                if recording and video_writer is not None:
                    video_writer.write(frame)

                cv2.imshow(
                    WINDOW_NAME,
                    frame,
                )

                continue

            # ------------------------------------------------
            # Pose values
            # ------------------------------------------------

            yaw, pitch, roll = pose

            # ------------------------------------------------
            # Process movement
            # ------------------------------------------------

            movement_x, movement_y = (
                movement_processor.process(
                    yaw,
                    pitch,
                )
            )

            # ------------------------------------------------
            # Camera control
            # ------------------------------------------------

            if state["camera_enabled"]:

                mouse_x = int(
                    -movement_x
                    * MOUSE_SENSITIVITY_X
                )

                mouse_y = int(
                    movement_y
                    * MOUSE_SENSITIVITY_Y
                )

                if mouse_x != 0 or mouse_y != 0:

                    move_mouse_relative(
                        mouse_x,
                        mouse_y,
                    )

                # ------------------------------------------------
                # Movement gesture
                # ------------------------------------------------

                movement_event = (
                    nod_detector.update(pitch)
                )

                if movement_event == "DOUBLE_DOWN":

                    movement_controller.start(
                        MovementController.FORWARD
                    )

                elif movement_event == "SINGLE_DOWN":

                    movement_controller.stop()

                # ------------------------------------------------
                # Interaction gesture
                # ------------------------------------------------

                interaction_event = (
                    interaction_gesture_detector.update(
                        yaw
                    )
                )

                if interaction_event == "INTERACT":

                    interaction_controller.interact()

            else:
                # Master control OFF: no game input is allowed.
                movement_controller.emergency_stop()

            # ------------------------------------------------
            # Movement status
            # ------------------------------------------------

            if (
                movement_controller.active_direction
                is None
            ):

                movement_status = "STOPPED"

            else:

                movement_status = (
                    movement_controller.active_direction
                )

            # ------------------------------------------------
            # Draw UI
            # ------------------------------------------------

            draw_ui(
                frame,
                yaw,
                pitch,
                movement_status,
                state["camera_enabled"],
                True,
                recording,
            )

            # Record the fully rendered HeadCraft feed, including
            # status, buttons, movement state, yaw/pitch and gestures.
            if recording and video_writer is not None:
                video_writer.write(frame)

            # ------------------------------------------------
            # Show
            # ------------------------------------------------

            cv2.imshow(
                WINDOW_NAME,
                frame,
            )

    finally:

        # ====================================================
        # Safety cleanup
        # ====================================================

        print()
        print("Shutting down HeadCraft...")

        movement_controller.emergency_stop()

        if video_writer is not None:
            video_writer.release()
            print(
                f"Recording saved: {recording_path}"
            )

        camera.release()

        cv2.destroyAllWindows()

        print("HeadCraft stopped safely.")


# ============================================================
# Entry point
# ============================================================

if __name__ == "__main__":
    main()