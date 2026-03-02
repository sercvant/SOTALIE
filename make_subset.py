from __future__ import annotations
import argparse
from pathlib import Path
import random
import shutil
from collections import defaultdict

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}

def list_images(root: Path):
    return [p for p in root.rglob("*") if p.suffix.lower() in IMG_EXT and p.is_file()]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True, help="Dossier de sortie (images à annoter)")
    ap.add_argument("--n", type=int, default=800)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    random.seed(args.seed)
    root = Path(args.root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    imgs = list_images(root)
    if not imgs:
        raise SystemExit("Aucune image trouvée.")

    # Stratégie simple: équilibrer par dossier parent (pour éviter un subset 100% même session)
    by_parent = defaultdict(list)
    for p in imgs:
        by_parent[str(p.parent)].append(p)

    parents = list(by_parent.keys())
    random.shuffle(parents)

    chosen = []
    # Round-robin sur les parents
    while len(chosen) < min(args.n, len(imgs)):
        progressed = False
        for par in parents:
            if by_parent[par]:
                chosen.append(by_parent[par].pop())
                progressed = True
                if len(chosen) >= min(args.n, len(imgs)):
                    break
        if not progressed:
            break

    for p in chosen:
        # nom unique pour éviter collisions
        rel = p.relative_to(root)
        safe_name = "__".join(rel.parts)
        dst = out / safe_name
        shutil.copy2(p, dst)

    print("Sélectionnées:", len(chosen))
    print("Dossier:", out.resolve())
    print("Astuce: annote ce dossier avec LabelImg/CVAT/Roboflow.")

if __name__ == "__main__":
    main()