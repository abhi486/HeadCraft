import time

from movement_controller import MovementController


def countdown(seconds):
    for i in range(seconds, 0, -1):
        print(f"  {i}...")
        time.sleep(1)


def test_direction(controller, direction, seconds):
    print()
    print(f">>> START {direction}")
    print(f">>> Character should move for {seconds} seconds")

    controller.start(direction)

    for remaining in range(seconds, 0, -1):
        print(f"    {direction}: {remaining}s")
        time.sleep(1)

    print(f">>> STOP {direction}")
    controller.stop()

    time.sleep(1)


def main():

    controller = MovementController()

    print("=" * 55)
    print("       HEADCRAFT - MOVEMENT CONTROLLER TEST")
    print("=" * 55)
    print()

    print("Minecraft should be:")
    print("  - Running")
    print("  - Inside a world")
    print("  - Character standing still")
    print()

    input("Press ENTER when Minecraft is ready...")

    print()
    print(">>> CLICK INSIDE MINECRAFT NOW <<<")
    print("Do NOT press any keyboard keys.")
    print()

    countdown(3)

    # Forward
    test_direction(
        controller,
        MovementController.FORWARD,
        3
    )

    # Backward
    test_direction(
        controller,
        MovementController.BACKWARD,
        3
    )

    # Left
    test_direction(
        controller,
        MovementController.LEFT,
        3
    )

    # Right
    test_direction(
        controller,
        MovementController.RIGHT,
        3
    )

    print()
    print(">>> TESTING CRITICAL SECTION <<<")
    print("Starting FORWARD...")

    controller.start(
        MovementController.FORWARD
    )

    time.sleep(2)

    print("Trying to start LEFT while FORWARD is active...")

    result = controller.start(
        MovementController.LEFT
    )

    print(f"Second movement accepted: {result}")

    time.sleep(2)

    print("Stopping...")
    controller.stop()

    print()
    print("=" * 55)
    print("       MOVEMENT TEST COMPLETE")
    print("=" * 55)


if __name__ == "__main__":
    main()