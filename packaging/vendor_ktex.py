"""Vendor kTeX's elements into kSlide: ``python packaging/vendor_ktex.py``.

kTeX (the React app, ../KherveTeX-React) draws its Insert / Math / Science
/ Office elements — timeline, checklist, Gantt chart, Venn diagram, unit
cells, mind maps, invoices… — in pure TypeScript: settings (JSON) in,
LaTeX out. Rather than port them by hand (and drift), kSlide runs kTeX's
own code: this script bundles it with kTeX's rolldown into one ES2017 file
that PySide6's QJSEngine runs (``kherveslide/ktex_elements.py``).

It writes, under kherveslide/ktex/:

- elements.js  — polyfills + the bundle (global ``kTeX``): DEFAULTS,
  WIDGET_NAMES, widgetLatex, widgetPreamble, and iconSvg(name, arg), kTeX's
  ribbon icons as SVG text (its React icons rendered by a tiny JSX shim).
- ribbon.json  — kTeX's ribbon as data: the Insert / Math / Science /
  Office groups and every element command (label, tooltip, icon, menu).
- schema.json  — each element's settings type, read from kTeX's TypeScript
  types (string / number / boolean / one of [...] / list / object), so the
  element editor offers the same choices kTeX does.
- SOURCE       — the kTeX commit these were built from.

Re-run it whenever kTeX's elements change; commit the three files.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KTEX = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "KherveTeX-React"
OUT = ROOT / "kherveslide" / "ktex"

# Things QJSEngine (ES2016-ish V4) lacks that kTeX's code uses.
POLYFILLS = r"""(function(){
function def(o,n,f){ if(!o[n]) Object.defineProperty(o,n,{value:f,writable:true,configurable:true}); }
def(Array.prototype,'flat',function(d){ d=d===undefined?1:d; var r=[]; (function f(a,l){ for(var i=0;i<a.length;i++){ var v=a[i]; if(Array.isArray(v)&&l>0) f(v,l-1); else r.push(v);} })(this,d); return r; });
def(Array.prototype,'flatMap',function(fn,t){ return Array.prototype.map.call(this,fn,t).flat(1); });
def(Array.prototype,'at',function(i){ i=Math.trunc(i)||0; if(i<0) i+=this.length; return this[i]; });
def(String.prototype,'at',function(i){ i=Math.trunc(i)||0; if(i<0) i+=this.length; var c=this.charAt(i); return c===''?undefined:c; });
def(Array.prototype,'findLast',function(fn,t){ for(var i=this.length-1;i>=0;i--) if(fn.call(t,this[i],i,this)) return this[i]; });
def(Array.prototype,'findLastIndex',function(fn,t){ for(var i=this.length-1;i>=0;i--) if(fn.call(t,this[i],i,this)) return i; return -1; });
def(String.prototype,'matchAll',function(re){ var src=re instanceof RegExp?re.source:String(re).replace(/[.*+?^${}()|[\]\\]/g,'\\$&'); var fl='g'+(re.ignoreCase?'i':'')+(re.multiline?'m':'')+(re.unicode?'u':'')+(re.sticky?'y':'')+(re.dotAll?'s':''); var r=new RegExp(src,fl), out=[], m; while((m=r.exec(this))!==null){ out.push(m); if(m[0]==='') r.lastIndex++; } return out; });
def(Object,'fromEntries',function(it){ var o={}; Array.from(it).forEach(function(e){o[e[0]]=e[1];}); return o; });
def(Object,'hasOwn',function(o,k){ return Object.prototype.hasOwnProperty.call(o,k); });
def(String.prototype,'replaceAll',function(a,b){ if(a instanceof RegExp) return this.replace(a,b); var s=String(this), out='', i=0, j; a=String(a); if(a==='') return s; while((j=s.indexOf(a,i))>=0){ out+=s.slice(i,j)+(typeof b==='function'?b(a,j,s):b); i=j+a.length; } return out+s.slice(i); });
def(String.prototype,'trimStart',String.prototype.trimLeft||function(){return this.replace(/^\s+/,'');});
def(String.prototype,'trimEnd',String.prototype.trimRight||function(){return this.replace(/\s+$/,'');});
if(typeof structuredClone==='undefined') this.structuredClone=function(v){ return v===undefined?v:JSON.parse(JSON.stringify(v)); };
if(typeof globalThis==='undefined') this.globalThis=this;
})();
"""

# React's automatic JSX runtime, reduced to "build an SVG tree".
JSX_SHIM = r"""
export const Fragment = '#frag'
export function jsx(type, props) {
  props = props || {}
  if (typeof type === 'function') return type(props)
  return { t: type, p: props }
}
export const jsxs = jsx
"""

ENTRY = r"""
export * from '@K/src/core/widgets.ts'
import { ICONS } from '@K/src/ui/icons.tsx'

