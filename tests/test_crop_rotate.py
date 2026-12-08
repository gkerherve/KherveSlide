"""Rotate and crop on the slide itself, as PowerPoint (no window)."""
import os

import pytest

pytest.importorskip("PySide6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication, QGraphicsScene  # noqa: E402


@pytest.fixture
def pic(tmp_path):
    QApplication.instance() or QApplication([])
    from kherveslide.canvas import PictureBoxItem
    from kherveslide.model import SlidePicture
    img = QImage(200, 100, QImage.Format_RGB32)
    img.fill(QColor("red"))
    path = tmp_path / "p.png"
    img.save(str(path))
    o = SlidePicture(x=0.1, y=0.1, w=0.4, h=0.4, path=str(path),
                     locked=False)
    it = PictureBoxItem(o, 1000, 500)
    sc = QGraphicsScene()
    sc.addItem(it)
    it.setSelected(True)
    return it, sc


def test_snap_angle():
    from kherveslide.canvas import snap_angle
    assert snap_angle(2.0) == 0.0
    assert snap_angle(88.6) == 90.0
    assert snap_angle(47.3) == 47.0
    assert snap_angle(47.3, fine=True) == 45.0
    assert snap_angle(270.0) == -90.0
    assert snap_angle(-180.0) == 180.0


def test_rotate_handle_turns_the_picture(pic):
    it, _ = pic
    h = it._rot_handle()
    assert h is not None and h.y() < 0
    assert it._on_rot_handle(h)
    it._rotating = True
    c = it.mapToScene(it._rect.center())

    class Ev:
        def __init__(self, p):
            self._p = p

        def scenePos(self):
            return self._p

        def modifiers(self):
            return Qt.NoModifier

        def accept(self):
            pass
    it.mouseMoveEvent(Ev(c + QPointF(100, 0)))     # to the right: 90°
    assert it.obj.rotation == 90.0
    got = []
    it.geometryChanged.connect(lambda: got.append(1))
    it.mouseReleaseEvent(Ev(c))
    assert got and not it._rotating


def test_crop_in_place_and_cancel(pic):
    from kherveslide.canvas import L, BR
    it, _ = pic
    assert it.start_crop() and it.in_crop()
    assert it._rot_handle() is None          # no turning while cropping
    x0 = it.pos().x()
    right = x0 + it._rect.width()
    it._crop_handle = L
    it._crop_drag(QPointF(x0 + it._rect.width() / 4, 0))
    assert it.obj.crop_l == pytest.approx(0.25, abs=1e-3)
    it._crop_handle = BR
    it._crop_drag(QPointF(right + 500, 10 ** 6))   # clamped to the picture
    assert it.obj.crop_r == 0.0 and it.obj.crop_b == 0.0
    it.finish_crop(keep=False)                     # Escape
    assert not it.in_crop() and it.obj.crop_l == 0.0
    assert it.pos().x() == pytest.approx(x0)


def test_crop_kept_on_deselect(pic):
    from kherveslide.canvas import T
    it, _ = pic
    it.start_crop()
    it._crop_handle = T
    it._crop_drag(QPointF(0, it.pos().y() + it._rect.height() / 2))
    it.setSelected(False)                          # a click elsewhere
    assert not it.in_crop()
    assert it.obj.crop_t == pytest.approx(0.5, abs=1e-3)
    assert it.obj.h == pytest.approx(0.2, abs=1e-3)
    # Cropped again later, the whole picture is found back.
    it.setSelected(True)
    it.start_crop()
    assert it._crop["full"].height() == pytest.approx(200, abs=1)
