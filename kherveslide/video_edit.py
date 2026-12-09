"""PowerPoint's Trim Video window: where the video starts and ends, with
a preview. It only changes the SlideVideo's trim fields — the file is
never re-encoded; the players honour the trim as they play. (Crop is done
on the slide itself, and the start / end markers are also on the video's
bar.)"""
from __future__ import annotations

import os

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QDoubleSpinBox,
                               QFormLayout, QHBoxLayout, QLabel,
                               QPushButton, QSlider, QVBoxLayout)



def _clock(sec: float) -> str:
    m, s = divmod(max(0.0, sec), 60)
    return f"{int(m)}:{s:05.2f}"


class TrimDialog(QDialog):
    """Trim Video: drag the green start and red end handles (or type the
    times); Play plays the trimmed part in the preview."""

    def __init__(self, video, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Trim Video")
        self.resize(640, 480)
        self.video = video
        lay = QVBoxLayout(self)
        self.duration = 0.0
        self.player = None
        self.preview = None
        try:
            from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
            from PySide6.QtMultimediaWidgets import QVideoWidget
            self.preview = QVideoWidget(self)
            self.preview.setMinimumHeight(260)
            self.player = QMediaPlayer(self)
            self._audio = QAudioOutput(self)
            self.player.setAudioOutput(self._audio)
            self.player.setVideoOutput(self.preview)
            self.player.durationChanged.connect(self._got_duration)
            self.player.positionChanged.connect(self._at)
            if video.path and os.path.isfile(video.path):
                self.player.setSource(QUrl.fromLocalFile(
                    os.path.abspath(video.path)))
            lay.addWidget(self.preview, 1)
        except Exception:
            lay.addWidget(QLabel("The preview needs Qt Multimedia."))
        self.now = QLabel("0:00.00")
        self.now.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.now)
        self.start_sl = QSlider(Qt.Horizontal)
        self.end_sl = QSlider(Qt.Horizontal)
        for sl, colour in ((self.start_sl, "#2E9E44"),
                           (self.end_sl, "#C0392B")):
            sl.setRange(0, 0)
            sl.setStyleSheet(
                "QSlider::handle:horizontal { background: %s; width: 12px;"
                " margin: -6px 0; border-radius: 3px; }" % colour)
        form = QFormLayout()
        self.start_sp = QDoubleSpinBox()
        self.end_sp = QDoubleSpinBox()
        for sp in (self.start_sp, self.end_sp):
            sp.setDecimals(2)
            sp.setSuffix(" s")
            sp.setSingleStep(0.1)
            sp.setRange(0, 24 * 3600)
        row = QHBoxLayout()
        row.addWidget(self.start_sl, 1)
        row.addWidget(self.start_sp)
        form.addRow("Start time", row)
        row = QHBoxLayout()
        row.addWidget(self.end_sl, 1)
        row.addWidget(self.end_sp)
        form.addRow("End time", row)
        lay.addLayout(form)
        self.start_sp.setValue(video.trim_start)
        self.end_sp.setValue(video.trim_end)
        self.start_sl.valueChanged.connect(
            lambda v: self._set("start", v / 100, from_slider=True))
        self.end_sl.valueChanged.connect(
            lambda v: self._set("end", v / 100, from_slider=True))
        self.start_sp.valueChanged.connect(lambda v: self._set("start", v))
        self.end_sp.valueChanged.connect(lambda v: self._set("end", v))
        bottom = QHBoxLayout()
        self.play_btn = QPushButton("▶  Play")
        self.play_btn.clicked.connect(self._play)
        self.play_btn.setEnabled(self.player is not None)
        bottom.addWidget(self.play_btn)
        reset = QPushButton("Reset")
        reset.setToolTip("Play the whole video again")
        reset.clicked.connect(self._reset)
        bottom.addWidget(reset)
        bottom.addStretch(1)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        bottom.addWidget(box)
        lay.addLayout(bottom)
        if self.player is not None:
            self.player.play()          # load it; pause on the first frame
            QTimer.singleShot(150, self.player.pause)

    # ── values ──────────────────────────────────────────────────────
    def times(self) -> tuple[float, float]:
        """(trim_start, trim_end) in seconds; end 0 = to the end."""
        s, e = self.start_sp.value(), self.end_sp.value()
        if self.duration and e >= self.duration - 0.01:
            e = 0.0
        if e and e <= s:
            e = 0.0
        return round(s, 2), round(e, 2)

    def _got_duration(self, ms: int) -> None:
        self.duration = ms / 1000
        n = int(ms // 10)
        for sl in (self.start_sl, self.end_sl):
            sl.blockSignals(True)
            sl.setRange(0, n)
            sl.blockSignals(False)
        for sp in (self.start_sp, self.end_sp):
            sp.setMaximum(self.duration)
        if not self.end_sp.value():
            self.end_sp.setValue(self.duration)
        self._sync_sliders()
        if self.start_sp.value():
            self.player.setPosition(int(self.start_sp.value() * 1000))

    def _sync_sliders(self) -> None:
        for sl, sp in ((self.start_sl, self.start_sp),
                       (self.end_sl, self.end_sp)):
            sl.blockSignals(True)
            sl.setValue(int(sp.value() * 100))
            sl.blockSignals(False)

    def _set(self, which: str, sec: float, from_slider=False) -> None:
        sp = self.start_sp if which == "start" else self.end_sp
        if which == "start" and self.end_sp.value() and \
                sec > self.end_sp.value() - 0.1:
            sec = max(0.0, self.end_sp.value() - 0.1)
        if which == "end" and sec < self.start_sp.value() + 0.1:
            sec = self.start_sp.value() + 0.1
        sp.blockSignals(True)
        sp.setValue(sec)
        sp.blockSignals(False)
        self._sync_sliders()
        if self.player is not None:
            self.player.pause()
            self.player.setPosition(int(sec * 1000))

    def _reset(self) -> None:
        self.start_sp.setValue(0.0)
        self.end_sp.setValue(self.duration)

    def _play(self) -> None:
        from PySide6.QtMultimedia import QMediaPlayer
        p = self.player
        if p.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            p.pause()
            self.play_btn.setText("▶  Play")
            return
        pos = p.position() / 1000
        s, e = self.start_sp.value(), self.end_sp.value()
        if pos < s or (e and pos >= e - 0.05):
            p.setPosition(int(s * 1000))
        p.play()
        self.play_btn.setText("❚❚  Pause")

    def _at(self, ms: int) -> None:
        self.now.setText(_clock(ms / 1000))
        e = self.end_sp.value()
        if e and ms / 1000 >= e and self.player is not None:
            self.player.pause()
            self.play_btn.setText("▶  Play")

    def done(self, r) -> None:
        if self.player is not None:
            self.player.stop()
        super().done(r)
