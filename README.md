# HeadCraft

HeadCraft is an accessibility-focused Minecraft controller that translates head movement and gestures into mouse and keyboard input. It uses a webcam, MediaPipe face landmarks, and OpenCV head-pose estimation so the player can look around, move forward, stop, and interact without conventional controls.

## Features

- Head movement controls the Minecraft camera.
- A double downward nod starts forward movement.
- A single downward nod stops movement.
- A quick left-to-right or right-to-left head gesture performs a left click.
- Losing face tracking immediately stops keyboard movement.
- All game input can be enabled or disabled from the camera window.
- The rendered HeadCraft camera view can be recorded to MP4.

## Requirements

- Windows (mouse movement uses the Windows `SendInput` API)
- Python with support for the installed MediaPipe release
- A webcam
- Minecraft Java Edition, or another game using relative mouse movement and WASD controls

Install the Python dependencies from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install opencv-python mediapipe numpy pynput
```

The MediaPipe Face Landmarker model is included at `models/face_landmarker.task`.

## Calibration

Run calibration before using the controller, and repeat it when the camera position, lighting, or seating position changes:

```powershell
python src/calibration.py
```

Follow the prompts to look straight, left, right, up, and down. The resulting yaw and pitch ranges are validated and saved to `models/calibration.json`.

Run commands from the repository root so the relative model and calibration paths resolve correctly.

## Run HeadCraft

1. Start Minecraft and enter a world.
2. Run the controller:

   ```powershell
   python src/headcraft_controller.py
   ```

3. Arrange the HeadCraft window beside Minecraft.
4. Focus Minecraft when you are ready to send game input.

### Controls

| Action | HeadCraft input |
| --- | --- |
| Look around | Move your head left, right, up, or down |
| Move forward | Double downward nod |
| Stop moving | Single downward nod |
| Interact / break block | Quick left-right or right-left gesture |
| Disable or enable input | Click `CONTROLS: ON/OFF` |
| Start or stop recording | Click `START/STOP RECORDING` |
| Exit | Press `Esc` while the HeadCraft window is focused |

Recordings are written to `src/recordings`.

## Project Structure

```text
models/
  face_landmarker.task       MediaPipe face landmark model
  calibration.json          Active head-pose calibration
src/
  calibration.py            Guided calibration workflow
  head_pose_test.py         Face landmark and pose estimation
  movement_processor.py     Normalization, dead zone, and smoothing
  nod_detector.py           Single and double downward nod detection
  movement_controller.py    Keyboard movement control
  interaction_controller.py Mouse interaction control
  interaction_gesture_test.py
                             Left-right interaction gesture detector
  headcraft_controller.py    Main application and status UI
```

The other `*_test.py` files are manual diagnostic tools for testing the webcam, face landmarks, gestures, and Minecraft input independently.

## Safety

HeadCraft releases the active movement key when face tracking is lost, controls are disabled, or the application exits. Keep the HeadCraft window accessible during testing so controls can be disabled quickly.

## Troubleshooting

- **Camera does not open:** Close other applications using the webcam and verify that Windows camera permissions allow Python access.
- **Model or calibration file is missing:** Run the command from the repository root and confirm that the `models` directory is present.
- **Movement direction is incorrect or unstable:** Run calibration again with steady lighting and keep your head still at each requested position.
- **Minecraft does not respond:** Focus the Minecraft window and check that HeadCraft controls are on.
- **Gestures trigger too easily:** Adjust the detector thresholds and cooldowns near the top of `src/headcraft_controller.py`.

## Current Status

This repository is an early Windows prototype. The included tests are interactive scripts rather than an automated test suite.