const ATTR = { className: 'class', viewBox: 'viewBox', preserveAspectRatio: 'preserveAspectRatio',
  xlinkHref: 'xlink:href', gradientUnits: 'gradientUnits', gradientTransform: 'gradientTransform',
  patternUnits: 'patternUnits', markerWidth: 'markerWidth', markerHeight: 'markerHeight',
  refX: 'refX', refY: 'refY', stdDeviation: 'stdDeviation', textLength: 'textLength', lengthAdjust: 'lengthAdjust' }
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
function attrs(p) {
  let out = ''
  for (const k of Object.keys(p)) {
    const v = p[k]
    if (k === 'children' || k === 'key' || v === undefined || v === null || v === false) continue
    let name = ATTR[k] || k.replace(/[A-Z]/g, c => '-' + c.toLowerCase())
    let val = v
    if (k === 'style' && typeof v === 'object')
      val = Object.keys(v).map(s => s.replace(/[A-Z]/g, c => '-' + c.toLowerCase()) + ':' + v[s]).join(';')
    out += ' ' + name + '="' + esc(val) + '"'
  }
  return out
}
function render(n) {
  if (n === null || n === undefined || n === false || n === true) return ''
  if (Array.isArray(n)) return n.map(render).join('')
  if (typeof n !== 'object') return esc(n)
  const kids = render(n.p.children)
  if (n.t === '#frag') return kids
  const extra = n.t === 'svg' ? ' xmlns="http://www.w3.org/2000/svg"' : ''
  return '<' + n.t + extra + attrs(n.p) + (kids ? '>' + kids + '</' + n.t + '>' : '/>')
}
// kTeX's ribbon icon *name* (with its arg) as SVG text; '' if unknown.
export function iconSvg(name, arg) {
  const C = ICONS[name]
  if (!C) return ''
  try { return render(C({ size: 32, arg: arg || undefined })) } catch (e) { return '' }
}
export const ICON_NAMES = Object.keys(ICONS)
"""

RIBBON_ENTRY = r"""
export { COMMANDS, RIBBON_TABS } from '@K/src/ui/ribbonModel.ts'
export { FEYNMAN_PROCESSES, MO_MOLECULES, GHS } from '@K/src/core/science.ts'
export { SIGNS, WAVE_KINDS } from '@K/src/core/science2.ts'
export { GEO_SHAPES } from '@K/src/core/geometry.ts'
export { CODE_LANGUAGES } from '@K/src/core/widgets.ts'
"""

# kTeX's element-tab option handlers that are one-liners:
#   x_y: upd('kind', (d: T) => { d.field = 'value' | 3 | !d.field })
#   x_y: upd((d: T) => { ... }, 'kind')      of_x: toggle('kind', 'field')
_UPD_FIRST = re.compile(
    r"(\w+): upd\('(\w+)', \((?:d|x)(?:: \w+)?\) => \{ d\.(\w+) = ([^;{}]+?) \}\)")
_UPD_LAST = re.compile(
    r"(\w+): upd\(\((?:d|x)(?:: \w+)?\) => \{ d\.(\w+) = ([^;{}]+?) \}, '(\w+)'\)")
_TOGGLE = re.compile(r"(\w+): toggle\('(\w+)', '(\w+)'\)")


def _option(kind, field, expr):
    expr = expr.strip()
    if expr == f"!d.{field}":
        return {"kind": kind, "op": "toggle", "field": field, "default": False}
    if expr == f"d.{field} === false":
        return {"kind": kind, "op": "toggle", "field": field, "default": True}
    m = re.fullmatch(r"'([^']*)'", expr)
    if m:
        return {"kind": kind, "op": "set", "field": field, "value": m.group(1)}
    if re.fullmatch(r"-?\d+(\.\d+)?", expr):
        v = float(expr)
        return {"kind": kind, "op": "set", "field": field,
                "value": int(v) if v.is_integer() else v}
    return None


def extract_options(consts: dict) -> dict:
    """{command: {kind, op: set|toggle|list, field, value…}} for the
    option buttons of kTeX's element tabs."""
    src = "\n".join(p.read_text(encoding="utf-8") for p in
                    sorted((KTEX / "src" / "app" / "actions").glob("*.ts")))
    opts = {}
    for cid, kind, field, expr in _UPD_FIRST.findall(src):
        o = _option(kind, field, expr)
        if o:
            opts[cid] = o
    for cid, field, expr, kind in _UPD_LAST.findall(src):
        o = _option(kind, field, expr)
        if o:
            opts[cid] = o
    for cid, kind, field in _TOGGLE.findall(src):
        opts[cid] = {"kind": kind, "op": "toggle", "field": field,
                     "default": False}
    # The ones kTeX makes in loops.
    for k, _name, labels in consts["FEYNMAN_PROCESSES"]:
        opts[f"fey_{k}"] = {"kind": "feynman", "op": "set", "field": "process",
                            "value": k, "also": {"labels": labels}}
    for m in consts["MO_MOLECULES"]:
        opts[f"mo_{m}"] = {"kind": "mo", "op": "set", "field": "molecule",
                           "value": m}
    for g in consts["GHS"]:
        opts[f"ghs_{g[0]}"] = {"kind": "hazard", "op": "list",
                               "field": "pictograms", "value": g[0]}
    for g in consts["SIGNS"]:
        opts[f"sg_{g[0]}"] = {"kind": "signs", "op": "list", "field": "signs",
                              "value": g[0]}
    for g in consts["WAVE_KINDS"]:
        opts[f"wv_k_{g[0]}"] = {"kind": "wave", "op": "set", "field": "kind",
                                "value": g[0]}
    for g in consts["GEO_SHAPES"]:
        if g[0] != "custom":        # free mode needs kTeX's editor
            opts[f"geo_{g[0]}"] = {"kind": "geometry", "op": "set",
                                   "field": "shape", "value": g[0]}
    for t in ("bar", "hbar", "line", "pie"):
        opts[f"ch_{t}"] = {"kind": "chart", "op": "set", "field": "type",
                           "value": t}
    for z in ("small", "medium", "large"):
        opts[f"ch_{z}"] = {"kind": "chart", "op": "set", "field": "size",
                           "value": z}
    for i, lang in enumerate(consts["CODE_LANGUAGES"]):
        opts[f"cd_lang_{i}"] = {"kind": "code", "op": "set",
                                "field": "language", "value": lang[0]}
    for v in ("month", "week", "day"):
        opts[f"of_cal_{v}"] = {"kind": "calendar", "op": "set",
                               "field": "view", "value": v}
    for st in ("bar", "centered", "side"):
        opts[f"of_lh_{st}"] = {"kind": "letterhead", "op": "set",
                               "field": "style", "value": st}
    return opts

