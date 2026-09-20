import cv2
import mediapipe as mp
import numpy as np
import json
import time

from head_pose_test import estimate_pose


CALIBRATION_FILE = "models/calibration.json"

SAMPLES_SECONDS = 2.5
COUNTDOWN_SECONDS = 3


def capture_position(cap, label):
    print()
    print("=" * 50)
    print(f"CALIBRATION: {label}")
    print("=" * 50)
    print(f"Get ready...")

    start = time.time()

    while time.time() - start < COUNTDOWN_SECONDS:
        ret, frame = cap.read()
        if not ret:
            continue

        remaining = COUNTDOWN_SECONDS - (time.time() - start)

        cv2.putText(
            frame,
            f"{label}: {remaining:.1f}",
            (50, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (0, 255, 0),
            3
        )

        cv2.imshow("HeadCraft Calibration", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            return None

    print(f"Hold {label}...")

    yaw_values = []
    pitch_values = []

    start = time.time()

    while time.time() - start < SAMPLES_SECONDS:
        ret, frame = cap.read()
        if not ret:
            continue

        pose = estimate_pose(frame)

        if pose is not None:
            yaw, pitch, roll = pose

            yaw_values.append(yaw)
            pitch_values.append(pitch)

        cv2.putText(
            frame,
            f"Hold: {label}",
            (50, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.2,
            (0, 255, 0),
            2
        )

        cv2.imshow("HeadCraft Calibration", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            return None

    if len(yaw_values) < 10:
        print(f"Not enough samples for {label}")
        return None

    # Remove extreme values to reduce noise/outliers
    yaw = float(np.median(yaw_values))
    pitch = float(np.median(pitch_values))

    print(f"{label}: yaw={yaw:.2f}, pitch={pitch:.2f}")

    return {
        "yaw": yaw,
        "pitch": pitch
    }


def normalize(value, center, minimum, maximum):
    if value >= center:
        if maximum == center:
            return 0.0

        return (value - center) / (maximum - center)

    else:
        if minimum == center:
            return 0.0

        return (value - center) / (center - minimum)


def main():

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("ERROR: Could not open webcam")
        return

    calibration = {}

    positions = [
        ("center", "LOOK STRAIGHT"),
        ("left", "LOOK LEFT"),
        ("right", "LOOK RIGHT"),
        ("up", "LOOK UP"),
        ("down", "LOOK DOWN")
    ]

    print("\n")
    print("========================================")
    print("       HEADCRAFT CALIBRATION")
    print("========================================")
    print()
    print("Follow the instructions on screen.")
    print("Keep your head still during each capture.")
    print("Press ESC to cancel.")
    print()

    for key, label in positions:

        result = capture_position(cap, label)

        if result is None:
            cap.release()
            cv2.destroyAllWindows()
            return

        calibration[key] = result

        time.sleep(0.5)

    # --------------------------------------------------
    # Validate calibration
    # --------------------------------------------------

    center_yaw = calibration["center"]["yaw"]
    left_yaw = calibration["left"]["yaw"]
    right_yaw = calibration["right"]["yaw"]

    center_pitch = calibration["center"]["pitch"]
    up_pitch = calibration["up"]["pitch"]
    down_pitch = calibration["down"]["pitch"]

    print()
    print("========================================")
    print("       CALIBRATION RESULTS")
    print("========================================")

    print(json.dumps(calibration, indent=4))

    print()
    print("Yaw range:")
    print(f"  LEFT  : {left_yaw:.2f}")
    print(f"  CENTER: {center_yaw:.2f}")
    print(f"  RIGHT : {right_yaw:.2f}")

    print()
    print("Pitch range:")
    print(f"  UP    : {up_pitch:.2f}")
    print(f"  CENTER: {center_pitch:.2f}")
    print(f"  DOWN  : {down_pitch:.2f}")

    # Basic validation
    yaw_valid = left_yaw < center_yaw < right_yaw
    pitch_valid = up_pitch < center_pitch < down_pitch

    if not yaw_valid:
        print("\nWARNING: Yaw calibration is not ordered correctly.")

    if not pitch_valid:
        print("\nWARNING: Pitch calibration is not ordered correctly.")

    if not yaw_valid or not pitch_valid:
        print("\nCalibration failed validation.")
        print("Please run calibration again.")
        cap.release()
        cv2.destroyAllWindows()
        return

    # Save only yaw/pitch
    with open(CALIBRATION_FILE, "w") as f:
        json.dump(calibration, f, indent=4)

    print()
    print(f"Calibration saved to: {CALIBRATION_FILE}")

    # --------------------------------------------------
    # LIVE NORMALIZED MOVEMENT
    # --------------------------------------------------

    print()
    print("========================================")
    print("       LIVE MOVEMENT MODE")
    print("========================================")
    print("Move your head around.")
    print("Press ESC to exit.")

    while True:

        ret, frame = cap.read()

        if not ret:
            continue

        pose = estimate_pose(frame)

        if pose is None:
            cv2.putText(
                frame,
                "FACE NOT DETECTED",
                (40, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 0, 255),
                2
            )

            cv2.imshow("HeadCraft Movement", frame)

            if cv2.waitKey(1) & 0xFF == 27:
                break

            continue

        yaw, pitch, roll = pose

        # Normalize yaw
        x = normalize(
            yaw,
            center_yaw,
            left_yaw,
            right_yaw
        )

        # Normalize pitch
        y = normalize(
            pitch,
            center_pitch,
            up_pitch,
            down_pitch
        )

        # Clamp
        x = float(np.clip(x, -1.0, 1.0))
        y = float(np.clip(y, -1.0, 1.0))

        # Draw values
        cv2.putText(
            frame,
            f"X: {x:+.2f}",
            (40, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Y: {y:+.2f}",
            (40, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Yaw: {yaw:+.1f}",
            (40, 140),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Pitch: {pitch:+.1f}",
            (40, 170),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        # Movement indicator
        h, w = frame.shape[:2]

        center_x = w // 2
        center_y = h // 2

        indicator_x = int(center_x + x * 250)
        indicator_y = int(center_y + y * 180)

        cv2.circle(
            frame,
            (center_x, center_y),
            250,
            (100, 100, 100),
            2
        )

        cv2.circle(
            frame,
            (indicator_x, indicator_y),
            15,
            (0, 255, 0),
            -1
        )

        cv2.imshow("HeadCraft Movement", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()