from __future__ import annotations
import argparse
from pathlib import Path
from PIL import Image
import pandas as pd
from tqdm import tqdm
from ultralytics import YOLO

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}

def list_images(root: Path):
    return [p for p in root.rglob("*") if p.suffix.lower() in IMG_EXT and p.is_file()]

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="Dossier racine photos")
    ap.add_argument("--out", required=True, help="Dossier sortie (crops + report)")
    ap.add_argument("--weights", required=True, help="best.pt")
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--max_det", type=int, default=10)
    args = ap.parse_args()

    root = Path(args.root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    model = YOLO(args.weights)
    imgs = list_images(root)
    if not imgs:
        raise SystemExit("Aucune image trouvée.")

    rows = []

    for img_path in tqdm(imgs, desc="Inference"):
        rel = img_path.relative_to(root)
        out_dir = out / "crops" / rel.parent
        out_dir.mkdir(parents=True, exist_ok=True)

        try:
            results = model.predict(
                source=str(img_path),
                conf=args.conf,
                max_det=args.max_det,
                verbose=False
            )
        except Exception as e:
            rows.append({
                "image": str(rel),
                "nb_ailerons": -1,
                "error": str(e),
                "boxes": "[]"
            })
            continue

        r = results[0]
        boxes = []
        if r.boxes is not None and len(r.boxes) > 0:
            # xyxy en pixels
            xyxy = r.boxes.xyxy.cpu().numpy().tolist()
            boxes = [(float(x1), float(y1), float(x2), float(y2)) for x1, y1, x2, y2 in xyxy]

        # Trier de gauche à droite pour numéroter
        boxes_sorted = sorted(boxes, key=lambda b: b[0])

        nb = len(boxes_sorted)

        # Recadrage
        if nb > 0:
            with Image.open(img_path) as im:
                W, H = im.size
                for i, (x1, y1, x2, y2) in enumerate(boxes_sorted, start=1):
                    x1 = int(clamp(round(x1), 0, W - 1))
                    y1 = int(clamp(round(y1), 0, H - 1))
                    x2 = int(clamp(round(x2), 1, W))
                    y2 = int(clamp(round(y2), 1, H))

                    if x2 <= x1 or y2 <= y1:
                        continue

                    crop = im.crop((x1, y1, x2, y2))
                    crop_name = f"{img_path.stem}_fin_{i:02d}{img_path.suffix.lower()}"
                    crop.save(out_dir / crop_name, quality=95)

        rows.append({
            "image": str(rel),
            "nb_ailerons": nb,
            "error": "",
            "boxes": str(boxes_sorted),
        })

    df = pd.DataFrame(rows)
    report_path = out / "report.csv"
    df.to_csv(report_path, index=False, encoding="utf-8")
    print("Report:", report_path.resolve())
    print("Crops :", (out / "crops").resolve())

if __name__ == "__main__":
    main()