# Read each element's settings type with the TypeScript checker.
SCHEMA_JS = r"""
import { createRequire } from 'node:module'
const require = createRequire(process.argv[2] + '/package.json')
const ts = require('typescript')
const file = process.argv[2] + '/src/core/widgets.ts'
const program = ts.createProgram([file], { allowImportingTsExtensions: true, noEmit: true,
  target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext, moduleResolution: ts.ModuleResolutionKind.Bundler,
  jsx: ts.JsxEmit.ReactJSX, strict: true, skipLibCheck: true })
const checker = program.getTypeChecker()
const sf = program.getSourceFile(file)
let wd = null
ts.forEachChild(sf, n => { if (ts.isTypeAliasDeclaration(n) && n.name.text === 'WidgetData') wd = checker.getTypeAtLocation(n.name) })
function walk(t, depth) {
  if (depth > 6) return { type: 'any' }
  const flags = t.getFlags()
  if (t.isUnion()) {
    const parts = t.types.filter(x => !(x.getFlags() & (ts.TypeFlags.Undefined | ts.TypeFlags.Null)))
    if (parts.length && parts.every(x => x.isStringLiteral())) return { type: 'enum', options: parts.map(x => x.value) }
    if (parts.length && parts.every(x => x.getFlags() & ts.TypeFlags.BooleanLiteral)) return { type: 'boolean' }
    if (parts.length && parts.every(x => x.isNumberLiteral())) return { type: 'number', options: parts.map(x => x.value) }
    if (parts.length === 1) return walk(parts[0], depth)
    return { type: 'any' }
  }
  if (t.isStringLiteral()) return { type: 'enum', options: [t.value] }
  if (flags & ts.TypeFlags.StringLike) return { type: 'string' }
  if (flags & ts.TypeFlags.NumberLike) return { type: 'number' }
  if (flags & ts.TypeFlags.BooleanLike) return { type: 'boolean' }
  if (checker.isArrayType(t) || checker.isTupleType(t)) {
    const args = checker.getTypeArguments(t)
    if (checker.isTupleType(t)) return { type: 'tuple', items: args.map(a => walk(a, depth + 1)) }
    return { type: 'array', items: walk(args[0], depth + 1) }
  }
  if (flags & ts.TypeFlags.Object) {
    const fields = {}
    for (const p of checker.getPropertiesOfType(t)) {
      const pt = checker.getTypeOfSymbol(p)
      const f = walk(pt, depth + 1)
      if (p.getFlags() & ts.SymbolFlags.Optional) f.optional = true
      fields[p.getName()] = f
    }
    return { type: 'object', fields }
  }
  return { type: 'any' }
}
const out = {}
for (const p of checker.getPropertiesOfType(wd)) out[p.getName()] = walk(checker.getTypeOfSymbol(p), 0)
process.stdout.write(JSON.stringify(out))
"""

