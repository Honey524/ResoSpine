#!/usr/bin/env python3
"""Validate and optionally fix a dataset arranged as:
data/
  train/
    normal/
    abnormal/
  test/
    normal/
    abnormal/

Checks for corrupt files, DICOM files, image mode and size. Can optionally convert DICOM to PNG
and convert grayscale to RGB when `--fix` is used. Produces a CSV manifest by default.
"""
import argparse
import csv
import os
from pathlib import Path
from PIL import Image, UnidentifiedImageError

try:
    from ml.preprocessing.diacom_to_png import dicom_to_png
except Exception:
    dicom_to_png = None


def is_image_file(fn: str):
    return fn.lower().endswith(('.png', '.jpg', '.jpeg', '.dcm'))


def validate_folder(root: Path, split: str, fix: bool = False):
    base = root / split
    rows = []
    if not base.exists():
        return rows

    for label in ('normal', 'abnormal'):
        d = base / label
        if not d.exists():
            continue
        for fn in sorted(d.iterdir()):
            if not is_image_file(fn.name):
                continue
            rel = fn.relative_to(root)
            status = 'ok'
            reason = ''
            out_path = str(rel)
            try:
                if fn.suffix.lower() == '.dcm':
                    if dicom_to_png is None:
                        status = 'error'
                        reason = 'pydicom not available to convert DICOM'
                    else:
                        # convert to png next to original
                        png_path = fn.with_suffix('.png')
                        dicom_to_png(str(fn), str(png_path))
                        if fix:
                            fn = png_path
                            out_path = str(fn.relative_to(root))
                try:
                    img = Image.open(fn)
                    img.verify()
                except (UnidentifiedImageError, Exception) as e:
                    status = 'error'
                    reason = f'corrupt: {e}'
                    if fix and fn.suffix.lower() != '.dcm':
                        # try re-open/convert and save
                        try:
                            img = Image.open(fn).convert('RGB')
                            img.save(fn.with_suffix('.png'))
                            status = 'fixed'
                            out_path = str(fn.with_suffix('.png').relative_to(root))
                        except Exception:
                            pass
                # additional checks
                if status == 'ok' and fix:
                    img = Image.open(fn)
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                        img.save(fn.with_suffix('.png'))
                        status = 'fixed'
                        out_path = str(fn.with_suffix('.png').relative_to(root))
            except Exception as e:
                status = 'error'
                reason = str(e)

            rows.append({'path': out_path, 'split': split, 'label': label, 'status': status, 'reason': reason})

    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data-dir', default='data', help='Root data directory')
    p.add_argument('--fix', action='store_true', help='Attempt to fix simple issues (convert DICOM, grayscale to RGB)')
    p.add_argument('--manifest', default='data/manifest.csv', help='Output CSV manifest path')
    args = p.parse_args()

    root = Path(args.data_dir)
    splits = ['train', 'val', 'test']
    all_rows = []
    for s in splits:
        rows = validate_folder(root, s, fix=args.fix)
        all_rows.extend(rows)

    # write manifest
    if all_rows:
        out_path = Path(args.manifest)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['path', 'split', 'label', 'status', 'reason'])
            writer.writeheader()
            for r in all_rows:
                writer.writerow(r)
        print(f"Wrote manifest to {out_path}")
    else:
        print('No images found in dataset structure under', root)

    # summary
    from collections import Counter
    cnt = Counter((r['split'], r['label'], r['status']) for r in all_rows)
    for k, v in sorted(cnt.items()):
        print(f"{k}: {v}")


if __name__ == '__main__':
    main()
