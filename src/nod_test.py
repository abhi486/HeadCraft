import cv2

from head_pose_test import estimate_pose
from gesture_detector import NodDetector


def main():

    detector = NodDetector(
        threshold=8.0,
        double_window=0.55,
        cooldown=0.25
    )

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("ERROR: Could not open webcam")
        return

    print()
    print("========================================")
    print("       HEADCRAFT NOD DETECTOR")
    print("========================================")
    print()
    print("Try:")
    print()
    print("  One downward nod")
    print("      -> SINGLE_DOWN")
    print()
    print("  Two quick downward nods")
    print("      -> DOUBLE_DOWN")
    print()
    print("Press ESC to exit.")
    print()

    message = ""
    message_until = 0

    while True:

        ret, frame = cap.read()

        if not ret:
            continue

        pose = estimate_pose(frame)

        if pose is not None:

            yaw, pitch, roll = pose

            event = detector.update(pitch)

            if event is not None:

                print(event)

                message = event
                message_until = 20

            cv2.putText(
                frame,
                f"Pitch: {pitch:+.1f}",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

            if detector.pending_nod_time is not None:

                cv2.putText(
                    frame,
                    "NOD PENDING...",
                    (30, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2
                )

            if message_until > 0:

                cv2.putText(
                    frame,
                    message,
                    (30, 140),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.2,
                    (0, 255, 0),
                    3
                )

                message_until -= 1

        else:

            cv2.putText(
                frame,
                "FACE NOT DETECTED",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 0, 255),
                2
            )

        cv2.imshow(
            "HeadCraft - Nod Detector",
            frame
        )

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()