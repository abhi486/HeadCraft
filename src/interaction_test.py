import time
from pynput.mouse import Button, Controller


mouse = Controller()


def main():

    print("=" * 50)
    print("     HEADCRAFT - DIG INTERACTION TEST")
    print("=" * 50)
    print()

    print("Minecraft should be:")
    print("  1. Running")
    print("  2. Inside a world")
    print("  3. Crosshair aimed at a block")
    print("  4. Minecraft is the active window")
    print()

    input("Press ENTER when Minecraft is ready...")

    print()
    print(">>> CLICK INSIDE MINECRAFT NOW <<<")
    print("Do NOT click the mouse yourself.")
    print()

    for i in range(3, 0, -1):
        print(f"  {i}...")
        time.sleep(1)

    print()
    print(">>> DIG ACTION <<<")
    print(">>> Sending LEFT CLICK")
    print()

    mouse.click(Button.left)

    time.sleep(2)

    print("Dig interaction complete.")


if __name__ == "__main__":
    main()