KEEP_TABS = ("Insert", "Math", "Science", "Office")


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise SystemExit(f"{' '.join(map(str, cmd))} failed:\n{r.stdout}\n{r.stderr}")
    return r.stdout


def bundle(tmp: Path, entry: Path, out: Path, fmt: str):
    shim = tmp / "jsx-runtime.js"
    cfg = tmp / f"rolldown.{entry.stem}.config.mjs"
    cfg.write_text(f"""export default {{
  input: {json.dumps(str(entry))},
  platform: 'browser',
  resolve: {{ alias: {{ '@K': {json.dumps(str(KTEX))},
    'react/jsx-runtime': {json.dumps(str(shim))},
    'react/jsx-dev-runtime': {json.dumps(str(shim))} }} }},
  transform: {{ target: 'es2017', jsx: {{ runtime: 'automatic' }} }},
  output: {{ format: {json.dumps(fmt)}, name: 'kTeX', file: {json.dumps(str(out))} }},
}}
""", encoding="utf-8")
    run([str(KTEX / "node_modules" / ".bin" / "rolldown"), "-c", str(cfg)],
        cwd=KTEX)


def main():
    if not (KTEX / "src" / "core" / "widgets.ts").is_file():
        raise SystemExit(f"kTeX not found at {KTEX}")
    OUT.mkdir(parents=True, exist_ok=True)
    # Inside kTeX's node_modules (so node resolves its packages), under a
    # fixed name (the bundle quotes the shim's path: no diff noise).
    tmp = KTEX / "node_modules" / ".kslide_vendor"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    try:
        (tmp / "jsx-runtime.js").write_text(JSX_SHIM, encoding="utf-8")
        (tmp / "entry.ts").write_text(ENTRY, encoding="utf-8")
        (tmp / "ribbon.ts").write_text(RIBBON_ENTRY, encoding="utf-8")
        (tmp / "schema.mjs").write_text(SCHEMA_JS, encoding="utf-8")

        # 1. The elements + icons, for QJSEngine.
        bundle(tmp, tmp / "entry.ts", tmp / "elements.js", "iife")
        js = (tmp / "elements.js").read_text(encoding="utf-8")
        sha = run(["git", "rev-parse", "--short=7", "HEAD"], cwd=KTEX).strip()
        count = run(["git", "rev-list", "--count", "HEAD"], cwd=KTEX).strip()
        head = (f"// kTeX's elements, vendored from KherveTeX-React v{count} "
                f"({sha}) by packaging/vendor_ktex.py. Do not edit.\n")
        (OUT / "elements.js").write_text(head + POLYFILLS + js,
                                         encoding="utf-8")

        # 2. Each element's settings type.
        schema = json.loads(run(["node", str(tmp / "schema.mjs"), str(KTEX)],
                                cwd=tmp))
        (OUT / "schema.json").write_text(
            json.dumps(schema, indent=1, ensure_ascii=False),
            encoding="utf-8")

        # 3. The ribbon as data (run in node, dumped as JSON): the element
        # tabs, each element's own tab, and what its option buttons do.
        bundle(tmp, tmp / "ribbon.ts", tmp / "ribbon.mjs", "esm")
        dump = tmp / "dump.mjs"
        names = ["COMMANDS", "RIBBON_TABS", "FEYNMAN_PROCESSES",
                 "MO_MOLECULES", "GHS", "SIGNS", "WAVE_KINDS", "GEO_SHAPES",
                 "CODE_LANGUAGES"]
        dump.write_text(
            f"import {{ {', '.join(names)} }} from "
            f"{json.dumps(str(tmp / 'ribbon.mjs'))}\n"
            f"process.stdout.write(JSON.stringify({{ {', '.join(names)} }}))\n",
            encoding="utf-8")
        data = json.loads(run(["node", str(dump)], cwd=tmp))
        tabs = [t for t in data["RIBBON_TABS"]
                if t["name"] in KEEP_TABS and not t.get("context")]
        context = [t for t in data["RIBBON_TABS"]
                   if t.get("context") in schema]
        used: set[str] = set()

        def collect(cid):
            if not isinstance(cid, str) or cid in used:
                return
            used.add(cid)
            for m in (data["COMMANDS"].get(cid) or {}).get("menu") or []:
                walk_menu(m)

        def walk_menu(m):
            if isinstance(m, dict):
                collect(m.get("command"))
                for s in m.get("items") or []:
                    walk_menu(s)
        for t in tabs + context:
            for g in t["groups"]:
                for cid in (g.get("large") or []):
                    collect(cid)
                for row in (g.get("rows") or []):
                    for cid in row:
                        collect(cid)
        commands = {k: v for k, v in data["COMMANDS"].items() if k in used}
        options = {k: v for k, v in extract_options(data).items()
                   if k in used}
        (OUT / "ribbon.json").write_text(
            json.dumps({"tabs": tabs, "context": context,
                        "commands": commands, "options": options}, indent=1,
                       ensure_ascii=False), encoding="utf-8")
        (OUT / "SOURCE").write_text(f"KherveTeX-React v{count} {sha}\n",
                                    encoding="utf-8")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for f in ("elements.js", "ribbon.json", "schema.json"):
        print(f"{f}: {(OUT / f).stat().st_size // 1024} KB")


if __name__ == "__main__":
    if not shutil.which("node"):
        raise SystemExit("node is needed (it runs kTeX's rolldown)")
    main()
