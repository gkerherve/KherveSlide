"""Arrows in the flowchart builder can be dragged from box to box."""
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication


def _drag(app, v, a, b):
    QTest.mousePress(v.viewport(), Qt.LeftButton, Qt.NoModifier, a)
    QTest.mouseMove(v.viewport(), b)
    QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, b)
    app.processEvents()


def test_drag_arrow_between_boxes():
    app = QApplication.instance() or QApplication([])
    from kherveslide.flowchart_builder import FlowchartBuilderDialog
    d = FlowchartBuilderDialog()
    d.resize(1200, 800)
    d.show()
    app.processEvents()
    ids = [n.id for n in d.fc.nodes]
    v = d.view

    def centre(nid):
        return v.mapFromScene(d._items[nid].sceneBoundingRect().center())

    def rim(nid):
        r = d._items[nid].sceneBoundingRect()
        return v.mapFromScene(r.center().x(), r.top() + 3)
    # With the Arrow tool: press on one box, release on another.
    d._tool_buttons["end"].setChecked(True)
    _drag(app, v, centre(ids[0]), centre(ids[-1]))
    assert any(e.src == ids[0] and e.dst == ids[-1] for e in d.fc.edges)
    d._tool_buttons["end"].setChecked(False)
    # Without the tool: pull an arrow off a box's rim.
    _drag(app, v, rim(ids[-1]), centre(ids[0]))
    assert any(e.src == ids[-1] and e.dst == ids[0] for e in d.fc.edges)
    d.close()
