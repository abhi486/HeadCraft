import cv2

from head_pose_test import estimate_pose
from gesture_detector import GestureDetector


def main():

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError("Could not open webcam.")

    detector = GestureDetector(
        threshold=8.0,
        double_window=0.55,
        cooldown=0.25,
    )

    print("=" * 55)
    print("           HEADCRAFT - GESTURE TEST")
    print("=" * 55)
    print()
    print("Try these gestures:")
    print()
    print("  Quick DOWN       -> SINGLE_DOWN")
    print("  Quick DOWN DOWN  -> DOUBLE_DOWN")
    print()
    print("  Quick UP         -> SINGLE_UP")
    print("  Quick UP UP      -> DOUBLE_UP")
    print()
    print("  Quick LEFT       -> SINGLE_LEFT")
    print("  Quick LEFT LEFT  -> DOUBLE_LEFT")
    print()
    print("  Quick RIGHT      -> SINGLE_RIGHT")
    print("  Quick RIGHT RIGHT-> DOUBLE_RIGHT")
    print()
    print("Press ESC to exit.")
    print()

    while True:

        ret, frame = camera.read()

        if not ret:
            continue

        pose = estimate_pose(frame)

        if pose is not None:

            yaw, pitch, roll = pose

            gesture = detector.update(
                yaw,
                pitch
            )

            if gesture is not None:
                print(f">>> GESTURE: {gesture}")

            cv2.putText(
                frame,
                f"Yaw: {yaw:.1f}",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
            )

            cv2.putText(
                frame,
                f"Pitch: {pitch:.1f}",
                (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
            )

            cv2.putText(
                frame,
                "Gesture test active",
                (20, 100),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 0),
                2,
            )

        else:

            cv2.putText(
                frame,
                "FACE NOT DETECTED",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2,
            )

        cv2.imshow(
            "HeadCraft Gesture Test",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()