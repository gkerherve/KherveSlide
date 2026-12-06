"""Overleaf in the window, as kTeX has it (KherveTeX-React
src/app/actions/overleaf.ts, ui/TitleBar.tsx, ui/dialogs/OverleafDialog.tsx):

- Set up Overleaf: the Git token of your Overleaf account, once for every
  presentation (kept in the system's keychain when there is one).
- Link to an Overleaf project: this presentation's project (each has its
  own, remembered beside its file).
- Sync with Overleaf (the title bar's Sync, Compile ▸ Overleaf): saves,
  brings in what co-authors changed there, sends what you changed, and
  says which in the status bar.
- Overleaf AutoSync (the title bar's switch): the same every minute (or
  2 / 5 / 10), for this presentation only.
- Send to / Get changes from Overleaf, Open in Overleaf.
- Free Overleaf plan: Download for Overleaf (.zip) and Get changes from an
  Overleaf .zip.

The git work runs on a worker thread; the status bar counts the seconds.
Every change that comes in goes through the window's normal change path,
so Ctrl+Z takes it back.
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from pathlib import Path

from PySide6.QtCore import QSettings, QStandardPaths, Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
    QLabel, QLineEdit, QMenu, QMessageBox, QVBoxLayout,
)

from . import overleaf as ol
from .model import deck_from_json, deck_to_json

SYNC_MINUTES = (1, 2, 5, 10)
_KEYCHAIN = "kSlide Overleaf"
_TOKEN_KEY = "overleaf-git-token"


def _settings() -> QSettings:
    return QSettings("kherveDOC", "KherveSlide")


# ------------------------------------------------------------ the token
# One per Overleaf account: the system keychain when there is one (the
# keyring package, or macOS's security tool), else this run only.

_token = ""


def _secret_get() -> str:
    try:
        import keyring
        return keyring.get_password(_KEYCHAIN, _TOKEN_KEY) or ""
    except Exception:       # noqa: BLE001 — no keyring package / backend
        pass
    if sys.platform == "darwin" and shutil.which("security"):
        r = subprocess.run(["security", "find-generic-password", "-s",
                            _KEYCHAIN, "-a", _TOKEN_KEY, "-w"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout.strip()
    return ""


def _secret_set(token: str) -> bool:
    try:
        import keyring
        if token:
            keyring.set_password(_KEYCHAIN, _TOKEN_KEY, token)
        else:
            try:
                keyring.delete_password(_KEYCHAIN, _TOKEN_KEY)
            except Exception:   # noqa: BLE001
                pass
        return True
    except Exception:       # noqa: BLE001
        pass
    if sys.platform == "darwin" and shutil.which("security"):
        if not token:
            subprocess.run(["security", "delete-generic-password", "-s",
                            _KEYCHAIN, "-a", _TOKEN_KEY],
                           capture_output=True)
            return True
        r = subprocess.run(["security", "add-generic-password", "-U", "-s",
                            _KEYCHAIN, "-a", _TOKEN_KEY, "-w", token],
                           capture_output=True)
        return r.returncode == 0
    return False


def saved_token() -> str:
    global _token
    if not _token:
        _token = _secret_get()
    return _token


# ------------------------------------------------------------- dialogs

def _muted(text: str) -> QLabel:
    lab = QLabel(text)
    lab.setWordWrap(True)
    lab.setTextFormat(Qt.RichText)
    lab.setOpenExternalLinks(True)
    lab.setStyleSheet("color: palette(placeholder-text);")
    return lab


def _token_steps() -> str:
    return (
        "kSlide works with Overleaf through Git, using a token from your "
        "Overleaf account. You set it up once; every presentation then "
        "uses it.<ol>"
        "<li>Sign in to overleaf.com and open Account Settings (Account, "
        f"top right). <a href='{ol.ACCOUNT_SETTINGS}'>Open Overleaf Account "
        "Settings</a></li>"
        "<li>Scroll to Git Integration and click Generate token. Overleaf "
        "shows the token only once.</li>"
        "<li>Copy the token (it starts with olp_) and paste it here.</li>"
        "</ol>")


class SetupDialog(QDialog):
    """Set up Overleaf: the account's Git token."""

    def __init__(self, token: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Set up Overleaf")
        self.setMinimumWidth(540)
        lay = QVBoxLayout(self)
        steps = QLabel(_token_steps())
        steps.setWordWrap(True)
        steps.setTextFormat(Qt.RichText)
        steps.setOpenExternalLinks(True)
        lay.addWidget(steps)
        lay.addWidget(_muted(
            "Git integration needs an Overleaf plan that includes it "
            "(Standard, Professional, or through your university). On a "
            "free plan, use Download for Overleaf (.zip) instead."))
        form = QFormLayout()
        self.edit = QLineEdit(token)
        self.edit.setEchoMode(QLineEdit.Password)
        self.edit.setPlaceholderText("olp_…")
        form.addRow("Git token:", self.edit)
        lay.addLayout(form)
        lay.addWidget(_muted("The token is kept in your system’s keychain, "
                             "for all your presentations."))
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText("Continue")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    def token(self) -> str:
        return self.edit.text().strip()


class LinkDialog(QDialog):
    """Send to / Get from / Link to Overleaf: the project's link."""

    def __init__(self, action: str, link: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"{action} Overleaf")
        self.setMinimumWidth(540)
        lay = QVBoxLayout(self)
        intro = QLabel(
            "Co-authors edit the project on overleaf.com; kSlide sends your "
            "presentation there as beamer LaTeX and brings their changes "
            "back into the slides.<br><br>Open the project on Overleaf and "
            "copy the address from the browser.")
        intro.setWordWrap(True)
        intro.setTextFormat(Qt.RichText)
        lay.addWidget(intro)
        form = QFormLayout()
        self.edit = QLineEdit(link)
        self.edit.setPlaceholderText("https://www.overleaf.com/project/…")
        form.addRow("Project link:", self.edit)
        lay.addLayout(form)
        lay.addWidget(_muted(
            "Each presentation has its own project. The Git token is set "
            "once, in Set up Overleaf."))
        lay.addWidget(_muted(
            "What comes back into the slides: slide titles and the words of "
            "text boxes, and pictures co-authors replace. Other changes "
            "made on Overleaf (new frames, the preamble…) stay in its "
            "History."))
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText(action)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    def link(self) -> str:
        return self.edit.text().strip()


# ------------------------------------------------------------- the sync

class OverleafSync:
    """Overleaf for one window."""

    def __init__(self, win) -> None:
        self.win = win
        self.busy = False
        self.ask_again = ""          # "token" | "link" after a refusal
        self._untitled = uuid.uuid4().hex[:12]
        self._last_look = 0.0
        self._came_in = ""
        self.timer = QTimer(win)
        self.timer.setInterval(60_000)
        self.timer.timeout.connect(self.look)
        self.timer.start()
        # The prompts, replaceable in tests.
        self.ask_token = self._ask_token
        self.ask_link = self._ask_link
        self.question = lambda title, text: QMessageBox.question(
            win, title, text) == QMessageBox.Yes
        self.warning = lambda title, text: QMessageBox.warning(
            win, title, text)

    # ---------------------------------------------------- settings / keys
    def link_key(self) -> str:
        p = self.win.path
        return f"overleaf/{p}" if p else f"overleaf/untitled/{self._untitled}"

    def linked(self) -> str:
        return str(_settings().value(self.link_key(), "") or "")

    def set_link(self, link: str) -> None:
        _settings().setValue(self.link_key(), link)
        self.win._sync_overleaf_ui()

    def auto_on(self) -> bool:
        if not self.linked():
            return False
        return _settings().value(self.link_key() + "#autosync", "off") == "on"

    def set_auto(self, on: bool) -> None:
        _settings().setValue(self.link_key() + "#autosync",
                             "on" if on else "off")
        self.win._sync_overleaf_ui()

    @staticmethod
    def minutes() -> int:
        try:
            return max(1, int(_settings().value("overleaf/sync_minutes", 1)))
        except (TypeError, ValueError):
            return 1

    def set_minutes(self, m: int) -> None:
        _settings().setValue("overleaf/sync_minutes", int(m))
        if not self.auto_on():
            self.toggle_auto()
        self.win._sync_overleaf_ui()

    @staticmethod
    def data_dir() -> Path:
        d = Path(QStandardPaths.writableLocation(
            QStandardPaths.AppLocalDataLocation) or tempfile.gettempdir())
        return d / "overleaf"

    def cache(self, link: str) -> Path:
        return self.data_dir() / ol.cache_key(link)

    def _base_file(self, link: str) -> Path:
        who = str(self.win.path) if self.win.path else self._untitled
        key = hashlib.sha1(f"{link}|{who}".encode()).hexdigest()[:16]
        return self.data_dir() / "bases" / f"{key}.json"

    def load_base(self, link: str) -> ol.Base | None:
        f = self._base_file(link)
        return ol.Base.from_json(f.read_text(encoding="utf-8")) \
            if f.is_file() else None

    def keep_base(self, link: str, base: ol.Base) -> None:
        f = self._base_file(link)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(base.to_json(), encoding="utf-8")

    def src_dir(self) -> Path | None:
        return self.win.path.parent if self.win.path else None

    # --------------------------------------------------------- prompts
    def _ask_token(self, token: str) -> str | None:
        dlg = SetupDialog(token, self.win)
        return dlg.token() if dlg.exec() and dlg.token() else None

    def _ask_link(self, action: str, link: str) -> str | None:
        dlg = LinkDialog(action, link, self.win)
        return dlg.link() if dlg.exec() and dlg.link() else None

    def set_token(self, token: str) -> None:
        global _token
        _token = token.strip()
        if self.ask_again == "token":
            self.ask_again = ""
        if not _secret_set(_token):
            self.status("The token could not be kept in a keychain: it is "
                        "kept until you quit.", 8000)

    def link_and_token(self, action: str, pick: bool = False
                       ) -> tuple[str, str] | None:
        """The project and token, asked for the first time (or after
        Overleaf refused one, or when *pick* says so)."""
        token = saved_token()
        if not token or self.ask_again == "token":
            answer = self.ask_token(token)
            if answer is None:
                return None
            self.set_token(answer)
            token = answer
        link = self.linked()
        if not link or pick or self.ask_again == "link":
            answer = self.ask_link(action, link)
            if answer is None:
                return None
            try:
                ol.git_url(answer)
            except ol.OverleafError as exc:
                self.warning(f"{action} Overleaf", str(exc))
                return None
            link = answer
            self.set_link(link)
        self.ask_again = ""
        return link, token

    # ------------------------------------------------------- running
    def status(self, text: str, ms: int = 0) -> None:
        self.win.statusBar().showMessage(text, ms)

    def run(self, title: str, fn):
        """Run *fn* (git, files) off the UI thread; the status bar counts
        the seconds. Returns its result or raises its exception."""
        box: dict = {}

        def work():
            try:
                box["r"] = fn()
            except BaseException as exc:   # noqa: BLE001 — re-raised below
                box["e"] = exc
        t = threading.Thread(target=work, daemon=True)
        start = time.monotonic()
        t.start()
        while t.is_alive():
            secs = int(time.monotonic() - start)
            self.status(f"{title}… {secs} s")
            QApplication.processEvents()
            t.join(0.05)
        if "e" in box:
            raise box["e"]
        return box.get("r")

    # --------------------------------------------------- bringing in
    def _bring_in(self, link: str, folder: Path, their_tex: str,
                  base: ol.Base) -> tuple[bool, list[str]]:
        """Their changes into the open presentation. (came in, what could
        not be read back)."""
        reading = ol.read_changes(base, their_tex)
        project = ol.project_for(self.win.deck, self.src_dir())
        pics = ol.bring_pictures(base, folder, project)
        merged = ol.merge_into(self.win.deck, base, reading)
        if merged.applied or pics:
            who = ol.authors_since(folder, base.commit)
            names = ", ".join(who) if who else "A co-author"
            parts = []
            if merged.applied:
                parts.append(f"{merged.applied} text change"
                             + ("s" if merged.applied > 1 else ""))
            if pics:
                parts.append(f"{pics} picture" + ("s" if pics > 1 else ""))
            self._came_in = f"{names}: " + ", ".join(parts)
            if merged.clashes:
                self._came_in += (f" ({merged.clashes} you both changed: "
                                  "theirs kept, Ctrl+Z brings yours back)")
            self.win._reload_all()
            self.win._refresh_latex()
        return bool(merged.applied or pics), reading.other

    def _take_theirs(self, link: str, folder: Path, main: Path,
                     why: str) -> bool:
        deck = ol.kslide_in(folder, main)
        if deck is None:
            self.warning(
                "Get from Overleaf",
                "This Overleaf project was not sent from kSlide (it has no "
                f"{main.stem}.kslide beside {main.name}), so its slides "
                "cannot be read back. Send this presentation to it to start "
                "working together.")
            return False
        if not self.question("Get from Overleaf", why):
            return False
        # The pictures come beside the presentation (a folder of its own
        # until it is saved).
        dest = self.src_dir() or (Path(tempfile.gettempdir())
                                  / "kherveslide_overleaf"
                                  / ol.cache_key(link))
        for obj in ol._all_objects(deck):
            for attr in ol._media_fields(obj):
                rel = getattr(obj, attr, "")
                if not rel or ".." in rel or Path(rel).is_absolute():
                    continue
                src = folder / rel
                if src.is_file():
                    target = dest / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, target)
                    side = src.with_name(src.stem + ".ktex.json")
                    if side.is_file():
                        shutil.copyfile(side, target.with_name(side.name))
                    if self.src_dir() is None:
                        setattr(obj, attr, str(target))
        tex = ol.read_text(main)
        self.win.deck = deck
        self.win.current = 0
        self.win._reload_all()
        self.win._refresh_latex()
        project = ol.project_for(deck, self.src_dir() or dest)
        self.keep_base(link, ol.Base(
            tex, deck_from_json(deck_to_json(
                ol.project_for(deck, self.src_dir() or dest).deck)),
            {rel: ol._sha(p) for rel, p in project.files.items()},
            ol.head_commit(folder)))
        self.status("The Overleaf version: save it to keep it.", 8000)
        return True

    # ---------------------------------------------------------- send
    def send(self, auto: bool = False) -> str:
        """Send: their changes come in first (never written over), then
        yours go. "sent", "same", or "" when nothing went."""
        if self.busy:
            self.status("Overleaf is busy: one moment…", 3000)
            return ""
        ask = self.link_and_token("Send to")
        if ask is None:
            return ""
        link, token = ask
        title = f"Send to Overleaf {ol.project_label(link)}"
        self.busy = True
        try:
            overwrite = False
            for attempt in range(3):
                folder = self.run(title, lambda: ol.open_project(
                    link, token, self.cache(link)))
                main = ol.main_tex(folder)
                base = self.load_base(link)
                their = ol.read_text(main) if main else ""
                if main and base and not overwrite and (
                        their != base.tex
                        or ol.changed_pictures(base, folder)):
                    _came, other = self._bring_in(link, folder, their, base)
                    if other:
                        what = "; ".join(dict.fromkeys(other))
                        if auto:
                            self.status(
                                "Overleaf AutoSync held: co-authors changed "
                                f"{what} on Overleaf, which kSlide cannot "
                                "put into the slides. Sync by hand to "
                                "decide.", 0)
                            return ""
                        if not self.question(
                                "Send to Overleaf",
                                f"Co-authors changed {what} on Overleaf. "
                                "kSlide cannot put that into the slides, so "
                                "sending writes over it (Overleaf keeps it "
                                "in its History).\n\nSend anyway?"):
                            self.status("Not sent.", 4000)
                            return ""
                        overwrite = True
                elif main and not base and not overwrite \
                        and their.strip() and not ol.is_starter(their):
                    if auto:
                        self.status("Overleaf AutoSync held: the project "
                                    "has its own .tex. Sync by hand.", 0)
                        return ""
                    if not self.question(
                            "Send to Overleaf",
                            f"The Overleaf project already has its own "
                            f"{main.name}, which was not sent from this "
                            "presentation.\n\nSend this presentation over "
                            "it? Overleaf keeps the old one in its "
                            "History.\n\nTo start from the Overleaf version "
                            "instead, choose No, then Get changes from "
                            "Overleaf."):
                        return ""
                    overwrite = True
                project = ol.project_for(self.win.deck, self.src_dir())
                stem = main.stem if main else "main"
                previous = list(base.pictures) if base else []
                ol.write_project(project, folder, stem, previous)
                try:
                    sent, commit = self.run(title, lambda: ol.push(
                        folder, token))
                except ol.OverleafError as exc:
                    if attempt < 2 and ol.PUSH_REFUSED.search(str(exc)):
                        continue
                    raise
                self.keep_base(link, ol.base_for(project, project.tex,
                                                 folder, commit))
                self.status(("Sent to Overleaf" if sent else
                             "Overleaf already has this version")
                            + f" ({stem}.tex). — {link}", 8000)
                return "sent" if sent else "same"
            return ""
        except ol.OverleafError as exc:
            self.status("")
            self.ask_again = ol.refused(exc) or self.ask_again
            if not auto:
                self.warning("Send to Overleaf", str(exc))
            return ""
        finally:
            self.busy = False

    # ----------------------------------------------------------- get
    def get(self) -> None:
        """Get changes: what co-authors changed on Overleaf comes into the
        open presentation."""
        if self.busy:
            self.status("Overleaf is busy: one moment…", 3000)
            return
        ask = self.link_and_token("Get from")
        if ask is None:
            return
        link, token = ask
        self.busy = True
        try:
            folder = self.run(f"Get from Overleaf {ol.project_label(link)}",
                              lambda: ol.open_project(link, token,
                                                      self.cache(link)))
            self.status("")
            main = ol.main_tex(folder)
            if main is None:
                self.warning("Get from Overleaf",
                             "The Overleaf project has no main .tex file "
                             "yet.")
                return
            base = self.load_base(link)
            if base is None:
                self._take_theirs(
                    link, folder, main,
                    "This presentation has not been sent to (or got from) "
                    "this Overleaf project before, so kSlide cannot tell "
                    "what changed there.\n\nReplace it with the Overleaf "
                    "version? Your file stays as it is until you save.")
                return
            self._came_in = ""
            came, other = self._bring_in(link, folder, ol.read_text(main),
                                         base)
            note = ""
            if other:
                note = (" Not in the slides (kept on Overleaf): "
                        + "; ".join(dict.fromkeys(other)) + ".")
            if came:
                self.status(f"↓ from Overleaf: {self._came_in}.{note}", 0)
            else:
                self.status("✔ Overleaf has nothing new since your last "
                            f"send or get.{note}", 8000)
        except ol.OverleafError as exc:
            self.status("")
            self.ask_again = ol.refused(exc) or self.ask_again
            self.warning("Get from Overleaf", str(exc))
        finally:
            self.busy = False

    # ---------------------------------------------------------- sync
    def sync(self, auto: bool = False) -> None:
        """What changed on Overleaf comes in, what you changed goes, and
        the status bar says which. Unsaved changes are saved first."""
        if self.busy:
            if not auto:
                self.status("Overleaf is busy: one moment…", 3000)
            return
        w = self.win
        if w.path and w.has_unsaved_changes():
            w._save_deck()
        self._came_in = ""
        result = self.send(auto)
        if not result:
            return
        parts = []
        if self._came_in:
            parts.append(f"↓ from Overleaf: {self._came_in}")
            if w.path and w.has_unsaved_changes():
                w._save_deck()
        if result == "sent":
            parts.append("↑ your changes sent")
        now = time.strftime("%H:%M")
        self.status(f"✔ Overleaf synced {now}: {'; '.join(parts)}."
                    if parts else
                    f"✔ Overleaf is up to date ({now}): nothing changed on "
                    "either side.", 0)

    def toggle_auto(self) -> None:
        """AutoSync on: link (and sync) first when the presentation has no
        project yet."""
        if self.auto_on():
            self.set_auto(False)
            self.status("Overleaf AutoSync is off for this presentation.",
                        4000)
            return
        if not self.linked() or self.load_base(self.linked()) is None:
            self.sync()
            if self.linked() and self.load_base(self.linked()) is not None:
                self.set_auto(True)
            else:
                self.win._sync_overleaf_ui()
            return
        self.set_auto(True)
        self.look(force=True)

    def look(self, force: bool = False) -> None:
        """AutoSync's minute: a linked presentation with nothing unsaved
        syncs; with unsaved changes it waits for a save."""
        if not self.auto_on() or self.busy:
            return
        every = self.minutes() * 60
        if not force and time.monotonic() - self._last_look < every - 5:
            return
        self._last_look = time.monotonic()
        link, token = self.linked(), saved_token()
        if not link or not token or self.ask_again:
            return
        if self.load_base(link) is None:
            return
        if self.win.has_unsaved_changes() and not self.win.path:
            return
        self.sync(auto=True)

    # ------------------------------------------------------ the rest
    def setup(self) -> None:
        answer = self.ask_token(saved_token())
        if answer is not None:
            self.set_token(answer)
            self.status("Overleaf is set up: link a presentation to a "
                        "project to sync it.", 6000)

    def link(self) -> None:
        ask = self.link_and_token("Link to", pick=True)
        if ask:
            self.status(f"Linked to Overleaf {ol.project_label(ask[0])}",
                        6000)

    def open(self) -> None:
        link = self.linked()
        QDesktopServices.openUrl(QUrl(ol.web_url(link) if link
                                      else ol.PROJECTS))

    def _stem(self) -> str:
        return self.win._deck_stem(self.win.path) if self.win.path \
            else "presentation"

    def zip_link(self) -> str:
        return f"zip:{self.win.path or self._untitled}"

    def download_zip(self) -> None:
        """A zip to upload as a new Overleaf project (works on a free
        plan)."""
        w = self.win
        stem = self._stem()
        default = str(w.path.with_name(f"{stem}.zip")) if w.path \
            else f"{stem}.zip"
        out, _ = QFileDialog.getSaveFileName(
            w, "Download for Overleaf", default, "Zip archive (*.zip)")
        if not out:
            return
        out = Path(out)
        if out.suffix.lower() != ".zip":
            out = out.with_suffix(".zip")
        project = ol.project_for(w.deck, self.src_dir())
        ol.project_zip(project, out, stem)
        self.keep_base(self.zip_link(), ol.base_for(project, project.tex))
        self.status(f"Saved {out}", 6000)
        if self.question("Download for Overleaf",
                         f"Saved {out.name}.\n\nOpen Overleaf to upload it? "
                         "On Overleaf choose New Project › Upload Project "
                         "and pick this zip."):
            QDesktopServices.openUrl(QUrl(ol.PROJECTS))

    def get_zip(self, path: str | None = None) -> None:
        """Get changes from an Overleaf .zip (Menu › Download › Source)."""
        if path is None:
            path, _ = QFileDialog.getOpenFileName(
                self.win, "The project downloaded from Overleaf (Menu › "
                "Download › Source)", "", "Zip archive (*.zip)")
        if not path:
            return
        folder = ol.unpack_zip(Path(path), Path(tempfile.gettempdir())
                               / "kherveslide_overleaf_zip")
        stem = self._stem()
        main = folder / f"{stem}.tex"
        if not main.is_file():
            main = ol.main_tex(folder)
        if main is None:
            self.warning("Get changes from an Overleaf .zip",
                         "That zip has no main .tex file.")
            return
        link = self.zip_link()
        base = self.load_base(link)
        if base is None:
            self._take_theirs(
                link, folder, main,
                "This presentation was not sent with Download for Overleaf "
                "before, so kSlide cannot tell what changed in that zip."
                "\n\nReplace it with the version in the zip? Your file "
                "stays as it is until you save.")
            return
        self._came_in = ""
        came, other = self._bring_in(link, folder, ol.read_text(main), base)
        note = (" Not in the slides: " + "; ".join(dict.fromkeys(other))
                + ".") if other else ""
        if came:
            self.status(f"↓ from the Overleaf zip: {self._came_in}.{note}", 0)
        else:
            self.status("✔ That zip has nothing new since your last "
                        f"Download for Overleaf.{note}", 8000)

    # ------------------------------------------------------- menus
    def settings_menu(self, menu: QMenu) -> None:
        """The ▾ beside the title bar's Overleaf switch (rebuilt each
        time it opens)."""
        menu.clear()
        link = self.linked()
        head = menu.addAction(f"Linked to Overleaf {ol.project_label(link)}"
                              if link else
                              "Not linked to an Overleaf project yet")
        head.setEnabled(False)
        auto, every = self.auto_on(), self.minutes()
        for m in SYNC_MINUTES:
            a = menu.addAction(f"Sync every {m} minute"
                               + ("s" if m > 1 else ""))
            a.setCheckable(True)
            a.setChecked(auto and every == m)
            a.triggered.connect(lambda _=False, m_=m: self.set_minutes(m_))
        menu.addSeparator()
        menu.addAction("Sync now", self.sync)
        if link:
            menu.addAction("Open in Overleaf", self.open)
        menu.addSeparator()
        menu.addAction("Set up Overleaf…", self.setup)
        menu.addAction("Link to another Overleaf project…" if link
                       else "Link to an Overleaf project…", self.link)
