"""PowerPoint's title bar: the coloured band across the top of the window
with AutoSave, Home, Save, Undo and Redo at the left, the presentation's
name in the middle, and Comments, the mode (Editing ▾) and Share at the
right, as kTeX.

It only arranges the window's own actions and menus (it holds no state);
the window keeps the AutoSave switch and the name up to date.

On macOS the native title bar is made transparent (through the
Objective-C runtime, no extra package — as KherveSheet does) so the band
takes its place beside the window's close / minimise / zoom buttons.
On Windows 11 the native caption is painted in the same orange (DWM), so
caption and band read as one strip; elsewhere the band sits under it."""
from __future__ import annotations

import sys

from PySide6.QtCore import QEvent, QObject, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QAbstractButton, QFrame, QHBoxLayout, QLabel, QSizePolicy, QToolButton,
    QWidget,
)

from . import icons

# PowerPoint for Mac's title band (sampled from PowerPoint itself), and the
# light peach of its Share button.
BAND = "#CF785D"
BAND_DARK = "#8A3A24"
SHARE_BG = "#F5DDD3"
_H = 38
_MAC_LIGHTS = 78          # room for the window's close / minimise / zoom


class _Switch(QAbstractButton):
    """The small AutoSave on / off switch."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(QSize(30, 16))
        self.setFocusPolicy(Qt.NoFocus)

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(0.5, 0.5, self.width() - 1, self.height() - 1)
        on = self.isChecked()
        p.setPen(QColor("#ffffff"))
        p.setBrush(QColor("#ffffff") if on else QColor(0, 0, 0, 0))
        p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        d = r.height() - 5
        x = r.right() - d - 2.5 if on else r.left() + 2.5
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(BAND) if on else QColor("#ffffff"))
        p.drawEllipse(QRectF(x, r.top() + 2.5, d, d))
        p.end()


class TitleBar(QWidget):
    """The band. `actions` maps "home", "save", "undo", "redo" and
    "comments" (and, optionally, "export_pdf", "sync" and "search") to
    QActions; `self.mode` is the Editing ▾ pill (corner.ModeButton);
    `share_menu` and `more_menu` are QMenus; `overleaf_menu`, when given,
    is the ▾ beside the Overleaf AutoSync switch, as in kTeX."""

    autosaveToggled = Signal(bool)
    overleafToggled = Signal(bool)

    def __init__(self, actions: dict, share_menu, more_menu,
                 dark: bool = False, parent=None,
                 overleaf_menu=None) -> None:
        super().__init__(parent)
        self.setObjectName("PowerPointTitleBar")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedHeight(_H)
        self.setStyleSheet(f"""
            QWidget#PowerPointTitleBar {{
                background: {BAND_DARK if dark else BAND}; }}
            QWidget#PowerPointTitleBar QLabel {{ color: #ffffff; }}
            QWidget#PowerPointTitleBar QToolButton {{
                border: none; border-radius: 4px; padding: 2px;
                color: #ffffff; background: transparent; }}
            QWidget#PowerPointTitleBar QToolButton:hover {{
                background: rgba(255, 255, 255, 46); }}
            QWidget#PowerPointTitleBar QToolButton:pressed {{
                background: rgba(255, 255, 255, 80); }}
            QWidget#PowerPointTitleBar QToolButton::menu-indicator {{
                image: none; }}
            QWidget#PowerPointTitleBar QToolButton#TitleShare {{
                background: #ffffff; border: 1px solid #ffffff;
                color: #242424; border-radius: 14px;
                padding: 4px 14px 4px 10px; font-weight: 600; }}
            QWidget#PowerPointTitleBar QToolButton#TitleShare:hover {{
                background: {SHARE_BG}; }}
            QWidget#PowerPointTitleBar QToolButton#TitleFeedback {{
                border: 1px solid rgba(255, 255, 255, 170);
                border-radius: 11px; padding: 2px 10px; font-size: 12px; }}
            QWidget#PowerPointTitleBar QToolButton#TitleCoffee {{
                border-radius: 15px; padding: 1px 3px; }}
            QWidget#PowerPointTitleBar QToolButton#TitleSearch {{
                background: rgba(0, 0, 0, 38);
                border: 1.5px solid rgba(255, 255, 255, 150);
                border-radius: 14px; padding: 0; }}
            QWidget#PowerPointTitleBar QToolButton#TitleSearch:hover {{
                background: rgba(255, 255, 255, 60); }}
            QWidget#PowerPointTitleBar QToolButton#TitleMode {{
                border: 1.5px solid rgba(255, 255, 255, 200);
                border-radius: 14px; padding: 3px 13px 3px 9px;
                font-weight: 600; }}
            QLabel#TitleName {{ font-weight: 600; font-size: 13px; }}
            QFrame#TitleSep {{ background: rgba(255, 255, 255, 110); }}
        """)
        h = QHBoxLayout(self)
        h.setContentsMargins(_MAC_LIGHTS if sys.platform == "darwin" else 10,
                             0, 10, 0)
        h.setSpacing(4)

        self.autosave_label = QLabel("AutoSave")
        self.autosave = _Switch()
        self.autosave.toggled.connect(self.autosaveToggled)
        self.autosave.setToolTip(
            "AutoSave: save the presentation a few seconds after each "
            "change (once it has a file)")
        h.addWidget(self.autosave_label)
        h.addWidget(self.autosave)
        h.addSpacing(6)
        for key in ("home", "save", "export_pdf", "export_zip", "undo",
                    "redo"):
            if key in actions:
                h.addWidget(self._icon_button(actions[key]))
        more = QToolButton()
        more.setText("···")
        more.setToolTip("More commands")
        more.setMenu(more_menu)
        more.setPopupMode(QToolButton.InstantPopup)
        more.setFocusPolicy(Qt.NoFocus)
        h.addWidget(more)

        # kTeX's Overleaf AutoSync: a switch, its ▾ (link, how often,
        # set up…) and Sync now.
        self.overleaf = None
        if overleaf_menu is not None:
            sep = QFrame()
            sep.setObjectName("TitleSep")
            sep.setFixedSize(1, 18)
            h.addSpacing(6)
            h.addWidget(sep)
            h.addSpacing(6)
            lab = QLabel("Overleaf")
            lab.setToolTip("Overleaf AutoSync: sync this presentation with "
                           "its Overleaf project every minute")
            self.overleaf = _Switch()
            self.overleaf.setToolTip(lab.toolTip())
            self.overleaf.toggled.connect(self.overleafToggled)
            h.addWidget(lab)
            h.addWidget(self.overleaf)
            drop = QToolButton()
            drop.setText("Off ▾")
            drop.setToolTip("Overleaf: the linked project, how often to "
                            "sync, set up")
            drop.setMenu(overleaf_menu)
            drop.setPopupMode(QToolButton.InstantPopup)
            drop.setFocusPolicy(Qt.NoFocus)
            self.overleaf_state = drop
            h.addWidget(drop)
            if "sync" in actions:
                sync = QToolButton()
                sync.setDefaultAction(actions["sync"])
                sync.setText("Sync")
                sync.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
                sync.setIconSize(QSize(16, 16))
                sync.setFocusPolicy(Qt.NoFocus)
                h.addWidget(sync)

        h.addStretch(1)
        # Centred on the whole window, as in PowerPoint (placed in
        # resizeEvent, not in the layout).
        self.name = QLabel("Presentation", self)
        self.name.setObjectName("TitleName")
        self.name.setAlignment(Qt.AlignCenter)
        self.name.setAttribute(Qt.WA_TransparentForMouseEvents)

        h.addWidget(self._icon_button(actions["comments"]))
        h.addSpacing(4)
        # kTeX's Send feedback and the coffee mug, after Comments.
        from . import version_string
        from .corner import FEEDBACK_EMAIL, send_feedback, show_coffee
        fb = QToolButton()
        fb.setObjectName("TitleFeedback")
        fb.setText("Send feedback")
        fb.setToolTip(f"Email your feedback to {FEEDBACK_EMAIL}")
        fb.setFocusPolicy(Qt.NoFocus)
        fb.clicked.connect(lambda: send_feedback(version_string()))
        h.addWidget(fb)
        cup = QToolButton()
        cup.setObjectName("TitleCoffee")
        cup.setIcon(icons.coffee_icon())
        cup.setIconSize(QSize(26, 26))
        cup.setToolTip("Buy me a coffee: support kSlide (shows a QR code)")
        cup.setFocusPolicy(Qt.NoFocus)
        cup.clicked.connect(lambda: show_coffee(self.window()))
        h.addWidget(cup)
        self.feedback, self.coffee = fb, cup
        h.addSpacing(8)
        # Word's / kTeX's mode menu: Editing, Reviewing, Viewing.
        from .corner import ModeButton
        self.mode = ModeButton()
        h.addWidget(self.mode)
        h.addSpacing(6)
        share = QToolButton()
        share.setObjectName("TitleShare")
        share.setIcon(icons.share_icon())
        share.setText("Share ▾")
        share.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        share.setMenu(share_menu)
        share.setPopupMode(QToolButton.InstantPopup)
        share.setFocusPolicy(Qt.NoFocus)
        share.setToolTip("Share: export the PDF or PowerPoint, or push to "
                         "the Git remote")
        self.share = share
        h.addWidget(share)
        # Search tools: a round button at the far right; it opens kTeX's
        # Search tools box under it (corner.SearchPopup).
        h.addSpacing(8)
        search = QToolButton()
        search.setObjectName("TitleSearch")
        search.setIcon(icons.title_search())
        search.setIconSize(QSize(15, 15))
        search.setFixedSize(28, 28)
        search.setToolTip("Search tools: type what you want to do")
        search.setFocusPolicy(Qt.NoFocus)
        search.clicked.connect(self._open_search)
        self.search = search
        self._ribbon = None
        self._search_popup = None
        h.addWidget(search)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._forward_presses()

    def set_ribbon(self, ribbon) -> None:
        """The ribbon whose buttons Search tools finds."""
        self._ribbon = ribbon

    def _open_search(self) -> None:
        if self._ribbon is None:
            return
        from .corner import SearchPopup
        if self._search_popup is None:
            self._search_popup = SearchPopup(self._ribbon, self.window())
        self._search_popup.open_under(self.search)

    @staticmethod
    def _icon_button(action) -> QToolButton:
        b = QToolButton()
        b.setDefaultAction(action)
        b.setToolButtonStyle(Qt.ToolButtonIconOnly)
        b.setIconSize(QSize(18, 18))
        b.setFocusPolicy(Qt.NoFocus)
        return b

    def set_name(self, text: str) -> None:
        self.name.setText(text)
        self._place_name()

    def resizeEvent(self, ev) -> None:
        super().resizeEvent(ev)
        self._place_name()

    def _place_name(self) -> None:
        w = self.name.sizeHint().width() + 20
        self.name.setGeometry((self.width() - w) // 2, 0, w, self.height())
        self.name.lower()

    # The band replaces the title bar: drag it to move the window,
    # double-click it to zoom. On macOS the window is asked to follow the
    # mouse itself ([NSWindow performWindowDragWithEvent:], as
    # KherveSheet), which keeps the system's snapping and Spaces and works
    # when the window is zoomed too. Elsewhere the system's own move
    # (startSystemMove) is tried, then the window is moved by hand.
    #
    # The old code refused to drag whenever Qt said the window was
    # maximized. On macOS that is NSWindow.isZoomed, which is also YES
    # when the window merely fills the screen's zoom frame (a laptop
    # screen, or after the green button / a double-click on the band) —
    # so in exactly that state no spot of the band moved the window.
    _drag_from = None

    def _forward_presses(self) -> None:
        """Every non-interactive descendant (labels, separators, the name,
        layout containers) hands its presses to the band, so any spot of
        it that is not a control drags the window."""
        self._forwarder = _BandForwarder(self)
        for w in self.findChildren(QWidget):
            if not _is_control(w, self):
                w.installEventFilter(self._forwarder)

    def mousePressEvent(self, ev) -> None:
        if ev.button() != Qt.LeftButton:
            super().mousePressEvent(ev)
            return
        self._drag_from = None
        win = self.window()
        ev.accept()
        if win.isFullScreen():
            return
        if sys.platform == "darwin" and _mac_drag(win):
            return
        wh = win.windowHandle()
        if wh is not None and wh.startSystemMove():
            return
        if not win.isMaximized():
            self._drag_from = (ev.globalPosition().toPoint()
                               - win.frameGeometry().topLeft())

    def mouseMoveEvent(self, ev) -> None:
        if self._drag_from is not None and ev.buttons() & Qt.LeftButton:
            self.window().move(ev.globalPosition().toPoint()
                               - self._drag_from)
            ev.accept()
            return
        super().mouseMoveEvent(ev)

    def mouseReleaseEvent(self, ev) -> None:
        self._drag_from = None
        super().mouseReleaseEvent(ev)

    def mouseDoubleClickEvent(self, ev) -> None:
        if ev.button() != Qt.LeftButton:
            return
        win = self.window()
        if win.isFullScreen():
            return
        if win.isMaximized():
            win.showNormal()
        else:
            win.showMaximized()

    def set_overleaf(self, on: bool, linked: bool = True) -> None:
        """The Overleaf AutoSync switch and its On / Off label."""
        if self.overleaf is None:
            return
        self.overleaf.blockSignals(True)
        self.overleaf.setChecked(on)
        self.overleaf.blockSignals(False)
        self.overleaf.update()
        self.overleaf_state.setText(("On" if on else "Off") + " ▾")

    def set_autosave(self, on: bool) -> None:
        self.autosave.blockSignals(True)
        self.autosave.setChecked(on)
        self.autosave.blockSignals(False)
        self.autosave.update()


def _is_control(w, bar) -> bool:
    """Whether `w` (a descendant of the band) is, or sits inside, a
    button or another control that must keep its own clicks."""
    while w is not None and w is not bar:
        if isinstance(w, QAbstractButton) or type(w).__name__ in (
                "QComboBox", "QLineEdit", "QSlider"):
            return True
        w = w.parentWidget()
    return False


class _BandForwarder(QObject):
    """Sends the presses of the band's empty children to the band."""

    _HANDLERS = {QEvent.MouseButtonPress: "mousePressEvent",
                 QEvent.MouseMove: "mouseMoveEvent",
                 QEvent.MouseButtonRelease: "mouseReleaseEvent",
                 QEvent.MouseButtonDblClick: "mouseDoubleClickEvent"}

    def __init__(self, bar) -> None:
        super().__init__(bar)
        self._bar = bar

    def eventFilter(self, obj, ev) -> bool:
        name = self._HANDLERS.get(ev.type())
        if name is None or not obj.isWidgetType():
            return False
        if ev.type() == QEvent.MouseMove and self._bar._drag_from is None:
            return False
        getattr(self._bar, name)(ev)      # the band reads global positions
        return True


