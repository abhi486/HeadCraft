import cv2
import json

from head_pose_test import estimate_pose
from movement_processor import MovementProcessor


CALIBRATION_FILE = "models/calibration.json"


def main():

    # ----------------------------------------
    # Load calibration
    # ----------------------------------------

    with open(CALIBRATION_FILE, "r") as f:
        calibration = json.load(f)

    processor = MovementProcessor(
        calibration,
        alpha=0.25,
        dead_zone=0.08
    )

    # ----------------------------------------
    # Start webcam
    # ----------------------------------------

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("ERROR: Could not open webcam")
        return

    print("HeadCraft Movement Test")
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

            # --------------------------------
            # Display
            # --------------------------------

            cv2.putText(
                frame,
                f"X: {x:+.3f}",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Y: {y:+.3f}",
                (30, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Yaw: {yaw:+.1f}",
                (30, 130),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Pitch: {pitch:+.1f}",
                (30, 165),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            # --------------------------------
            # Movement indicator
            # --------------------------------

            h, w = frame.shape[:2]

            center_x = w // 2
            center_y = h // 2

            indicator_x = int(
                center_x + x * 250
            )

            indicator_y = int(
                center_y + y * 180
            )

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

        cv2.imshow(
            "HeadCraft - Movement Processor",
            frame
        )

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()