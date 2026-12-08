"""kherveSlide — a dedicated WYSIWYG slide designer that compiles to
beamer LaTeX. Shares KherveTeX's tectonic / preview / icon engine but is
its own application."""
from __future__ import annotations

from pathlib import Path

# As kTeX: the version IS the commit count — "N", with N = `git rev-list
# --count HEAD` once the commit that sets it is made — shown "vN". Set it
# in every commit (the subject starts "vN: ").
__version__ = "285"


def _git_build_info() -> tuple[int, str] | None:
    repo_root = Path(__file__).resolve().parent.parent
    try:
        import pygit2
        if not (repo_root / ".git").exists():
            return None
        repo = pygit2.Repository(str(repo_root))
        if repo.head_is_unborn:
            return None
        head_oid = repo.head.target
        count = sum(1 for _ in repo.walk(head_oid, pygit2.GIT_SORT_NONE))
        return count, str(head_oid)[:7]
    except Exception:
        return None


def version_string() -> str:
    info = _git_build_info()
    if info is None:
        # A frozen build has no .git: the packaging stamps VERSION instead.
        stamped = Path(__file__).resolve().parent / "VERSION"
        try:
            return "v" + stamped.read_text(encoding="ascii").strip() \
                .split("+")[0]
        except OSError:
            return f"v{__version__}"
    count, _sha = info
    return f"v{count}"