def _mac_drag(win) -> bool:
    """macOS: start the native window drag for the mouse-down being
    handled ([NSWindow performWindowDragWithEvent:], as KherveSheet).
    False if it could not (not Cocoa, or the current event is no left
    mouse-down)."""
    from PySide6.QtGui import QGuiApplication
    if QGuiApplication.platformName() != "cocoa":
        return False
    try:
        import ctypes
        import ctypes.util
        objc = ctypes.cdll.LoadLibrary(ctypes.util.find_library("objc"))
        objc.objc_getClass.restype = ctypes.c_void_p
        objc.objc_getClass.argtypes = [ctypes.c_char_p]
        objc.sel_registerName.restype = ctypes.c_void_p
        objc.sel_registerName.argtypes = [ctypes.c_char_p]
        send = ctypes.cast(objc.objc_msgSend, ctypes.c_void_p).value

        def fn(res, *args):
            return ctypes.CFUNCTYPE(res, ctypes.c_void_p, ctypes.c_void_p,
                                    *args)(send)

        def sel(n):
            return objc.sel_registerName(n.encode())

        view = ctypes.c_void_p(int(win.winId()))
        window = fn(ctypes.c_void_p)(view, sel("window"))
        app = fn(ctypes.c_void_p)(objc.objc_getClass(b"NSApplication"),
                                  sel("sharedApplication"))
        event = fn(ctypes.c_void_p)(app, sel("currentEvent"))
        if not window or not event:
            return False
        if fn(ctypes.c_ulong)(event, sel("type")) != 1:  # LeftMouseDown
            return False
        fn(None, ctypes.c_void_p)(window, sel("performWindowDragWithEvent:"),
                                  event)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------
