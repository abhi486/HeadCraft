import cv2
import time

from head_pose_test import estimate_pose


class InteractionGestureDetector:

    def __init__(
        self,
        threshold=15.0,
        max_gap=0.5,
        cooldown=0.8
    ):
        self.threshold = threshold
        self.max_gap = max_gap
        self.cooldown = cooldown

        self.previous_yaw = None

        self.first_direction = None
        self.first_time = None

        self.last_event_time = 0.0

    def update(self, yaw):

        now = time.time()

        if self.previous_yaw is None:
            self.previous_yaw = yaw
            return None

        delta = yaw - self.previous_yaw
        self.previous_yaw = yaw

        if abs(delta) < self.threshold:
            return None

        direction = "LEFT" if delta > 0 else "RIGHT"

        # Prevent repeated triggering.
        if now - self.last_event_time < self.cooldown:
            return None

        # First movement.
        if self.first_direction is None:
            self.first_direction = direction
            self.first_time = now
            return None

        # Too slow → restart sequence.
        if now - self.first_time > self.max_gap:
            self.first_direction = direction
            self.first_time = now
            return None

        # LEFT -> RIGHT
        if (
            self.first_direction == "LEFT"
            and direction == "RIGHT"
        ):
            self.first_direction = None
            self.first_time = None
            self.last_event_time = now

            return "INTERACT"

        # RIGHT -> LEFT
        if (
            self.first_direction == "RIGHT"
            and direction == "LEFT"
        ):
            self.first_direction = None
            self.first_time = None
            self.last_event_time = now

            return "INTERACT"

        # Same direction twice → treat the latest as new start.
        self.first_direction = direction
        self.first_time = now

        return None


def main():

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError("Could not open webcam.")

    detector = InteractionGestureDetector()

    print("=" * 55)
    print("      HEADCRAFT - INTERACTION GESTURE TEST")
    print("=" * 55)
    print()
    print("Gesture:")
    print()
    print("       LEFT -> RIGHT")
    print("       OR")
    print("       RIGHT -> LEFT")
    print()
    print("Expected: INTERACT")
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

            event = detector.update(yaw)

            if event:
                print(">>> GESTURE: INTERACT")

            cv2.putText(
                frame,
                f"Yaw: {yaw:.1f}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                "Interaction: LEFT <-> RIGHT",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 0),
                2
            )

        else:

            cv2.putText(
                frame,
                "FACE NOT DETECTED",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

        cv2.imshow(
            "HeadCraft Interaction Gesture",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()