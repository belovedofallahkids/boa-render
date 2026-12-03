#!/bin/bash
# usage: bash syncnet_eval.sh /kaggle/working/clip.mp4 ref_name   (CPU, prints AV offset + confidence)
set -e
V=$1; R=${2:-clip}
D=/tmp/syncnet_python
if [ ! -d $D ]; then
  git clone -q --depth 1 https://github.com/joonson/syncnet_python $D
  pip install -q python_speech_features scenedetect >/dev/null 2>&1 || true
  mkdir -p $D/data $D/detectors/s3fd/weights
  curl -sL -o $D/data/syncnet_v2.model https://huggingface.co/lithiumice/syncnet/resolve/main/syncnet_v2.model
  curl -sL -o $D/detectors/s3fd/weights/sfd_face.pth https://huggingface.co/lithiumice/syncnet/resolve/main/sfd_face.pth
fi
cd $D
rm -rf /tmp/sn_$R
CUDA_VISIBLE_DEVICES="" python run_pipeline.py --videofile $V --reference $R --data_dir /tmp/sn_$R --min_track 30 > /tmp/sn_$R.pipe.log 2>&1
CUDA_VISIBLE_DEVICES="" python run_syncnet.py --videofile $V --reference $R --data_dir /tmp/sn_$R 2>&1 | grep -E "AV offset|Min dist|Confidence"
