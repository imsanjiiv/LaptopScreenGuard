"""Check bundled imports, face models and landmark graph without opening a webcam."""
import json
import os
from pathlib import Path
import sys
import traceback

base=Path(__file__).resolve().parent
log=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'LaptopScreenGuard'/'MultiUserFaceGuard'
log.mkdir(parents=True,exist_ok=True)
try:
    import numpy as np
    import cv2
    import mediapipe as mp
    from PySide6 import QtWidgets, QtCore, QtNetwork
    from face_store import MAX_FACES
    assert MAX_FACES == 4
    from monitoring import FacePresence
    app=QtWidgets.QApplication([])
    cv2.FaceDetectorYN.create(str(base/'face_detection_yunet_2023mar.onnx'),'',(320,240))
    cv2.FaceRecognizerSF.create(str(base/'face_recognition_sface_2021dec.onnx'),'')
    mesh=mp.solutions.face_mesh.FaceMesh(max_num_faces=1,refine_landmarks=True)
    mesh.close()
    check=FacePresence();check.observe(10,True,False,True);assert not check.away(11)
    (log/'installation-check.log').write_text('OK: runtime, NumPy, OpenCV, Qt, face models, landmark graph, default eyes OFF.\n',encoding='utf-8')
except Exception:
    (log/'installation-check.log').write_text(traceback.format_exc(),encoding='utf-8')
    sys.exit(1)
