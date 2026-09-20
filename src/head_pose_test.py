import cv2
import mediapipe as mp
import numpy as np
import math


# --------------------------------------------------
# MediaPipe setup
# --------------------------------------------------

BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

MODEL_PATH = "models/face_landmarker.task"


options = FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=VisionRunningMode.IMAGE,
    num_faces=1,
)

landmarker = FaceLandmarker.create_from_options(options)


# --------------------------------------------------
# Face landmarks
# --------------------------------------------------

NOSE_TIP = 1
CHIN = 152
LEFT_EYE_CORNER = 263
RIGHT_EYE_CORNER = 33
LEFT_MOUTH = 287
RIGHT_MOUTH = 57


# --------------------------------------------------
# Approximate 3D face model
# --------------------------------------------------

MODEL_POINTS = np.array([
    [0.0, 0.0, 0.0],          # Nose
    [0.0, -63.6, -12.5],      # Chin
    [-43.3, 32.7, -26.0],     # Left eye
    [43.3, 32.7, -26.0],      # Right eye
    [-28.9, -28.9, -24.1],    # Left mouth
    [28.9, -28.9, -24.1],     # Right mouth
], dtype=np.float64)


# --------------------------------------------------
# Convert rotation matrix -> Euler angles
# --------------------------------------------------

def rotation_matrix_to_euler_angles(R):
    sy = math.sqrt(R[0, 0] * R[0, 0] +
                   R[1, 0] * R[1, 0])

    singular = sy < 1e-6

    if not singular:
        x = math.atan2(R[2, 1], R[2, 2])
        y = math.atan2(-R[2, 0], sy)
        z = math.atan2(R[1, 0], R[0, 0])
    else:
        x = math.atan2(-R[1, 2], R[1, 1])
        y = math.atan2(-R[2, 0], sy)
        z = 0

    return np.degrees([x, y, z])


# --------------------------------------------------
# Main pose estimation function
# --------------------------------------------------

def estimate_pose(frame):

    h, w = frame.shape[:2]

    # OpenCV -> RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )

    result = landmarker.detect(mp_image)

    if not result.face_landmarks:
        return None

    landmarks = result.face_landmarks[0]

    # Get the six required 2D points
    image_points = np.array([
        [
            landmarks[NOSE_TIP].x * w,
            landmarks[NOSE_TIP].y * h
        ],
        [
            landmarks[CHIN].x * w,
            landmarks[CHIN].y * h
        ],
        [
            landmarks[LEFT_EYE_CORNER].x * w,
            landmarks[LEFT_EYE_CORNER].y * h
        ],
        [
            landmarks[RIGHT_EYE_CORNER].x * w,
            landmarks[RIGHT_EYE_CORNER].y * h
        ],
        [
            landmarks[LEFT_MOUTH].x * w,
            landmarks[LEFT_MOUTH].y * h
        ],
        [
            landmarks[RIGHT_MOUTH].x * w,
            landmarks[RIGHT_MOUTH].y * h
        ],
    ], dtype=np.float64)

    # --------------------------------------------------
    # Camera matrix
    # --------------------------------------------------

    focal_length = w

    camera_matrix = np.array([
        [focal_length, 0, w / 2],
        [0, focal_length, h / 2],
        [0, 0, 1]
    ], dtype=np.float64)

    dist_coeffs = np.zeros((4, 1))

    # --------------------------------------------------
    # Solve PnP
    # --------------------------------------------------

    success, rotation_vector, translation_vector = cv2.solvePnP(
        MODEL_POINTS,
        image_points,
        camera_matrix,
        dist_coeffs,
        flags=cv2.SOLVEPNP_ITERATIVE
    )

    if not success:
        return None

    # Rotation vector -> rotation matrix
    rotation_matrix, _ = cv2.Rodrigues(rotation_vector)

    # Rotation matrix -> Euler angles
    pitch, yaw, roll = rotation_matrix_to_euler_angles(
        rotation_matrix
    )

    return float(yaw), float(pitch), float(roll)


# --------------------------------------------------
# Diagnostic viewer
# --------------------------------------------------

def main():

    cap = cv2.VideoCapture(0)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    if not cap.isOpened():
        print("ERROR: Could not open webcam")
        return

    while True:

        ret, frame = cap.read()

        if not ret:
            continue

        pose = estimate_pose(frame)

        if pose is not None:

            yaw, pitch, roll = pose

            cv2.putText(
                frame,
                f"Yaw: {yaw:+.1f}",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Pitch: {pitch:+.1f}",
                (30, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Roll: {roll:+.1f}",
                (30, 130),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

        else:

            cv2.putText(
                frame,
                "FACE NOT DETECTED",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 0, 255),
                2
            )

        cv2.imshow("HeadCraft - Head Pose", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()