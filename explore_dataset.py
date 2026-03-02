from __future__ import annotations
import argparse
from pathlib import Path
from PIL import Image
import random
from collections import Counter

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}

def list_images(root: Path):
    return [p for p in root.rglob("*") if p.suffix.lower() in IMG_EXT and p.is_file()]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="Dossier racine des photos")
    ap.add_argument("--sample", type=int, default=200, help="Taille échantillon pour stats de dimension")
    args = ap.parse_args()

    root = Path(args.root)
    imgs = list_images(root)
    print("Root:", root.resolve())
    print("Nb images:", len(imgs))

    # Distribution des extensions
    ext_count = Counter([p.suffix.lower() for p in imgs])
    print("Extensions:", dict(ext_count))

    # Stats tailles (sur un sample)
    if not imgs:
        return

    sample = random.sample(imgs, min(args.sample, len(imgs)))
    sizes = []
    broken = 0
    for p in sample:
        try:
            with Image.open(p) as im:
                sizes.append(im.size)  # (w,h)
        except Exception:
            broken += 1

    if sizes:
        ws = [w for w, _ in sizes]
        hs = [h for _, h in sizes]
        print(f"Sample OK: {len(sizes)} | cassées: {broken}")
        print("Largeur min/median/max:", min(ws), sorted(ws)[len(ws)//2], max(ws))
        print("Hauteur  min/median/max:", min(hs), sorted(hs)[len(hs)//2], max(hs))

    # Afficher quelques chemins d’exemple (pour vérifier l’arborescence)
    print("\nExemples de fichiers:")
    for p in imgs[:10]:
        print("-", p.relative_to(root))

if __name__ == "__main__":
    main()