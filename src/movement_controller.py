from pynput.keyboard import Controller


class MovementController:
    FORWARD = "FORWARD"
    BACKWARD = "BACKWARD"
    LEFT = "LEFT"
    RIGHT = "RIGHT"

    KEY_MAP = {
        FORWARD: "w",
        BACKWARD: "s",
        LEFT: "a",
        RIGHT: "d",
    }

    def __init__(self):
        self.keyboard = Controller()
        self.active_direction = None

    def start(self, direction):
        # Already moving in this direction
        if self.active_direction == direction:
            return False

        # Critical section:
        # Never allow two movement directions simultaneously.
        if self.active_direction is not None:
            return False

        key = self.KEY_MAP.get(direction)

        if key is None:
            return False

        self.keyboard.press(key)
        self.active_direction = direction

        print(f"MOVEMENT: {direction} ON")
        return True

    def stop(self):
        if self.active_direction is None:
            return False

        key = self.KEY_MAP[self.active_direction]

        self.keyboard.release(key)

        print(f"MOVEMENT: {self.active_direction} OFF")

        self.active_direction = None

        return True

    def emergency_stop(self):
        if self.active_direction is not None:
            key = self.KEY_MAP[self.active_direction]

            self.keyboard.release(key)

            print(
                f"MOVEMENT: {self.active_direction} "
                f"EMERGENCY STOP"
            )

        self.active_direction = None