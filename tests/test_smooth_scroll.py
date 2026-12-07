from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import QApplication, QListWidget


def _wheel(w, ang=0, pix=0):
    ev = QWheelEvent(QPointF(5, 5), QPointF(5, 5), QPoint(0, pix),
                     QPoint(0, ang), Qt.NoButton, Qt.NoModifier,
                     Qt.NoScrollPhase, False)
    QApplication.sendEvent(w.viewport(), ev)


def test_wheel_glides_a_fixed_distance():
    qapp = QApplication.instance() or QApplication([])
    from kherveslide.smooth_scroll import NOTCH_PX, install
    lst = QListWidget()
    lst.setVerticalScrollMode(QListWidget.ScrollPerPixel)
    lst.addItems([f"row {i}" for i in range(300)])
    lst.resize(200, 200)
    lst.show()
    qapp.processEvents()
    sm = install(lst)
    bar = lst.verticalScrollBar()
    _wheel(lst, ang=-120)
    _wheel(lst, ang=-120)            # notches in a row add up
    assert sm._target == 2 * NOTCH_PX
    sm._anim.setCurrentTime(sm._anim.duration())
    assert bar.value() == 2 * NOTCH_PX
    _wheel(lst, pix=-15)             # trackpad: one-for-one
    assert bar.value() == 2 * NOTCH_PX + 15
