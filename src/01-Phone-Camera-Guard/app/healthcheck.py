"""Validate bundled phone engine without using the webcam or network."""
import os,sys,traceback
from pathlib import Path
base=Path(__file__).resolve().parent
log=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'LaptopScreenGuard'/'PhoneCameraGuard'
log.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('YOLO_CONFIG_DIR',str(log/'detector-config'))
try:
 import numpy as np
 import cv2,torch,torchvision
 from PySide6 import QtWidgets,QtCore,QtNetwork
 app=QtWidgets.QApplication([])
 assert torch.version.cuda is None
 torch.set_num_threads(2)
 from ultralytics import YOLO
 model=YOLO(str(base/'yolo11n.pt'))
 phone=next(k for k,v in model.names.items() if v=='cell phone')
 model.predict(np.zeros((640,640,3),dtype=np.uint8),classes=[phone],imgsz=640,device='cpu',verbose=False,save=False)
 (log/'installation-check.log').write_text('OK: private runtime, Qt, OpenCV, CPU Torch/Torchvision, local YOLO phone model and inference.\n',encoding='utf-8')
except Exception:
 (log/'installation-check.log').write_text(traceback.format_exc(),encoding='utf-8')
 sys.exit(1)