# macOS: the band in place of the native title bar (from KherveSheet)
# ---------------------------------------------------------------------

def merge_into_title_bar(win, dark: bool = False) -> None:
    """Make the band the window's title bar. macOS: the band replaces
    the native bar, beside the close / minimise / zoom buttons. Windows
    11: the native caption is painted in the band's colour, so caption
    and band read as one orange strip. Applied after the window is shown
    (earlier AppKit keeps the bar opaque) and again whenever it is shown
    or changes state; a window never shown (the tests) is not touched."""
    if sys.platform not in ("darwin", "win32"):
        return
    win._title_merge_dark = dark
    win._title_merge_wanted = True
    _qt_expand(win, True)
    if getattr(win, "_title_hook", None) is None:
        win._title_hook = _ShowHook(win)
        win.installEventFilter(win._title_hook)
    if win.isVisible():
        QTimer.singleShot(0, lambda: _merge_if_alive(win))


def _qt_expand(win, on: bool) -> None:
    """macOS: Qt's own full-size-content window (the contents go up under
    the title bar, beside the window buttons) with no title-bar
    background. Qt keeps these itself — a style mask set behind Qt's
    back is reset by Qt as soon as it next updates the window (a new
    title, a state change), which undid the merge in the real app."""
    from PySide6.QtGui import QGuiApplication
    if sys.platform != "darwin" or QGuiApplication.platformName() != "cocoa":
        return
    hints = [getattr(Qt.WindowType, n, None) for n in
             ("ExpandedClientAreaHint", "NoTitleBarBackgroundHint")]
    hints = [h for h in hints if h is not None]
    if not hints or all(bool(win.windowFlags() & h) == on for h in hints):
        return
    visible = win.isVisible()
    for h in hints:
        win.setWindowFlag(h, on)          # hides a shown window …
    if visible:
        win.show()                        # … so show it again
    win.setAttribute(Qt.WA_ContentsMarginsRespectsSafeArea, not on)
    cw = win.centralWidget()
    if cw is not None:
        cw.setAttribute(Qt.WA_ContentsMarginsRespectsSafeArea, not on)


