# Tri photo-ID Sotalie (GEPOG) - Pipeline

## Prérequis
Python 3.10+
pip install pillow opencv-python pandas tqdm ultralytics

> Note: ultralytics sert pour YOLO (train + inference).

## 1) Explorer le dataset
python explore_dataset.py --root "PHOTOS" --sample 200

## 2) Créer un sous-ensemble à annoter
python make_subset.py --root "PHOTOS" --out "to_annotate" --n 800 --seed 42

## 3) Entraîner le détecteur (après annotation)
python train_detector.py --data "dataset.yaml" --model "yolov8n.pt" --epochs 50 --imgsz 640

## 4) Inférence + recadrage + numérotation + report
python infer_and_crop.py --root "PHOTOS" --out "SORTIE" --weights "runs/detect/train/weights/best.pt" --conf 0.25# SOTALIE
# SOTALIE
