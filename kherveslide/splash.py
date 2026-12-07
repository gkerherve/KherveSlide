"""Startup splash screen: the Kherve lab robot in kSlide's lecture theatre
(splash.jpg, 1280 x 720, drawn at half size so it stays sharp on a 2x
screen), with a dark strip beneath for what is loading, a progress bar in
the robot's cyan, and the live version — the same robot and strip as
kTeX, kSheet and kCAD."""
from __future__ import annotations

import os

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import (
    QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPixmap,
)
from PySide6.QtWidgets import QApplication, QSplashScreen

PICTURE_H = 360                     # the 16:9 picture, 640 x 360
STRIP_H = 44                        # the strip beneath it
WIDTH, HEIGHT = 640, PICTURE_H + STRIP_H
_PICTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "splash.jpg")
_STRIP = QColor("#160d08")
_EYE = QColor("#6ff3ff")            # the robot's eyes

#: The steps main() reports, in order; the bar advances through them.
STEPS = ("Preparing the LaTeX packages", "Loading the designer", "Building the window",
         "Opening the presentation", "Ready")


def _font(size: float, bold: bool = False) -> QFont:
    font = QFont()
    font.setPixelSize(int(round(size)))
    font.setBold(bold)
    return font


def splash_pixmap(dpr: float = 1.0) -> QPixmap:
    from . import __version__
    pm = QPixmap(int(WIDTH * dpr), int(HEIGHT * dpr))
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(0, 0, WIDTH, HEIGHT), 14, 14)
    p.setClipPath(clip)
    picture = QRectF(0, 0, WIDTH, PICTURE_H)
    image = QPixmap(_PICTURE)
    if image.isNull():
        room = QLinearGradient(picture.topLeft(), picture.bottomRight())
        room.setColorAt(0.0, QColor("#D35230"))
        room.setColorAt(1.0, QColor("#5a1d0c"))
        p.fillRect(picture, room)
        p.setPen(QColor("#ffffff"))
        p.setFont(_font(46, bold=True))
        p.drawText(picture.adjusted(40, 40, 0, 0),
                   Qt.AlignLeft | Qt.AlignTop, "kSlide")
    else:
        p.drawPixmap(picture, image, QRectF(image.rect()))
    p.fillRect(QRectF(0, PICTURE_H, WIDTH, STRIP_H), _STRIP)
    p.setPen(QColor(255, 255, 255, 150))
    p.setFont(_font(12))
    p.drawText(QRectF(300, PICTURE_H + 5, WIDTH - 320, 18),
               Qt.AlignRight | Qt.AlignVCenter, f"kSlide v{__version__}")
    p.setPen(QColor(255, 255, 255, 90))
    p.setFont(_font(10.5))
    p.drawText(QRectF(300, PICTURE_H + 22, WIDTH - 320, 16),
               Qt.AlignRight | Qt.AlignVCenter,
               "© 2026 Gwilherm Kerherve · GPL-3.0")
    p.end()
    return pm


class Splash(QSplashScreen):
    """The start-up picture plus a status line and a progress bar."""

    def __init__(self):
        screen = QApplication.primaryScreen()
        ratio = screen.devicePixelRatio() if screen is not None else 1.0
        super().__init__(splash_pixmap(max(1.0, ratio)),
                         Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.step_text = STEPS[0]
        self.fraction = 0.0

    def step(self, text: str) -> None:
        self.step_text = text
        if text in STEPS:
            self.fraction = STEPS.index(text) / (len(STEPS) - 1)
        self.repaint()
        QApplication.processEvents()

    def drawContents(self, p: QPainter) -> None:
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor(255, 255, 255, 215))
        p.setFont(_font(12))
        dots = "" if self.step_text == STEPS[-1] else "…"
        p.drawText(QRectF(20, PICTURE_H + 5, 280, 18),
                   Qt.AlignLeft | Qt.AlignVCenter, self.step_text + dots)
        bar = QRectF(20, PICTURE_H + 28, 260, 4)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 35))
        p.drawRoundedRect(bar, 2, 2)
        if self.fraction > 0:
            p.setBrush(_EYE)
            p.drawRoundedRect(QRectF(bar.x(), bar.y(),
                                     bar.width() * self.fraction,
                                     bar.height()), 2, 2)
