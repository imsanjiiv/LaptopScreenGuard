"""Local Face Mesh eye openness and guided pose; no frames leave the PC."""
import math


def eye_ratio(points, indices):
    def distance(a, b):
        return math.hypot(points[a].x-points[b].x, points[a].y-points[b].y)
    a,b,c,d,e,f = indices
    return (distance(b,f)+distance(c,e))/(2*max(distance(a,d),1e-6))


class Attention:
    def __init__(self):
        import mediapipe as mp
        self.mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=4, refine_landmarks=True,
            min_detection_confidence=0.6, min_tracking_confidence=0.6)

    def inspect(self, frame):
        import cv2
        result = self.mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        observations = []
        for face in result.multi_face_landmarks or []:
            p = face.landmark
            left = eye_ratio(p, (33,160,158,133,153,144))
            right = eye_ratio(p, (362,385,387,263,373,380))
            # Normalized nose displacement relative to the outer eye corners.
            span = max(abs(p[263].x-p[33].x), 1e-6)
            yaw = (p[1].x-(p[33].x+p[263].x)/2)/span
            pose = 'left' if yaw > 0.12 else 'right' if yaw < -0.12 else 'center'
            observations.append(((p[1].x,p[1].y), pose, left > 0.19 and right > 0.19))
        return observations
