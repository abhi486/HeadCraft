import time


class NodDetector:
    """
    Reliable prototype detector for downward nods.

    One nod:
        SINGLE_DOWN

    Two quick nods:
        DOUBLE_DOWN
    """

    def __init__(
        self,
        threshold=8.0,
        double_window=0.55,
        cooldown=0.25
    ):
        self.threshold = threshold
        self.double_window = double_window
        self.cooldown = cooldown

        self.previous_pitch = None
        self.last_nod_time = 0.0
        self.pending_nod_time = None

    def update(self, pitch):

        now = time.time()

        if self.previous_pitch is None:
            self.previous_pitch = pitch
            return None

        pitch_delta = pitch - self.previous_pitch

        self.previous_pitch = pitch

        downward_nod = pitch_delta > self.threshold

        if downward_nod:

            if now - self.last_nod_time < self.cooldown:
                return None

            self.last_nod_time = now

            # Second nod
            if self.pending_nod_time is not None:

                elapsed = now - self.pending_nod_time

                if elapsed <= self.double_window:

                    self.pending_nod_time = None

                    return "DOUBLE_DOWN"

            # First nod
            self.pending_nod_time = now

        # Single nod timeout
        if self.pending_nod_time is not None:

            if now - self.pending_nod_time > self.double_window:

                self.pending_nod_time = None

                return "SINGLE_DOWN"

        return None