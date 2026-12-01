import sys,subprocess,numpy as np,mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
p=sys.argv[1]
W,H=960,540
raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}','-r','25','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
opt=vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path='/home/claude/models/face_landmarker.task'),running_mode=vision.RunningMode.IMAGE,num_faces=1,min_face_detection_confidence=0.2,min_face_presence_confidence=0.2)
det=vision.FaceLandmarker.create_from_options(opt)
ap=[]
for f in F:
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)))
    if not r.face_landmarks: ap.append(np.nan);continue
    lm=r.face_landmarks[0]
    up,lo=lm[13],lm[14]; l,rr=lm[78],lm[308]; t,b=lm[10],lm[152]
    face=np.hypot(t.x-b.x,(t.y-b.y)*H/W)
    ap.append(np.hypot(up.x-lo.x,(up.y-lo.y)*H/W)/face)
np.save(sys.argv[2],np.array(ap));a=np.array(ap)
print('frames',len(a),'detected',np.isfinite(a).sum())
