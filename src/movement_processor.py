import numpy as np


class MovementProcessor:
    def __init__(
        self,
        calibration,
        alpha=0.25,
        dead_zone=0.08
    ):
        self.calibration = calibration

        # Smoothing factor
        # Higher = more responsive
        # Lower = smoother
        self.alpha = alpha

        # Ignore tiny movements around center
        self.dead_zone = dead_zone

        self.smoothed_x = 0.0
        self.smoothed_y = 0.0

    def normalize(self, value, center, minimum, maximum):
        if value >= center:
            if maximum == center:
                return 0.0

            result = (value - center) / (maximum - center)

        else:
            if minimum == center:
                return 0.0

            result = (value - center) / (center - minimum)

        return float(np.clip(result, -1.0, 1.0))

    def apply_dead_zone(self, value):
        if abs(value) < self.dead_zone:
            return 0.0

        # Re-map the remaining range so movement starts at 0
        # immediately outside the dead zone.
        sign = 1.0 if value > 0 else -1.0

        value = (abs(value) - self.dead_zone) / (
            1.0 - self.dead_zone
        )

        return sign * value

    def process(self, yaw, pitch):

        # ----------------------------------------
        # 1. Normalize yaw
        # ----------------------------------------

        center_yaw = self.calibration["center"]["yaw"]
        left_yaw = self.calibration["left"]["yaw"]
        right_yaw = self.calibration["right"]["yaw"]

        x = self.normalize(
            yaw,
            center_yaw,
            left_yaw,
            right_yaw
        )

        # ----------------------------------------
        # 2. Normalize pitch
        # ----------------------------------------

        center_pitch = self.calibration["center"]["pitch"]
        up_pitch = self.calibration["up"]["pitch"]
        down_pitch = self.calibration["down"]["pitch"]

        y = self.normalize(
            pitch,
            center_pitch,
            up_pitch,
            down_pitch
        )

        # ----------------------------------------
        # 3. Dead zone
        # ----------------------------------------

        x = self.apply_dead_zone(x)
        y = self.apply_dead_zone(y)

        # ----------------------------------------
        # 4. EMA smoothing
        # ----------------------------------------

        self.smoothed_x = (
            self.alpha * x
            + (1.0 - self.alpha) * self.smoothed_x
        )

        self.smoothed_y = (
            self.alpha * y
            + (1.0 - self.alpha) * self.smoothed_y
        )

        return self.smoothed_x, self.smoothed_y