"""Entry point for the make.fun news-image-20261125 entry (b103, NUMBERS).

Stdlib only: copies the pre-rendered entry.png into MAKEFUN_OUTPUT_DIR.
The image itself is rendered at build time by gen.py (Pillow), so the
grader -- which runs with the standard library only -- just copies a file.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    # The copy is byte-identical to the rendered file: the grader's
    # output hash must match entry.png's sha256 exactly.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote", dst, "(1024x1024, 50 stories)")


if __name__ == "__main__":
    main()
