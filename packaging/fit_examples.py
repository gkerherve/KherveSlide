"""Make every example presentation's text boxes tall enough for their text.

Compiles each example, reads where TeX put each box's lines
(kherveslide.text_check) and writes, for each box whose text runs out of
its bottom, the height that holds it to kherveslide/examples_fit.json.
build_example applies those heights. Re-run after changing an example:

    .venv/bin/python packaging/fit_examples.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main() -> None:
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])  # noqa: F841
    from kherveslide import examples, text_check
    from kherveslide.model import SlideText
    from kherveslide.serializer import serialize_deck
    out_file = ROOT / "kherveslide" / "examples_fit.json"
    out_file.write_text("{}\n")          # measure the unfitted examples
    tect = str(ROOT / "build" / "tectonic" / "tectonic")
    fits: dict = {}
    for name in examples.example_names():
        with tempfile.TemporaryDirectory() as tmp:
            d = examples.build_example(name, Path(tmp))
            tex = Path(tmp) / "m.tex"
            tex.write_text(serialize_deck(d), encoding="utf-8")
            subprocess.run([tect, "-X", "compile", "--only-cached",
                            str(tex)], capture_output=True, cwd=tmp)
            pdf = tex.with_suffix(".pdf")
            if not pdf.exists():
                print("could not compile", name)
                continue
            page = 0
            for si, s in enumerate(d.slides):
                if s.hidden:
                    continue
                boxes = [(oi, (o.x, o.y, o.w, o.h), o.text)
                         for oi, o in enumerate(s.objects)
                         if isinstance(o, SlideText) and o.text]
                checks = text_check.assign(
                    text_check.page_lines(pdf, page), boxes)
                for oi, rect, _t in boxes:
                    c = checks[oi]
                    if text_check.overflows(c, rect):
                        o = s.objects[oi]
                        # last baseline + a descender's room (0.3 em)
                        desc = o.font_pt * 0.3 / 256.0
                        h = round(c.bottom + desc - o.y + 0.01, 3)
                        fits.setdefault(name, {}).setdefault(
                            str(si), {})[str(oi)] = h
                        print(f"{name} · slide {si + 1}: "
                              f"{o.h:.3f} → {h:.3f}")
                page += 1
    out_file.write_text(json.dumps(fits, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