def unmerge_title_bar(win) -> None:
    """Back to the plain native title bar (the classic toolbars)."""
    win._title_merge_wanted = False
    _qt_expand(win, False)
    from PySide6.QtGui import QGuiApplication
    if not win.isVisible():
        return
    if (sys.platform == "darwin"
            and QGuiApplication.platformName() == "cocoa"
            and getattr(win, "_title_merged", False)):
        _mac_title(win, False, False)
    elif sys.platform == "win32" and QGuiApplication.platformName() == "windows":
        _win_caption(win, None)


class _ShowHook(QObject):
    def eventFilter(self, obj, ev):
        if (ev.type() in (QEvent.Show, QEvent.WindowStateChange)
                and obj.isWindow()
                and getattr(obj, "_title_merge_wanted", False)):
            QTimer.singleShot(0, lambda: _merge_if_alive(obj))
        return False


def _merge_if_alive(win) -> None:
    from PySide6.QtGui import QGuiApplication
    try:
        import shiboken6
        if not shiboken6.isValid(win):
            return
    except ImportError:
        pass
    if not win.isVisible() or not getattr(win, "_title_merge_wanted", False):
        return
    bar = getattr(win, "_title_bar", None)
    if bar is None or not bar.isVisibleTo(win):
        return
    dark = getattr(win, "_title_merge_dark", False)
    platform = QGuiApplication.platformName()
    if platform == "cocoa":
        _mac_title(win, True, dark)
    elif platform == "windows":
        _win_caption(win, BAND_DARK if dark else BAND)


def _win_caption(win, colour: str | None) -> None:
    """Windows 11: paint the native caption in `colour` with white text
    (DWMWA_CAPTION_COLOR / DWMWA_TEXT_COLOR); None gives the system's
    own back. Older Windows ignores it and keeps its usual caption."""
    try:
        import ctypes
        from ctypes import wintypes
        dwm = ctypes.windll.dwmapi
        hwnd = wintypes.HWND(int(win.winId()))

        def colorref(hex_color: str | None) -> int:
            if hex_color is None:
                return 0xFFFFFFFF                  # DWMWA_COLOR_DEFAULT
            c = QColor(hex_color)
            return c.red() | (c.green() << 8) | (c.blue() << 16)

        for attr, value in ((35, colorref(colour)),          # caption
                            (36, colorref("#FFFFFF" if colour else None)),
                            (34, colorref(colour))):         # border
            v = wintypes.DWORD(value)
            dwm.DwmSetWindowAttribute(hwnd, wintypes.DWORD(attr),
                                      ctypes.byref(v), ctypes.sizeof(v))
    except Exception:                     # never block start-up on this
        pass


def _mac_title(win, merged: bool, dark: bool) -> None:
    """Transparent, title-less native bar with the content beneath it
    and the window background in the band's colour — or back."""
    from PySide6.QtGui import QGuiApplication
    if QGuiApplication.platformName() != "cocoa":
        return                       # offscreen / tests: no NSView
    win._title_merged = merged
    _qt_expand(win, merged)
    try:
        import ctypes
        import ctypes.util
        objc = ctypes.cdll.LoadLibrary(ctypes.util.find_library("objc"))
        objc.objc_getClass.restype = ctypes.c_void_p
        objc.objc_getClass.argtypes = [ctypes.c_char_p]
        objc.sel_registerName.restype = ctypes.c_void_p
        objc.sel_registerName.argtypes = [ctypes.c_char_p]
        send = ctypes.cast(objc.objc_msgSend, ctypes.c_void_p).value

        def fn(res, *args):
            return ctypes.CFUNCTYPE(res, ctypes.c_void_p, ctypes.c_void_p,
                                    *args)(send)

        def sel(n):
            return objc.sel_registerName(n.encode())

        view = ctypes.c_void_p(int(win.winId()))
        window = fn(ctypes.c_void_p)(view, sel("window"))
        if not window:
            return
        fn(None, ctypes.c_bool)(window,
                                sel("setTitlebarAppearsTransparent:"), merged)
        fn(None, ctypes.c_long)(window, sel("setTitleVisibility:"),
                                1 if merged else 0)
        # Older Qt without ExpandedClientAreaHint: set the full-size
        # content view directly (Qt may reset it; re-applied on changes).
        if not hasattr(Qt.WindowType, "ExpandedClientAreaHint"):
            mask = fn(ctypes.c_ulong)(window, sel("styleMask"))
            full = 1 << 15
            fn(None, ctypes.c_ulong)(window, sel("setStyleMask:"),
                                     (mask | full) if merged
                                     else (mask & ~full))
        if merged:
            c = QColor(BAND_DARK if dark else BAND)
            ns_color = fn(ctypes.c_void_p, ctypes.c_double, ctypes.c_double,
                          ctypes.c_double, ctypes.c_double)(
                objc.objc_getClass(b"NSColor"),
                sel("colorWithSRGBRed:green:blue:alpha:"),
                c.redF(), c.greenF(), c.blueF(), 1.0)
            fn(None, ctypes.c_void_p)(window, sel("setBackgroundColor:"),
                                      ns_color)
    except Exception:                    # never block start-up on this
        pass
