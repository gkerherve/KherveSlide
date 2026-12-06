// kTeX's elements, vendored from KherveTeX-React v434 (92b8e9c) by packaging/vendor_ktex.py. Do not edit.
(function(){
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
var kTeX = (function(exports) {
	Object.defineProperty(exports, Symbol.toStringTag, { value: "Module" });
	// \0rolldown/runtime.js
	var __create = Object.create;
	var __defProp = Object.defineProperty;
	var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
	var __getOwnPropNames = Object.getOwnPropertyNames;
	var __getProtoOf = Object.getPrototypeOf;
	var __hasOwnProp = Object.prototype.hasOwnProperty;
	var __commonJSMin = (cb, mod) => () => (mod || (cb((mod = { exports: {} }).exports, mod, mod.exports), cb = null), mod.exports);
	var __copyProps = (to, from, except, desc) => {
		if (from && typeof from === "object" || typeof from === "function") for (var keys = __getOwnPropNames(from), i = 0, n = keys.length, key; i < n; i++) {
			key = keys[i];
			if (!__hasOwnProp.call(to, key) && key !== except) __defProp(to, key, {
				get: ((k) => from[k]).bind(null, key),
				enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable
			});
		}
		return to;
	};
	var __toESM = (mod, isNodeMode, target) => (target = mod != null ? __create(__getProtoOf(mod)) : {}, __copyProps(isNodeMode || !mod || !mod.__esModule || !__hasOwnProp.call(mod, "default") ? __defProp(target, "default", {
		value: mod,
		enumerable: true
	}) : target, mod));
	// \0@oxc-project+runtime@0.156.0/helpers/esm/typeof.js
	function _typeof(o) {
		"@babel/helpers - typeof";
		return _typeof = "function" == typeof Symbol && "symbol" == typeof Symbol.iterator ? function(o) {
			return typeof o;
		} : function(o) {
			return o && "function" == typeof Symbol && o.constructor === Symbol && o !== Symbol.prototype ? "symbol" : typeof o;
		}, _typeof(o);
	}
	// \0@oxc-project+runtime@0.156.0/helpers/esm/toPrimitive.js
	function toPrimitive(t, r) {
		if ("object" != _typeof(t) || !t) return t;
		var e = t[Symbol.toPrimitive];
		if (void 0 !== e) {
			var i = e.call(t, r || "default");
			if ("object" != _typeof(i)) return i;
			throw new TypeError("@@toPrimitive must return a primitive value.");
		}
		return ("string" === r ? String : Number)(t);
	}
	// \0@oxc-project+runtime@0.156.0/helpers/esm/toPropertyKey.js
	function toPropertyKey(t) {
		var i = toPrimitive(t, "string");
		return "symbol" == _typeof(i) ? i : i + "";
	}
	// \0@oxc-project+runtime@0.156.0/helpers/esm/defineProperty.js
	function _defineProperty(e, r, t) {
		return (r = toPropertyKey(r)) in e ? Object.defineProperty(e, r, {
			value: t,
			enumerable: !0,
			configurable: !0,
			writable: !0
		}) : e[r] = t, e;
	}
	// \0@oxc-project+runtime@0.156.0/helpers/esm/objectSpread2.js
	function ownKeys(e, r) {
		var t = Object.keys(e);
		if (Object.getOwnPropertySymbols) {
			var o = Object.getOwnPropertySymbols(e);
			r && (o = o.filter(function(r) {
				return Object.getOwnPropertyDescriptor(e, r).enumerable;
			})), t.push.apply(t, o);
		}
		return t;
	}
	function _objectSpread2(e) {
		for (var r = 1; r < arguments.length; r++) {
			var t = null != arguments[r] ? arguments[r] : {};
			r % 2 ? ownKeys(Object(t), !0).forEach(function(r) {
				_defineProperty(e, r, t[r]);
			}) : Object.getOwnPropertyDescriptors ? Object.defineProperties(e, Object.getOwnPropertyDescriptors(t)) : ownKeys(Object(t)).forEach(function(r) {
				Object.defineProperty(e, r, Object.getOwnPropertyDescriptor(t, r));
			});
		}
		return e;
	}
	// src/core/draw.ts
	const f$1 = (n) => String(Math.round(n * 1e3) / 1e3);
	const hex$8 = (c) => c.replace("#", "").toUpperCase();
	function texText(s) {
		return s.replace(/[\\{}$&#^_%~]/g, (c) => c === "\\" ? "\\textbackslash{}" : c === "^" ? "\\^{}" : c === "~" ? "\\~{}" : "\\" + c);
	}
	const FONT = [
		[6, "\\tiny"],
		[7.5, "\\scriptsize"],
		[8.5, "\\footnotesize"],
		[9.5, "\\small"],
		[11, "\\normalsize"],
		[13, "\\large"],
		[99, "\\Large"]
	];
	const fontCmd = (pt = 10) => FONT.find(([p]) => pt <= p)[1];
	function drawingTikz(d) {
		const colors = /* @__PURE__ */ new Set();
		const col = (c) => {
			if (!c) return "";
			const h = hex$8(c);
			colors.add(h);
			return `kD${h}`;
		};
		const body = [];
		for (const s of d.shapes) switch (s.t) {
			case "rect": {
				const opts = [
					s.fill ? `fill=${col(s.fill)}` : "",
					s.stroke ? `draw=${col(s.stroke)}` : "",
					s.lw ? `line width=${f$1(s.lw)}pt` : "",
					s.r ? `rounded corners=${f$1(s.r)}cm` : ""
				].filter(Boolean);
				body.push(`\\path[${opts.join(",")}] (${f$1(s.x)},${f$1(s.y)}) rectangle (${f$1(s.x + s.w)},${f$1(s.y + s.h)});`);
				break;
			}
			case "line":
				var _s$lw;
				body.push(`\\draw[${col(s.stroke)},line width=${f$1((_s$lw = s.lw) !== null && _s$lw !== void 0 ? _s$lw : .6)}pt${s.dash ? ",dashed" : ""}${s.arrow ? ",-{Latex[length=2mm]}" : ""},line cap=round,line join=round] ${s.pts.map(([x, y]) => `(${f$1(x)},${f$1(y)})`).join(" -- ")};`);
				break;
			case "poly":
				var _s$lw2;
				body.push(`\\path[fill=${col(s.fill)}${s.stroke ? `,draw=${col(s.stroke)},line width=${f$1((_s$lw2 = s.lw) !== null && _s$lw2 !== void 0 ? _s$lw2 : .5)}pt` : ""}] ${s.pts.map(([x, y]) => `(${f$1(x)},${f$1(y)})`).join(" -- ")} -- cycle;`);
				break;
			case "circle":
				var _s$lw4;
				if (s.ball && s.fill) {
					var _s$lw3;
					body.push(`\\shade[ball color=${col(s.fill)}] (${f$1(s.x)},${f$1(s.y)}) circle (${f$1(s.r)});`);
					if (s.stroke) body.push(`\\draw[${col(s.stroke)},line width=${f$1((_s$lw3 = s.lw) !== null && _s$lw3 !== void 0 ? _s$lw3 : .6)}pt] (${f$1(s.x)},${f$1(s.y)}) circle (${f$1(s.r)});`);
					break;
				}
				body.push(`\\path[${[s.fill ? `fill=${col(s.fill)}` : "", s.stroke ? `draw=${col(s.stroke)},line width=${f$1((_s$lw4 = s.lw) !== null && _s$lw4 !== void 0 ? _s$lw4 : .6)}pt` : ""].filter(Boolean).join(",")}] (${f$1(s.x)},${f$1(s.y)}) circle (${f$1(s.r)});`);
				break;
			case "text": {
				var _s$anchor, _s$tex;
				const family = s.font === "sans" ? "\\sffamily" : s.font === "mono" ? "\\ttfamily" : "";
				const size = s.pt ? `\\fontsize{${f$1(s.pt)}}{${f$1(s.pt * 1.2)}}\\selectfont` : fontCmd(s.size);
				body.push(`\\node[anchor=${(_s$anchor = s.anchor) !== null && _s$anchor !== void 0 ? _s$anchor : "center"},inner sep=1pt,font=${size}${family}${s.bold ? "\\bfseries" : ""}${s.italic ? "\\itshape" : ""}${s.color ? `,text=${col(s.color)}` : ""}${s.rotate ? `,rotate=${s.rotate}` : ""}] at (${f$1(s.x)},${f$1(s.y)}) {${(_s$tex = s.tex) !== null && _s$tex !== void 0 ? _s$tex : texText(s.s)}};`);
				break;
			}
			case "path": {
				var _s$lw5;
				const opts = [
					s.fill ? `fill=${col(s.fill)}` : "",
					s.stroke ? `draw=${col(s.stroke)},line width=${f$1((_s$lw5 = s.lw) !== null && _s$lw5 !== void 0 ? _s$lw5 : .6)}pt` : "",
					s.dash ? "dashed" : "",
					"line join=round"
				].filter(Boolean);
				const parts = [];
				for (const g of s.segs) if (g[0] === "M") parts.push(`${parts.length ? " " : ""}(${f$1(g[1])},${f$1(g[2])})`);
				else if (g[0] === "L") parts.push(` -- (${f$1(g[1])},${f$1(g[2])})`);
				else if (g[0] === "C") parts.push(` .. controls (${f$1(g[1])},${f$1(g[2])}) and (${f$1(g[3])},${f$1(g[4])}) .. (${f$1(g[5])},${f$1(g[6])})`);
				else parts.push(" -- cycle");
				body.push(`\\path[${opts.join(",")}] ${parts.join("")};`);
				break;
			}
			case "wedge":
				body.push(`\\fill[${col(s.fill)},draw=white,line width=0.8pt] (${f$1(s.x)},${f$1(s.y)}) -- ++(${f$1(s.a0)}:${f$1(s.r)}) arc[start angle=${f$1(s.a0)},end angle=${f$1(s.a1)},radius=${f$1(s.r)}] -- cycle;`);
				break;
			case "arc": body.push(`\\draw[${col(s.stroke)},line width=${f$1(s.lw)}pt] (${f$1(s.x)},${f$1(s.y)}) ++(${f$1(s.a0)}:${f$1(s.r)}) arc[start angle=${f$1(s.a0)},end angle=${f$1(s.a1)},radius=${f$1(s.r)}];`);
		}
		return `{${[...colors].map((c) => `\\definecolor{kD${c}}{HTML}{${c}}`).join("")}\\sbox0{${`\\begin{tikzpicture}[x=1cm,y=1cm,baseline=(current bounding box.center)]\n\\useasboundingbox (0,0) rectangle (${f$1(d.w)},${f$1(d.h)});\n${body.join("\n")}\n\\end{tikzpicture}`}}\\ifdim\\wd0>\\linewidth\\resizebox{\\linewidth}{!}{\\usebox0}\\else\\usebox0\\fi}`;
	}
	function niceMax(max, ticks = 5) {
		if (!(max > 0)) return {
			top: 1,
			step: .2
		};
		const raw = max / ticks;
		const p = Math.pow(10, Math.floor(Math.log10(raw)));
		const step = [
			1,
			2,
			2.5,
			5,
			10
		].map((k) => k * p).find((s) => s >= raw);
		return {
			top: Math.ceil(max / step - 1e-9) * step,
			step
		};
	}
	const fmtNum = (v) => Math.abs(v) >= 1e3 || Number.isInteger(v) ? String(Math.round(v * 100) / 100) : String(Math.round(v * 100) / 100);
	function starPts(cx, cy, r) {
		const pts = [];
		for (let i = 0; i < 10; i++) {
			const a = Math.PI / 2 + i * Math.PI / 5;
			const rr = i % 2 ? r * .42 : r;
			pts.push([cx + rr * Math.cos(a), cy + rr * Math.sin(a)]);
		}
		return pts;
	}
	function clipLeft(pts, xc) {
		const out = [];
		for (let i = 0; i < pts.length; i++) {
			const a = pts[i], b = pts[(i + 1) % pts.length];
			const ain = a[0] <= xc, bin = b[0] <= xc;
			if (ain) out.push(a);
			if (ain !== bin) {
				const t = (xc - a[0]) / (b[0] - a[0]);
				out.push([xc, a[1] + t * (b[1] - a[1])]);
			}
		}
		return out;
	}
	function moveSegs(segs, dx, dy) {
		return segs.map((g) => g[0] === "Z" ? g : g[0] === "C" ? [
			"C",
			g[1] + dx,
			g[2] + dy,
			g[3] + dx,
			g[4] + dy,
			g[5] + dx,
			g[6] + dy
		] : [
			g[0],
			g[1] + dx,
			g[2] + dy
		]);
	}
	function pad(d, left, top, right = 0) {
		const mv = (s) => {
			switch (s.t) {
				case "line":
				case "poly": return _objectSpread2(_objectSpread2({}, s), {}, { pts: s.pts.map(([x, y]) => [x + left, y]) });
				case "path": return _objectSpread2(_objectSpread2({}, s), {}, { segs: moveSegs(s.segs, left, 0) });
				default: return _objectSpread2(_objectSpread2({}, s), {}, { x: s.x + left });
			}
		};
		return {
			w: d.w + left + right,
			h: d.h + top,
			shapes: d.shapes.map(mv)
		};
	}
	// src/core/widgetsMore.ts
	const MORE_DEFAULTS = {
		pullquote: {
			text: "The best way to predict the future is to invent it.",
			author: "Alan Kay",
			style: "rules",
			color: "1F6FB5"
		},
		sidebar: {
			title: "Fact file",
			position: "right",
			color: "1F6FB5",
			text: "Founded: 1898\nStaff: 1,200\nStudents: 18,000\n\nA sidebar sits beside the text, which flows around it in the PDF."
		},
		rating: {
			max: 5,
			symbol: "stars",
			show_value: true,
			color: "F9A825",
			items: [
				{
					label: "Comfort",
					value: 4.5
				},
				{
					label: "Value for money",
					value: 4
				},
				{
					label: "Service",
					value: 3
				},
				{
					label: "Location",
					value: 5
				}
			]
		},
		gauge: {
			style: "half",
			color: "1F6FB5",
			items: [
				{
					label: "Budget used",
					value: 64
				},
				{
					label: "Time elapsed",
					value: 75
				},
				{
					label: "Scope done",
					value: 58
				}
			]
		},
		steps: {
			layout: "horizontal",
			color: "1F6FB5",
			steps: [
				{
					title: "Plan",
					text: "Define the question"
				},
				{
					title: "Measure",
					text: "Collect the data"
				},
				{
					title: "Analyse",
					text: "Fit and test"
				},
				{
					title: "Report",
					text: "Write it up"
				}
			]
		},
		gantt: {
			periods: 12,
			unit: "Month",
			grid: true,
			color: "1F6FB5",
			tasks: [
				{
					name: "Literature review",
					start: 1,
					end: 3
				},
				{
					name: "Experiments",
					start: 3,
					end: 8
				},
				{
					name: "Data analysis",
					start: 6,
					end: 10
				},
				{
					name: "Writing",
					start: 9,
					end: 12
				},
				{
					name: "Submission",
					start: 12,
					end: 12,
					milestone: true
				}
			]
		},
		chart: {
			type: "bar",
			title: "Yield by sample",
			size: "medium",
			legend: true,
			color: "1F6FB5",
			labels: [
				"A",
				"B",
				"C",
				"D"
			],
			series: [{
				name: "2025",
				values: [
					85,
					78,
					91,
					80
				]
			}, {
				name: "2026",
				values: [
					88,
					84,
					93,
					86
				]
			}]
		}
	};
	const hex$7 = (c) => (/^#?[0-9a-fA-F]{6}$/.test(c) ? c.replace("#", "") : "1F6FB5").toUpperCase();
	const tex$3 = (s) => s.replace(/[\\{}$&#^_%~]/g, (c) => c === "\\" ? "\\textbackslash{}" : c === "^" ? "\\^{}" : c === "~" ? "\\~{}" : "\\" + c);
	const paras = (s) => s.split(/\n\s*\n/).map((p) => p.split("\n").map(tex$3).join("\\\\\n")).join("\n\n");
	const textW = (s, pt = 10) => s.length * .019 * pt;
	function tintHex$1(c, pct) {
		const h = hex$7(c);
		return [
			0,
			2,
			4
		].map((i) => Math.round(255 - (255 - parseInt(h.slice(i, i + 2), 16)) * pct / 100).toString(16).padStart(2, "0")).join("").toUpperCase();
	}
	const GREY$5 = "BDBDBD";
	const LIGHT$2 = "EEEEEE";
	const INK$6 = "333333";
	function pullQuoteLatex(d) {
		const C = hex$7(d.color);
		const author = d.author.trim() ? `\\par\\smallskip{\\normalsize\\upshape\\color{black}--- ${tex$3(d.author.trim())}}` : "";
		const common = "enhanced,breakable,frame hidden,boxrule=0pt,before skip=10pt,after skip=10pt,top=6pt,bottom=6pt";
		return `\\begingroup\\definecolor{kW}{HTML}{${C}}\n\\begin{tcolorbox}[${d.style === "bar" ? `${common},colback=white,borderline west={4pt}{0pt}{kW},left=12pt,halign=left,fontupper=\\large\\itshape\\color{kW}` : d.style === "marks" ? `${common},colback=kW!6,arc=2pt,left=1.2cm,right=1.2cm,halign=center,fontupper=\\Large\\itshape\\color{kW},overlay={\\node[anchor=north west,text=kW!45,font=\\fontsize{48}{48}\\selectfont] at ([xshift=4pt,yshift=6pt]frame.north west) {\\textquotedblleft};}` : `${common},colback=white,borderline north={1pt}{0pt}{kW},borderline south={1pt}{0pt}{kW},left=1cm,right=1cm,halign=center,fontupper=\\Large\\itshape\\color{kW}`}]\n${paras(d.text)}${author}\n\\end{tcolorbox}\n\\endgroup\n`;
	}
	function sidebarLatex(d) {
		const C = hex$7(d.color);
		const box = `\\begin{tcolorbox}[enhanced,breakable,colback=kW!8,frame hidden,boxrule=0pt,arc=0pt,borderline north={2pt}{0pt}{kW},left=6pt,right=6pt,top=4pt,bottom=4pt,fontupper=\\small${d.title.trim() ? `,title={${tex$3(d.title.trim())}},coltitle=kW,colbacktitle=kW!8,fonttitle=\\bfseries,titlerule=0pt` : ""}]\n${paras(d.text)}\n\\end{tcolorbox}`;
		if (d.position === "full") return `\\begingroup\\definecolor{kW}{HTML}{${C}}\n${box}\n\\endgroup\n`;
		return `\\definecolor{kW}{HTML}{${C}}\n\\begin{wrapfigure}{${d.position === "left" ? "l" : "r"}}{0.38\\linewidth}\n\\vspace{-\\baselineskip}\n${box.replace("breakable,", "")}\n\\vspace{-\\baselineskip}\n\\end{wrapfigure}\n`;
	}
	function stepsLatex(d) {
		const C = hex$7(d.color);
		const n = Math.max(1, d.steps.length);
		const out = [`\\begingroup\\definecolor{kW}{HTML}{${C}}`, "\\begin{center}"];
		if (d.layout === "horizontal") {
			const unit = (.98 / n).toFixed(4);
			out.push(`\\begin{tikzpicture}[x={${unit}\\linewidth}]`);
			d.steps.forEach((s, i) => {
				const x = i + .5;
				out.push(`\\node[circle,fill=kW,text=white,font=\\bfseries,minimum size=8mm,inner sep=0pt] (s${i}) at (${x},0) {${i + 1}};`);
				out.push(`\\node[below=3pt of s${i}.south,anchor=north,text width=${(.88 * .98 / n).toFixed(4)}\\linewidth,align=center,font=\\small] {${s.title.trim() ? `\\textbf{${tex$3(s.title)}}` : ""}${s.title.trim() && s.text.trim() ? "\\\\" : ""}${tex$3(s.text)}};`);
				if (i > 0) out.push(`\\draw[kW!60,line width=1.2pt,-{Latex[length=2.2mm]}] (s${i - 1}.east) ++(2pt,0) -- ([xshift=-2pt]s${i}.west);`);
			});
			out.push("\\end{tikzpicture}");
		} else {
			out.push("\\begin{tabular}{@{}c@{\\hspace{0.8em}}p{0.75\\linewidth}@{}}");
			d.steps.forEach((s, i) => {
				out.push(`\\tikz[baseline=-0.7ex]\\node[circle,fill=kW,text=white,font=\\bfseries,minimum size=7mm,inner sep=0pt] {${i + 1}}; & ${s.title.trim() ? `\\textbf{${tex$3(s.title)}}` : ""}${s.title.trim() && s.text.trim() ? "\\newline " : ""}${tex$3(s.text)} \\\\[6pt]`);
			});
			out.push("\\end{tabular}");
		}
		out.push("\\end{center}", "\\endgroup");
		return out.join("\n") + "\n";
	}
	const drawnLatex = (d) => `\\begin{center}\n${drawingTikz(d)}\n\\end{center}\n`;
	function ratingDrawing(d) {
		const C = hex$7(d.color);
		const max = Math.max(1, Math.min(10, Math.round(d.max) || 5));
		const labelW = Math.min(6, Math.max(1, ...d.items.map((i) => textW(i.label))) + .4);
		const rowH = .6, r = .21, gap = .52;
		const W = labelW + max * gap + (d.show_value ? 1 : 0);
		const H = d.items.length * rowH + .1;
		const shapes = [];
		d.items.forEach((it, k) => {
			const y = H - (k + .5) * rowH;
			shapes.push({
				t: "text",
				x: 0,
				y,
				s: it.label,
				anchor: "west",
				size: 10,
				color: INK$6
			});
			const v = Math.max(0, Math.min(max, it.value));
			for (let i = 0; i < max; i++) {
				const cx = labelW + i * gap + r;
				const full = v >= i + 1, half = !full && v >= i + .5;
				if (d.symbol === "dots") {
					shapes.push({
						t: "circle",
						x: cx,
						y,
						r: r * .75,
						fill: full ? C : "FFFFFF",
						stroke: C,
						lw: .8
					});
					if (half) shapes.push({
						t: "poly",
						pts: clipLeft(Array.from({ length: 24 }, (_, j) => [cx + r * .75 * Math.cos(j * Math.PI / 12), y + r * .75 * Math.sin(j * Math.PI / 12)]), cx),
						fill: C
					});
				} else {
					const pts = starPts(cx, y, r);
					shapes.push({
						t: "poly",
						pts,
						fill: full ? C : "FFFFFF",
						stroke: C,
						lw: .7
					});
					if (half) shapes.push({
						t: "poly",
						pts: clipLeft(pts, cx),
						fill: C
					});
				}
			}
			if (d.show_value) shapes.push({
				t: "text",
				x: labelW + max * gap + .15,
				y,
				s: fmtNum(v),
				anchor: "west",
				size: 9,
				color: "777777"
			});
		});
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function gaugeDrawing(d) {
		const C = hex$7(d.color);
		const n = Math.max(1, d.items.length);
		const cellW = 3.6, ring = d.style === "ring";
		const H = ring ? 3.1 : 2.4;
		const shapes = [];
		d.items.forEach((it, i) => {
			const v = Math.max(0, Math.min(100, it.value));
			const cx = i * cellW + cellW / 2;
			if (ring) {
				const cy = 1.75, r = .95;
				shapes.push({
					t: "arc",
					x: cx,
					y: cy,
					r,
					a0: 90,
					a1: -270,
					stroke: tintHex$1(C, 18),
					lw: 7
				});
				if (v > 0) shapes.push({
					t: "arc",
					x: cx,
					y: cy,
					r,
					a0: 90,
					a1: 90 - 3.6 * v,
					stroke: C,
					lw: 7
				});
				shapes.push({
					t: "text",
					x: cx,
					y: cy,
					s: `${fmtNum(v)}%`,
					size: 13,
					bold: true,
					color: C
				});
				shapes.push({
					t: "text",
					x: cx,
					y: .3,
					s: it.label,
					size: 9.5,
					color: INK$6
				});
			} else {
				const cy = .85, r = 1.15;
				shapes.push({
					t: "arc",
					x: cx,
					y: cy,
					r,
					a0: 180,
					a1: 0,
					stroke: tintHex$1(C, 18),
					lw: 8
				});
				if (v > 0) shapes.push({
					t: "arc",
					x: cx,
					y: cy,
					r,
					a0: 180,
					a1: 180 - 1.8 * v,
					stroke: C,
					lw: 8
				});
				shapes.push({
					t: "text",
					x: cx,
					y: 1.15,
					s: `${fmtNum(v)}%`,
					size: 13,
					bold: true,
					color: C
				});
				shapes.push({
					t: "text",
					x: cx,
					y: .3,
					s: it.label,
					size: 9.5,
					color: INK$6
				});
			}
		});
		return {
			w: n * cellW,
			h: H,
			shapes
		};
	}
	function ganttDrawing(d) {
		const C = hex$7(d.color);
		const P = Math.max(1, Math.min(60, Math.round(d.periods) || 12));
		const nameW = Math.min(5, Math.max(2.5, ...d.tasks.map((t) => textW(t.name, 9.5) + .4)));
		const W = 15, colW = (W - nameW) / P, rowH = .62, headH = .6;
		const n = d.tasks.length;
		const H = headH + n * rowH + .1;
		const shapes = [];
		const top = H - headH;
		d.tasks.forEach((_, k) => {
			if (k % 2 === 0) shapes.push({
				t: "rect",
				x: 0,
				y: top - (k + 1) * rowH,
				w: W,
				h: rowH,
				fill: "F6F7F9"
			});
		});
		if (d.grid) for (let i = 0; i <= P; i++) shapes.push({
			t: "line",
			pts: [[nameW + i * colW, top - n * rowH], [nameW + i * colW, top]],
			stroke: "DDDDDD",
			lw: .4
		});
		shapes.push({
			t: "text",
			x: .1,
			y: top + headH / 2,
			s: d.unit,
			anchor: "west",
			size: 8.5,
			bold: true,
			color: "777777"
		});
		const every = colW < .45 ? Math.ceil(.45 / colW) : 1;
		for (let i = 0; i < P; i++) if (i % every === 0) shapes.push({
			t: "text",
			x: nameW + (i + .5) * colW,
			y: top + headH / 2,
			s: String(i + 1),
			size: 8.5,
			color: "777777"
		});
		shapes.push({
			t: "line",
			pts: [[0, top], [W, top]],
			stroke: GREY$5,
			lw: .6
		});
		d.tasks.forEach((t, k) => {
			const y = top - (k + .5) * rowH;
			shapes.push({
				t: "text",
				x: .1,
				y,
				s: t.name,
				anchor: "west",
				size: 9.5,
				color: INK$6,
				bold: !!t.milestone
			});
			const s = Math.max(1, Math.min(P, t.start)), e = Math.max(s, Math.min(P, t.end));
			if (t.milestone) {
				const x = nameW + (s - .5) * colW, r = .2;
				shapes.push({
					t: "poly",
					pts: [
						[x, y + r],
						[x + r, y],
						[x, y - r],
						[x - r, y]
					],
					fill: C
				});
			} else shapes.push({
				t: "rect",
				x: nameW + (s - 1) * colW + .04,
				y: y - .18,
				w: (e - s + 1) * colW - .08,
				h: .36,
				fill: C,
				r: .07
			});
		});
		shapes.push({
			t: "line",
			pts: [[0, top - n * rowH], [W, top - n * rowH]],
			stroke: GREY$5,
			lw: .6
		});
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const CHART_PALETTE = [
		"1F6FB5",
		"E65100",
		"2E7D32",
		"6A1B9A",
		"C62828",
		"00838F",
		"F9A825",
		"5D4037"
	];
	const CHART_W = {
		small: 8,
		medium: 11,
		large: 14
	};
	function chartColors(d, n) {
		const base = hex$7(d.color);
		return [base, ...CHART_PALETTE.filter((c) => c !== base)].slice(0, Math.max(n, 1)).concat(CHART_PALETTE).slice(0, Math.max(n, 1));
	}
	function chartDrawing(d) {
		var _CHART_W$d$size;
		const W = (_CHART_W$d$size = CHART_W[d.size]) !== null && _CHART_W$d$size !== void 0 ? _CHART_W$d$size : 11;
		const H = Math.round(W * .56 * 100) / 100;
		const shapes = [];
		const series = d.series.length ? d.series : [{
			name: "",
			values: []
		}];
		const n = d.labels.length;
		const pal = d.type === "pie" ? chartColors(d, n) : chartColors(d, series.length);
		const T = d.title.trim() ? .75 : .3;
		if (d.title.trim()) shapes.push({
			t: "text",
			x: W / 2,
			y: H - .35,
			s: d.title,
			size: 11,
			bold: true,
			color: INK$6
		});
		if (d.type === "pie") {
			const vals = d.labels.map((_, i) => {
				var _series$0$values$i;
				return Math.max(0, (_series$0$values$i = series[0].values[i]) !== null && _series$0$values$i !== void 0 ? _series$0$values$i : 0);
			});
			const total = vals.reduce((a, b) => a + b, 0) || 1;
			const r = Math.min((H - T - .4) / 2, W * .22);
			const cx = r + .6, cy = (H - T) / 2 + .1;
			let a = 90;
			vals.forEach((v, i) => {
				const sweep = v / total * 360;
				if (sweep > 0) shapes.push({
					t: "wedge",
					x: cx,
					y: cy,
					r,
					a0: a,
					a1: a - sweep,
					fill: pal[i % pal.length]
				});
				a -= sweep;
			});
			const lx = cx + r + .9, rowH = Math.min(.55, (H - T - .3) / Math.max(1, n));
			d.labels.forEach((lab, i) => {
				const y = H - T - .3 - i * rowH;
				shapes.push({
					t: "rect",
					x: lx,
					y: y - .13,
					w: .26,
					h: .26,
					fill: pal[i % pal.length],
					r: .04
				});
				shapes.push({
					t: "text",
					x: lx + .4,
					y,
					s: `${lab}  ${Math.round(vals[i] / total * 100)}%`,
					anchor: "west",
					size: 9.5,
					color: INK$6
				});
			});
			return {
				w: W,
				h: H,
				shapes
			};
		}
		const legend = d.legend && series.length > 1;
		const { top, step } = niceMax(Math.max(0, ...series.flatMap((s) => s.values.filter((v) => Number.isFinite(v)))));
		const B = (d.type === "hbar" ? .7 : .9) + (legend ? .5 : 0);
		if (legend) {
			let x = .3;
			series.forEach((s, j) => {
				shapes.push({
					t: "rect",
					x,
					y: .17,
					w: .26,
					h: .26,
					fill: pal[j % pal.length],
					r: .04
				});
				shapes.push({
					t: "text",
					x: x + .36,
					y: .3,
					s: s.name,
					anchor: "west",
					size: 9,
					color: INK$6
				});
				x += .36 + Math.max(.8, s.name.length * .17) + .5;
			});
		}
		if (d.type === "hbar") {
			const L = Math.min(4, Math.max(.8, ...d.labels.map((l) => textW(l, 9))) + .3);
			const x0 = L, y0 = B, pw = W - L - .4, ph = H - B - T;
			for (let v = 0; v <= top + 1e-9; v += step) {
				const x = x0 + v / top * pw;
				shapes.push({
					t: "line",
					pts: [[x, y0], [x, y0 + ph]],
					stroke: LIGHT$2,
					lw: .5
				});
				shapes.push({
					t: "text",
					x,
					y: y0 - .12,
					s: fmtNum(v),
					anchor: "north",
					size: 8,
					color: "777777"
				});
			}
			const gh = ph / Math.max(1, n), bh = gh * .72 / series.length;
			d.labels.forEach((lab, i) => {
				const gy = y0 + ph - (i + 1) * gh;
				shapes.push({
					t: "text",
					x: x0 - .12,
					y: gy + gh / 2,
					s: lab,
					anchor: "east",
					size: 9,
					color: INK$6
				});
				series.forEach((s, j) => {
					var _s$values$i;
					const v = Math.max(0, (_s$values$i = s.values[i]) !== null && _s$values$i !== void 0 ? _s$values$i : 0);
					shapes.push({
						t: "rect",
						x: x0,
						y: gy + gh * .14 + (series.length - 1 - j) * bh,
						w: v / top * pw,
						h: bh * .92,
						fill: pal[j % pal.length]
					});
				});
			});
			shapes.push({
				t: "line",
				pts: [[x0, y0], [x0, y0 + ph]],
				stroke: "999999",
				lw: .6
			});
			return {
				w: W,
				h: H,
				shapes
			};
		}
		const L = Math.max(.9, fmtNum(top).length * .17 + .35);
		const x0 = L, y0 = B, pw = W - L - .3, ph = H - B - T;
		for (let v = 0; v <= top + 1e-9; v += step) {
			const y = y0 + v / top * ph;
			shapes.push({
				t: "line",
				pts: [[x0, y], [x0 + pw, y]],
				stroke: LIGHT$2,
				lw: .5
			});
			shapes.push({
				t: "text",
				x: x0 - .12,
				y,
				s: fmtNum(v),
				anchor: "east",
				size: 8,
				color: "777777"
			});
		}
		const gw = pw / Math.max(1, n);
		d.labels.forEach((lab, i) => shapes.push({
			t: "text",
			x: x0 + (i + .5) * gw,
			y: y0 - .12,
			s: lab,
			anchor: "north",
			size: 9,
			color: INK$6
		}));
		if (d.type === "line") series.forEach((s, j) => {
			const pts = d.labels.map((_, i) => {
				var _s$values$i2;
				return [x0 + (i + .5) * gw, y0 + Math.max(0, (_s$values$i2 = s.values[i]) !== null && _s$values$i2 !== void 0 ? _s$values$i2 : 0) / top * ph];
			});
			if (pts.length > 1) shapes.push({
				t: "line",
				pts,
				stroke: pal[j % pal.length],
				lw: 1.6
			});
			for (const [x, y] of pts) shapes.push({
				t: "circle",
				x,
				y,
				r: .075,
				fill: pal[j % pal.length]
			});
		});
		else {
			const bw = gw * .72 / series.length;
			d.labels.forEach((_, i) => series.forEach((s, j) => {
				var _s$values$i3;
				const v = Math.max(0, (_s$values$i3 = s.values[i]) !== null && _s$values$i3 !== void 0 ? _s$values$i3 : 0);
				shapes.push({
					t: "rect",
					x: x0 + i * gw + gw * .14 + j * bw,
					y: y0,
					w: bw * .92,
					h: v / top * ph,
					fill: pal[j % pal.length]
				});
			}));
		}
		shapes.push({
			t: "line",
			pts: [[x0, y0], [x0 + pw, y0]],
			stroke: "999999",
			lw: .6
		});
		return {
			w: W,
			h: H,
			shapes
		};
	}
	// src/core/elements.ts
	const RAW = "H,Hydrogen,1.008,nm|He,Helium,4.0026,ng|Li,Lithium,6.94,al|Be,Beryllium,9.0122,ae|B,Boron,10.81,md|C,Carbon,12.011,nm|N,Nitrogen,14.007,nm|O,Oxygen,15.999,nm|F,Fluorine,18.998,ha|Ne,Neon,20.180,ng|Na,Sodium,22.990,al|Mg,Magnesium,24.305,ae|Al,Aluminium,26.982,pt|Si,Silicon,28.085,md|P,Phosphorus,30.974,nm|S,Sulfur,32.06,nm|Cl,Chlorine,35.45,ha|Ar,Argon,39.948,ng|K,Potassium,39.098,al|Ca,Calcium,40.078,ae|Sc,Scandium,44.956,tm|Ti,Titanium,47.867,tm|V,Vanadium,50.942,tm|Cr,Chromium,51.996,tm|Mn,Manganese,54.938,tm|Fe,Iron,55.845,tm|Co,Cobalt,58.933,tm|Ni,Nickel,58.693,tm|Cu,Copper,63.546,tm|Zn,Zinc,65.38,tm|Ga,Gallium,69.723,pt|Ge,Germanium,72.630,md|As,Arsenic,74.922,md|Se,Selenium,78.971,nm|Br,Bromine,79.904,ha|Kr,Krypton,83.798,ng|Rb,Rubidium,85.468,al|Sr,Strontium,87.62,ae|Y,Yttrium,88.906,tm|Zr,Zirconium,91.224,tm|Nb,Niobium,92.906,tm|Mo,Molybdenum,95.95,tm|Tc,Technetium,98,tm|Ru,Ruthenium,101.07,tm|Rh,Rhodium,102.91,tm|Pd,Palladium,106.42,tm|Ag,Silver,107.87,tm|Cd,Cadmium,112.41,tm|In,Indium,114.82,pt|Sn,Tin,118.71,pt|Sb,Antimony,121.76,md|Te,Tellurium,127.60,md|I,Iodine,126.90,ha|Xe,Xenon,131.29,ng|Cs,Caesium,132.91,al|Ba,Barium,137.33,ae|La,Lanthanum,138.91,la|Ce,Cerium,140.12,la|Pr,Praseodymium,140.91,la|Nd,Neodymium,144.24,la|Pm,Promethium,145,la|Sm,Samarium,150.36,la|Eu,Europium,151.96,la|Gd,Gadolinium,157.25,la|Tb,Terbium,158.93,la|Dy,Dysprosium,162.50,la|Ho,Holmium,164.93,la|Er,Erbium,167.26,la|Tm,Thulium,168.93,la|Yb,Ytterbium,173.05,la|Lu,Lutetium,174.97,la|Hf,Hafnium,178.49,tm|Ta,Tantalum,180.95,tm|W,Tungsten,183.84,tm|Re,Rhenium,186.21,tm|Os,Osmium,190.23,tm|Ir,Iridium,192.22,tm|Pt,Platinum,195.08,tm|Au,Gold,196.97,tm|Hg,Mercury,200.59,tm|Tl,Thallium,204.38,pt|Pb,Lead,207.2,pt|Bi,Bismuth,208.98,pt|Po,Polonium,209,pt|At,Astatine,210,ha|Rn,Radon,222,ng|Fr,Francium,223,al|Ra,Radium,226,ae|Ac,Actinium,227,ac|Th,Thorium,232.04,ac|Pa,Protactinium,231.04,ac|U,Uranium,238.03,ac|Np,Neptunium,237,ac|Pu,Plutonium,244,ac|Am,Americium,243,ac|Cm,Curium,247,ac|Bk,Berkelium,247,ac|Cf,Californium,251,ac|Es,Einsteinium,252,ac|Fm,Fermium,257,ac|Md,Mendelevium,258,ac|No,Nobelium,259,ac|Lr,Lawrencium,266,ac|Rf,Rutherfordium,267,tm|Db,Dubnium,268,tm|Sg,Seaborgium,269,tm|Bh,Bohrium,270,tm|Hs,Hassium,277,tm|Mt,Meitnerium,278,tm|Ds,Darmstadtium,281,tm|Rg,Roentgenium,282,tm|Cn,Copernicium,285,tm|Nh,Nihonium,286,pt|Fl,Flerovium,289,pt|Mc,Moscovium,290,pt|Lv,Livermorium,293,pt|Ts,Tennessine,294,ha|Og,Oganesson,294,ng";
	const FAM = {
		nm: "nonmetal",
		ng: "noble",
		al: "alkali",
		ae: "alkaline",
		tm: "transition",
		pt: "post",
		md: "metalloid",
		ha: "halogen",
		la: "lanthanide",
		ac: "actinide"
	};
	const ELEMENTS$1 = RAW.split("|").map((e, i) => {
		const [symbol, name, mass, f] = e.split(",");
		return {
			z: i + 1,
			symbol,
			name,
			mass,
			family: FAM[f]
		};
	});
	const FAMILY_COLORS = {
		nonmetal: "2E7D32",
		noble: "6A1B9A",
		alkali: "C62828",
		alkaline: "E65100",
		transition: "1F6FB5",
		post: "00838F",
		metalloid: "827717",
		halogen: "AD1457",
		lanthanide: "5D4037",
		actinide: "37474F"
	};
	function element(q) {
		var _ELEMENTS, _ELEMENTS$find, _ELEMENTS2;
		if (typeof q === "number") return (_ELEMENTS = ELEMENTS$1[q - 1]) !== null && _ELEMENTS !== void 0 ? _ELEMENTS : null;
		const t = q.trim().toLowerCase();
		return (_ELEMENTS$find = ELEMENTS$1.find((e) => e.symbol.toLowerCase() === t || e.name.toLowerCase() === t)) !== null && _ELEMENTS$find !== void 0 ? _ELEMENTS$find : Number(t) ? (_ELEMENTS2 = ELEMENTS$1[Number(t) - 1]) !== null && _ELEMENTS2 !== void 0 ? _ELEMENTS2 : null : null;
	}
	function shells(z) {
		const order = [
			[1, 0],
			[2, 0],
			[2, 1],
			[3, 0],
			[3, 1],
			[4, 0],
			[3, 2],
			[4, 1],
			[5, 0],
			[4, 2],
			[5, 1],
			[6, 0],
			[4, 3],
			[5, 2],
			[6, 1],
			[7, 0],
			[5, 3],
			[6, 2],
			[7, 1]
		];
		const out = [];
		let left = z;
		for (const [n, l] of order) {
			var _out;
			if (left <= 0) break;
			const k = Math.min(left, 2 * (2 * l + 1));
			out[n - 1] = ((_out = out[n - 1]) !== null && _out !== void 0 ? _out : 0) + k;
			left -= k;
		}
		return Array.from({ length: out.length }, (_, i) => {
			var _out$i;
			return (_out$i = out[i]) !== null && _out$i !== void 0 ? _out$i : 0;
		});
	}
	// src/core/science.ts
	const hex$6 = (c) => (/^#?[0-9a-fA-F]{6}$/.test(c) ? c.replace("#", "") : "1F6FB5").toUpperCase();
	const tex$2 = (s) => s.replace(/[\\{}$&#^_%~]/g, (c) => c === "\\" ? "\\textbackslash{}" : c === "^" ? "\\^{}" : c === "~" ? "\\~{}" : "\\" + c);
	const texMath = (s) => s.split(/(\$[^$]*\$)/).map((p, i) => i % 2 ? p : tex$2(p)).join("");
	const INK$5 = "333333";
	const GREY$4 = "999999";
	const SCIENCE_DEFAULTS = {
		plot: {
			title: "",
			xlabel: "Binding energy (eV)",
			ylabel: "Intensity (a.u.)",
			reverse_x: true,
			points: false,
			y_ticks: false,
			color: "1F6FB5",
			peaks: "458.8: Ti 2p3/2\n464.5: Ti 2p1/2",
			data: "BE, Ti 2p\n" + Array.from({ length: 61 }, (_, i) => {
				const x = 470 - i * .25;
				const g = (c, w, a) => a * Math.exp(-((x - c) ** 2) / (2 * w * w));
				return `${x.toFixed(2)}, ${(120 + (x < 461 ? 0 : 60) + g(458.8, .6, 1e3) + g(464.5, .9, 480)).toFixed(0)}`;
			}).join("\n")
		},
		circuit: {
			layout: "series",
			color: "000000",
			components: "battery 9 V\nswitch S\nresistor R1 = 100 Ω\nlamp L\nammeter"
		},
		feynman: {
			process: "annihilation",
			labels: [
				"e⁻",
				"e⁺",
				"μ⁻",
				"μ⁺",
				"γ"
			],
			color: "1F6FB5"
		},
		mo: {
			molecule: "O2",
			color: "1F6FB5"
		},
		bohr: {
			element: "Na",
			color: "1F6FB5"
		},
		element: {
			elements: "H, C, N, O, Fe, Ti",
			show_mass: true
		},
		hazard: {
			pictograms: ["flame", "exclam"],
			signal: "Danger",
			statements: "H225\nH319\nP210\nP280"
		},
		scheme: {
			steps: [
				{
					name: "ethanol",
					chemfig: "CH_3-CH_2-OH"
				},
				{
					name: "ethanal",
					chemfig: "CH_3-C(=[1]O)-[7]H"
				},
				{
					name: "ethanoic acid",
					chemfig: "CH_3-C(=[1]O)-[7]OH"
				}
			],
			arrows: [{
				above: "[O]",
				below: "K₂Cr₂O₇"
			}, {
				above: "[O]",
				below: "reflux"
			}]
		},
		algorithm: {
			title: "Bisection method",
			numbers: true,
			code: "function Bisect(f, a, b, tol)\n  while b - a > tol\n    m = (a + b) / 2\n    if f(a) * f(m) <= 0 then\n      b = m\n    else\n      a = m\n  return (a + b) / 2"
		},
		notebook: {
			date: "24 Nov 2026",
			title: "Sample 12: annealing in air",
			color: "37474F",
			layout: "beside",
			signature: false,
			sections: [
				{
					heading: "Aim",
					text: "Find whether 2 h at 450 °C removes the carbon contamination."
				},
				{
					heading: "Method",
					text: "Anneal in the tube furnace, 5 °C/min ramp, then XPS survey and C 1s region."
				},
				{
					heading: "Observations",
					text: "C 1s fell from 18 at.% to 4 at.%; the Ti 2p shape did not change."
				},
				{
					heading: "Result",
					text: "Annealing works; use it for samples 13-20."
				}
			]
		}
	};
	function parsePlotData(text) {
		const rows = text.split("\n").map((l) => l.trim()).filter((l) => l && !l.startsWith("#"));
		let names = [];
		const xs = [];
		const ys = [];
		for (const r of rows) {
			const nums = r.split(/[,;\t ]+/).filter((c) => c).map((c) => parseFloat(c.replace(/,/g, ".")));
			if (nums.some((n) => !Number.isFinite(n))) {
				if (!xs.length) names = r.split(/[,;\t]+/).map((c) => c.trim()).slice(1);
				continue;
			}
			xs.push(nums[0]);
			nums.slice(1).forEach((v, j) => {
				var _ys$j;
				(ys[j] = (_ys$j = ys[j]) !== null && _ys$j !== void 0 ? _ys$j : []).push(v);
			});
		}
		return {
			names,
			xs,
			ys
		};
	}
	function niceRange(lo, hi) {
		if (!(hi > lo)) hi = lo + 1;
		const { step } = niceMax(hi - lo, 5);
		return {
			a: Math.floor(lo / step) * step,
			b: Math.ceil(hi / step) * step,
			step
		};
	}
	const SERIES = [
		"1F6FB5",
		"E65100",
		"2E7D32",
		"6A1B9A",
		"C62828",
		"00838F"
	];
	function plotDrawing(d) {
		const W = 12, H = 7.2;
		const { names, xs, ys } = parsePlotData(d.data);
		const shapes = [];
		const L = d.y_ticks ? 1.5 : .8, B = 1.1, T = d.title.trim() ? .8 : .35;
		const pw = W - L - .3, ph = 6.1 - T;
		if (d.title.trim()) shapes.push({
			t: "text",
			x: W / 2,
			y: 6.8500000000000005,
			s: d.title,
			size: 11,
			bold: true,
			color: INK$5
		});
		const xr = niceRange(Math.min(...xs), Math.max(...xs));
		const all = ys.flat();
		const yr = niceRange(Math.min(0, ...all), Math.max(...all) * 1.05);
		const X = (x) => L + (d.reverse_x ? xr.b - x : x - xr.a) / (xr.b - xr.a) * pw;
		const Y = (y) => B + (y - yr.a) / (yr.b - yr.a) * ph;
		shapes.push({
			t: "rect",
			x: L,
			y: B,
			w: pw,
			h: ph,
			stroke: GREY$4,
			lw: .6
		});
		for (let v = xr.a; v <= xr.b + 1e-9; v += xr.step) {
			shapes.push({
				t: "line",
				pts: [[X(v), B], [X(v), 1.2200000000000002]],
				stroke: GREY$4,
				lw: .6
			});
			shapes.push({
				t: "text",
				x: X(v),
				y: .9800000000000001,
				s: fmtNum(Math.round(v * 1e3) / 1e3),
				anchor: "north",
				size: 8.5,
				color: INK$5
			});
		}
		if (d.y_ticks) for (let v = yr.a; v <= yr.b + 1e-9; v += yr.step) {
			shapes.push({
				t: "line",
				pts: [[L, Y(v)], [L + .12, Y(v)]],
				stroke: GREY$4,
				lw: .6
			});
			shapes.push({
				t: "text",
				x: L - .12,
				y: Y(v),
				s: fmtNum(Math.round(v * 1e3) / 1e3),
				anchor: "east",
				size: 8.5,
				color: INK$5
			});
		}
		shapes.push({
			t: "text",
			x: L + pw / 2,
			y: .25,
			s: d.xlabel,
			size: 10,
			color: INK$5
		});
		shapes.push({
			t: "text",
			x: L - (d.y_ticks ? 1.2 : .4),
			y: B + ph / 2,
			s: d.ylabel,
			size: 10,
			color: INK$5,
			rotate: 90
		});
		const base = hex$6(d.color);
		const pal = [base, ...SERIES.filter((c) => c !== base)];
		ys.forEach((col, j) => {
			const c = pal[j % pal.length];
			const pts = xs.map((x, i) => {
				var _col$i;
				return [X(x), Y((_col$i = col[i]) !== null && _col$i !== void 0 ? _col$i : 0)];
			});
			if (d.points) for (const [x, y] of pts) shapes.push({
				t: "circle",
				x,
				y,
				r: .05,
				fill: c
			});
			else if (pts.length > 1) shapes.push({
				t: "line",
				pts,
				stroke: c,
				lw: 1.1
			});
		});
		if (ys.length > 1) ys.forEach((_, j) => {
			var _names$j;
			const y = H - T - .35 - j * .42, x = L + pw - 2.6;
			shapes.push({
				t: "line",
				pts: [[x, y], [x + .5, y]],
				stroke: pal[j % pal.length],
				lw: 1.4
			});
			shapes.push({
				t: "text",
				x: x + .6,
				y,
				s: (_names$j = names[j]) !== null && _names$j !== void 0 ? _names$j : `Series ${j + 1}`,
				anchor: "west",
				size: 8.5,
				color: INK$5
			});
		});
		for (const line of d.peaks.split("\n")) {
			const m = /^\s*([-\d.]+)\s*[:|]\s*(.+)$/.exec(line);
			if (!m || !xs.length || !ys.length) continue;
			const px = parseFloat(m[1]);
			let k = 0;
			xs.forEach((x, i) => {
				if (Math.abs(x - px) < Math.abs(xs[k] - px)) k = i;
			});
			const py = Math.max(...ys.map((c) => {
				var _c$k;
				return (_c$k = c[k]) !== null && _c$k !== void 0 ? _c$k : 0;
			}));
			shapes.push({
				t: "line",
				pts: [[X(px), Y(py) + .1], [X(px), Y(py) + .45]],
				stroke: GREY$4,
				lw: .5
			});
			shapes.push({
				t: "text",
				x: X(px),
				y: Y(py) + .5,
				s: m[2].trim(),
				anchor: "south",
				size: 8.5,
				color: INK$5
			});
		}
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const CIRCUIT_PARTS = [
		"battery",
		"cell",
		"resistor",
		"lamp",
		"switch",
		"capacitor",
		"inductor",
		"diode",
		"led",
		"ammeter",
		"voltmeter",
		"motor",
		"fuse",
		"wire"
	];
	function part(kind, label, cx, cy, vertical, C) {
		const out = [];
		const P = (x, y) => vertical ? [cx - y, cy + x] : [cx + x, cy + y];
		const line = (pts, lw = .9) => out.push({
			t: "line",
			pts: pts.map(([x, y]) => P(x, y)),
			stroke: C,
			lw
		});
		const wire = (a) => {
			line([[-.6, 0], [-a, 0]]);
			line([[a, 0], [.6, 0]]);
		};
		const circle = (letter) => {
			wire(.3);
			const [x, y] = P(0, 0);
			out.push({
				t: "circle",
				x,
				y,
				r: .3,
				stroke: C,
				lw: .9,
				fill: "FFFFFF"
			});
			if (letter) out.push({
				t: "text",
				x,
				y,
				s: letter,
				size: 10,
				bold: true,
				color: C
			});
		};
		switch (kind) {
			case "resistor":
				wire(.4);
				line([
					[-.4, -.13],
					[.4, -.13],
					[.4, .13],
					[-.4, .13],
					[-.4, -.13]
				]);
				break;
			case "fuse":
				wire(.4);
				line([
					[-.4, -.1],
					[.4, -.1],
					[.4, .1],
					[-.4, .1],
					[-.4, -.1]
				]);
				line([[-.4, 0], [.4, 0]], .6);
				break;
			case "cell":
				wire(.06);
				line([[-.06, -.3], [-.06, .3]]);
				line([[.06, -.15], [.06, .15]], 2);
				break;
			case "battery":
				wire(.2);
				line([[-.2, -.3], [-.2, .3]]);
				line([[-.08, -.15], [-.08, .15]], 2);
				line([[.08, -.3], [.08, .3]]);
				line([[.2, -.15], [.2, .15]], 2);
				break;
			case "capacitor":
				wire(.07);
				line([[-.07, -.28], [-.07, .28]], 1.4);
				line([[.07, -.28], [.07, .28]], 1.4);
				break;
			case "inductor": {
				wire(.4);
				const pts = [];
				for (let k = 0; k < 4; k++) for (let a = 0; a <= 12; a++) {
					const t = Math.PI * a / 12;
					pts.push([-.4 + .2 * k + .1 - .1 * Math.cos(t), .12 * Math.sin(t)]);
				}
				line(pts);
				break;
			}
			case "switch":
				wire(.3);
				line([[-.3, 0], [.25, .25]]);
				{
					const [x, y] = P(-.3, 0);
					out.push({
						t: "circle",
						x,
						y,
						r: .04,
						fill: C
					});
				}
				{
					const [x, y] = P(.3, 0);
					out.push({
						t: "circle",
						x,
						y,
						r: .04,
						fill: C
					});
				}
				break;
			case "diode":
			case "led":
				wire(.2);
				out.push({
					t: "poly",
					pts: [
						P(-.2, -.2),
						P(-.2, .2),
						P(.18, 0)
					],
					fill: C
				});
				line([[.2, -.2], [.2, .2]], 1.2);
				if (kind === "led") {
					line([[0, .25], [.2, .45]], .7);
					line([[.12, .2], [.32, .4]], .7);
				}
				break;
			case "lamp": {
				circle("");
				const r = .21;
				line([[-.21, -.21], [r, r]]);
				line([[-.21, r], [r, -.21]]);
				break;
			}
			case "ammeter":
				circle("A");
				break;
			case "voltmeter":
				circle("V");
				break;
			case "motor":
				circle("M");
				break;
			default: line([[-.6, 0], [.6, 0]]);
		}
		if (label) {
			const [x, y] = P(0, .5);
			out.push({
				t: "text",
				x: vertical ? x - .05 : x,
				y,
				s: label,
				anchor: vertical ? "east" : "south",
				size: 9,
				color: INK$5
			});
		}
		return out;
	}
	function parseCircuit(text) {
		return text.split("\n").map((l) => l.trim()).filter((l) => l).map((l) => {
			const [k, ...rest] = l.split(/\s+/);
			return {
				kind: CIRCUIT_PARTS.includes(k.toLowerCase()) ? k.toLowerCase() : "resistor",
				label: CIRCUIT_PARTS.includes(k.toLowerCase()) ? rest.join(" ") : l
			};
		});
	}
	const CIRCUITIKZ = {
		battery: "battery",
		cell: "battery1",
		resistor: "R",
		lamp: "lamp",
		switch: "nos",
		capacitor: "C",
		inductor: "L",
		diode: "D",
		led: "leD",
		ammeter: "ammeter",
		voltmeter: "voltmeter",
		motor: "Telmech=M",
		fuse: "fuse",
		wire: "short"
	};
	const n3 = (v) => String(Math.round(v * 1e3) / 1e3);
	function circuitLatex(d) {
		const { tikz } = circuitBuild(d);
		return `\\begin{center}\n\\begin{circuitikz}[scale=1.4, color={rgb,255:red,${parseInt(hex$6(d.color).slice(0, 2), 16)};green,${parseInt(hex$6(d.color).slice(2, 4), 16)};blue,${parseInt(hex$6(d.color).slice(4, 6), 16)}}]\n${tikz.join("\n")}\n\\end{circuitikz}\n\\end{center}\n`;
	}
	function circuitBuild(d) {
		const C = hex$6(d.color);
		const parts = parseCircuit(d.components);
		const shapes = [];
		const tikz = [];
		const wire = (pts) => {
			shapes.push({
				t: "line",
				pts,
				stroke: C,
				lw: .9
			});
			if (Math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]) > 1e-6) tikz.push(`\\draw (${n3(pts[0][0])},${n3(pts[0][1])}) -- (${n3(pts[1][0])},${n3(pts[1][1])});`);
		};
		const place = (kind, label, cx, cy, vertical) => {
			var _CIRCUITIKZ$kind;
			shapes.push(...part(kind, label, cx, cy, vertical, C));
			const a = vertical ? [cx, cy - .6] : [cx - .6, cy], b = vertical ? [cx, cy + .6] : [cx + .6, cy];
			const lab = label.trim() ? `, l={${texMath(label.trim())}}` : "";
			tikz.push(`\\draw (${n3(a[0])},${n3(a[1])}) to[${(_CIRCUITIKZ$kind = CIRCUITIKZ[kind]) !== null && _CIRCUITIKZ$kind !== void 0 ? _CIRCUITIKZ$kind : "R"}${lab}] (${n3(b[0])},${n3(b[1])});`);
		};
		const dot = (x, y) => {
			shapes.push({
				t: "circle",
				x,
				y,
				r: .05,
				fill: C
			});
			tikz.push(`\\node[circ] at (${n3(x)},${n3(y)}) {};`);
		};
		if (d.layout === "parallel" && parts.length > 1) {
			const n = parts.length - 1, gap = 2.2, W = 1.5 + n * gap + .5, H = 3.2;
			wire([[.8, .4], [W - .6, .4]]);
			wire([[.8, 2.8000000000000003], [W - .6, 2.8000000000000003]]);
			wire([[.8, .4], [.8, H / 2 - .6]]);
			wire([[.8, 2.2], [.8, 2.8000000000000003]]);
			place(parts[0].kind, parts[0].label, .8, H / 2, true);
			parts.slice(1).forEach((p, i) => {
				const x = .8 + (i + 1) * gap;
				wire([[x, .4], [x, H / 2 - .6]]);
				wire([[x, 2.2], [x, 2.8000000000000003]]);
				place(p.kind, p.label, x, H / 2, true);
				dot(x, .4);
				dot(x, 2.8000000000000003);
			});
			return {
				drawing: pad({
					w: W,
					h: 3.5,
					shapes
				}, 1.4, .2),
				tikz
			};
		}
		const n = Math.max(1, parts.length);
		const top = Math.ceil(n / 2), side = n - top;
		const W = Math.max(5, top * 1.9 + 1), H = side ? 3.6 : 3;
		const x0 = .9, x1 = W - .3, y0 = .3, y1 = H - .3;
		const slots = [];
		slots.push({
			cx: x0,
			cy: (y0 + y1) / 2,
			v: true
		});
		const topN = Math.max(0, Math.ceil((n - 1) * .6)), botN = n - 1 - topN;
		for (let i = 0; i < topN; i++) slots.push({
			cx: x0 + (i + 1) * (x1 - x0) / (topN + 1),
			cy: y1,
			v: false
		});
		for (let i = 0; i < botN; i++) slots.push({
			cx: x1 - (i + 1) * (x1 - x0) / (botN + 1),
			cy: y0,
			v: false
		});
		const segs = [
			[
				x0,
				y0,
				x0,
				y1
			],
			[
				x0,
				y1,
				x1,
				y1
			],
			[
				x1,
				y1,
				x1,
				y0
			],
			[
				x1,
				y0,
				x0,
				y0
			]
		];
		for (const [ax, ay, bx, by] of segs) {
			const vert = ax === bx;
			const here = slots.filter((s) => vert ? s.v && Math.abs(s.cx - ax) < 1e-6 : !s.v && Math.abs(s.cy - ay) < 1e-6);
			const along = (s) => vert ? s.cy : s.cx;
			const a = vert ? ay : ax, b = vert ? by : bx;
			const cuts = here.map(along).sort((p, q) => a < b ? p - q : q - p);
			let start = a;
			for (const c of cuts) {
				const e = a < b ? c - .6 : c + .6;
				wire(vert ? [[ax, start], [ax, e]] : [[start, ay], [e, ay]]);
				start = a < b ? c + .6 : c - .6;
			}
			wire(vert ? [[ax, start], [ax, b]] : [[start, ay], [b, ay]]);
		}
		parts.forEach((p, i) => {
			const s = slots[i];
			if (s) place(p.kind, p.label, s.cx, s.cy, s.v);
		});
		return {
			drawing: pad({
				w: W + .2,
				h: H,
				shapes
			}, 1.4, .6),
			tikz
		};
	}
	const LABEL_TEX = {
		"e⁻": "$e^-$",
		"e⁺": "$e^+$",
		"μ⁻": "$\\mu^-$",
		"μ⁺": "$\\mu^+$",
		"γ": "$\\gamma$",
		"ν̄": "$\\bar\\nu_e$",
		"W⁻": "$W^-$",
		"u": "$u$",
		"d": "$d$"
	};
	const labelTex = (s) => {
		var _LABEL_TEX$s;
		return (_LABEL_TEX$s = LABEL_TEX[s]) !== null && _LABEL_TEX$s !== void 0 ? _LABEL_TEX$s : texMath(s);
	};
	function feynmanLatex(d) {
		const L = (i) => {
			var _d$labels$i2;
			return labelTex((_d$labels$i2 = d.labels[i]) !== null && _d$labels$i2 !== void 0 ? _d$labels$i2 : "");
		};
		const v = (name, x, y, label) => `\\vertex (${name}) at (${x},${y})${label !== void 0 ? ` {${label}}` : ""};`;
		let vs, edges;
		switch (d.process) {
			case "scattering":
				vs = [
					v("a", .6, 3.4, L(0)),
					v("b", .6, 0, L(1)),
					v("c", 4.4, 3.4, L(2)),
					v("d", 4.4, 0, L(3)),
					v("v1", 2.5, 2.7),
					v("v2", 2.5, .7)
				];
				edges = `(a) -- [fermion] (v1) -- [fermion] (c), (b) -- [fermion] (v2) -- [fermion] (d), (v1) -- [photon, edge label=${L(4)}] (v2)`;
				break;
			case "compton":
				vs = [
					v("a", .6, .2, L(0)),
					v("p", .6, 3.2, L(1)),
					v("c", 5, .2, L(2)),
					v("q", 5, 3.2, L(3)),
					v("v1", 2, 1.7),
					v("v2", 3.6, 1.7)
				];
				edges = `(a) -- [fermion] (v1) -- [fermion, edge label'=${L(4)}] (v2) -- [fermion] (c), (p) -- [photon] (v1), (v2) -- [photon] (q)`;
				break;
			case "beta":
				vs = [
					v("a", .6, 1.2, L(0)),
					v("b", 5, .4, L(1)),
					v("c", 5.2, 3.2, L(2)),
					v("d", 5.2, 1.7, L(3)),
					v("v1", 2.4, 1.2),
					v("v2", 3.8, 2.4)
				];
				edges = `(a) -- [fermion] (v1) -- [fermion] (b), (v1) -- [boson, edge label=${L(4)}] (v2), (v2) -- [fermion] (c), (d) -- [fermion] (v2)`;
				break;
			default:
				vs = [
					v("a", .5, 3.2, L(0)),
					v("b", .5, .2, L(1)),
					v("c", 5.1, 3.2, L(2)),
					v("d", 5.1, .2, L(3)),
					v("v1", 1.8, 1.7),
					v("v2", 3.8, 1.7)
				];
				edges = `(a) -- [fermion] (v1) -- [fermion] (b), (v1) -- [photon, edge label=${L(4)}] (v2), (v2) -- [fermion] (c), (d) -- [fermion] (v2)`;
		}
		const rgb = hex$6(d.color);
		return `\\begin{center}\n\\begin{tikzpicture}[color={rgb,255:red,${parseInt(rgb.slice(0, 2), 16)};green,${parseInt(rgb.slice(2, 4), 16)};blue,${parseInt(rgb.slice(4, 6), 16)}}]\n\\begin{feynman}\n${vs.join("\n")}\n\\diagram* { ${edges} };\n\\end{feynman}\n\\end{tikzpicture}\n\\end{center}\n`;
	}
	function fill(n, levels) {
		const out = [];
		for (let k = 0; k < Math.min(n, levels); k++) out.push([k, true]);
		for (let k = 0; k < Math.min(Math.max(0, n - levels), levels); k++) out.push([k, false]);
		return out;
	}
	function moLatex(d) {
		var _element$z, _element;
		const sym = d.molecule.replace(/2$/, "");
		const z = (_element$z = (_element = element(sym)) === null || _element === void 0 ? void 0 : _element.z) !== null && _element$z !== void 0 ? _element$z : 8;
		const one = (e) => e >= 2 ? "pair" : e === 1 ? "up" : "";
		const many = (e, levels) => {
			const out = Array.from({ length: levels }, () => "");
			for (const [k, up] of fill(e, levels)) out[k] = up ? "up" : "pair";
			return out;
		};
		const name = sym.replace(/[^A-Za-z]/g, "");
		const head = `\\begin{center}\n\\begin{modiagram}[labels, names]\n`;
		const foot = `\\EnergyAxis\n\\end{modiagram}\n\\end{center}\n`;
		if (z <= 2) {
			const ao = one(z), mo = 2 * z;
			return head + `\\atom[${name}]{left}{1s={;${ao}}}\n\\atom[${name}]{right}{1s={;${ao}}}\n\\molecule[${name}$_2$]{1sMO={.75;${one(Math.min(2, mo))},${one(Math.max(0, mo - 2))}}}\n` + foot;
		}
		const val = z - 2;
		const swap = z >= 8;
		const atom = `2s={;${one(Math.min(2, val))}}, 2p={6.2;${many(Math.max(0, val - 2), 3).join(",")}}`;
		const order = [
			["s", 1],
			["sa", 1],
			...swap ? [["sp", 1], ["pp", 2]] : [["pp", 2], ["sp", 1]],
			["pa", 2],
			["spa", 1]
		];
		let left = 2 * val;
		const e = {};
		for (const [k, n] of order) {
			const got = Math.min(left, 2 * n);
			left -= got;
			e[k] = n === 1 ? [one(got)] : many(got, 2);
		}
		const energy = swap ? "1.6/1.8,.8/.6" : ".8/1.8,1.5/.6";
		return head + `\\atom[${name}]{left}{${atom}}\n\\atom[${name}]{right}{${atom}}\n\\molecule[${name}$_2$]{2sMO={.75;${e.s[0]},${e.sa[0]}}, 2pMO={${energy};${e.sp[0]},${e.pp.join(",")},${e.pa.join(",")},${e.spa[0]}}}\n` + foot;
	}
	function bohrDrawing(d) {
		var _element2;
		const C = hex$6(d.color);
		const el = (_element2 = element(d.element)) !== null && _element2 !== void 0 ? _element2 : element(11);
		const sh = shells(el.z);
		const R0 = .55, step = .42;
		const Rmax = R0 + step * sh.length;
		const cx = Rmax + .1, cy = Rmax + .6;
		const shapes = [];
		shapes.push({
			t: "circle",
			x: cx,
			y: cy,
			r: R0 * .8,
			fill: C
		});
		shapes.push({
			t: "text",
			x: cx,
			y: cy,
			s: el.symbol,
			size: 11,
			bold: true,
			color: "FFFFFF"
		});
		sh.forEach((n, k) => {
			const r = R0 + step * (k + 1);
			shapes.push({
				t: "circle",
				x: cx,
				y: cy,
				r,
				stroke: GREY$4,
				lw: .6
			});
			for (let i = 0; i < n; i++) {
				const a = Math.PI / 2 + i * 2 * Math.PI / n;
				shapes.push({
					t: "circle",
					x: cx + r * Math.cos(a),
					y: cy + r * Math.sin(a),
					r: .07,
					fill: C
				});
			}
		});
		shapes.push({
			t: "text",
			x: cx,
			y: .3,
			s: `${el.name} (${sh.join(", ")})`,
			size: 9.5,
			color: INK$5
		});
		return {
			w: 2 * cx,
			h: cy + Rmax + .1,
			shapes
		};
	}
	function elementTilesDrawing(d) {
		const els = d.elements.split(/[,\s]+/).map((s) => element(s)).filter((e) => e);
		const S = 2.2, gap = .25;
		const shapes = [];
		els.forEach((e, i) => {
			const x = i * 2.45, C = FAMILY_COLORS[e.family];
			shapes.push({
				t: "rect",
				x,
				y: 0,
				w: S,
				h: S,
				fill: tintHex(C, 14),
				stroke: C,
				lw: 1,
				r: .08
			});
			shapes.push({
				t: "text",
				x: x + .15,
				y: 2.0500000000000003,
				s: String(e.z),
				anchor: "north west",
				size: 9,
				color: INK$5
			});
			shapes.push({
				t: "text",
				x: x + S / 2,
				y: 1.2200000000000002,
				s: e.symbol,
				size: 99,
				bold: true,
				color: C
			});
			shapes.push({
				t: "text",
				x: x + S / 2,
				y: .5,
				s: e.name,
				size: e.name.length > 10 ? 7 : 8.5,
				color: INK$5
			});
			if (d.show_mass) shapes.push({
				t: "text",
				x: x + S / 2,
				y: .18,
				s: e.mass,
				size: 7.5,
				color: "666666"
			});
		});
		return {
			w: Math.max(S, els.length * 2.45 - gap),
			h: S,
			shapes
		};
	}
	function tintHex(c, pct) {
		const h = hex$6(c);
		return [
			0,
			2,
			4
		].map((i) => Math.round(255 - (255 - parseInt(h.slice(i, i + 2), 16)) * pct / 100).toString(16).padStart(2, "0")).join("").toUpperCase();
	}
	const GHS = [
		[
			"explos",
			"Explosive",
			"💥",
			"bomb"
		],
		[
			"flame",
			"Flammable",
			"🔥",
			"fire"
		],
		[
			"flame-O",
			"Oxidising",
			"⭘",
			"fire-alt"
		],
		[
			"bottle",
			"Gas under pressure",
			"🧯",
			"prescription-bottle"
		],
		[
			"acid",
			"Corrosive",
			"🧪",
			"flask"
		],
		[
			"skull",
			"Acute toxicity",
			"☠",
			"skull-crossbones"
		],
		[
			"exclam",
			"Harmful / irritant",
			"❗",
			"exclamation"
		],
		[
			"health",
			"Health hazard",
			"⚕",
			"user-injured"
		],
		[
			"aqpol",
			"Environmental hazard",
			"🐟",
			"fish"
		]
	];
	const GHS_TEXT = {
		H200: "Unstable explosive.",
		H220: "Extremely flammable gas.",
		H222: "Extremely flammable aerosol.",
		H224: "Extremely flammable liquid and vapour.",
		H225: "Highly flammable liquid and vapour.",
		H226: "Flammable liquid and vapour.",
		H228: "Flammable solid.",
		H270: "May cause or intensify fire; oxidiser.",
		H272: "May intensify fire; oxidiser.",
		H280: "Contains gas under pressure; may explode if heated.",
		H290: "May be corrosive to metals.",
		H300: "Fatal if swallowed.",
		H301: "Toxic if swallowed.",
		H302: "Harmful if swallowed.",
		H304: "May be fatal if swallowed and enters airways.",
		H310: "Fatal in contact with skin.",
		H311: "Toxic in contact with skin.",
		H312: "Harmful in contact with skin.",
		H314: "Causes severe skin burns and eye damage.",
		H315: "Causes skin irritation.",
		H317: "May cause an allergic skin reaction.",
		H318: "Causes serious eye damage.",
		H319: "Causes serious eye irritation.",
		H330: "Fatal if inhaled.",
		H331: "Toxic if inhaled.",
		H332: "Harmful if inhaled.",
		H334: "May cause allergy or asthma symptoms or breathing difficulties if inhaled.",
		H335: "May cause respiratory irritation.",
		H336: "May cause drowsiness or dizziness.",
		H340: "May cause genetic defects.",
		H341: "Suspected of causing genetic defects.",
		H350: "May cause cancer.",
		H351: "Suspected of causing cancer.",
		H360: "May damage fertility or the unborn child.",
		H370: "Causes damage to organs.",
		H372: "Causes damage to organs through prolonged or repeated exposure.",
		H400: "Very toxic to aquatic life.",
		H410: "Very toxic to aquatic life with long lasting effects.",
		H411: "Toxic to aquatic life with long lasting effects.",
		H412: "Harmful to aquatic life with long lasting effects.",
		P201: "Obtain special instructions before use.",
		P210: "Keep away from heat, hot surfaces, sparks, open flames and other ignition sources. No smoking.",
		P233: "Keep container tightly closed.",
		P260: "Do not breathe dust/fume/gas/mist/vapours/spray.",
		P261: "Avoid breathing dust/fume/gas/mist/vapours/spray.",
		P264: "Wash hands thoroughly after handling.",
		P270: "Do not eat, drink or smoke when using this product.",
		P271: "Use only outdoors or in a well-ventilated area.",
		P273: "Avoid release to the environment.",
		P280: "Wear protective gloves/protective clothing/eye protection/face protection.",
		P301: "IF SWALLOWED:",
		P302: "IF ON SKIN:",
		P304: "IF INHALED:",
		P305: "IF IN EYES:",
		P310: "Immediately call a POISON CENTER/doctor.",
		P338: "Remove contact lenses, if present and easy to do. Continue rinsing.",
		P351: "Rinse cautiously with water for several minutes.",
		P403: "Store in a well-ventilated place.",
		P501: "Dispose of contents/container in accordance with local regulations."
	};
	function hazardDrawing(d) {
		const pics = d.pictograms.map((p) => GHS.find(([k]) => k === p)).filter(Boolean);
		const S = 1.7, gap = .35;
		const shapes = [];
		pics.forEach(([, , ch, fa], i) => {
			const cx = i * 2.05 + S / 2, cy = S / 2 + (d.signal ? .55 : 0);
			shapes.push({
				t: "poly",
				pts: [
					[cx, cy + S / 2],
					[cx + S / 2, cy],
					[cx, cy - S / 2],
					[cx - S / 2, cy]
				],
				fill: "FFFFFF",
				stroke: "D50000",
				lw: 3
			});
			shapes.push({
				t: "text",
				x: cx,
				y: cy,
				s: ch,
				tex: `\\faIcon{${fa}}`,
				size: 99,
				color: "000000"
			});
		});
		const W = Math.max(S, pics.length * 2.05 - gap);
		if (d.signal) shapes.push({
			t: "text",
			x: W / 2,
			y: .15,
			s: d.signal.toUpperCase(),
			size: 13,
			bold: true,
			color: d.signal === "Danger" ? "D50000" : "000000"
		});
		return {
			w: W,
			h: S + (d.signal ? .55 : 0),
			shapes
		};
	}
	const hazardLines = (d) => d.statements.split("\n").map((l) => l.trim().toUpperCase()).filter((l) => /^[HP]\d{3}$/.test(l)).map((code) => {
		var _GHS_TEXT$code;
		return [code, (_GHS_TEXT$code = GHS_TEXT[code]) !== null && _GHS_TEXT$code !== void 0 ? _GHS_TEXT$code : ""];
	});
	function hazardLatex(d) {
		const lines = hazardLines(d).map(([c, t]) => `\\textbf{${c}}\\quad ${tex$2(t)}`).join("\\\\\n");
		return scienceDrawn(hazardDrawing(d)) + (lines ? `\\begin{flushleft}\\small\n${lines}\n\\end{flushleft}\n` : "");
	}
	const chemText = (s) => texMath(s).replace(/₀|₁|₂|₃|₄|₅|₆|₇|₈|₉/g, (c) => `\\textsubscript{${"₀₁₂₃₄₅₆₇₈₉".indexOf(c)}}`);
	function schemeLatex(d) {
		const parts = [];
		d.steps.forEach((s, i) => {
			if (i > 0) {
				var _d$arrows;
				const a = (_d$arrows = d.arrows[i - 1]) !== null && _d$arrows !== void 0 ? _d$arrows : {
					above: "",
					below: ""
				};
				parts.push(`\\arrow{->[${chemText(a.above)}][${chemText(a.below)}]}`);
			}
			parts.push(`\\chemname{\\chemfig{${s.chemfig.trim() || "?"}}}{${tex$2(s.name)}}`);
		});
		return `\\begin{center}\n\\schemestart\n${parts.join("\n")}\n\\schemestop\n\\end{center}\n\\vspace{1.5em}\n`;
	}
	function algorithmLatex(d) {
		const lines = d.code.split("\n").filter((l) => l.trim());
		const out = [];
		const stack = [];
		const indent = (l) => l.length - l.trimStart().length;
		const close = (ind) => {
			while (stack.length && stack[stack.length - 1].ind >= ind) out.push(stack.pop().end);
		};
		const txt = (s) => texMath(s.replace(/\s*(then|do|:)\s*$/i, "")).replace(/<=/g, "$\\le$").replace(/>=/g, "$\\ge$").replace(/!=/g, "$\\ne$").replace(/ \* /g, " $\\cdot$ ").replace(/\\textbackslash\{\}leftarrow/g, "$\\leftarrow$");
		for (const raw of lines) {
			const ind = indent(raw);
			const l = raw.trim();
			if (/^(else\b|else if\b|elseif\b)/i.test(l)) close(ind + 1);
			else close(ind);
			let m;
			if (m = /^(function|procedure)\s+(\w+)\s*\((.*)\)\s*:?$/i.exec(l)) {
				out.push(`\\Function{${m[2]}}{${txt(m[3])}}`);
				stack.push({
					ind,
					end: "\\EndFunction"
				});
			} else if (m = /^(else if|elseif)\s+(.*)$/i.exec(l)) out.push(`\\ElsIf{${txt(m[2])}}`);
			else if (/^else\s*:?$/i.test(l)) out.push("\\Else");
			else if (m = /^if\s+(.*)$/i.exec(l)) {
				out.push(`\\If{${txt(m[1])}}`);
				stack.push({
					ind,
					end: "\\EndIf"
				});
			} else if (m = /^for\s+(.*)$/i.exec(l)) {
				out.push(`\\For{${txt(m[1])}}`);
				stack.push({
					ind,
					end: "\\EndFor"
				});
			} else if (m = /^while\s+(.*)$/i.exec(l)) {
				out.push(`\\While{${txt(m[1])}}`);
				stack.push({
					ind,
					end: "\\EndWhile"
				});
			} else if (m = /^return\s*(.*)$/i.exec(l)) out.push(`\\State \\Return ${txt(m[1])}`);
			else out.push(`\\State ${txt(l).replace(/^(\w+)\s*=\s*/, "$1 $\\gets$ ")}`);
		}
		close(-1);
		return `\\begin{algorithm}[H]\n${d.title.trim() ? `\\caption{${tex$2(d.title.trim())}}\n` : ""}\\begin{algorithmic}${d.numbers ? "[1]" : ""}\n${out.join("\n")}\n\\end{algorithmic}\n\\end{algorithm}\n`;
	}
	function notebookSections(d) {
		if (d.sections) return d.sections;
		return [
			["Aim", d.aim],
			["Method", d.method],
			["Observations", d.observations],
			["Result", d.result]
		].filter(([, v]) => v && v.trim()).map(([heading, text]) => ({
			heading,
			text
		}));
	}
	function parseNoteText(text) {
		const out = [];
		let para = [];
		const flush = () => {
			if (para.length) {
				out.push({
					t: "p",
					text: para.join(" ")
				});
				para = [];
			}
		};
		for (const raw of text.split("\n")) {
			const l = raw.trim();
			const last = out[out.length - 1];
			let m;
			if (!l) {
				flush();
				continue;
			}
			if (m = /^\[( |x|X|✓)\]\s+(.*)$/.exec(l)) {
				flush();
				const it = [m[1] !== " ", m[2]];
				if ((last === null || last === void 0 ? void 0 : last.t) === "check") last.items.push(it);
				else out.push({
					t: "check",
					items: [it]
				});
			} else if (m = /^[-•*]\s+(.*)$/.exec(l)) {
				flush();
				if ((last === null || last === void 0 ? void 0 : last.t) === "ul") last.items.push(m[1]);
				else out.push({
					t: "ul",
					items: [m[1]]
				});
			} else if (m = /^\d+[.)]\s+(.*)$/.exec(l)) {
				flush();
				if ((last === null || last === void 0 ? void 0 : last.t) === "ol") last.items.push(m[1]);
				else out.push({
					t: "ol",
					items: [m[1]]
				});
			} else if (l.startsWith("|")) {
				flush();
				const cells = l.replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
				if (cells.every((c) => /^:?-{2,}:?$/.test(c))) continue;
				if ((last === null || last === void 0 ? void 0 : last.t) === "table") last.rows.push(cells);
				else out.push({
					t: "table",
					rows: [cells]
				});
			} else para.push(l);
		}
		flush();
		return out;
	}
	function noteInline(s) {
		return s.split(/(\$[^$]*\$)/).map((p, i) => i % 2 ? p : tex$2(p).replace(/\*\*([^*]+)\*\*/g, "\\textbf{$1}").replace(/\*([^*]+)\*/g, "\\emph{$1}")).join("");
	}
	function noteBodyLatex(text) {
		return parseNoteText(text).map((b) => {
			switch (b.t) {
				case "p": return noteInline(b.text) + "\\par";
				case "ul": return `\\begin{itemize}\\setlength{\\itemsep}{0pt}\\setlength{\\topsep}{2pt}\n${b.items.map((x) => `\\item ${noteInline(x)}`).join("\n")}\n\\end{itemize}`;
				case "ol": return `\\begin{enumerate}\\setlength{\\itemsep}{0pt}\\setlength{\\topsep}{2pt}\n${b.items.map((x) => `\\item ${noteInline(x)}`).join("\n")}\n\\end{enumerate}`;
				case "check": return b.items.map(([on, x]) => `\\noindent\\makebox[1.3em][l]{${on ? "$\\boxtimes$" : "$\\square$"}}${noteInline(x)}\\par`).join("\n");
				case "table": {
					const n = Math.max(...b.rows.map((r) => r.length));
					const row = (r, head) => Array.from({ length: n }, (_, i) => {
						var _r$i, _r$i2;
						return head ? `\\textbf{${noteInline((_r$i = r[i]) !== null && _r$i !== void 0 ? _r$i : "")}}` : noteInline((_r$i2 = r[i]) !== null && _r$i2 !== void 0 ? _r$i2 : "");
					}).join(" & ") + " \\\\";
					return `\\par\\smallskip{\\small\\begin{tabular}{${"l".repeat(n)}}\\hline\n${row(b.rows[0], true)}\\hline\n${b.rows.slice(1).map((r) => row(r, false)).join("\n")}\n\\hline\\end{tabular}}\\par\\smallskip`;
				}
			}
		}).join("\n");
	}
	function notebookRefs(d) {
		var _d$entry, _d$page, _d$time, _d$author$trim, _d$author, _d$continued_from$tri, _d$continued_from, _d$continued_on$trim, _d$continued_on;
		const entry = (_d$entry = d.entry) === null || _d$entry === void 0 ? void 0 : _d$entry.trim(), page = (_d$page = d.page) === null || _d$page === void 0 ? void 0 : _d$page.trim(), time = (_d$time = d.time) === null || _d$time === void 0 ? void 0 : _d$time.trim();
		const left = entry ? `Entry ${entry}${d.title ? ": " + d.title : ""}` : d.title;
		const date = time ? [d.date, time].filter(Boolean).join(", ") : d.date;
		return {
			left,
			right: page ? [`p. ${page}`, date].filter(Boolean).join(" · ") : date,
			author: (_d$author$trim = (_d$author = d.author) === null || _d$author === void 0 ? void 0 : _d$author.trim()) !== null && _d$author$trim !== void 0 ? _d$author$trim : "",
			from: (_d$continued_from$tri = (_d$continued_from = d.continued_from) === null || _d$continued_from === void 0 ? void 0 : _d$continued_from.trim()) !== null && _d$continued_from$tri !== void 0 ? _d$continued_from$tri : "",
			on: (_d$continued_on$trim = (_d$continued_on = d.continued_on) === null || _d$continued_on === void 0 ? void 0 : _d$continued_on.trim()) !== null && _d$continued_on$trim !== void 0 ? _d$continued_on$trim : ""
		};
	}
	function notebookLatex(d) {
		var _d$author$trim2, _d$author2;
		const C = hex$6(d.color);
		const above = d.layout === "above";
		const sec = notebookSections(d).filter((x) => x.heading.trim() || x.text.trim()).map((x) => {
			const body = noteBodyLatex(x.text);
			const simple = !/\\begin|\\par\n|\\noindent/.test(body.replace(/\\par$/, ""));
			return above || !simple ? `{\\sffamily\\bfseries\\color{kW}${tex$2(x.heading)}}\\par\\nopagebreak\\smallskip\n${body}\\par\\medskip\n` : `\\textbf{${tex$2(x.heading)}}\\quad ${body}\\smallskip\n`;
		}).join("");
		const nb = notebookRefs(d);
		const line = (label, who) => `\\noindent ${label}: \\begin{tabular}[t]{@{}c@{}}\\rule{6cm}{0.4pt}${who ? `\\\\[-2pt]{\\footnotesize ${tex$2(who)}}` : ""}\\end{tabular}\\hfill Date: \\rule{3cm}{0.4pt}\\par\\medskip\n`;
		const sign = d.witness === void 0 ? d.signature ? "\\par\\bigskip\\noindent Signed: \\rule{5cm}{0.4pt}\\hfill Witness: \\rule{5cm}{0.4pt}\\par\\smallskip\n\\noindent Date: \\rule{3cm}{0.4pt}\\par\n" : "" : (d.signature || d.witness ? "\\par\\bigskip\n" : "") + (d.signature ? line("Signed", (_d$author$trim2 = (_d$author2 = d.author) === null || _d$author2 === void 0 ? void 0 : _d$author2.trim()) !== null && _d$author$trim2 !== void 0 ? _d$author$trim2 : "") : "") + (d.witness ? line("Witnessed by", "") + "{\\footnotesize\\itshape I have read and understood this entry.}\\par\n" : "");
		const meta = nb.author || nb.from ? `{\\small${nb.author ? ` Author: ${tex$2(nb.author)}` : ""}\\hfill${nb.from ? ` \\textit{Continued from ${tex$2(nb.from)}}` : ""}}\\par\\smallskip\n` : "";
		const on = nb.on ? `\\par\\smallskip{\\small\\hfill\\textit{Continued on ${tex$2(nb.on)}} $\\rightarrow$}\\par\n` : "";
		return `\\begingroup\\definecolor{kW}{HTML}{${C}}\n\\begin{tcolorbox}[enhanced,breakable,colback=kW!4,colframe=kW,boxrule=0.6pt,arc=1pt,fonttitle=\\bfseries\\sffamily,title={${tex$2(nb.left)}\\hfill ${tex$2(nb.right)}},left=6pt,right=6pt]\n` + meta + sec + on + sign + "\\end{tcolorbox}\n\\endgroup\n";
	}
	const scienceDrawn = (d) => `\\begin{center}\n${drawingTikz(d)}\n\\end{center}\n`;
	// src/core/science2.ts
	const hex$5 = (c) => (/^#?[0-9a-fA-F]{6}$/.test(c) ? c.replace("#", "") : "1F6FB5").toUpperCase();
	const INK$4 = "333333";
	const GREY$3 = "999999";
	const LIGHT$1 = "E8E8E8";
	const num$2 = (s) => parseFloat(String(s).replace(",", "."));
	const lines$2 = (s) => s.split("\n").map((l) => l.trim()).filter((l) => l);
	function arrow(a, b, C, lw = 1.2, head = .18) {
		const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
		const bx = b[0] - ux * head, by = b[1] - uy * head;
		return [{
			t: "line",
			pts: [a, [bx, by]],
			stroke: C,
			lw
		}, {
			t: "poly",
			pts: [
				b,
				[bx - uy * head * .5, by + ux * head * .5],
				[bx + uy * head * .5, by - ux * head * .5]
			],
			fill: C
		}];
	}
	const text$3 = (x, y, s, o = {}) => _objectSpread2({
		t: "text",
		x,
		y,
		s,
		size: 9.5,
		color: INK$4
	}, o);
	const SCIENCE2_DEFAULTS = {
		risk: {
			color: "000000",
			risks: "Burn from hot plate: 3, 2\nHF splash: 2, 5\nCut from glass: 3, 2\nTrip on cable: 2, 1"
		},
		signs: {
			signs: [
				"goggles",
				"gloves",
				"coat",
				"nosmoking",
				"nofood",
				"toxic",
				"firstaid",
				"eyewash",
				"extinguisher"
			],
			captions: true
		},
		forces: {
			object: "slope",
			angle: 30,
			color: "C62828",
			forces: "Weight W: 270, 1.6\nNormal N: 60, 1.4\nFriction F: 150, 0.8"
		},
		optics: {
			lens: "converging",
			focal: 4,
			object: 7,
			height: 1.5,
			color: "1F6FB5"
		},
		wave: {
			kind: "sine",
			wavelength: 4,
			amplitude: 1,
			cycles: 2,
			phase: 0,
			shift: 90,
			ratio: 1.1,
			damping: .25,
			axis: "x",
			axes: true,
			peaks: false,
			arrow: false,
			labels: true,
			second: false,
			color: "1F6FB5"
		},
		levels: {
			color: "1F6FB5",
			levels: "n = 1: -13.6\nn = 2: -3.40\nn = 3: -1.51\nn = 4: -0.85\nn = 5: -0.54\nn = ∞: 0",
			transitions: "3 → 2: Hα 656 nm\n4 → 2: Hβ 486 nm\n2 → 1: Lyman α"
		},
		function: {
			functions: "sin(x)\n0.5*x^2 - 2",
			xmin: -4,
			xmax: 4,
			ymin: "",
			ymax: "",
			grid: true,
			color: "1F6FB5"
		},
		numberline: {
			from: -5,
			to: 5,
			step: 1,
			points: "-2: closed\n3: open",
			intervals: "-2 to 3",
			color: "1F6FB5"
		},
		venn: {
			sets: "Physics, Chemistry, Biology",
			regions: "A: 12\nB: 9\nC: 15\nAB: 4\nAC: 3\nBC: 5\nABC: 2",
			color: "1F6FB5"
		},
		triangle: {
			a: 5,
			b: 4,
			c: 3,
			labels: "A, B, C",
			angles: true,
			color: "1F6FB5"
		},
		stats: {
			kind: "histogram",
			bins: 7,
			xlabel: "Height (cm)",
			color: "1F6FB5",
			data: "152 158 160 161 163 164 165 166 166 167 168 169 170 170 171 172 172 173 174 175 175 176 177 178 180 181 183 185 188 192"
		},
		unitcircle: {
			angles: "30, 45, 60, 120",
			projections: true,
			color: "1F6FB5"
		}
	};
	const RISK_COLOR = (score) => score >= 15 ? "E53935" : score >= 8 ? "FB8C00" : score >= 4 ? "FDD835" : "43A047";
	function parseRisks(text) {
		return lines$2(text).map((l) => {
			const m = /^(.*?)[:|]\s*(\d)\s*[,x×]\s*(\d)\s*$/.exec(l);
			return m ? {
				label: m[1].trim(),
				l: Math.max(1, Math.min(5, Number(m[2]))),
				s: Math.max(1, Math.min(5, Number(m[3])))
			} : null;
		}).filter(Boolean);
	}
	function riskDrawing(d) {
		const cell = 1.1, x0 = 2.4, y0 = 1.1;
		const shapes = [];
		const risks = parseRisks(d.risks);
		for (let l = 1; l <= 5; l++) for (let s = 1; s <= 5; s++) {
			const x = x0 + (s - 1) * cell, y = y0 + (l - 1) * cell;
			shapes.push({
				t: "rect",
				x,
				y,
				w: cell,
				h: cell,
				fill: RISK_COLOR(l * s),
				stroke: "FFFFFF",
				lw: 1.5
			});
			shapes.push(text$3(x + cell - .12, y + cell - .12, String(l * s), {
				anchor: "north east",
				size: 7,
				color: "00000080".slice(0, 6)
			}));
		}
		const L = [
			"Rare",
			"Unlikely",
			"Possible",
			"Likely",
			"Almost certain"
		], S = [
			"Negligible",
			"Minor",
			"Moderate",
			"Major",
			"Severe"
		];
		L.forEach((t, i) => shapes.push(text$3(2.3, y0 + (i + .5) * cell, t, {
			anchor: "east",
			size: 7.5
		})));
		S.forEach((t, i) => shapes.push(text$3(x0 + (i + .5) * cell, 1, t, {
			anchor: "north",
			size: 7.5
		})));
		shapes.push(text$3(5.15, .15, "Severity", {
			bold: true,
			size: 9
		}));
		shapes.push(text$3(.2, 3.85, "Likelihood", {
			bold: true,
			size: 9,
			rotate: 90
		}));
		const kx = 8.4;
		const counts = /* @__PURE__ */ new Map();
		risks.forEach((r, i) => {
			var _counts$get;
			const k = `${r.l},${r.s}`, n = (_counts$get = counts.get(k)) !== null && _counts$get !== void 0 ? _counts$get : 0;
			counts.set(k, n + 1);
			const cx = x0 + (r.s - 1) * cell + .32 + n % 3 * .3, cy = y0 + (r.l - 1) * cell + .32 + Math.floor(n / 3) * .3;
			shapes.push({
				t: "circle",
				x: cx,
				y: cy,
				r: .13,
				fill: "FFFFFF",
				stroke: "000000",
				lw: .6
			});
			shapes.push(text$3(cx, cy, String(i + 1), {
				size: 6.5,
				bold: true,
				color: "000000"
			}));
			const ky = 6.3 - i * .5;
			shapes.push({
				t: "circle",
				x: kx,
				y: ky,
				r: .13,
				fill: RISK_COLOR(r.l * r.s),
				stroke: "000000",
				lw: .5
			});
			shapes.push(text$3(kx, ky, String(i + 1), {
				size: 6.5,
				bold: true,
				color: "000000"
			}));
			shapes.push(text$3(8.65, ky, `${r.label} (${r.l} × ${r.s} = ${r.l * r.s})`, {
				anchor: "west",
				size: 8.5
			}));
		});
		return {
			w: 8.75 + Math.max(3, ...risks.map((r) => (r.label.length + 16) * .155)),
			h: 6.6 + .1,
			shapes
		};
	}
	const SIGNS = [
		[
			"goggles",
			"Wear eye protection",
			"mandatory",
			"glasses",
			"👓"
		],
		[
			"gloves",
			"Wear gloves",
			"mandatory",
			"mitten",
			"🧤"
		],
		[
			"coat",
			"Wear a lab coat",
			"mandatory",
			"tshirt",
			"🥼"
		],
		[
			"mask",
			"Wear a mask",
			"mandatory",
			"head-side-mask",
			"😷"
		],
		[
			"helmet",
			"Wear a hard hat",
			"mandatory",
			"hard-hat",
			"⛑"
		],
		[
			"ears",
			"Wear ear protection",
			"mandatory",
			"deaf",
			"🎧"
		],
		[
			"nosmoking",
			"No smoking",
			"prohibition",
			"smoking",
			"🚬"
		],
		[
			"nofood",
			"No eating or drinking",
			"prohibition",
			"utensils",
			"🍴"
		],
		[
			"nophone",
			"No mobile phones",
			"prohibition",
			"mobile-alt",
			"📱"
		],
		[
			"notouch",
			"Do not touch",
			"prohibition",
			"hand-paper",
			"✋"
		],
		[
			"toxic",
			"Toxic",
			"warning",
			"skull-crossbones",
			"☠"
		],
		[
			"radiation",
			"Radiation",
			"warning",
			"radiation",
			"☢"
		],
		[
			"electric",
			"Electricity",
			"warning",
			"bolt",
			"⚡"
		],
		[
			"biohazard",
			"Biological hazard",
			"warning",
			"biohazard",
			"☣"
		],
		[
			"magnet",
			"Magnetic field",
			"warning",
			"magnet",
			"🧲"
		],
		[
			"hot",
			"Hot surface",
			"warning",
			"temperature-high",
			"🌡"
		],
		[
			"general",
			"General warning",
			"warning",
			"exclamation-triangle",
			"⚠"
		],
		[
			"firstaid",
			"First aid",
			"emergency",
			"first-aid",
			"✚"
		],
		[
			"eyewash",
			"Eye wash",
			"emergency",
			"eye",
			"👁"
		],
		[
			"shower",
			"Safety shower",
			"emergency",
			"shower",
			"🚿"
		],
		[
			"exit",
			"Emergency exit",
			"emergency",
			"running",
			"🏃"
		],
		[
			"extinguisher",
			"Fire extinguisher",
			"fire",
			"fire-extinguisher",
			"🧯"
		]
	];
	function signsDrawing(d) {
		const S = 1.6, gap = .5;
		const shapes = [];
		const list = d.signs.map((k) => SIGNS.find((s) => s[0] === k)).filter(Boolean);
		list.forEach(([, cap, fam, fa, ch], i) => {
			const cx = i * 2.1 + S / 2 + .2, cy = S / 2 + (d.captions ? .75 : .1);
			const icon = (color) => shapes.push({
				t: "text",
				x: cx,
				y: cy,
				s: ch,
				tex: `\\faIcon{${fa}}`,
				size: 99,
				color
			});
			switch (fam) {
				case "mandatory":
					shapes.push({
						t: "circle",
						x: cx,
						y: cy,
						r: S / 2,
						fill: "005EB8"
					});
					icon("FFFFFF");
					break;
				case "prohibition":
					shapes.push({
						t: "circle",
						x: cx,
						y: cy,
						r: S / 2 - .08,
						fill: "FFFFFF",
						stroke: "D50000",
						lw: 5
					});
					icon("000000");
					shapes.push({
						t: "line",
						pts: [[cx - S * .33, cy + S * .33], [cx + S * .33, cy - S * .33]],
						stroke: "D50000",
						lw: 5
					});
					break;
				case "warning": {
					const r = S * .6;
					shapes.push({
						t: "poly",
						pts: [
							[cx, cy + r],
							[cx + r * .95, cy - r * .6],
							[cx - r * .95, cy - r * .6]
						],
						fill: "FFD600",
						stroke: "000000",
						lw: 2
					});
					shapes.push({
						t: "text",
						x: cx,
						y: cy - .12,
						s: ch,
						tex: `{\\footnotesize\\faIcon{${fa}}}`,
						size: 99,
						color: "000000"
					});
					break;
				}
				case "emergency":
					shapes.push({
						t: "rect",
						x: cx - S / 2,
						y: cy - S / 2,
						w: S,
						h: S,
						fill: "00843D",
						r: .08
					});
					icon("FFFFFF");
					break;
				case "fire":
					shapes.push({
						t: "rect",
						x: cx - S / 2,
						y: cy - S / 2,
						w: S,
						h: S,
						fill: "D50000",
						r: .08
					});
					icon("FFFFFF");
			}
			if (d.captions) {
				const words = cap.split(" "), half = Math.ceil(words.length / 2);
				const l1 = words.length > 2 ? words.slice(0, half).join(" ") : cap, l2 = words.length > 2 ? words.slice(half).join(" ") : "";
				shapes.push(text$3(cx, l2 ? .45 : .3, l1, { size: 7.5 }));
				if (l2) shapes.push(text$3(cx, .15, l2, { size: 7.5 }));
			}
		});
		return {
			w: Math.max(S, list.length * 2.1 - gap + .4),
			h: S + (d.captions ? .85 : .2),
			shapes
		};
	}
	function forcesDrawing(d) {
		const C = hex$5(d.color);
		const shapes = [];
		const cx = 4, cy = 3;
		const tilt = d.object === "slope" ? Math.max(0, Math.min(60, d.angle)) : 0;
		const tr = tilt * Math.PI / 180;
		if (d.object === "slope") {
			const base = 7, h = Math.tan(tr) * base;
			const ox = cx - Math.cos(tr) * 3.2 - .1, oy = cy - Math.sin(tr) * 3.2 - .5;
			shapes.push({
				t: "poly",
				pts: [
					[ox, oy],
					[ox + base, oy],
					[ox + base, oy + h]
				],
				fill: "EEEEEE",
				stroke: GREY$3,
				lw: .8
			});
			shapes.push(text$3(ox + 1.1, oy + .18, `${fmtNum(tilt)}°`, { size: 8.5 }));
		} else if (d.object === "box") shapes.push({
			t: "line",
			pts: [[1.5, 2.5], [6.5, 2.5]],
			stroke: GREY$3,
			lw: 1
		});
		const corner = (u, v) => [cx + u * Math.cos(tr) - v * Math.sin(tr), cy + u * Math.sin(tr) + v * Math.cos(tr)];
		if (d.object === "ball") shapes.push({
			t: "circle",
			x: cx,
			y: cy,
			r: .5,
			fill: "DDE7F3",
			stroke: INK$4,
			lw: .8
		});
		else shapes.push({
			t: "poly",
			pts: [
				corner(-.6, -.5),
				corner(.6, -.5),
				corner(.6, .5),
				corner(-.6, .5)
			],
			fill: "DDE7F3",
			stroke: INK$4,
			lw: .8
		});
		shapes.push({
			t: "circle",
			x: cx,
			y: cy,
			r: .05,
			fill: INK$4
		});
		for (const l of lines$2(d.forces)) {
			const m = /^(.*?):\s*(-?[\d.]+)\s*[,;]\s*([\d.]+)\s*$/.exec(l);
			if (!m) continue;
			const a = num$2(m[2]) * Math.PI / 180, len = Math.max(.3, Math.min(3, num$2(m[3])));
			const tip = [cx + len * Math.cos(a), cy + len * Math.sin(a)];
			shapes.push(...arrow([cx, cy], tip, C, 1.4, .22));
			const lx = tip[0] + .25 * Math.cos(a), ly = tip[1] + .25 * Math.sin(a);
			shapes.push(text$3(lx, ly, m[1].trim(), {
				anchor: Math.cos(a) > .3 ? "west" : Math.cos(a) < -.3 ? "east" : Math.sin(a) > 0 ? "south" : "north",
				bold: true,
				color: C,
				size: 9.5
			}));
		}
		return {
			w: 8,
			h: 6,
			shapes
		};
	}
	function opticsDrawing(d) {
		const C = hex$5(d.color);
		const f = Math.max(.5, Math.abs(d.focal)) * (d.lens === "diverging" ? -1 : 1);
		const u = Math.max(.5, d.object), h = Math.max(.3, d.height);
		const v = 1 / (1 / f - 1 / u);
		const mag = -v / u;
		const span = Math.max(u, Math.abs(v), Math.abs(f) * 1.5, 3) + 1;
		const W = 2 * span, H = Math.max(4.5, Math.abs(mag * h) * 2 + 2, h * 2 + 2);
		const x0 = span, y0 = H / 2;
		const X = (x) => x0 + x, Y = (y) => y0 + y;
		const shapes = [];
		shapes.push({
			t: "line",
			pts: [[.1, y0], [W - .1, y0]],
			stroke: GREY$3,
			lw: .6
		});
		shapes.push(...arrow([X(0), Y(-H / 2 + .4)], [X(0), Y(H / 2 - .4)], INK$4, 1.2, d.lens === "converging" ? .25 : .001));
		shapes.push(...arrow([X(0), Y(H / 2 - .4)], [X(0), Y(-H / 2 + .4)], INK$4, 1.2, d.lens === "converging" ? .25 : .001));
		if (d.lens === "diverging") for (const s of [1, -1]) shapes.push({
			t: "line",
			pts: [
				[X(-.2), Y(s * (H / 2 - .65))],
				[X(0), Y(s * (H / 2 - .4))],
				[X(.2), Y(s * (H / 2 - .65))]
			],
			stroke: INK$4,
			lw: 1.2
		});
		for (const s of [1, -1]) {
			shapes.push({
				t: "circle",
				x: X(s * Math.abs(f)),
				y: y0,
				r: .06,
				fill: INK$4
			});
			shapes.push(text$3(X(s * Math.abs(f)), y0 - .15, "F", {
				anchor: "north",
				size: 8.5
			}));
		}
		shapes.push(...arrow([X(-u), y0], [X(-u), Y(h)], "000000", 1.6));
		shapes.push(text$3(X(-u), Y(h) + .12, "object", {
			anchor: "south",
			size: 8
		}));
		const ih = mag * h, ix = X(v);
		const virtual = v < 0;
		if (Number.isFinite(v) && Math.abs(v) < 60) {
			shapes.push({
				t: "line",
				pts: [[ix, y0], [ix, Y(ih)]],
				stroke: "7B1FA2",
				lw: 1.6,
				dash: virtual
			});
			shapes.push({
				t: "poly",
				pts: [
					[ix, Y(ih)],
					[ix - .1, Y(ih - Math.sign(ih) * .2)],
					[ix + .1, Y(ih - Math.sign(ih) * .2)]
				],
				fill: "7B1FA2"
			});
			shapes.push(text$3(ix, Y(ih) + (ih > 0 ? .12 : -.12), virtual ? "virtual image" : "image", {
				anchor: ih > 0 ? "south" : "north",
				size: 8,
				color: "7B1FA2"
			}));
		}
		const top = [X(-u), Y(h)];
		const far = (from, to) => {
			const dx = to[0] - from[0], dy = to[1] - from[1], k = (W - .1 - from[0]) / (dx || 1e-9);
			return [from[0] + dx * k, from[1] + dy * k];
		};
		const atLens = [X(0), Y(h)];
		shapes.push({
			t: "line",
			pts: [top, atLens],
			stroke: C,
			lw: 1
		});
		if (f > 0) shapes.push({
			t: "line",
			pts: [atLens, far(atLens, [X(f), y0])],
			stroke: C,
			lw: 1
		});
		else {
			const away = far(atLens, [atLens[0] + (atLens[0] - X(f)), atLens[1] + (atLens[1] - y0)]);
			shapes.push({
				t: "line",
				pts: [atLens, away],
				stroke: C,
				lw: 1
			}, {
				t: "line",
				pts: [[X(f), y0], atLens],
				stroke: C,
				lw: .7,
				dash: true
			});
		}
		shapes.push({
			t: "line",
			pts: [top, far(top, [X(0), y0])],
			stroke: C,
			lw: 1
		});
		if (virtual && Number.isFinite(v)) shapes.push({
			t: "line",
			pts: [[ix, Y(ih)], top],
			stroke: C,
			lw: .7,
			dash: true
		});
		shapes.push(text$3(.2, .2, `f = ${fmtNum(f)}, u = ${fmtNum(u)}, v = ${Number.isFinite(v) ? fmtNum(Math.round(v * 100) / 100) : "∞"}, m = ${Number.isFinite(mag) ? fmtNum(Math.round(mag * 100) / 100) : "∞"}`, {
			anchor: "west",
			size: 8,
			color: "666666"
		}));
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function waveShape(kind, t) {
		const f = t - Math.floor(t);
		switch (kind) {
			case "square": return f < .5 ? 1 : -1;
			case "triangle": return f < .25 ? 4 * f : f < .75 ? 2 - 4 * f : 4 * f - 4;
			case "sawtooth": return f < .5 ? 2 * f : 2 * f - 2;
			default: return Math.sin(2 * Math.PI * t);
		}
	}
	function waveDrawing(d) {
		var _d$kind, _d$phase;
		const C = hex$5(d.color);
		const kind = (_d$kind = d.kind) !== null && _d$kind !== void 0 ? _d$kind : "sine";
		const lam = Math.max(.5, d.wavelength), A = Math.max(.2, d.amplitude), n = Math.max(.5, Math.min(12, d.cycles));
		const ph = ((_d$phase = d.phase) !== null && _d$phase !== void 0 ? _d$phase : 0) / 360, axisT = d.axis === "t", axes = d.axes !== false;
		const L = lam * n, sx = Math.min(1, 11 / L), sy = Math.min(1, 1.6 / A);
		const lead = axes ? 1.1 : .8;
		const W = L * sx + lead + .9, H = 2 * A * sy + (axes ? 2.4 : 1.8) + (d.arrow ? .5 : 0);
		const x0 = lead, y0 = H / 2 + (d.arrow ? .25 : 0);
		const shapes = [];
		const X = (x) => x0 + x * sx, Y = (y) => y0 + y * sy;
		const N = 400;
		const curve = (fn, col, lw, dash = false) => shapes.push({
			t: "line",
			pts: Array.from({ length: 401 }, (_, i) => {
				const x = i / N * L;
				return [X(x), Y(fn(x))];
			}),
			stroke: col,
			lw,
			dash
		});
		if (axes) {
			shapes.push(...arrow([X(0) - .2, y0], [X(L) + .45, y0], INK$4, .7, .14));
			shapes.push(...arrow([X(0), Y(-A) - .3], [X(0), Y(A) + .35], INK$4, .7, .14));
			shapes.push(text$3(X(L) + .5, y0, axisT ? "t" : "x", {
				anchor: "west",
				tex: axisT ? "$t$" : "$x$"
			}));
			shapes.push(text$3(X(0) - .15, Y(A) + .3, "y", {
				anchor: "east",
				tex: "$y$"
			}));
		} else shapes.push({
			t: "line",
			pts: [[X(0) - .3, y0], [X(L) + .3, y0]],
			stroke: GREY$3,
			lw: .6
		});
		const k = (x) => x / lam + ph;
		switch (kind) {
			case "longitudinal": {
				const count = Math.round(n * 14);
				for (let i = 0; i <= count; i++) {
					const xr = i / count * L;
					const xd = xr - .11 * lam * Math.sin(2 * Math.PI * k(xr));
					if (xd < 0 || xd > L) continue;
					shapes.push({
						t: "line",
						pts: [[X(xd), Y(-A)], [X(xd), Y(A)]],
						stroke: C,
						lw: .9
					});
				}
				if (d.peaks) for (let c = 0; c < n; c++) {
					const xc = (c - ph) * lam, xs = (c + .5 - ph) * lam;
					if (xc >= 0 && xc <= L) shapes.push(text$3(X(xc), Y(-A) - .2, "C", {
						anchor: "north",
						size: 8.5
					}));
					if (xs >= 0 && xs <= L) shapes.push(text$3(X(xs), Y(-A) - .2, "R", {
						anchor: "north",
						size: 8.5
					}));
				}
				break;
			}
			case "standing":
				curve((x) => A * Math.sin(2 * Math.PI * k(x)), C, 1.4);
				curve((x) => -A * Math.sin(2 * Math.PI * k(x)), C, .8, true);
				if (d.peaks) for (let m = 0; m <= 2 * n; m++) {
					const xn = (m / 2 - ph) * lam;
					if (xn >= -1e-9 && xn <= L + 1e-9) shapes.push({
						t: "circle",
						x: X(xn),
						y: y0,
						r: .06,
						fill: INK$4
					}, text$3(X(xn), y0 - .2, "N", {
						anchor: "north",
						size: 8.5
					}));
					const xa = xn + lam / 4;
					if (xa >= 0 && xa <= L) shapes.push(text$3(X(xa), Y(A) + .12, "A", {
						anchor: "south",
						size: 8.5
					}));
				}
				break;
			case "beats": {
				const r = d.ratio && d.ratio > 0 ? d.ratio : 1.1;
				curve((x) => A / 2 * (Math.sin(2 * Math.PI * k(x)) + Math.sin(2 * Math.PI * k(x) * r)), C, 1.2);
				curve((x) => A * Math.abs(Math.cos(Math.PI * k(x) * (r - 1))), "E65100", .8, true);
				curve((x) => -A * Math.abs(Math.cos(Math.PI * k(x) * (r - 1))), "E65100", .8, true);
				break;
			}
			case "packet": {
				const env = (x) => A * Math.exp(-(((x - L / 2) / (L / 6)) ** 2));
				curve((x) => env(x) * Math.sin(2 * Math.PI * k(x)), C, 1.3);
				curve(env, "E65100", .8, true);
				curve((x) => -env(x), "E65100", .8, true);
				break;
			}
			case "damped": {
				var _d$damping;
				const g = Math.max(0, (_d$damping = d.damping) !== null && _d$damping !== void 0 ? _d$damping : .25);
				curve((x) => A * Math.exp(-g * x / lam) * Math.sin(2 * Math.PI * k(x)), C, 1.4);
				curve((x) => A * Math.exp(-g * x / lam), "E65100", .8, true);
				curve((x) => -A * Math.exp(-g * x / lam), "E65100", .8, true);
				break;
			}
			default:
				if (d.second) curve((x) => {
					var _d$shift;
					return A * waveShape(kind, k(x) - ((_d$shift = d.shift) !== null && _d$shift !== void 0 ? _d$shift : 90) / 360);
				}, "E65100", 1);
				curve((x) => A * waveShape(kind, k(x)), C, 1.4);
				if (d.peaks && kind === "sine") for (let c = 0; c < n + 1; c++) {
					const xc = (c + .25 - ph) * lam, xt = (c + .75 - ph) * lam;
					if (xc >= 0 && xc <= L) shapes.push(text$3(X(xc), Y(A) + .12, "crest", {
						anchor: "south",
						size: 7.5
					}));
					if (xt >= 0 && xt <= L) shapes.push(text$3(X(xt), Y(-A) - .12, "trough", {
						anchor: "north",
						size: 7.5
					}));
				}
		}
		if (d.labels) {
			const c1 = X(((.25 - ph) % 1 + 1) % 1 * lam), c2 = c1 + lam * sx, top = Y(A) + (d.peaks ? .55 : .35);
			if (c2 <= X(L) + 1e-6) {
				shapes.push(...arrow([c1 + .05, top], [c2 - .05, top], INK$4, .7, .14), ...arrow([c2 - .05, top], [c1 + .05, top], INK$4, .7, .14));
				shapes.push({
					t: "line",
					pts: [[c1, Y(A)], [c1, top + .1]],
					stroke: GREY$3,
					lw: .4
				}, {
					t: "line",
					pts: [[c2, Y(A)], [c2, top + .1]],
					stroke: GREY$3,
					lw: .4
				});
				shapes.push(text$3((c1 + c2) / 2, top + .12, `${axisT ? "T" : "λ"} = ${fmtNum(lam)}`, {
					anchor: "south",
					tex: `$${axisT ? "T" : "\\lambda"} = ${fmtNum(lam)}$`
				}));
			}
			if (kind !== "longitudinal") {
				const xa = X(0) + .15;
				shapes.push(...arrow([xa, y0], [xa, Y(A) - .02], INK$4, .7, .12));
				shapes.push(text$3(xa + .12, y0 + A * sy * .55, `A = ${fmtNum(A)}`, {
					anchor: "west",
					size: 8.5,
					tex: `$A = ${fmtNum(A)}$`
				}));
			}
		}
		if (d.arrow) {
			const yy = Y(-A) - .55;
			shapes.push(...arrow([X(L) - 1.6, yy], [X(L), yy], C, 1.1, .18), text$3(X(L) - 1.7, yy, "v", {
				anchor: "east",
				size: 9,
				tex: "$v$",
				color: C
			}));
		}
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function levelsDrawing(d) {
		const C = hex$5(d.color);
		const lv = lines$2(d.levels).map((l) => {
			const m = /^(.*?):\s*(-?[\d.]+)\s*$/.exec(l);
			return m ? {
				name: m[1].trim(),
				e: num$2(m[2])
			} : null;
		}).filter(Boolean);
		if (!lv.length) return {
			w: 2,
			h: 1,
			shapes: []
		};
		const emin = Math.min(...lv.map((l) => l.e)), emax = Math.max(...lv.map((l) => l.e));
		const H = 6, y0 = .4;
		const Y = (e) => y0 + (e - emin) / (emax - emin || 1) * 5.2;
		const x0 = 1.6, x1 = 7.6;
		const shapes = [];
		const sorted = [...lv].sort((p, q) => p.e - q.e);
		const ly = /* @__PURE__ */ new Map();
		let last = -Infinity;
		for (const l of sorted) {
			const y = Math.max(Y(l.e), last + .34);
			ly.set(l, y);
			last = y;
		}
		const over = last - 5.8;
		if (over > 0) for (const l of sorted) ly.set(l, ly.get(l) - over * (ly.get(l) - y0) / (last - y0 || 1));
		for (const l of lv) {
			const y = ly.get(l);
			shapes.push({
				t: "line",
				pts: [[x0, Y(l.e)], [x1, Y(l.e)]],
				stroke: INK$4,
				lw: 1
			});
			if (Math.abs(y - Y(l.e)) > .02) shapes.push({
				t: "line",
				pts: [[1.52, Y(l.e)], [1.35, y]],
				stroke: GREY$3,
				lw: .4
			}, {
				t: "line",
				pts: [[7.68, Y(l.e)], [7.85, y]],
				stroke: GREY$3,
				lw: .4
			});
			shapes.push(text$3(1.3, y, l.name, {
				anchor: "east",
				size: 9
			}));
			shapes.push(text$3(7.8999999999999995, y, `${fmtNum(l.e)} eV`, {
				anchor: "west",
				size: 8.5,
				color: "666666"
			}));
		}
		const find = (k) => lv.find((l) => l.name.replace(/\s/g, "").toLowerCase() === `n=${k}`.toLowerCase() || l.name === k);
		lines$2(d.transitions).forEach((t, i) => {
			const m = /^([^\s:→]+)\s*(?:→|->|to)\s*([^\s:]+)\s*:?\s*(.*)$/.exec(t);
			if (!m) return;
			const a = find(m[1]), b = find(m[2]);
			if (!a || !b) return;
			const x = 2.4000000000000004 + i * 1.3;
			shapes.push(...arrow([x, Y(a.e)], [x, Y(b.e)], C, 1.2, .18));
			if (m[3]) shapes.push(text$3(x + .12, (Y(a.e) + Y(b.e)) / 2, m[3], {
				anchor: "west",
				size: 8,
				color: C
			}));
		});
		return {
			w: 9.4,
			h: H,
			shapes
		};
	}
	function compileExpr(src) {
		const s = src.replace(/\s+/g, "").replace(/\*\*/g, "^").replace(/π/g, "pi");
		let i = 0;
		const FN = {
			sin: Math.sin,
			cos: Math.cos,
			tan: Math.tan,
			asin: Math.asin,
			acos: Math.acos,
			atan: Math.atan,
			sinh: Math.sinh,
			cosh: Math.cosh,
			tanh: Math.tanh,
			exp: Math.exp,
			ln: Math.log,
			log: Math.log10,
			sqrt: Math.sqrt,
			abs: Math.abs
		};
		const peek = () => s[i];
		function expr() {
			let l = term();
			while (peek() === "+" || peek() === "-") {
				const op = s[i++];
				const r = term();
				const a = l;
				l = op === "+" ? (x) => a(x) + r(x) : (x) => a(x) - r(x);
			}
			return l;
		}
		function term() {
			let l = unary();
			for (;;) if (peek() === "*" || peek() === "/") {
				const op = s[i++];
				const r = unary();
				const a = l;
				l = op === "*" ? (x) => a(x) * r(x) : (x) => a(x) / r(x);
			} else if (peek() && /[a-z(\d.]/i.test(peek())) {
				const r = power();
				const a = l;
				l = (x) => a(x) * r(x);
			} else return l;
		}
		function unary() {
			if (peek() === "-") {
				i++;
				const u = unary();
				return (x) => -u(x);
			}
			if (peek() === "+") {
				i++;
				return unary();
			}
			return power();
		}
		function power() {
			const b = atom();
			if (peek() === "^") {
				i++;
				const e = unary();
				return (x) => Math.pow(b(x), e(x));
			}
			return b;
		}
		function atom() {
			if (peek() === "(") {
				i++;
				const e = expr();
				if (s[i++] !== ")") throw new Error(")");
				return e;
			}
			const m = /^(\d+\.?\d*|\.\d+)/.exec(s.slice(i));
			if (m) {
				i += m[0].length;
				const v = Number(m[0]);
				return () => v;
			}
			const w = /^[a-z]+/i.exec(s.slice(i));
			if (!w) throw new Error("?");
			const name = w[0].toLowerCase();
			i += w[0].length;
			if (name === "x") return (x) => x;
			if (name === "pi") return () => Math.PI;
			if (name === "e") return () => Math.E;
			const f = FN[name];
			if (!f) throw new Error(name);
			const arg = atom();
			return (x) => f(arg(x));
		}
		try {
			const f = expr();
			if (i !== s.length) return null;
			return f;
		} catch (_unused) {
			return null;
		}
	}
	function exprTex(s) {
		return s.replace(/\*\*/g, "^").replace(/\*/g, "\\,").replace(/\b(sin|cos|tan|exp|ln|log|sqrt|abs|sinh|cosh|tanh)\b/g, "\\$1").replace(/\\sqrt\(([^()]*)\)/g, "\\sqrt{$1}").replace(/\\abs\(([^()]*)\)/g, "|$1|").replace(/pi/g, "\\pi").replace(/\^(\d+|\([^()]*\))/g, (_m, e) => `^{${e.replace(/^\(|\)$/g, "")}}`);
	}
	const PAL = [
		"1F6FB5",
		"E65100",
		"2E7D32",
		"6A1B9A",
		"C62828"
	];
	function functionDrawing(d) {
		const W = 10, H = 7;
		const fs = lines$2(d.functions).map((t) => ({
			t,
			f: compileExpr(t)
		}));
		const a = Math.min(d.xmin, d.xmax - .1), b = Math.max(d.xmax, a + .1);
		const samples = fs.map(({ f }) => f ? Array.from({ length: 401 }, (_, i) => {
			const x = a + (b - a) * i / 400;
			return [x, f(x)];
		}) : []);
		const ys = samples.flat().map((p) => p[1]).filter(Number.isFinite);
		let lo = d.ymin.trim() !== "" ? num$2(d.ymin) : Math.min(...ys, 0), hi = d.ymax.trim() !== "" ? num$2(d.ymax) : Math.max(...ys, 0);
		if (!(hi > lo)) {
			lo -= 1;
			hi += 1;
		}
		const clampSpan = hi - lo > 50 ? 50 : hi - lo;
		if (d.ymin.trim() === "" && d.ymax.trim() === "" && clampSpan < hi - lo) {
			lo = Math.max(lo, -25);
			hi = Math.min(hi, 25);
		}
		const px = .6, py = .5, pw = W - 2 * px, ph = H - 2 * py - .4;
		const X = (x) => px + (x - a) / (b - a) * pw, Y = (y) => .9 + (y - lo) / (hi - lo) * ph;
		const shapes = [];
		const xs = niceMax(Math.max(Math.abs(a), Math.abs(b)), 5).step, ysS = niceMax(Math.max(Math.abs(lo), Math.abs(hi)), 4).step;
		if (d.grid) {
			for (let x = Math.ceil(a / xs) * xs; x <= b + 1e-9; x += xs) shapes.push({
				t: "line",
				pts: [[X(x), Y(lo)], [X(x), Y(hi)]],
				stroke: LIGHT$1,
				lw: .5
			});
			for (let y = Math.ceil(lo / ysS) * ysS; y <= hi + 1e-9; y += ysS) shapes.push({
				t: "line",
				pts: [[X(a), Y(y)], [X(b), Y(y)]],
				stroke: LIGHT$1,
				lw: .5
			});
		}
		const ax = Math.min(Math.max(0, lo), hi), ay = Math.min(Math.max(0, a), b);
		shapes.push(...arrow([X(a), Y(ax)], [X(b) + .25, Y(ax)], INK$4, .8, .15), ...arrow([X(ay), Y(lo)], [X(ay), Y(hi) + .25], INK$4, .8, .15));
		shapes.push(text$3(X(b) + .3, Y(ax), "x", {
			anchor: "west",
			tex: "$x$"
		}), text$3(X(ay), Y(hi) + .3, "y", {
			anchor: "south",
			tex: "$y$"
		}));
		for (let x = Math.ceil(a / xs) * xs; x <= b + 1e-9; x += xs) if (Math.abs(x) > 1e-9) {
			shapes.push({
				t: "line",
				pts: [[X(x), Y(ax) - .07], [X(x), Y(ax) + .07]],
				stroke: INK$4,
				lw: .6
			});
			shapes.push(text$3(X(x), Y(ax) - .12, fmtNum(Math.round(x * 1e3) / 1e3), {
				anchor: "north",
				size: 7.5
			}));
		}
		for (let y = Math.ceil(lo / ysS) * ysS; y <= hi + 1e-9; y += ysS) if (Math.abs(y) > 1e-9) {
			shapes.push({
				t: "line",
				pts: [[X(ay) - .07, Y(y)], [X(ay) + .07, Y(y)]],
				stroke: INK$4,
				lw: .6
			});
			shapes.push(text$3(X(ay) - .12, Y(y), fmtNum(Math.round(y * 1e3) / 1e3), {
				anchor: "east",
				size: 7.5
			}));
		}
		const base = hex$5(d.color), pal = [base, ...PAL.filter((c) => c !== base)];
		samples.forEach((pts, j) => {
			let run = [];
			const flush = () => {
				if (run.length > 1) shapes.push({
					t: "line",
					pts: run,
					stroke: pal[j % pal.length],
					lw: 1.4
				});
				run = [];
			};
			for (const [x, y] of pts) {
				if (!Number.isFinite(y) || y < lo || y > hi) {
					flush();
					continue;
				}
				run.push([X(x), Y(y)]);
			}
			flush();
			const t = fs[j].t;
			shapes.push({
				t: "line",
				pts: [[.7, .25], [1.2, .25]],
				stroke: pal[j % pal.length],
				lw: 1.6
			});
			shapes[shapes.length - 1] = {
				t: "line",
				pts: [[.7 + j * 3, .2], [1.2 + j * 3, .2]],
				stroke: pal[j % pal.length],
				lw: 1.6
			};
			shapes.push(text$3(1.2999999999999998 + j * 3, .2, fs[j].f ? `y = ${t}` : `${t} (not understood)`, {
				anchor: "west",
				size: 8.5,
				tex: fs[j].f ? `$y = ${exprTex(t)}$` : void 0
			}));
		});
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function numberLineDrawing(d) {
		const C = hex$5(d.color);
		const a = Math.min(d.from, d.to - 1), b = Math.max(d.to, a + 1), step = d.step > 0 ? d.step : 1;
		const W = 12, x0 = .5, pw = 11;
		const X = (x) => x0 + (x - a) / (b - a) * pw;
		const y = .9;
		const shapes = [];
		for (const l of lines$2(d.intervals)) {
			const m = /^(-?[\d.]+|-∞|-inf)\s*(?:to|–|-|,)\s*(-?[\d.]+|∞|inf)$/.exec(l.replace(/\s+/g, " ").trim());
			if (!m) continue;
			const p = m[1].includes("∞") || m[1].includes("inf") ? a : num$2(m[1]), q = m[2].includes("∞") || m[2].includes("inf") ? b : num$2(m[2]);
			shapes.push({
				t: "line",
				pts: [[X(p), y], [X(q), y]],
				stroke: C,
				lw: 4
			});
		}
		shapes.push(...arrow([.2, y], [11.8, y], INK$4, .9, .18), ...arrow([11.8, y], [.2, y], INK$4, .9, .18));
		const count = Math.round((b - a) / step);
		for (let k = 0; k <= count && k <= 60; k++) {
			const v = a + k * step;
			shapes.push({
				t: "line",
				pts: [[X(v), .78], [X(v), 1.02]],
				stroke: INK$4,
				lw: .7
			});
			shapes.push(text$3(X(v), .7, fmtNum(Math.round(v * 1e3) / 1e3), {
				anchor: "north",
				size: 8.5
			}));
		}
		for (const l of lines$2(d.points)) {
			var _m$;
			const m = /^(-?[\d.]+)\s*:?\s*(open|closed)?\s*(.*)$/i.exec(l);
			if (!m) continue;
			const v = num$2(m[1]), open = ((_m$ = m[2]) !== null && _m$ !== void 0 ? _m$ : "closed").toLowerCase() === "open";
			shapes.push({
				t: "circle",
				x: X(v),
				y,
				r: .12,
				fill: open ? "FFFFFF" : C,
				stroke: C,
				lw: 1.4
			});
			if (m[3]) shapes.push(text$3(X(v), 1.12, m[3], {
				anchor: "south",
				size: 8.5,
				color: C
			}));
		}
		return {
			w: W,
			h: 1.6,
			shapes
		};
	}
	function vennDrawing(d) {
		var _regions$get;
		const C = hex$5(d.color);
		const names = d.sets.split(",").map((s) => s.trim()).filter(Boolean).slice(0, 3);
		const n = Math.max(2, names.length);
		const regions = new Map(lines$2(d.regions).map((l) => {
			const m = /^([A-C]+)\s*:\s*(.*)$/i.exec(l);
			return m ? [m[1].toUpperCase().split("").sort().join(""), m[2]] : ["", ""];
		}));
		const r = 1.8;
		const centres = n === 2 ? [[2.6, 2.3], [4.6, 2.3]] : [
			[2.7, 3.2],
			[4.5, 3.2],
			[3.6, 1.65]
		];
		const cols = [
			C,
			"E65100",
			"2E7D32"
		];
		const shapes = [];
		shapes.push({
			t: "rect",
			x: .1,
			y: .1,
			w: 7.1,
			h: n === 2 ? 4.4 : 5.6,
			stroke: GREY$3,
			lw: .6
		});
		centres.slice(0, n).forEach(([x, y], i) => {
			var _names$i;
			shapes.push({
				t: "circle",
				x,
				y,
				r,
				stroke: cols[i],
				lw: 1.5
			});
			const lx = n === 2 ? i === 0 ? x - r * .75 : x + r * .75 : i === 2 ? x : i === 0 ? x - r * .8 : x + r * .8;
			const ly = n === 2 ? y + r + .15 : i === 2 ? y - r - .15 : y + r * .95;
			shapes.push(text$3(lx, ly, (_names$i = names[i]) !== null && _names$i !== void 0 ? _names$i : String.fromCharCode(65 + i), {
				anchor: n === 3 && i === 2 ? "north" : "south",
				bold: true,
				color: cols[i],
				size: 10
			}));
		});
		const put = (key, x, y) => {
			const v = regions.get(key);
			if (v) shapes.push(text$3(x, y, v, { size: 10 }));
		};
		if (n === 2) {
			put("A", 1.7, 2.3);
			put("B", 5.5, 2.3);
			put("AB", 3.6, 2.3);
		} else {
			put("A", 2, 3.7);
			put("B", 5.2, 3.7);
			put("C", 3.6, .9);
			put("AB", 3.6, 3.75);
			put("AC", 2.85, 2.35);
			put("BC", 4.35, 2.35);
			put("ABC", 3.6, 2.75);
		}
		const outside = (_regions$get = regions.get("O")) !== null && _regions$get !== void 0 ? _regions$get : regions.get("");
		if (outside) shapes.push(text$3(6.9, .35, outside, {
			anchor: "east",
			size: 9
		}));
		return {
			w: 7.3,
			h: n === 2 ? 4.6 : 5.8,
			shapes
		};
	}
	function triangleDrawing(d) {
		const C = hex$5(d.color);
		const a = Math.max(.1, d.a), b = Math.max(.1, d.b), c = Math.max(.1, d.c);
		const ok = a + b > c && a + c > b && b + c > a;
		const shapes = [];
		if (!ok) return {
			w: 6,
			h: 1,
			shapes: [text$3(3, .5, "These three sides cannot make a triangle.", { color: "C62828" })]
		};
		const A = Math.acos((b * b + c * c - a * a) / (2 * b * c));
		const pts = [
			[0, 0],
			[c, 0],
			[b * Math.cos(A), b * Math.sin(A)]
		];
		const minX = Math.min(...pts.map((p) => p[0])), maxX = Math.max(...pts.map((p) => p[0])), maxY = Math.max(...pts.map((p) => p[1]));
		const s = 5.5 / Math.max(maxX - minX, maxY, 1);
		const P = pts.map(([x, y]) => [.9 + (x - minX) * s, .8 + y * s]);
		shapes.push({
			t: "poly",
			pts: P,
			fill: "EEF3FA",
			stroke: C,
			lw: 1.4
		});
		const names = d.labels.split(",").map((t) => t.trim());
		const ang = [
			A,
			Math.acos((a * a + c * c - b * b) / (2 * a * c)),
			0
		];
		ang[2] = Math.PI - ang[0] - ang[1];
		const cen = [(P[0][0] + P[1][0] + P[2][0]) / 3, (P[0][1] + P[1][1] + P[2][1]) / 3];
		P.forEach((p, i) => {
			var _names$i2;
			const dx = p[0] - cen[0], dy = p[1] - cen[1], L = Math.hypot(dx, dy);
			shapes.push(text$3(p[0] + dx / L * .35, p[1] + dy / L * .35, (_names$i2 = names[i]) !== null && _names$i2 !== void 0 ? _names$i2 : "", {
				bold: true,
				size: 10.5,
				color: C
			}));
			if (d.angles) {
				const deg = ang[i] * 180 / Math.PI;
				if (Math.abs(deg - 90) < .05) {
					const q1 = P[(i + 1) % 3], q2 = P[(i + 2) % 3];
					const u1 = [q1[0] - p[0], q1[1] - p[1]], u2 = [q2[0] - p[0], q2[1] - p[1]];
					const l1 = Math.hypot(u1[0], u1[1]), l2 = Math.hypot(u2[0], u2[1]), k = .3;
					shapes.push({
						t: "line",
						pts: [
							[p[0] + u1[0] / l1 * k, p[1] + u1[1] / l1 * k],
							[p[0] + u1[0] / l1 * k + u2[0] / l2 * k, p[1] + u1[1] / l1 * k + u2[1] / l2 * k],
							[p[0] + u2[0] / l2 * k, p[1] + u2[1] / l2 * k]
						],
						stroke: INK$4,
						lw: .7
					});
				} else shapes.push(text$3(p[0] - dx / L * .75, p[1] - dy / L * .75, `${fmtNum(Math.round(deg * 10) / 10)}°`, { size: 8 }));
			}
		});
		const side = (i, j, len) => {
			const mx = (P[i][0] + P[j][0]) / 2, my = (P[i][1] + P[j][1]) / 2, dx = mx - cen[0], dy = my - cen[1], L = Math.hypot(dx, dy);
			shapes.push(text$3(mx + dx / L * .3, my + dy / L * .3, fmtNum(len), { size: 9 }));
		};
		side(1, 2, a);
		side(0, 2, b);
		side(0, 1, c);
		return {
			w: 7.3,
			h: .8 + maxY * s + .9,
			shapes
		};
	}
	function statsSummary(xs) {
		const s = [...xs].sort((p, q) => p - q), n = s.length;
		const q = (p) => {
			const i = (n - 1) * p, lo = Math.floor(i), hi = Math.ceil(i);
			return s[lo] + (s[hi] - s[lo]) * (i - lo);
		};
		const mean = s.reduce((a, b) => a + b, 0) / (n || 1);
		const sd = Math.sqrt(s.reduce((a, b) => a + (b - mean) ** 2, 0) / Math.max(1, n - 1));
		return {
			n,
			min: s[0],
			max: s[n - 1],
			q1: q(.25),
			median: q(.5),
			q3: q(.75),
			mean,
			sd
		};
	}
	function statsDrawing(d) {
		const C = hex$5(d.color);
		const xs = d.data.split(/[\s,;]+/).map(num$2).filter(Number.isFinite);
		const shapes = [];
		if (xs.length < 2) return {
			w: 6,
			h: 1,
			shapes: [text$3(3, .5, "Type at least two numbers.", { color: "C62828" })]
		};
		const st = statsSummary(xs);
		const W = 10, x0 = 1, pw = 8.5;
		const lo = st.min - (st.max - st.min) * .05, hi = st.max + (st.max - st.min) * .05 || st.min + 1;
		const X = (v) => x0 + (v - lo) / (hi - lo) * pw;
		const summary = `n = ${st.n}   mean = ${fmtNum(Math.round(st.mean * 100) / 100)}   median = ${fmtNum(Math.round(st.median * 100) / 100)}   s = ${fmtNum(Math.round(st.sd * 100) / 100)}`;
		if (d.kind === "boxplot") {
			const y = 1.6, h = .8;
			shapes.push({
				t: "line",
				pts: [[X(st.min), y], [X(st.q1), y]],
				stroke: INK$4,
				lw: .9
			}, {
				t: "line",
				pts: [[X(st.q3), y], [X(st.max), y]],
				stroke: INK$4,
				lw: .9
			});
			for (const v of [st.min, st.max]) shapes.push({
				t: "line",
				pts: [[X(v), y - h / 3], [X(v), 1.8666666666666667]],
				stroke: INK$4,
				lw: .9
			});
			shapes.push({
				t: "rect",
				x: X(st.q1),
				y: y - h / 2,
				w: X(st.q3) - X(st.q1),
				h,
				fill: "DDE7F3",
				stroke: C,
				lw: 1.2
			});
			shapes.push({
				t: "line",
				pts: [[X(st.median), y - h / 2], [X(st.median), 2]],
				stroke: C,
				lw: 2
			});
			shapes.push({
				t: "circle",
				x: X(st.mean),
				y,
				r: .07,
				fill: "E65100"
			});
			for (const v of [
				st.min,
				st.q1,
				st.median,
				st.q3,
				st.max
			]) shapes.push(text$3(X(v), y - h / 2 - .15, fmtNum(Math.round(v * 100) / 100), {
				anchor: "north",
				size: 7.5
			}));
			shapes.push(text$3(5.25, .25, d.xlabel, { size: 9 }), text$3(5.25, 2.55, summary, {
				size: 8,
				color: "666666"
			}));
			return {
				w: W,
				h: 2.8,
				shapes
			};
		}
		const k = Math.max(2, Math.min(30, Math.round(d.bins) || 7));
		const w = (st.max - st.min) / k || 1;
		const counts = Array(k).fill(0);
		for (const v of xs) counts[Math.min(k - 1, Math.floor((v - st.min) / w))]++;
		const cmax = niceMax(Math.max(...counts), 4);
		const y0 = .9, ph = 4.5;
		const Xh = (v) => x0 + (v - st.min) / (st.max - st.min || 1) * pw;
		for (let c = 0; c <= cmax.top + 1e-9; c += cmax.step) {
			shapes.push({
				t: "line",
				pts: [[x0, y0 + c / cmax.top * ph], [9.5, y0 + c / cmax.top * ph]],
				stroke: LIGHT$1,
				lw: .5
			});
			shapes.push(text$3(.88, y0 + c / cmax.top * ph, fmtNum(c), {
				anchor: "east",
				size: 7.5
			}));
		}
		counts.forEach((cnt, i) => shapes.push({
			t: "rect",
			x: Xh(st.min + i * w),
			y: y0,
			w: Xh(st.min + (i + 1) * w) - Xh(st.min + i * w),
			h: cnt / cmax.top * ph,
			fill: C,
			stroke: "FFFFFF",
			lw: .8
		}));
		for (let i = 0; i <= k; i++) shapes.push(text$3(Xh(st.min + i * w), .78, fmtNum(Math.round((st.min + i * w) * 10) / 10), {
			anchor: "north",
			size: 7
		}));
		shapes.push({
			t: "line",
			pts: [[Xh(st.mean), y0], [Xh(st.mean), 5.5]],
			stroke: "E65100",
			lw: 1.2,
			dash: true
		});
		shapes.push(text$3(Xh(st.mean), 5.4 + .15, "mean", {
			anchor: "south",
			size: 7.5,
			color: "E65100"
		}));
		shapes.push(text$3(5.25, .25, d.xlabel, { size: 9 }), text$3(5.25, 5.4 + .65, summary, {
			size: 8,
			color: "666666"
		}));
		shapes.push(text$3(.2, 3.15, "Count", {
			size: 8.5,
			rotate: 90
		}));
		return {
			w: W,
			h: 5.4 + .9,
			shapes
		};
	}
	function unitCircleDrawing(d) {
		const C = hex$5(d.color);
		const R = 2.4, cx = 3.2, cy = 3.2;
		const shapes = [];
		shapes.push(...arrow([.30000000000000027, cy], [6.1, cy], INK$4, .8, .15), ...arrow([cx, .30000000000000027], [cx, 6.1], INK$4, .8, .15));
		shapes.push({
			t: "circle",
			x: cx,
			y: cy,
			r: R,
			stroke: INK$4,
			lw: 1
		});
		shapes.push(text$3(5.6 + .1, 3.0500000000000003, "1", {
			anchor: "north west",
			size: 8.5
		}), text$3(3.3000000000000003, 5.6 + .05, "1", {
			anchor: "south west",
			size: 8.5
		}));
		d.angles.split(/[,\s]+/).map(num$2).filter(Number.isFinite).slice(0, 8).forEach((deg, i) => {
			const a = deg * Math.PI / 180, px = cx + R * Math.cos(a), py = cy + R * Math.sin(a);
			const col = [
				C,
				"E65100",
				"2E7D32",
				"6A1B9A",
				"C62828"
			][i % 5];
			shapes.push({
				t: "line",
				pts: [[cx, cy], [px, py]],
				stroke: col,
				lw: 1.1
			});
			if (d.projections) shapes.push({
				t: "line",
				pts: [[px, py], [px, cy]],
				stroke: col,
				lw: .6,
				dash: true
			}, {
				t: "line",
				pts: [[px, py], [cx, py]],
				stroke: col,
				lw: .6,
				dash: true
			});
			shapes.push({
				t: "circle",
				x: px,
				y: py,
				r: .06,
				fill: col
			});
			const c = Math.cos(a), s = Math.sin(a);
			const f = (v) => fmtNum(Math.round(v * 1e3) / 1e3);
			shapes.push(text$3(px + .18 * Math.cos(a), py + .18 * Math.sin(a), `${fmtNum(deg)}° (${f(c)}, ${f(s)})`, {
				anchor: c >= 0 ? "west" : "east",
				size: 7.5,
				color: col
			}));
		});
		return pad({
			w: 6.4,
			h: 6.4,
			shapes
		}, .8, 0, .8);
	}
	// src/core/geometry.ts
	const GEOMETRY_DEFAULT = {
		shape: "triangle",
		a: 5,
		b: 4,
		c: 3,
		angle: 60,
		n: 6,
		names: "A, B, C, D, E, F, G, H",
		sides: true,
		angles: true,
		ticks: true,
		fill: true,
		color: "1F6FB5",
		script: ""
	};
	const f2 = (v) => fmtNum(Math.round(v * 100) / 100);
	const deg = (r) => r * 180 / Math.PI;
	function presetScript(d) {
		const nm = d.names.split(/[,\s]+/).filter(Boolean);
		const N = (i) => {
			var _nm$i;
			return (_nm$i = nm[i]) !== null && _nm$i !== void 0 ? _nm$i : String.fromCharCode(65 + i);
		};
		const pts = [];
		const extra = [];
		const a = Math.max(.1, d.a), b = Math.max(.1, d.b), c = Math.max(.1, d.c);
		switch (d.shape) {
			case "triangle": {
				if (!(a + b > c && a + c > b && b + c > a)) return "# These three sides cannot make a triangle.";
				const A = Math.acos((b * b + c * c - a * a) / (2 * b * c));
				pts.push([0, 0], [c, 0], [b * Math.cos(A), b * Math.sin(A)]);
				break;
			}
			case "right":
				pts.push([0, 0], [a, 0], [0, b]);
				break;
			case "square":
				pts.push([0, 0], [a, 0], [a, a], [0, a]);
				break;
			case "rectangle":
				pts.push([0, 0], [a, 0], [a, b], [0, b]);
				break;
			case "parallelogram": {
				const t = d.angle * Math.PI / 180;
				pts.push([0, 0], [a, 0], [a + b * Math.cos(t), b * Math.sin(t)], [b * Math.cos(t), b * Math.sin(t)]);
				break;
			}
			case "trapezium":
				pts.push([0, 0], [a, 0], [(a + b) / 2, c], [(a - b) / 2, c]);
				break;
			case "polygon": {
				const n = Math.max(3, Math.min(12, Math.round(d.n))), R = a / (2 * Math.sin(Math.PI / n));
				for (let i = 0; i < n; i++) {
					const t = -Math.PI / 2 - Math.PI / n + i * 2 * Math.PI / n;
					pts.push([R * Math.cos(t), R * Math.sin(t)]);
				}
				break;
			}
			case "circle": {
				const lines = [
					`O = (0, 0)`,
					`circle O ${f2(a)}${d.fill ? " fill" : ""}`,
					`P = (${f2(a)}, 0)`,
					`segment O P`
				];
				if (d.sides) lines.push(`length O P r = ${f2(a)}`);
				if (d.angle > 0 && d.angle < 360) {
					const t = d.angle * Math.PI / 180;
					lines.push(`Q = (${f2(a * Math.cos(t))}, ${f2(a * Math.sin(t))})`, "segment O Q");
					if (d.angles) lines.push("angle P O Q");
				}
				lines.push("dot O", "text O \"O\" below");
				return lines.join("\n");
			}
			default: return d.script;
		}
		const names = pts.map((_, i) => N(i));
		const lines = pts.map(([x, y], i) => `${names[i]} = (${f2(x)}, ${f2(y)})`);
		lines.push(`polygon ${names.join(" ")}${d.fill ? " fill" : ""}`);
		const n = pts.length;
		for (let i = 0; i < n; i++) {
			const p = names[i], q = names[(i + 1) % n];
			if (d.sides) lines.push(`length ${p} ${q}`);
		}
		if (d.ticks) {
			const lens = pts.map((p, i) => Math.hypot(pts[(i + 1) % n][0] - p[0], pts[(i + 1) % n][1] - p[1]));
			const groups = [];
			lens.forEach((L, i) => {
				if (lens.filter((M) => Math.abs(M - L) < 1e-6).length < 2) return;
				let g = groups.findIndex((G) => Math.abs(lens[G] - L) < 1e-6);
				if (g < 0) {
					groups.push(i);
					g = groups.length - 1;
				}
				lines.push(`tick ${names[i]} ${names[(i + 1) % n]} ${g + 1}`);
			});
		}
		if (d.angles) for (let i = 0; i < n; i++) {
			const p = names[(i + n - 1) % n], q = names[i], r = names[(i + 1) % n];
			const u = [pts[(i + n - 1) % n][0] - pts[i][0], pts[(i + n - 1) % n][1] - pts[i][1]], v = [pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]];
			const ang = deg(Math.acos((u[0] * v[0] + u[1] * v[1]) / (Math.hypot(u[0], u[1]) * Math.hypot(v[0], v[1]))));
			lines.push(`${Math.abs(ang - 90) < .05 ? "right" : "angle"} ${p} ${q} ${r}`);
		}
		return [...lines, ...extra].join("\n");
	}
	const scriptOf = (d) => d.shape === "custom" ? d.script : presetScript(d);
	function parseGeometry(script) {
		const pts = /* @__PURE__ */ new Map();
		const cmds = [];
		const errors = [];
		script.split("\n").forEach((raw, li) => {
			var _l$match;
			const l = raw.replace(/#.*$/, "").trim();
			if (!l) return;
			let m;
			if (m = /^([A-Za-z][\w']*)\s*=\s*\(\s*(-?[\d.]+)\s*[,;]\s*(-?[\d.]+)\s*\)$/.exec(l)) {
				pts.set(m[1], [Number(m[2]), Number(m[3])]);
				return;
			}
			const [k, ...rest] = (_l$match = l.match(/"[^"]*"|\S+/g)) !== null && _l$match !== void 0 ? _l$match : [];
			const flags = new Set(rest.filter((w) => [
				"fill",
				"dashed",
				"above",
				"below",
				"left",
				"right"
			].includes(w)));
			const args = rest.filter((w) => !flags.has(w));
			const known = (p) => {
				if (!pts.has(p)) errors.push(`Line ${li + 1}: no point ${p}.`);
				return pts.has(p);
			};
			switch (k === null || k === void 0 ? void 0 : k.toLowerCase()) {
				case "polygon":
				case "polyline":
					if (args.every(known) && args.length >= 2) cmds.push({
						k: k.toLowerCase(),
						pts: args,
						fill: flags.has("fill"),
						dashed: flags.has("dashed")
					});
					break;
				case "segment":
				case "line":
				case "arrow":
					if (args.length >= 2 && known(args[0]) && known(args[1])) cmds.push({
						k: k.toLowerCase() === "arrow" ? "arrow" : "segment",
						p: args[0],
						q: args[1],
						dashed: flags.has("dashed")
					});
					break;
				case "circle":
					if (args.length >= 2 && known(args[0])) cmds.push({
						k: "circle",
						o: args[0],
						r: Number(args[1]) || 1,
						fill: flags.has("fill"),
						dashed: flags.has("dashed")
					});
					break;
				case "angle":
				case "right":
					if (args.length >= 3 && args.slice(0, 3).every(known)) cmds.push({
						k: k.toLowerCase(),
						p: args[0],
						q: args[1],
						r: args[2],
						label: args.slice(3).join(" ").replace(/"/g, "") || void 0
					});
					break;
				case "length":
					if (args.length >= 2 && known(args[0]) && known(args[1])) cmds.push({
						k: "length",
						p: args[0],
						q: args[1],
						label: args.slice(2).join(" ").replace(/"/g, "") || void 0
					});
					break;
				case "tick":
					if (args.length >= 2 && known(args[0]) && known(args[1])) cmds.push({
						k: "tick",
						p: args[0],
						q: args[1],
						n: Math.max(1, Math.min(3, Number(args[2]) || 1))
					});
					break;
				case "dot":
					for (const p of args) if (known(p)) cmds.push({
						k: "dot",
						p
					});
					break;
				case "text":
					var _find;
					if (args.length >= 2 && known(args[0])) cmds.push({
						k: "text",
						p: args[0],
						s: args.slice(1).join(" ").replace(/^"|"$/g, ""),
						where: (_find = [...flags].find((w) => [
							"above",
							"below",
							"left",
							"right"
						].includes(w))) !== null && _find !== void 0 ? _find : "above"
					});
					break;
				default: errors.push(`Line ${li + 1}: "${l}" is not understood.`);
			}
		});
		return {
			pts,
			cmds,
			errors
		};
	}
	const hex$4 = (c) => (/^#?[0-9a-fA-F]{6}$/.test(c) ? c.replace("#", "") : "1F6FB5").toUpperCase();
	function geometryDrawing(d) {
		var _errors$;
		const C = hex$4(d.color);
		const { pts, cmds, errors } = parseGeometry(scriptOf(d));
		const shapes = [];
		if (!pts.size) return {
			w: 8,
			h: 1,
			shapes: [{
				t: "text",
				x: 4,
				y: .5,
				s: (_errors$ = errors[0]) !== null && _errors$ !== void 0 ? _errors$ : "Nothing to draw yet: add points and shapes with Edit…",
				size: 9,
				color: "C62828"
			}]
		};
		let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
		const grow = (x, y, r = 0) => {
			x0 = Math.min(x0, x - r);
			y0 = Math.min(y0, y - r);
			x1 = Math.max(x1, x + r);
			y1 = Math.max(y1, y + r);
		};
		for (const [x, y] of pts.values()) grow(x, y);
		for (const c of cmds) if (c.k === "circle") {
			const [x, y] = pts.get(c.o);
			grow(x, y, c.r);
		}
		const s = Math.min(7 / Math.max(x1 - x0, 1e-6), 5.5 / Math.max(y1 - y0, 1e-6), 3);
		const M = .9;
		const P = (name) => {
			const [x, y] = pts.get(name);
			return [M + (x - x0) * s, M + (y - y0) * s];
		};
		const cx = M + (x1 - x0) * s / 2, cy = M + (y1 - y0) * s / 2;
		const ink = "333333";
		const fillC = "EEF3FA";
		for (const c of cmds) {
			if (c.k === "polygon" && c.fill) shapes.push({
				t: "poly",
				pts: c.pts.map(P),
				fill: fillC
			});
			if (c.k === "circle" && c.fill) {
				const [x, y] = P(c.o);
				shapes.push({
					t: "circle",
					x,
					y,
					r: c.r * s,
					fill: fillC
				});
			}
		}
		const dashLine = (a, b, dashed, lw = 1.3) => shapes.push({
			t: "line",
			pts: [a, b],
			stroke: C,
			lw,
			dash: dashed
		});
		for (const c of cmds) switch (c.k) {
			case "polygon":
			case "polyline": {
				const ps = c.pts.map(P);
				shapes.push({
					t: "line",
					pts: c.k === "polygon" ? [...ps, ps[0]] : ps,
					stroke: C,
					lw: 1.4,
					dash: c.dashed
				});
				break;
			}
			case "segment":
				dashLine(P(c.p), P(c.q), c.dashed);
				break;
			case "arrow": {
				const a = P(c.p), b = P(c.q), L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L, h = .2;
				dashLine(a, [b[0] - ux * h, b[1] - uy * h], c.dashed);
				shapes.push({
					t: "poly",
					pts: [
						b,
						[b[0] - ux * h - uy * h * .5, b[1] - uy * h + ux * h * .5],
						[b[0] - ux * h + uy * h * .5, b[1] - uy * h - ux * h * .5]
					],
					fill: C
				});
				break;
			}
			case "circle": {
				const [x, y] = P(c.o);
				shapes.push({
					t: "circle",
					x,
					y,
					r: c.r * s,
					stroke: C,
					lw: 1.4
				});
				break;
			}
			case "angle":
			case "right": {
				var _c$label;
				const q = P(c.q), p = P(c.p), r = P(c.r);
				const u = [p[0] - q[0], p[1] - q[1]], v = [r[0] - q[0], r[1] - q[1]];
				const lu = Math.hypot(u[0], u[1]) || 1, lv = Math.hypot(v[0], v[1]) || 1;
				if (c.k === "right") {
					const k = .3;
					shapes.push({
						t: "line",
						pts: [
							[q[0] + u[0] / lu * k, q[1] + u[1] / lu * k],
							[q[0] + u[0] / lu * k + v[0] / lv * k, q[1] + u[1] / lu * k + v[1] / lv * k],
							[q[0] + v[0] / lv * k, q[1] + v[1] / lv * k]
						],
						stroke: ink,
						lw: .7
					});
					break;
				}
				let a0 = Math.atan2(u[1], u[0]);
				let sweep = Math.atan2(v[1], v[0]) - a0;
				while (sweep <= -Math.PI) sweep += 2 * Math.PI;
				while (sweep > Math.PI) sweep -= 2 * Math.PI;
				shapes.push({
					t: "arc",
					x: q[0],
					y: q[1],
					r: .45,
					a0: deg(a0),
					a1: deg(a0 + sweep),
					stroke: ink,
					lw: .7
				});
				const mid = a0 + sweep / 2;
				const value = Math.abs(deg(sweep));
				shapes.push({
					t: "text",
					x: q[0] + .77 * Math.cos(mid),
					y: q[1] + .77 * Math.sin(mid),
					s: (_c$label = c.label) !== null && _c$label !== void 0 ? _c$label : `${fmtNum(Math.round(value * 10) / 10)}°`,
					size: 8,
					color: ink,
					tex: c.label ? void 0 : `$${fmtNum(Math.round(value * 10) / 10)}^\\circ$`
				});
				break;
			}
			case "length": {
				var _c$label2;
				const a = P(c.p), b = P(c.q);
				const [ax, ay] = pts.get(c.p), [bx, by] = pts.get(c.q);
				const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
				let nx = -(b[1] - a[1]), ny = b[0] - a[0];
				const L = Math.hypot(nx, ny) || 1;
				nx /= L;
				ny /= L;
				if ((mx - cx) * nx + (my - cy) * ny < 0) {
					nx = -nx;
					ny = -ny;
				}
				shapes.push({
					t: "text",
					x: mx + nx * .3,
					y: my + ny * .3,
					s: (_c$label2 = c.label) !== null && _c$label2 !== void 0 ? _c$label2 : f2(Math.hypot(bx - ax, by - ay)),
					size: 8.5,
					color: ink
				});
				break;
			}
			case "tick": {
				const a = P(c.p), b = P(c.q), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
				const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L;
				for (let i = 0; i < c.n; i++) {
					const o = (i - (c.n - 1) / 2) * .1;
					shapes.push({
						t: "line",
						pts: [[mx + ux * o - uy * .12, my + uy * o + ux * .12], [mx + ux * o + uy * .12, my + uy * o - ux * .12]],
						stroke: C,
						lw: 1
					});
				}
				break;
			}
			case "dot": {
				const [x, y] = P(c.p);
				shapes.push({
					t: "circle",
					x,
					y,
					r: .05,
					fill: ink
				});
				break;
			}
			case "text": {
				const [x, y] = P(c.p);
				const off = {
					above: [
						0,
						.22,
						"south"
					],
					below: [
						0,
						-.22,
						"north"
					],
					left: [
						-.22,
						0,
						"east"
					],
					right: [
						.22,
						0,
						"west"
					]
				}[c.where];
				shapes.push({
					t: "text",
					x: x + off[0],
					y: y + off[1],
					s: c.s,
					anchor: off[2],
					size: 9.5,
					color: ink
				});
				break;
			}
		}
		const named = /* @__PURE__ */ new Set();
		for (const c of cmds) if (c.k === "polygon" || c.k === "polyline") for (const p of c.pts) {
			if (named.has(p)) continue;
			named.add(p);
			const [x, y] = P(p), dx = x - cx, dy = y - cy, L = Math.hypot(dx, dy) || 1;
			shapes.push({
				t: "text",
				x: x + dx / L * .32,
				y: y + dy / L * .32,
				s: p,
				size: 10.5,
				bold: true,
				color: C
			});
		}
		if (errors.length) shapes.push({
			t: "text",
			x: M,
			y: .25,
			s: errors[0],
			anchor: "west",
			size: 7.5,
			color: "C62828"
		});
		return {
			w: (x1 - x0) * s + 2 * M,
			h: (y1 - y0) * s + 2 * M,
			shapes
		};
	}
	// src/core/fieldsci.ts
	var import_qrcode = /* @__PURE__ */ __toESM((/* @__PURE__ */ __commonJSMin(((exports, module) => {
		var qrcode = function() {
			/**
			* qrcode
			* @param typeNumber 1 to 40
			* @param errorCorrectionLevel 'L','M','Q','H'
			*/
			var qrcode = function(typeNumber, errorCorrectionLevel) {
				var PAD0 = 236;
				var PAD1 = 17;
				var _typeNumber = typeNumber;
				var _errorCorrectionLevel = QRErrorCorrectionLevel[errorCorrectionLevel];
				var _modules = null;
				var _moduleCount = 0;
				var _dataCache = null;
				var _dataList = [];
				var _this = {};
				var makeImpl = function(test, maskPattern) {
					_moduleCount = _typeNumber * 4 + 17;
					_modules = function(moduleCount) {
						var modules = new Array(moduleCount);
						for (var row = 0; row < moduleCount; row += 1) {
							modules[row] = new Array(moduleCount);
							for (var col = 0; col < moduleCount; col += 1) modules[row][col] = null;
						}
						return modules;
					}(_moduleCount);
					setupPositionProbePattern(0, 0);
					setupPositionProbePattern(_moduleCount - 7, 0);
					setupPositionProbePattern(0, _moduleCount - 7);
					setupPositionAdjustPattern();
					setupTimingPattern();
					setupTypeInfo(test, maskPattern);
					if (_typeNumber >= 7) setupTypeNumber(test);
					if (_dataCache == null) _dataCache = createData(_typeNumber, _errorCorrectionLevel, _dataList);
					mapData(_dataCache, maskPattern);
				};
				var setupPositionProbePattern = function(row, col) {
					for (var r = -1; r <= 7; r += 1) {
						if (row + r <= -1 || _moduleCount <= row + r) continue;
						for (var c = -1; c <= 7; c += 1) {
							if (col + c <= -1 || _moduleCount <= col + c) continue;
							if (0 <= r && r <= 6 && (c == 0 || c == 6) || 0 <= c && c <= 6 && (r == 0 || r == 6) || 2 <= r && r <= 4 && 2 <= c && c <= 4) _modules[row + r][col + c] = true;
							else _modules[row + r][col + c] = false;
						}
					}
				};
				var getBestMaskPattern = function() {
					var minLostPoint = 0;
					var pattern = 0;
					for (var i = 0; i < 8; i += 1) {
						makeImpl(true, i);
						var lostPoint = QRUtil.getLostPoint(_this);
						if (i == 0 || minLostPoint > lostPoint) {
							minLostPoint = lostPoint;
							pattern = i;
						}
					}
					return pattern;
				};
				var setupTimingPattern = function() {
					for (var r = 8; r < _moduleCount - 8; r += 1) {
						if (_modules[r][6] != null) continue;
						_modules[r][6] = r % 2 == 0;
					}
					for (var c = 8; c < _moduleCount - 8; c += 1) {
						if (_modules[6][c] != null) continue;
						_modules[6][c] = c % 2 == 0;
					}
				};
				var setupPositionAdjustPattern = function() {
					var pos = QRUtil.getPatternPosition(_typeNumber);
					for (var i = 0; i < pos.length; i += 1) for (var j = 0; j < pos.length; j += 1) {
						var row = pos[i];
						var col = pos[j];
						if (_modules[row][col] != null) continue;
						for (var r = -2; r <= 2; r += 1) for (var c = -2; c <= 2; c += 1) if (r == -2 || r == 2 || c == -2 || c == 2 || r == 0 && c == 0) _modules[row + r][col + c] = true;
						else _modules[row + r][col + c] = false;
					}
				};
				var setupTypeNumber = function(test) {
					var bits = QRUtil.getBCHTypeNumber(_typeNumber);
					for (var i = 0; i < 18; i += 1) {
						var mod = !test && (bits >> i & 1) == 1;
						_modules[Math.floor(i / 3)][i % 3 + _moduleCount - 8 - 3] = mod;
					}
					for (var i = 0; i < 18; i += 1) {
						var mod = !test && (bits >> i & 1) == 1;
						_modules[i % 3 + _moduleCount - 8 - 3][Math.floor(i / 3)] = mod;
					}
				};
				var setupTypeInfo = function(test, maskPattern) {
					var data = _errorCorrectionLevel << 3 | maskPattern;
					var bits = QRUtil.getBCHTypeInfo(data);
					for (var i = 0; i < 15; i += 1) {
						var mod = !test && (bits >> i & 1) == 1;
						if (i < 6) _modules[i][8] = mod;
						else if (i < 8) _modules[i + 1][8] = mod;
						else _modules[_moduleCount - 15 + i][8] = mod;
					}
					for (var i = 0; i < 15; i += 1) {
						var mod = !test && (bits >> i & 1) == 1;
						if (i < 8) _modules[8][_moduleCount - i - 1] = mod;
						else if (i < 9) _modules[8][15 - i - 1 + 1] = mod;
						else _modules[8][15 - i - 1] = mod;
					}
					_modules[_moduleCount - 8][8] = !test;
				};
				var mapData = function(data, maskPattern) {
					var inc = -1;
					var row = _moduleCount - 1;
					var bitIndex = 7;
					var byteIndex = 0;
					var maskFunc = QRUtil.getMaskFunction(maskPattern);
					for (var col = _moduleCount - 1; col > 0; col -= 2) {
						if (col == 6) col -= 1;
						while (true) {
							for (var c = 0; c < 2; c += 1) if (_modules[row][col - c] == null) {
								var dark = false;
								if (byteIndex < data.length) dark = (data[byteIndex] >>> bitIndex & 1) == 1;
								if (maskFunc(row, col - c)) dark = !dark;
								_modules[row][col - c] = dark;
								bitIndex -= 1;
								if (bitIndex == -1) {
									byteIndex += 1;
									bitIndex = 7;
								}
							}
							row += inc;
							if (row < 0 || _moduleCount <= row) {
								row -= inc;
								inc = -inc;
								break;
							}
						}
					}
				};
				var createBytes = function(buffer, rsBlocks) {
					var offset = 0;
					var maxDcCount = 0;
					var maxEcCount = 0;
					var dcdata = new Array(rsBlocks.length);
					var ecdata = new Array(rsBlocks.length);
					for (var r = 0; r < rsBlocks.length; r += 1) {
						var dcCount = rsBlocks[r].dataCount;
						var ecCount = rsBlocks[r].totalCount - dcCount;
						maxDcCount = Math.max(maxDcCount, dcCount);
						maxEcCount = Math.max(maxEcCount, ecCount);
						dcdata[r] = new Array(dcCount);
						for (var i = 0; i < dcdata[r].length; i += 1) dcdata[r][i] = 255 & buffer.getBuffer()[i + offset];
						offset += dcCount;
						var rsPoly = QRUtil.getErrorCorrectPolynomial(ecCount);
						var modPoly = qrPolynomial(dcdata[r], rsPoly.getLength() - 1).mod(rsPoly);
						ecdata[r] = new Array(rsPoly.getLength() - 1);
						for (var i = 0; i < ecdata[r].length; i += 1) {
							var modIndex = i + modPoly.getLength() - ecdata[r].length;
							ecdata[r][i] = modIndex >= 0 ? modPoly.getAt(modIndex) : 0;
						}
					}
					var totalCodeCount = 0;
					for (var i = 0; i < rsBlocks.length; i += 1) totalCodeCount += rsBlocks[i].totalCount;
					var data = new Array(totalCodeCount);
					var index = 0;
					for (var i = 0; i < maxDcCount; i += 1) for (var r = 0; r < rsBlocks.length; r += 1) if (i < dcdata[r].length) {
						data[index] = dcdata[r][i];
						index += 1;
					}
					for (var i = 0; i < maxEcCount; i += 1) for (var r = 0; r < rsBlocks.length; r += 1) if (i < ecdata[r].length) {
						data[index] = ecdata[r][i];
						index += 1;
					}
					return data;
				};
				var createData = function(typeNumber, errorCorrectionLevel, dataList) {
					var rsBlocks = QRRSBlock.getRSBlocks(typeNumber, errorCorrectionLevel);
					var buffer = qrBitBuffer();
					for (var i = 0; i < dataList.length; i += 1) {
						var data = dataList[i];
						buffer.put(data.getMode(), 4);
						buffer.put(data.getLength(), QRUtil.getLengthInBits(data.getMode(), typeNumber));
						data.write(buffer);
					}
					var totalDataCount = 0;
					for (var i = 0; i < rsBlocks.length; i += 1) totalDataCount += rsBlocks[i].dataCount;
					if (buffer.getLengthInBits() > totalDataCount * 8) throw "code length overflow. (" + buffer.getLengthInBits() + ">" + totalDataCount * 8 + ")";
					if (buffer.getLengthInBits() + 4 <= totalDataCount * 8) buffer.put(0, 4);
					while (buffer.getLengthInBits() % 8 != 0) buffer.putBit(false);
					while (true) {
						if (buffer.getLengthInBits() >= totalDataCount * 8) break;
						buffer.put(PAD0, 8);
						if (buffer.getLengthInBits() >= totalDataCount * 8) break;
						buffer.put(PAD1, 8);
					}
					return createBytes(buffer, rsBlocks);
				};
				_this.addData = function(data, mode) {
					mode = mode || "Byte";
					var newData = null;
					switch (mode) {
						case "Numeric":
							newData = qrNumber(data);
							break;
						case "Alphanumeric":
							newData = qrAlphaNum(data);
							break;
						case "Byte":
							newData = qr8BitByte(data);
							break;
						case "Kanji":
							newData = qrKanji(data);
							break;
						default: throw "mode:" + mode;
					}
					_dataList.push(newData);
					_dataCache = null;
				};
				_this.isDark = function(row, col) {
					if (row < 0 || _moduleCount <= row || col < 0 || _moduleCount <= col) throw row + "," + col;
					return _modules[row][col];
				};
				_this.getModuleCount = function() {
					return _moduleCount;
				};
				_this.make = function() {
					if (_typeNumber < 1) {
						var typeNumber = 1;
						for (; typeNumber < 40; typeNumber++) {
							var rsBlocks = QRRSBlock.getRSBlocks(typeNumber, _errorCorrectionLevel);
							var buffer = qrBitBuffer();
							for (var i = 0; i < _dataList.length; i++) {
								var data = _dataList[i];
								buffer.put(data.getMode(), 4);
								buffer.put(data.getLength(), QRUtil.getLengthInBits(data.getMode(), typeNumber));
								data.write(buffer);
							}
							var totalDataCount = 0;
							for (var i = 0; i < rsBlocks.length; i++) totalDataCount += rsBlocks[i].dataCount;
							if (buffer.getLengthInBits() <= totalDataCount * 8) break;
						}
						_typeNumber = typeNumber;
					}
					makeImpl(false, getBestMaskPattern());
				};
				_this.createTableTag = function(cellSize, margin) {
					cellSize = cellSize || 2;
					margin = typeof margin == "undefined" ? cellSize * 4 : margin;
					var qrHtml = "";
					qrHtml += "<table style=\"";
					qrHtml += " border-width: 0px; border-style: none;";
					qrHtml += " border-collapse: collapse;";
					qrHtml += " padding: 0px; margin: " + margin + "px;";
					qrHtml += "\">";
					qrHtml += "<tbody>";
					for (var r = 0; r < _this.getModuleCount(); r += 1) {
						qrHtml += "<tr>";
						for (var c = 0; c < _this.getModuleCount(); c += 1) {
							qrHtml += "<td style=\"";
							qrHtml += " border-width: 0px; border-style: none;";
							qrHtml += " border-collapse: collapse;";
							qrHtml += " padding: 0px; margin: 0px;";
							qrHtml += " width: " + cellSize + "px;";
							qrHtml += " height: " + cellSize + "px;";
							qrHtml += " background-color: ";
							qrHtml += _this.isDark(r, c) ? "#000000" : "#ffffff";
							qrHtml += ";";
							qrHtml += "\"/>";
						}
						qrHtml += "</tr>";
					}
					qrHtml += "</tbody>";
					qrHtml += "</table>";
					return qrHtml;
				};
				_this.createSvgTag = function(cellSize, margin, alt, title) {
					var opts = {};
					if (typeof arguments[0] == "object") {
						opts = arguments[0];
						cellSize = opts.cellSize;
						margin = opts.margin;
						alt = opts.alt;
						title = opts.title;
					}
					cellSize = cellSize || 2;
					margin = typeof margin == "undefined" ? cellSize * 4 : margin;
					alt = typeof alt === "string" ? { text: alt } : alt || {};
					alt.text = alt.text || null;
					alt.id = alt.text ? alt.id || "qrcode-description" : null;
					title = typeof title === "string" ? { text: title } : title || {};
					title.text = title.text || null;
					title.id = title.text ? title.id || "qrcode-title" : null;
					var size = _this.getModuleCount() * cellSize + margin * 2;
					var c, mc, r, mr, qrSvg = "", rect = "l" + cellSize + ",0 0," + cellSize + " -" + cellSize + ",0 0,-" + cellSize + "z ";
					qrSvg += "<svg version=\"1.1\" xmlns=\"http://www.w3.org/2000/svg\"";
					qrSvg += !opts.scalable ? " width=\"" + size + "px\" height=\"" + size + "px\"" : "";
					qrSvg += " viewBox=\"0 0 " + size + " " + size + "\" ";
					qrSvg += " preserveAspectRatio=\"xMinYMin meet\"";
					qrSvg += title.text || alt.text ? " role=\"img\" aria-labelledby=\"" + escapeXml([title.id, alt.id].join(" ").trim()) + "\"" : "";
					qrSvg += ">";
					qrSvg += title.text ? "<title id=\"" + escapeXml(title.id) + "\">" + escapeXml(title.text) + "</title>" : "";
					qrSvg += alt.text ? "<description id=\"" + escapeXml(alt.id) + "\">" + escapeXml(alt.text) + "</description>" : "";
					qrSvg += "<rect width=\"100%\" height=\"100%\" fill=\"white\" cx=\"0\" cy=\"0\"/>";
					qrSvg += "<path d=\"";
					for (r = 0; r < _this.getModuleCount(); r += 1) {
						mr = r * cellSize + margin;
						for (c = 0; c < _this.getModuleCount(); c += 1) if (_this.isDark(r, c)) {
							mc = c * cellSize + margin;
							qrSvg += "M" + mc + "," + mr + rect;
						}
					}
					qrSvg += "\" stroke=\"transparent\" fill=\"black\"/>";
					qrSvg += "</svg>";
					return qrSvg;
				};
				_this.createDataURL = function(cellSize, margin) {
					cellSize = cellSize || 2;
					margin = typeof margin == "undefined" ? cellSize * 4 : margin;
					var size = _this.getModuleCount() * cellSize + margin * 2;
					var min = margin;
					var max = size - margin;
					return createDataURL(size, size, function(x, y) {
						if (min <= x && x < max && min <= y && y < max) {
							var c = Math.floor((x - min) / cellSize);
							var r = Math.floor((y - min) / cellSize);
							return _this.isDark(r, c) ? 0 : 1;
						} else return 1;
					});
				};
				_this.createImgTag = function(cellSize, margin, alt) {
					cellSize = cellSize || 2;
					margin = typeof margin == "undefined" ? cellSize * 4 : margin;
					var size = _this.getModuleCount() * cellSize + margin * 2;
					var img = "";
					img += "<img";
					img += " src=\"";
					img += _this.createDataURL(cellSize, margin);
					img += "\"";
					img += " width=\"";
					img += size;
					img += "\"";
					img += " height=\"";
					img += size;
					img += "\"";
					if (alt) {
						img += " alt=\"";
						img += escapeXml(alt);
						img += "\"";
					}
					img += "/>";
					return img;
				};
				var escapeXml = function(s) {
					var escaped = "";
					for (var i = 0; i < s.length; i += 1) {
						var c = s.charAt(i);
						switch (c) {
							case "<":
								escaped += "&lt;";
								break;
							case ">":
								escaped += "&gt;";
								break;
							case "&":
								escaped += "&amp;";
								break;
							case "\"":
								escaped += "&quot;";
								break;
							default: escaped += c;
						}
					}
					return escaped;
				};
				var _createHalfASCII = function(margin) {
					var cellSize = 1;
					margin = typeof margin == "undefined" ? cellSize * 2 : margin;
					var size = _this.getModuleCount() * cellSize + margin * 2;
					var min = margin;
					var max = size - margin;
					var y, x, r1, r2, p;
					var blocks = {
						"██": "█",
						"█ ": "▀",
						" █": "▄",
						"  ": " "
					};
					var blocksLastLineNoMargin = {
						"██": "▀",
						"█ ": "▀",
						" █": " ",
						"  ": " "
					};
					var ascii = "";
					for (y = 0; y < size; y += 2) {
						r1 = Math.floor((y - min) / cellSize);
						r2 = Math.floor((y + 1 - min) / cellSize);
						for (x = 0; x < size; x += 1) {
							p = "█";
							if (min <= x && x < max && min <= y && y < max && _this.isDark(r1, Math.floor((x - min) / cellSize))) p = " ";
							if (min <= x && x < max && min <= y + 1 && y + 1 < max && _this.isDark(r2, Math.floor((x - min) / cellSize))) p += " ";
							else p += "█";
							ascii += margin < 1 && y + 1 >= max ? blocksLastLineNoMargin[p] : blocks[p];
						}
						ascii += "\n";
					}
					if (size % 2 && margin > 0) return ascii.substring(0, ascii.length - size - 1) + Array(size + 1).join("▀");
					return ascii.substring(0, ascii.length - 1);
				};
				_this.createASCII = function(cellSize, margin) {
					cellSize = cellSize || 1;
					if (cellSize < 2) return _createHalfASCII(margin);
					cellSize -= 1;
					margin = typeof margin == "undefined" ? cellSize * 2 : margin;
					var size = _this.getModuleCount() * cellSize + margin * 2;
					var min = margin;
					var max = size - margin;
					var y, x, r, p;
					var white = Array(cellSize + 1).join("██");
					var black = Array(cellSize + 1).join("  ");
					var ascii = "";
					var line = "";
					for (y = 0; y < size; y += 1) {
						r = Math.floor((y - min) / cellSize);
						line = "";
						for (x = 0; x < size; x += 1) {
							p = 1;
							if (min <= x && x < max && min <= y && y < max && _this.isDark(r, Math.floor((x - min) / cellSize))) p = 0;
							line += p ? white : black;
						}
						for (r = 0; r < cellSize; r += 1) ascii += line + "\n";
					}
					return ascii.substring(0, ascii.length - 1);
				};
				_this.renderTo2dContext = function(context, cellSize) {
					cellSize = cellSize || 2;
					var length = _this.getModuleCount();
					for (var row = 0; row < length; row++) for (var col = 0; col < length; col++) {
						context.fillStyle = _this.isDark(row, col) ? "black" : "white";
						context.fillRect(row * cellSize, col * cellSize, cellSize, cellSize);
					}
				};
				return _this;
			};
			qrcode.stringToBytesFuncs = { "default": function(s) {
				var bytes = [];
				for (var i = 0; i < s.length; i += 1) {
					var c = s.charCodeAt(i);
					bytes.push(c & 255);
				}
				return bytes;
			} };
			qrcode.stringToBytes = qrcode.stringToBytesFuncs["default"];
			/**
			* @param unicodeData base64 string of byte array.
			* [16bit Unicode],[16bit Bytes], ...
			* @param numChars
			*/
			qrcode.createStringToBytes = function(unicodeData, numChars) {
				var unicodeMap = function() {
					var bin = base64DecodeInputStream(unicodeData);
					var read = function() {
						var b = bin.read();
						if (b == -1) throw "eof";
						return b;
					};
					var count = 0;
					var unicodeMap = {};
					while (true) {
						var b0 = bin.read();
						if (b0 == -1) break;
						var b1 = read();
						var b2 = read();
						var b3 = read();
						var k = String.fromCharCode(b0 << 8 | b1);
						unicodeMap[k] = b2 << 8 | b3;
						count += 1;
					}
					if (count != numChars) throw count + " != " + numChars;
					return unicodeMap;
				}();
				var unknownChar = "?".charCodeAt(0);
				return function(s) {
					var bytes = [];
					for (var i = 0; i < s.length; i += 1) {
						var c = s.charCodeAt(i);
						if (c < 128) bytes.push(c);
						else {
							var b = unicodeMap[s.charAt(i)];
							if (typeof b == "number") {
								if ((b & 255) == b) bytes.push(b);
								else {
									bytes.push(b >>> 8);
									bytes.push(b & 255);
								}
							} else bytes.push(unknownChar);
						}
					}
					return bytes;
				};
			};
			var QRMode = {
				MODE_NUMBER: 1,
				MODE_ALPHA_NUM: 2,
				MODE_8BIT_BYTE: 4,
				MODE_KANJI: 8
			};
			var QRErrorCorrectionLevel = {
				L: 1,
				M: 0,
				Q: 3,
				H: 2
			};
			var QRMaskPattern = {
				PATTERN000: 0,
				PATTERN001: 1,
				PATTERN010: 2,
				PATTERN011: 3,
				PATTERN100: 4,
				PATTERN101: 5,
				PATTERN110: 6,
				PATTERN111: 7
			};
			var QRUtil = function() {
				var PATTERN_POSITION_TABLE = [
					[],
					[6, 18],
					[6, 22],
					[6, 26],
					[6, 30],
					[6, 34],
					[
						6,
						22,
						38
					],
					[
						6,
						24,
						42
					],
					[
						6,
						26,
						46
					],
					[
						6,
						28,
						50
					],
					[
						6,
						30,
						54
					],
					[
						6,
						32,
						58
					],
					[
						6,
						34,
						62
					],
					[
						6,
						26,
						46,
						66
					],
					[
						6,
						26,
						48,
						70
					],
					[
						6,
						26,
						50,
						74
					],
					[
						6,
						30,
						54,
						78
					],
					[
						6,
						30,
						56,
						82
					],
					[
						6,
						30,
						58,
						86
					],
					[
						6,
						34,
						62,
						90
					],
					[
						6,
						28,
						50,
						72,
						94
					],
					[
						6,
						26,
						50,
						74,
						98
					],
					[
						6,
						30,
						54,
						78,
						102
					],
					[
						6,
						28,
						54,
						80,
						106
					],
					[
						6,
						32,
						58,
						84,
						110
					],
					[
						6,
						30,
						58,
						86,
						114
					],
					[
						6,
						34,
						62,
						90,
						118
					],
					[
						6,
						26,
						50,
						74,
						98,
						122
					],
					[
						6,
						30,
						54,
						78,
						102,
						126
					],
					[
						6,
						26,
						52,
						78,
						104,
						130
					],
					[
						6,
						30,
						56,
						82,
						108,
						134
					],
					[
						6,
						34,
						60,
						86,
						112,
						138
					],
					[
						6,
						30,
						58,
						86,
						114,
						142
					],
					[
						6,
						34,
						62,
						90,
						118,
						146
					],
					[
						6,
						30,
						54,
						78,
						102,
						126,
						150
					],
					[
						6,
						24,
						50,
						76,
						102,
						128,
						154
					],
					[
						6,
						28,
						54,
						80,
						106,
						132,
						158
					],
					[
						6,
						32,
						58,
						84,
						110,
						136,
						162
					],
					[
						6,
						26,
						54,
						82,
						110,
						138,
						166
					],
					[
						6,
						30,
						58,
						86,
						114,
						142,
						170
					]
				];
				var G15 = 1335;
				var G18 = 7973;
				var G15_MASK = 21522;
				var _this = {};
				var getBCHDigit = function(data) {
					var digit = 0;
					while (data != 0) {
						digit += 1;
						data >>>= 1;
					}
					return digit;
				};
				_this.getBCHTypeInfo = function(data) {
					var d = data << 10;
					while (getBCHDigit(d) - getBCHDigit(G15) >= 0) d ^= G15 << getBCHDigit(d) - getBCHDigit(G15);
					return (data << 10 | d) ^ G15_MASK;
				};
				_this.getBCHTypeNumber = function(data) {
					var d = data << 12;
					while (getBCHDigit(d) - getBCHDigit(G18) >= 0) d ^= G18 << getBCHDigit(d) - getBCHDigit(G18);
					return data << 12 | d;
				};
				_this.getPatternPosition = function(typeNumber) {
					return PATTERN_POSITION_TABLE[typeNumber - 1];
				};
				_this.getMaskFunction = function(maskPattern) {
					switch (maskPattern) {
						case QRMaskPattern.PATTERN000: return function(i, j) {
							return (i + j) % 2 == 0;
						};
						case QRMaskPattern.PATTERN001: return function(i, j) {
							return i % 2 == 0;
						};
						case QRMaskPattern.PATTERN010: return function(i, j) {
							return j % 3 == 0;
						};
						case QRMaskPattern.PATTERN011: return function(i, j) {
							return (i + j) % 3 == 0;
						};
						case QRMaskPattern.PATTERN100: return function(i, j) {
							return (Math.floor(i / 2) + Math.floor(j / 3)) % 2 == 0;
						};
						case QRMaskPattern.PATTERN101: return function(i, j) {
							return i * j % 2 + i * j % 3 == 0;
						};
						case QRMaskPattern.PATTERN110: return function(i, j) {
							return (i * j % 2 + i * j % 3) % 2 == 0;
						};
						case QRMaskPattern.PATTERN111: return function(i, j) {
							return (i * j % 3 + (i + j) % 2) % 2 == 0;
						};
						default: throw "bad maskPattern:" + maskPattern;
					}
				};
				_this.getErrorCorrectPolynomial = function(errorCorrectLength) {
					var a = qrPolynomial([1], 0);
					for (var i = 0; i < errorCorrectLength; i += 1) a = a.multiply(qrPolynomial([1, QRMath.gexp(i)], 0));
					return a;
				};
				_this.getLengthInBits = function(mode, type) {
					if (1 <= type && type < 10) switch (mode) {
						case QRMode.MODE_NUMBER: return 10;
						case QRMode.MODE_ALPHA_NUM: return 9;
						case QRMode.MODE_8BIT_BYTE: return 8;
						case QRMode.MODE_KANJI: return 8;
						default: throw "mode:" + mode;
					}
					else if (type < 27) switch (mode) {
						case QRMode.MODE_NUMBER: return 12;
						case QRMode.MODE_ALPHA_NUM: return 11;
						case QRMode.MODE_8BIT_BYTE: return 16;
						case QRMode.MODE_KANJI: return 10;
						default: throw "mode:" + mode;
					}
					else if (type < 41) switch (mode) {
						case QRMode.MODE_NUMBER: return 14;
						case QRMode.MODE_ALPHA_NUM: return 13;
						case QRMode.MODE_8BIT_BYTE: return 16;
						case QRMode.MODE_KANJI: return 12;
						default: throw "mode:" + mode;
					}
					else throw "type:" + type;
				};
				_this.getLostPoint = function(qrcode) {
					var moduleCount = qrcode.getModuleCount();
					var lostPoint = 0;
					for (var row = 0; row < moduleCount; row += 1) for (var col = 0; col < moduleCount; col += 1) {
						var sameCount = 0;
						var dark = qrcode.isDark(row, col);
						for (var r = -1; r <= 1; r += 1) {
							if (row + r < 0 || moduleCount <= row + r) continue;
							for (var c = -1; c <= 1; c += 1) {
								if (col + c < 0 || moduleCount <= col + c) continue;
								if (r == 0 && c == 0) continue;
								if (dark == qrcode.isDark(row + r, col + c)) sameCount += 1;
							}
						}
						if (sameCount > 5) lostPoint += 3 + sameCount - 5;
					}
					for (var row = 0; row < moduleCount - 1; row += 1) for (var col = 0; col < moduleCount - 1; col += 1) {
						var count = 0;
						if (qrcode.isDark(row, col)) count += 1;
						if (qrcode.isDark(row + 1, col)) count += 1;
						if (qrcode.isDark(row, col + 1)) count += 1;
						if (qrcode.isDark(row + 1, col + 1)) count += 1;
						if (count == 0 || count == 4) lostPoint += 3;
					}
					for (var row = 0; row < moduleCount; row += 1) for (var col = 0; col < moduleCount - 6; col += 1) if (qrcode.isDark(row, col) && !qrcode.isDark(row, col + 1) && qrcode.isDark(row, col + 2) && qrcode.isDark(row, col + 3) && qrcode.isDark(row, col + 4) && !qrcode.isDark(row, col + 5) && qrcode.isDark(row, col + 6)) lostPoint += 40;
					for (var col = 0; col < moduleCount; col += 1) for (var row = 0; row < moduleCount - 6; row += 1) if (qrcode.isDark(row, col) && !qrcode.isDark(row + 1, col) && qrcode.isDark(row + 2, col) && qrcode.isDark(row + 3, col) && qrcode.isDark(row + 4, col) && !qrcode.isDark(row + 5, col) && qrcode.isDark(row + 6, col)) lostPoint += 40;
					var darkCount = 0;
					for (var col = 0; col < moduleCount; col += 1) for (var row = 0; row < moduleCount; row += 1) if (qrcode.isDark(row, col)) darkCount += 1;
					var ratio = Math.abs(100 * darkCount / moduleCount / moduleCount - 50) / 5;
					lostPoint += ratio * 10;
					return lostPoint;
				};
				return _this;
			}();
			var QRMath = function() {
				var EXP_TABLE = new Array(256);
				var LOG_TABLE = new Array(256);
				for (var i = 0; i < 8; i += 1) EXP_TABLE[i] = 1 << i;
				for (var i = 8; i < 256; i += 1) EXP_TABLE[i] = EXP_TABLE[i - 4] ^ EXP_TABLE[i - 5] ^ EXP_TABLE[i - 6] ^ EXP_TABLE[i - 8];
				for (var i = 0; i < 255; i += 1) LOG_TABLE[EXP_TABLE[i]] = i;
				var _this = {};
				_this.glog = function(n) {
					if (n < 1) throw "glog(" + n + ")";
					return LOG_TABLE[n];
				};
				_this.gexp = function(n) {
					while (n < 0) n += 255;
					while (n >= 256) n -= 255;
					return EXP_TABLE[n];
				};
				return _this;
			}();
			function qrPolynomial(num, shift) {
				if (typeof num.length == "undefined") throw num.length + "/" + shift;
				var _num = function() {
					var offset = 0;
					while (offset < num.length && num[offset] == 0) offset += 1;
					var _num = new Array(num.length - offset + shift);
					for (var i = 0; i < num.length - offset; i += 1) _num[i] = num[i + offset];
					return _num;
				}();
				var _this = {};
				_this.getAt = function(index) {
					return _num[index];
				};
				_this.getLength = function() {
					return _num.length;
				};
				_this.multiply = function(e) {
					var num = new Array(_this.getLength() + e.getLength() - 1);
					for (var i = 0; i < _this.getLength(); i += 1) for (var j = 0; j < e.getLength(); j += 1) num[i + j] ^= QRMath.gexp(QRMath.glog(_this.getAt(i)) + QRMath.glog(e.getAt(j)));
					return qrPolynomial(num, 0);
				};
				_this.mod = function(e) {
					if (_this.getLength() - e.getLength() < 0) return _this;
					var ratio = QRMath.glog(_this.getAt(0)) - QRMath.glog(e.getAt(0));
					var num = new Array(_this.getLength());
					for (var i = 0; i < _this.getLength(); i += 1) num[i] = _this.getAt(i);
					for (var i = 0; i < e.getLength(); i += 1) num[i] ^= QRMath.gexp(QRMath.glog(e.getAt(i)) + ratio);
					return qrPolynomial(num, 0).mod(e);
				};
				return _this;
			}
			var QRRSBlock = function() {
				var RS_BLOCK_TABLE = [
					[
						1,
						26,
						19
					],
					[
						1,
						26,
						16
					],
					[
						1,
						26,
						13
					],
					[
						1,
						26,
						9
					],
					[
						1,
						44,
						34
					],
					[
						1,
						44,
						28
					],
					[
						1,
						44,
						22
					],
					[
						1,
						44,
						16
					],
					[
						1,
						70,
						55
					],
					[
						1,
						70,
						44
					],
					[
						2,
						35,
						17
					],
					[
						2,
						35,
						13
					],
					[
						1,
						100,
						80
					],
					[
						2,
						50,
						32
					],
					[
						2,
						50,
						24
					],
					[
						4,
						25,
						9
					],
					[
						1,
						134,
						108
					],
					[
						2,
						67,
						43
					],
					[
						2,
						33,
						15,
						2,
						34,
						16
					],
					[
						2,
						33,
						11,
						2,
						34,
						12
					],
					[
						2,
						86,
						68
					],
					[
						4,
						43,
						27
					],
					[
						4,
						43,
						19
					],
					[
						4,
						43,
						15
					],
					[
						2,
						98,
						78
					],
					[
						4,
						49,
						31
					],
					[
						2,
						32,
						14,
						4,
						33,
						15
					],
					[
						4,
						39,
						13,
						1,
						40,
						14
					],
					[
						2,
						121,
						97
					],
					[
						2,
						60,
						38,
						2,
						61,
						39
					],
					[
						4,
						40,
						18,
						2,
						41,
						19
					],
					[
						4,
						40,
						14,
						2,
						41,
						15
					],
					[
						2,
						146,
						116
					],
					[
						3,
						58,
						36,
						2,
						59,
						37
					],
					[
						4,
						36,
						16,
						4,
						37,
						17
					],
					[
						4,
						36,
						12,
						4,
						37,
						13
					],
					[
						2,
						86,
						68,
						2,
						87,
						69
					],
					[
						4,
						69,
						43,
						1,
						70,
						44
					],
					[
						6,
						43,
						19,
						2,
						44,
						20
					],
					[
						6,
						43,
						15,
						2,
						44,
						16
					],
					[
						4,
						101,
						81
					],
					[
						1,
						80,
						50,
						4,
						81,
						51
					],
					[
						4,
						50,
						22,
						4,
						51,
						23
					],
					[
						3,
						36,
						12,
						8,
						37,
						13
					],
					[
						2,
						116,
						92,
						2,
						117,
						93
					],
					[
						6,
						58,
						36,
						2,
						59,
						37
					],
					[
						4,
						46,
						20,
						6,
						47,
						21
					],
					[
						7,
						42,
						14,
						4,
						43,
						15
					],
					[
						4,
						133,
						107
					],
					[
						8,
						59,
						37,
						1,
						60,
						38
					],
					[
						8,
						44,
						20,
						4,
						45,
						21
					],
					[
						12,
						33,
						11,
						4,
						34,
						12
					],
					[
						3,
						145,
						115,
						1,
						146,
						116
					],
					[
						4,
						64,
						40,
						5,
						65,
						41
					],
					[
						11,
						36,
						16,
						5,
						37,
						17
					],
					[
						11,
						36,
						12,
						5,
						37,
						13
					],
					[
						5,
						109,
						87,
						1,
						110,
						88
					],
					[
						5,
						65,
						41,
						5,
						66,
						42
					],
					[
						5,
						54,
						24,
						7,
						55,
						25
					],
					[
						11,
						36,
						12,
						7,
						37,
						13
					],
					[
						5,
						122,
						98,
						1,
						123,
						99
					],
					[
						7,
						73,
						45,
						3,
						74,
						46
					],
					[
						15,
						43,
						19,
						2,
						44,
						20
					],
					[
						3,
						45,
						15,
						13,
						46,
						16
					],
					[
						1,
						135,
						107,
						5,
						136,
						108
					],
					[
						10,
						74,
						46,
						1,
						75,
						47
					],
					[
						1,
						50,
						22,
						15,
						51,
						23
					],
					[
						2,
						42,
						14,
						17,
						43,
						15
					],
					[
						5,
						150,
						120,
						1,
						151,
						121
					],
					[
						9,
						69,
						43,
						4,
						70,
						44
					],
					[
						17,
						50,
						22,
						1,
						51,
						23
					],
					[
						2,
						42,
						14,
						19,
						43,
						15
					],
					[
						3,
						141,
						113,
						4,
						142,
						114
					],
					[
						3,
						70,
						44,
						11,
						71,
						45
					],
					[
						17,
						47,
						21,
						4,
						48,
						22
					],
					[
						9,
						39,
						13,
						16,
						40,
						14
					],
					[
						3,
						135,
						107,
						5,
						136,
						108
					],
					[
						3,
						67,
						41,
						13,
						68,
						42
					],
					[
						15,
						54,
						24,
						5,
						55,
						25
					],
					[
						15,
						43,
						15,
						10,
						44,
						16
					],
					[
						4,
						144,
						116,
						4,
						145,
						117
					],
					[
						17,
						68,
						42
					],
					[
						17,
						50,
						22,
						6,
						51,
						23
					],
					[
						19,
						46,
						16,
						6,
						47,
						17
					],
					[
						2,
						139,
						111,
						7,
						140,
						112
					],
					[
						17,
						74,
						46
					],
					[
						7,
						54,
						24,
						16,
						55,
						25
					],
					[
						34,
						37,
						13
					],
					[
						4,
						151,
						121,
						5,
						152,
						122
					],
					[
						4,
						75,
						47,
						14,
						76,
						48
					],
					[
						11,
						54,
						24,
						14,
						55,
						25
					],
					[
						16,
						45,
						15,
						14,
						46,
						16
					],
					[
						6,
						147,
						117,
						4,
						148,
						118
					],
					[
						6,
						73,
						45,
						14,
						74,
						46
					],
					[
						11,
						54,
						24,
						16,
						55,
						25
					],
					[
						30,
						46,
						16,
						2,
						47,
						17
					],
					[
						8,
						132,
						106,
						4,
						133,
						107
					],
					[
						8,
						75,
						47,
						13,
						76,
						48
					],
					[
						7,
						54,
						24,
						22,
						55,
						25
					],
					[
						22,
						45,
						15,
						13,
						46,
						16
					],
					[
						10,
						142,
						114,
						2,
						143,
						115
					],
					[
						19,
						74,
						46,
						4,
						75,
						47
					],
					[
						28,
						50,
						22,
						6,
						51,
						23
					],
					[
						33,
						46,
						16,
						4,
						47,
						17
					],
					[
						8,
						152,
						122,
						4,
						153,
						123
					],
					[
						22,
						73,
						45,
						3,
						74,
						46
					],
					[
						8,
						53,
						23,
						26,
						54,
						24
					],
					[
						12,
						45,
						15,
						28,
						46,
						16
					],
					[
						3,
						147,
						117,
						10,
						148,
						118
					],
					[
						3,
						73,
						45,
						23,
						74,
						46
					],
					[
						4,
						54,
						24,
						31,
						55,
						25
					],
					[
						11,
						45,
						15,
						31,
						46,
						16
					],
					[
						7,
						146,
						116,
						7,
						147,
						117
					],
					[
						21,
						73,
						45,
						7,
						74,
						46
					],
					[
						1,
						53,
						23,
						37,
						54,
						24
					],
					[
						19,
						45,
						15,
						26,
						46,
						16
					],
					[
						5,
						145,
						115,
						10,
						146,
						116
					],
					[
						19,
						75,
						47,
						10,
						76,
						48
					],
					[
						15,
						54,
						24,
						25,
						55,
						25
					],
					[
						23,
						45,
						15,
						25,
						46,
						16
					],
					[
						13,
						145,
						115,
						3,
						146,
						116
					],
					[
						2,
						74,
						46,
						29,
						75,
						47
					],
					[
						42,
						54,
						24,
						1,
						55,
						25
					],
					[
						23,
						45,
						15,
						28,
						46,
						16
					],
					[
						17,
						145,
						115
					],
					[
						10,
						74,
						46,
						23,
						75,
						47
					],
					[
						10,
						54,
						24,
						35,
						55,
						25
					],
					[
						19,
						45,
						15,
						35,
						46,
						16
					],
					[
						17,
						145,
						115,
						1,
						146,
						116
					],
					[
						14,
						74,
						46,
						21,
						75,
						47
					],
					[
						29,
						54,
						24,
						19,
						55,
						25
					],
					[
						11,
						45,
						15,
						46,
						46,
						16
					],
					[
						13,
						145,
						115,
						6,
						146,
						116
					],
					[
						14,
						74,
						46,
						23,
						75,
						47
					],
					[
						44,
						54,
						24,
						7,
						55,
						25
					],
					[
						59,
						46,
						16,
						1,
						47,
						17
					],
					[
						12,
						151,
						121,
						7,
						152,
						122
					],
					[
						12,
						75,
						47,
						26,
						76,
						48
					],
					[
						39,
						54,
						24,
						14,
						55,
						25
					],
					[
						22,
						45,
						15,
						41,
						46,
						16
					],
					[
						6,
						151,
						121,
						14,
						152,
						122
					],
					[
						6,
						75,
						47,
						34,
						76,
						48
					],
					[
						46,
						54,
						24,
						10,
						55,
						25
					],
					[
						2,
						45,
						15,
						64,
						46,
						16
					],
					[
						17,
						152,
						122,
						4,
						153,
						123
					],
					[
						29,
						74,
						46,
						14,
						75,
						47
					],
					[
						49,
						54,
						24,
						10,
						55,
						25
					],
					[
						24,
						45,
						15,
						46,
						46,
						16
					],
					[
						4,
						152,
						122,
						18,
						153,
						123
					],
					[
						13,
						74,
						46,
						32,
						75,
						47
					],
					[
						48,
						54,
						24,
						14,
						55,
						25
					],
					[
						42,
						45,
						15,
						32,
						46,
						16
					],
					[
						20,
						147,
						117,
						4,
						148,
						118
					],
					[
						40,
						75,
						47,
						7,
						76,
						48
					],
					[
						43,
						54,
						24,
						22,
						55,
						25
					],
					[
						10,
						45,
						15,
						67,
						46,
						16
					],
					[
						19,
						148,
						118,
						6,
						149,
						119
					],
					[
						18,
						75,
						47,
						31,
						76,
						48
					],
					[
						34,
						54,
						24,
						34,
						55,
						25
					],
					[
						20,
						45,
						15,
						61,
						46,
						16
					]
				];
				var qrRSBlock = function(totalCount, dataCount) {
					var _this = {};
					_this.totalCount = totalCount;
					_this.dataCount = dataCount;
					return _this;
				};
				var _this = {};
				var getRsBlockTable = function(typeNumber, errorCorrectionLevel) {
					switch (errorCorrectionLevel) {
						case QRErrorCorrectionLevel.L: return RS_BLOCK_TABLE[(typeNumber - 1) * 4 + 0];
						case QRErrorCorrectionLevel.M: return RS_BLOCK_TABLE[(typeNumber - 1) * 4 + 1];
						case QRErrorCorrectionLevel.Q: return RS_BLOCK_TABLE[(typeNumber - 1) * 4 + 2];
						case QRErrorCorrectionLevel.H: return RS_BLOCK_TABLE[(typeNumber - 1) * 4 + 3];
						default: return;
					}
				};
				_this.getRSBlocks = function(typeNumber, errorCorrectionLevel) {
					var rsBlock = getRsBlockTable(typeNumber, errorCorrectionLevel);
					if (typeof rsBlock == "undefined") throw "bad rs block @ typeNumber:" + typeNumber + "/errorCorrectionLevel:" + errorCorrectionLevel;
					var length = rsBlock.length / 3;
					var list = [];
					for (var i = 0; i < length; i += 1) {
						var count = rsBlock[i * 3 + 0];
						var totalCount = rsBlock[i * 3 + 1];
						var dataCount = rsBlock[i * 3 + 2];
						for (var j = 0; j < count; j += 1) list.push(qrRSBlock(totalCount, dataCount));
					}
					return list;
				};
				return _this;
			}();
			var qrBitBuffer = function() {
				var _buffer = [];
				var _length = 0;
				var _this = {};
				_this.getBuffer = function() {
					return _buffer;
				};
				_this.getAt = function(index) {
					return (_buffer[Math.floor(index / 8)] >>> 7 - index % 8 & 1) == 1;
				};
				_this.put = function(num, length) {
					for (var i = 0; i < length; i += 1) _this.putBit((num >>> length - i - 1 & 1) == 1);
				};
				_this.getLengthInBits = function() {
					return _length;
				};
				_this.putBit = function(bit) {
					var bufIndex = Math.floor(_length / 8);
					if (_buffer.length <= bufIndex) _buffer.push(0);
					if (bit) _buffer[bufIndex] |= 128 >>> _length % 8;
					_length += 1;
				};
				return _this;
			};
			var qrNumber = function(data) {
				var _mode = QRMode.MODE_NUMBER;
				var _data = data;
				var _this = {};
				_this.getMode = function() {
					return _mode;
				};
				_this.getLength = function(buffer) {
					return _data.length;
				};
				_this.write = function(buffer) {
					var data = _data;
					var i = 0;
					while (i + 2 < data.length) {
						buffer.put(strToNum(data.substring(i, i + 3)), 10);
						i += 3;
					}
					if (i < data.length) {
						if (data.length - i == 1) buffer.put(strToNum(data.substring(i, i + 1)), 4);
						else if (data.length - i == 2) buffer.put(strToNum(data.substring(i, i + 2)), 7);
					}
				};
				var strToNum = function(s) {
					var num = 0;
					for (var i = 0; i < s.length; i += 1) num = num * 10 + chatToNum(s.charAt(i));
					return num;
				};
				var chatToNum = function(c) {
					if ("0" <= c && c <= "9") return c.charCodeAt(0) - "0".charCodeAt(0);
					throw "illegal char :" + c;
				};
				return _this;
			};
			var qrAlphaNum = function(data) {
				var _mode = QRMode.MODE_ALPHA_NUM;
				var _data = data;
				var _this = {};
				_this.getMode = function() {
					return _mode;
				};
				_this.getLength = function(buffer) {
					return _data.length;
				};
				_this.write = function(buffer) {
					var s = _data;
					var i = 0;
					while (i + 1 < s.length) {
						buffer.put(getCode(s.charAt(i)) * 45 + getCode(s.charAt(i + 1)), 11);
						i += 2;
					}
					if (i < s.length) buffer.put(getCode(s.charAt(i)), 6);
				};
				var getCode = function(c) {
					if ("0" <= c && c <= "9") return c.charCodeAt(0) - "0".charCodeAt(0);
					else if ("A" <= c && c <= "Z") return c.charCodeAt(0) - "A".charCodeAt(0) + 10;
					else switch (c) {
						case " ": return 36;
						case "$": return 37;
						case "%": return 38;
						case "*": return 39;
						case "+": return 40;
						case "-": return 41;
						case ".": return 42;
						case "/": return 43;
						case ":": return 44;
						default: throw "illegal char :" + c;
					}
				};
				return _this;
			};
			var qr8BitByte = function(data) {
				var _mode = QRMode.MODE_8BIT_BYTE;
				var _bytes = qrcode.stringToBytes(data);
				var _this = {};
				_this.getMode = function() {
					return _mode;
				};
				_this.getLength = function(buffer) {
					return _bytes.length;
				};
				_this.write = function(buffer) {
					for (var i = 0; i < _bytes.length; i += 1) buffer.put(_bytes[i], 8);
				};
				return _this;
			};
			var qrKanji = function(data) {
				var _mode = QRMode.MODE_KANJI;
				var stringToBytes = qrcode.stringToBytesFuncs["SJIS"];
				if (!stringToBytes) throw "sjis not supported.";
				(function(c, code) {
					var test = stringToBytes(c);
					if (test.length != 2 || (test[0] << 8 | test[1]) != code) throw "sjis not supported.";
				})("友", 38726);
				var _bytes = stringToBytes(data);
				var _this = {};
				_this.getMode = function() {
					return _mode;
				};
				_this.getLength = function(buffer) {
					return ~~(_bytes.length / 2);
				};
				_this.write = function(buffer) {
					var data = _bytes;
					var i = 0;
					while (i + 1 < data.length) {
						var c = (255 & data[i]) << 8 | 255 & data[i + 1];
						if (33088 <= c && c <= 40956) c -= 33088;
						else if (57408 <= c && c <= 60351) c -= 49472;
						else throw "illegal char at " + (i + 1) + "/" + c;
						c = (c >>> 8 & 255) * 192 + (c & 255);
						buffer.put(c, 13);
						i += 2;
					}
					if (i < data.length) throw "illegal char at " + (i + 1);
				};
				return _this;
			};
			var byteArrayOutputStream = function() {
				var _bytes = [];
				var _this = {};
				_this.writeByte = function(b) {
					_bytes.push(b & 255);
				};
				_this.writeShort = function(i) {
					_this.writeByte(i);
					_this.writeByte(i >>> 8);
				};
				_this.writeBytes = function(b, off, len) {
					off = off || 0;
					len = len || b.length;
					for (var i = 0; i < len; i += 1) _this.writeByte(b[i + off]);
				};
				_this.writeString = function(s) {
					for (var i = 0; i < s.length; i += 1) _this.writeByte(s.charCodeAt(i));
				};
				_this.toByteArray = function() {
					return _bytes;
				};
				_this.toString = function() {
					var s = "";
					s += "[";
					for (var i = 0; i < _bytes.length; i += 1) {
						if (i > 0) s += ",";
						s += _bytes[i];
					}
					s += "]";
					return s;
				};
				return _this;
			};
			var base64EncodeOutputStream = function() {
				var _buffer = 0;
				var _buflen = 0;
				var _length = 0;
				var _base64 = "";
				var _this = {};
				var writeEncoded = function(b) {
					_base64 += String.fromCharCode(encode(b & 63));
				};
				var encode = function(n) {
					if (n < 0) {} else if (n < 26) return 65 + n;
					else if (n < 52) return 97 + (n - 26);
					else if (n < 62) return 48 + (n - 52);
					else if (n == 62) return 43;
					else if (n == 63) return 47;
					throw "n:" + n;
				};
				_this.writeByte = function(n) {
					_buffer = _buffer << 8 | n & 255;
					_buflen += 8;
					_length += 1;
					while (_buflen >= 6) {
						writeEncoded(_buffer >>> _buflen - 6);
						_buflen -= 6;
					}
				};
				_this.flush = function() {
					if (_buflen > 0) {
						writeEncoded(_buffer << 6 - _buflen);
						_buffer = 0;
						_buflen = 0;
					}
					if (_length % 3 != 0) {
						var padlen = 3 - _length % 3;
						for (var i = 0; i < padlen; i += 1) _base64 += "=";
					}
				};
				_this.toString = function() {
					return _base64;
				};
				return _this;
			};
			var base64DecodeInputStream = function(str) {
				var _str = str;
				var _pos = 0;
				var _buffer = 0;
				var _buflen = 0;
				var _this = {};
				_this.read = function() {
					while (_buflen < 8) {
						if (_pos >= _str.length) {
							if (_buflen == 0) return -1;
							throw "unexpected end of file./" + _buflen;
						}
						var c = _str.charAt(_pos);
						_pos += 1;
						if (c == "=") {
							_buflen = 0;
							return -1;
						} else if (c.match(/^\s$/)) continue;
						_buffer = _buffer << 6 | decode(c.charCodeAt(0));
						_buflen += 6;
					}
					var n = _buffer >>> _buflen - 8 & 255;
					_buflen -= 8;
					return n;
				};
				var decode = function(c) {
					if (65 <= c && c <= 90) return c - 65;
					else if (97 <= c && c <= 122) return c - 97 + 26;
					else if (48 <= c && c <= 57) return c - 48 + 52;
					else if (c == 43) return 62;
					else if (c == 47) return 63;
					else throw "c:" + c;
				};
				return _this;
			};
			var gifImage = function(width, height) {
				var _width = width;
				var _height = height;
				var _data = new Array(width * height);
				var _this = {};
				_this.setPixel = function(x, y, pixel) {
					_data[y * _width + x] = pixel;
				};
				_this.write = function(out) {
					out.writeString("GIF87a");
					out.writeShort(_width);
					out.writeShort(_height);
					out.writeByte(128);
					out.writeByte(0);
					out.writeByte(0);
					out.writeByte(0);
					out.writeByte(0);
					out.writeByte(0);
					out.writeByte(255);
					out.writeByte(255);
					out.writeByte(255);
					out.writeString(",");
					out.writeShort(0);
					out.writeShort(0);
					out.writeShort(_width);
					out.writeShort(_height);
					out.writeByte(0);
					var lzwMinCodeSize = 2;
					var raster = getLZWRaster(lzwMinCodeSize);
					out.writeByte(lzwMinCodeSize);
					var offset = 0;
					while (raster.length - offset > 255) {
						out.writeByte(255);
						out.writeBytes(raster, offset, 255);
						offset += 255;
					}
					out.writeByte(raster.length - offset);
					out.writeBytes(raster, offset, raster.length - offset);
					out.writeByte(0);
					out.writeString(";");
				};
				var bitOutputStream = function(out) {
					var _out = out;
					var _bitLength = 0;
					var _bitBuffer = 0;
					var _this = {};
					_this.write = function(data, length) {
						if (data >>> length != 0) throw "length over";
						while (_bitLength + length >= 8) {
							_out.writeByte(255 & (data << _bitLength | _bitBuffer));
							length -= 8 - _bitLength;
							data >>>= 8 - _bitLength;
							_bitBuffer = 0;
							_bitLength = 0;
						}
						_bitBuffer = data << _bitLength | _bitBuffer;
						_bitLength = _bitLength + length;
					};
					_this.flush = function() {
						if (_bitLength > 0) _out.writeByte(_bitBuffer);
					};
					return _this;
				};
				var getLZWRaster = function(lzwMinCodeSize) {
					var clearCode = 1 << lzwMinCodeSize;
					var endCode = (1 << lzwMinCodeSize) + 1;
					var bitLength = lzwMinCodeSize + 1;
					var table = lzwTable();
					for (var i = 0; i < clearCode; i += 1) table.add(String.fromCharCode(i));
					table.add(String.fromCharCode(clearCode));
					table.add(String.fromCharCode(endCode));
					var byteOut = byteArrayOutputStream();
					var bitOut = bitOutputStream(byteOut);
					bitOut.write(clearCode, bitLength);
					var dataIndex = 0;
					var s = String.fromCharCode(_data[dataIndex]);
					dataIndex += 1;
					while (dataIndex < _data.length) {
						var c = String.fromCharCode(_data[dataIndex]);
						dataIndex += 1;
						if (table.contains(s + c)) s = s + c;
						else {
							bitOut.write(table.indexOf(s), bitLength);
							if (table.size() < 4095) {
								if (table.size() == 1 << bitLength) bitLength += 1;
								table.add(s + c);
							}
							s = c;
						}
					}
					bitOut.write(table.indexOf(s), bitLength);
					bitOut.write(endCode, bitLength);
					bitOut.flush();
					return byteOut.toByteArray();
				};
				var lzwTable = function() {
					var _map = {};
					var _size = 0;
					var _this = {};
					_this.add = function(key) {
						if (_this.contains(key)) throw "dup key:" + key;
						_map[key] = _size;
						_size += 1;
					};
					_this.size = function() {
						return _size;
					};
					_this.indexOf = function(key) {
						return _map[key];
					};
					_this.contains = function(key) {
						return typeof _map[key] != "undefined";
					};
					return _this;
				};
				return _this;
			};
			var createDataURL = function(width, height, getPixel) {
				var gif = gifImage(width, height);
				for (var y = 0; y < height; y += 1) for (var x = 0; x < width; x += 1) gif.setPixel(x, y, getPixel(x, y));
				var b = byteArrayOutputStream();
				gif.write(b);
				var base64 = base64EncodeOutputStream();
				var bytes = b.toByteArray();
				for (var i = 0; i < bytes.length; i += 1) base64.writeByte(bytes[i]);
				base64.flush();
				return "data:image/gif;base64," + base64;
			};
			return qrcode;
		}();
		(function() {
			qrcode.stringToBytesFuncs["UTF-8"] = function(s) {
				function toUTF8Array(str) {
					var utf8 = [];
					for (var i = 0; i < str.length; i++) {
						var charcode = str.charCodeAt(i);
						if (charcode < 128) utf8.push(charcode);
						else if (charcode < 2048) utf8.push(192 | charcode >> 6, 128 | charcode & 63);
						else if (charcode < 55296 || charcode >= 57344) utf8.push(224 | charcode >> 12, 128 | charcode >> 6 & 63, 128 | charcode & 63);
						else {
							i++;
							charcode = 65536 + ((charcode & 1023) << 10 | str.charCodeAt(i) & 1023);
							utf8.push(240 | charcode >> 18, 128 | charcode >> 12 & 63, 128 | charcode >> 6 & 63, 128 | charcode & 63);
						}
					}
					return utf8;
				}
				return toUTF8Array(s);
			};
		})();
		(function(factory) {
			if (typeof define === "function" && define.amd) define([], factory);
			else if (typeof exports === "object") module.exports = factory();
		})(function() {
			return qrcode;
		});
	})))(), 1);
	const FIELD_KINDS = [
		"pfd",
		"streamtable",
		"massbalance",
		"mccabe",
		"ternary",
		"rose",
		"stratcol",
		"quantum",
		"commdiag",
		"kmap",
		"timing"
	];
	const FIELD_NAMES = {
		pfd: "Process Flow Diagram",
		streamtable: "Stream Table",
		massbalance: "Mass Balance",
		mccabe: "McCabe–Thiele",
		ternary: "Ternary Diagram",
		rose: "Rose Diagram",
		stratcol: "Stratigraphic Column",
		quantum: "Quantum Circuit",
		commdiag: "Commutative Diagram",
		kmap: "Karnaugh Map",
		timing: "Timing Diagram"
	};
	const FIELD_DEFAULTS = {
		pfd: {
			color: "1F6FB5",
			units: [
				[
					"F-1",
					"tank",
					"0",
					"1",
					"Feed tank"
				],
				[
					"P-1",
					"centrifugal pump",
					"3",
					"0",
					"Feed pump"
				],
				[
					"E-1",
					"heat exchanger",
					"6",
					"0",
					"Preheater"
				],
				[
					"R-1",
					"stirred reactor",
					"9.5",
					"1",
					"Reactor"
				],
				[
					"C-1",
					"condenser",
					"13",
					"3",
					"Condenser"
				],
				[
					"T-2",
					"drum",
					"13",
					"-1",
					"Product drum"
				]
			],
			streams: [
				[
					"F-1",
					"P-1",
					"main",
					"1"
				],
				[
					"P-1",
					"E-1",
					"main",
					"2"
				],
				[
					"E-1",
					"R-1",
					"main",
					"3"
				],
				[
					"R-1",
					"C-1",
					"main",
					"4"
				],
				[
					"R-1",
					"T-2",
					"main",
					"5"
				]
			]
		},
		streamtable: {
			title: "Stream table",
			streams: "1, 2, 3, 4, 5",
			color: "1F6FB5",
			rows: [
				[
					"Temperature",
					"°C",
					"25",
					"25",
					"80",
					"120",
					"40"
				],
				[
					"Pressure",
					"bar",
					"1.0",
					"4.0",
					"3.8",
					"3.5",
					"1.2"
				],
				[
					"Mass flow",
					"kg/h",
					"1200",
					"1200",
					"1200",
					"310",
					"890"
				],
				[
					"Water",
					"wt%",
					"62",
					"62",
					"62",
					"95",
					"50"
				],
				[
					"Ethanol",
					"wt%",
					"38",
					"38",
					"38",
					"5",
					"50"
				]
			]
		},
		massbalance: {
			title: "Mass balance",
			unit: "kg/h",
			ins: "Feed, Steam",
			outs: "Product, Bottoms",
			color: "1F6FB5",
			rows: [
				[
					"Ethanol",
					"456",
					"",
					"",
					"410",
					"44",
					""
				],
				[
					"Water",
					"744",
					"150",
					"",
					"35",
					"857",
					""
				],
				[
					"Acetic acid",
					"12",
					"",
					"",
					"",
					"12",
					""
				]
			]
		},
		mccabe: {
			alpha: 2.5,
			xF: .45,
			xD: .95,
			xB: .05,
			q: 1,
			R: 1.8,
			color: "1F6FB5"
		},
		ternary: {
			a: "Q (quartz)",
			b: "A (alkali feldspar)",
			c: "P (plagioclase)",
			color: "C62828",
			rows: [
				[
					"Granite",
					"35",
					"40",
					"25"
				],
				[
					"Granodiorite",
					"30",
					"15",
					"55"
				],
				[
					"Tonalite",
					"28",
					"5",
					"67"
				],
				[
					"Syenite",
					"3",
					"75",
					"22"
				]
			]
		},
		rose: {
			values: "12, 15, 18, 22, 25, 28, 31, 35, 40, 44, 48, 52, 55, 61, 64, 95, 102, 110, 118, 124, 131, 140, 152, 165, 172, 178, 195, 205, 212, 223, 228, 236, 248, 255, 300, 315, 330",
			bin: 15,
			bidirectional: false,
			color: "1F6FB5"
		},
		stratcol: {
			title: "Stratigraphic column",
			color: "333333",
			rows: [
				[
					"Glacial till",
					"4",
					"conglomerate",
					"Quaternary"
				],
				[
					"Upper sandstone",
					"12",
					"sandstone",
					"Jurassic"
				],
				[
					"Black shale",
					"8",
					"shale",
					"Jurassic"
				],
				[
					"Coal seam",
					"1.5",
					"coal",
					"Jurassic"
				],
				[
					"Oolitic limestone",
					"15",
					"limestone",
					"Triassic"
				],
				[
					"Red siltstone",
					"9",
					"siltstone",
					"Triassic"
				],
				[
					"Basement",
					"6",
					"granite",
					"Precambrian"
				]
			]
		},
		quantum: {
			color: "1F6FB5",
			rows: [[
				"|0⟩",
				"H",
				"•2",
				"M",
				"",
				"",
				"",
				"",
				""
			], [
				"|0⟩",
				"",
				"+",
				"M",
				"",
				"",
				"",
				"",
				""
			]]
		},
		commdiag: {
			color: "333333",
			cells: [["A", "B"], ["C", "D"]],
			arrows: [
				[
					"1,1",
					"1,2",
					"f",
					"→",
					"above"
				],
				[
					"1,1",
					"2,1",
					"h",
					"→",
					"left"
				],
				[
					"1,2",
					"2,2",
					"k",
					"→",
					"right"
				],
				[
					"2,1",
					"2,2",
					"g",
					"→",
					"below"
				]
			]
		},
		kmap: {
			vars: 4,
			names: "A, B, C, D",
			ones: "0, 2, 5, 7, 8, 10, 13, 15",
			dontcare: "",
			color: "1F6FB5"
		},
		timing: {
			color: "333333",
			rows: [
				["CLK", "12{C}"],
				["Enable", "LLHHHHHHHHLL"],
				["Data", "2Z 3D{0x1A} 3D{0x2B} 2X 2Z"]
			]
		}
	};
	const hex$3 = (c) => (/^#?[0-9a-fA-F]{6}$/.test(c) ? c.replace("#", "") : "1F6FB5").toUpperCase();
	const INK$3 = "333333";
	const GREY$2 = "888888";
	const LIGHT = "D0D0D0";
	const GOOD$1 = "2E7D32";
	const BAD$1 = "C62828";
	const num$1 = (s) => {
		const v = parseFloat(String(s !== null && s !== void 0 ? s : "").replace(/,/g, "").trim());
		return Number.isFinite(v) ? v : NaN;
	};
	const fx = (n) => String(Math.round(n * 1e3) / 1e3);
	const text$2 = (x, y, s, o = {}) => _objectSpread2({
		t: "text",
		x,
		y,
		s,
		size: 8.5,
		color: INK$3
	}, o);
	const list$1 = (s) => s.split(",").map((x) => x.trim()).filter(Boolean);
	const fmt = (v) => Number.isFinite(v) ? Math.abs(v) >= 100 ? String(Math.round(v)) : String(Math.round(v * 100) / 100) : "";
	const PFD_TYPES = [
		"tank",
		"drum",
		"spherical tank",
		"silos",
		"centrifugal pump",
		"reciprocating pump",
		"compressor",
		"fan",
		"turbine",
		"lamination valve",
		"heat exchanger",
		"plate heat exchanger",
		"condenser",
		"boiler",
		"kettle boiler",
		"air heat exchanger",
		"pipe furnace",
		"stirred reactor",
		"packed bed reactor",
		"fluidized bed reactor",
		"tube bundle reactor",
		"scrubber",
		"cyclone",
		"settler",
		"filter press",
		"bag filter",
		"rotary filter",
		"stirred crystallizer",
		"mill",
		"extruder",
		"hopper",
		"conveyor belt"
	];
	const ROUND = /pump|compressor|fan|turbine|heat exchanger|condenser|boiler/;
	const VESSEL = /tank|drum|reactor|scrubber|settler|crystallizer|silos|hopper/;
	function pfdUnits(d) {
		return d.units.map((r) => {
			var _r$, _r$2, _r$3;
			return {
				tag: ((_r$ = r[0]) !== null && _r$ !== void 0 ? _r$ : "").trim(),
				type: PFD_TYPES.includes(((_r$2 = r[1]) !== null && _r$2 !== void 0 ? _r$2 : "").trim()) ? r[1].trim() : "tank",
				x: num$1(r[2]),
				y: num$1(r[3]),
				label: (_r$3 = r[4]) !== null && _r$3 !== void 0 ? _r$3 : ""
			};
		}).filter((u) => u.tag && Number.isFinite(u.x) && Number.isFinite(u.y));
	}
	function pfdBox(d) {
		const us = pfdUnits(d);
		const xs = us.map((u) => u.x), ys = us.map((u) => u.y);
		return {
			us,
			x0: Math.min(0, ...xs) - 1,
			y0: Math.min(0, ...ys) - 1.9,
			x1: Math.max(1, ...xs) + 1,
			y1: Math.max(1, ...ys) + 1.2
		};
	}
	const PFD_SCALE = .6;
	function unitSize(type) {
		if (/reactor|scrubber|silos/.test(type)) return [.6, .95];
		if (type === "drum") return [.45, .25];
		if (VESSEL.test(type)) return [.6, .9];
		if (/heat|condenser|boiler/.test(type)) return [.55, .55];
		if (ROUND.test(type)) return [.4, .4];
		if (type === "lamination valve") return [.3, .2];
		if (type === "cyclone") return [.45, .7];
		return [.6, .45];
	}
	function streamPts(a, b) {
		const [aw, ah] = unitSize(a.type), [bw, bh] = unitSize(b.type), g = .08;
		const sx = Math.sign(b.x - a.x), sy = Math.sign(b.y - a.y);
		if (Math.abs(a.y - b.y) < .01) return [[a.x + sx * (aw + g), a.y], [b.x - sx * (bw + g), b.y]];
		if (Math.abs(a.x - b.x) < .01) return [[a.x, a.y + sy * (ah + g)], [b.x, b.y - sy * (bh + g)]];
		if (sy > 0) return [
			[a.x, a.y + ah + g],
			[a.x, b.y],
			[b.x - sx * (bw + g), b.y]
		];
		return [
			[a.x + sx * (aw + g), a.y],
			[b.x, a.y],
			[b.x, b.y - sy * (bh + g)]
		];
	}
	const STREAM_LW = {
		main: 1.2,
		secondary: .8,
		utility: .6
	};
	function pfdDrawing(d) {
		const C = hex$3(d.color);
		const { us, x0, y0, x1, y1 } = pfdBox(d);
		const at = (x, y) => [x - x0, y - y0];
		const s = [];
		const byTag = new Map(us.map((u) => [u.tag, u]));
		for (const r of d.streams) {
			var _r$4, _r$5, _r$6, _STREAM_LW$kind;
			const a = byTag.get(((_r$4 = r[0]) !== null && _r$4 !== void 0 ? _r$4 : "").trim()), b = byTag.get(((_r$5 = r[1]) !== null && _r$5 !== void 0 ? _r$5 : "").trim());
			if (!a || !b) continue;
			const kind = ((_r$6 = r[2]) !== null && _r$6 !== void 0 ? _r$6 : "main").trim();
			const pts = streamPts(a, b).map(([x, y]) => at(x, y));
			s.push({
				t: "line",
				pts,
				stroke: kind === "utility" ? GREY$2 : INK$3,
				lw: (_STREAM_LW$kind = STREAM_LW[kind]) !== null && _STREAM_LW$kind !== void 0 ? _STREAM_LW$kind : 1,
				dash: kind === "utility",
				arrow: true
			});
			if (r[3]) {
				const [mx, my] = [(pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2];
				s.push({
					t: "rect",
					x: mx - .22,
					y: my + .08,
					w: .44,
					h: .36,
					fill: "FFFFFF",
					stroke: INK$3,
					lw: .4
				}, text$2(mx, my + .26, r[3], { size: 7 }));
			}
		}
		for (const u of us) {
			const [x, y] = at(u.x, u.y);
			if (ROUND.test(u.type)) {
				s.push({
					t: "circle",
					x,
					y,
					r: .4,
					fill: "FFFFFF",
					stroke: INK$3,
					lw: .8
				});
				if (/heat|condenser|boiler/.test(u.type)) s.push({
					t: "line",
					pts: [
						[x - .4, y - .08],
						[x - .16, y - .08],
						[x - .04, y + .2],
						[x + .08, y - .2],
						[x + .2, y + .08],
						[x + .4, y + .08]
					],
					stroke: INK$3,
					lw: .6
				});
				else s.push({
					t: "poly",
					pts: [
						[x - .16, y + .24],
						[x + .28, y],
						[x - .16, y - .24]
					],
					fill: "FFFFFF",
					stroke: INK$3,
					lw: .6
				});
			} else if (VESSEL.test(u.type)) {
				const [hw, hh] = unitSize(u.type), w = hw * 2, h = hh * 2;
				s.push({
					t: "rect",
					x: x - w / 2,
					y: y - h / 2,
					w,
					h,
					fill: "FFFFFF",
					stroke: INK$3,
					lw: .8,
					r: .25
				});
				if (/stirred/.test(u.type)) s.push({
					t: "line",
					pts: [[x, y + h / 2], [x, y - h / 4]],
					stroke: INK$3,
					lw: .6
				}, {
					t: "line",
					pts: [[x - .25, y - h / 4], [x + .25, y - h / 4]],
					stroke: INK$3,
					lw: 1
				});
			} else if (u.type === "lamination valve") s.push({
				t: "poly",
				pts: [
					[x - .35, y + .2],
					[x + .35, y - .2],
					[x + .35, y + .2],
					[x - .35, y - .2]
				],
				fill: "FFFFFF",
				stroke: INK$3,
				lw: .8
			});
			else if (u.type === "cyclone") s.push({
				t: "poly",
				pts: [
					[x - .45, y + .7],
					[x + .45, y + .7],
					[x + .45, y + .2],
					[x + .08, y - .7],
					[x - .08, y - .7],
					[x - .45, y + .2]
				],
				fill: "FFFFFF",
				stroke: INK$3,
				lw: .8
			});
			else s.push({
				t: "rect",
				x: x - .65,
				y: y - .45,
				w: 1.3,
				h: .9,
				fill: "FFFFFF",
				stroke: INK$3,
				lw: .8
			});
			const lh = unitSize(u.type)[1];
			s.push(text$2(x, y - lh - .3, u.tag, {
				bold: true,
				color: C,
				size: 8
			}), text$2(x, y - lh - .7, u.label, { size: 7.5 }));
		}
		return {
			w: x1 - x0,
			h: y1 - y0,
			shapes: s
		};
	}
	function pfdLatex(d) {
		const C = hex$3(d.color);
		const { us, x0, y0, x1, y1 } = pfdBox(d);
		const byTag = new Map(us.map((u) => [u.tag, u]));
		const body = [`\\useasboundingbox (${fx(x0)},${fx(y0)}) rectangle (${fx(x1)},${fx(y1)});`];
		for (const u of us) {
			const lh = unitSize(u.type)[1];
			body.push(`\\pic[scale=${PFD_SCALE},transform shape] at (${fx(u.x)},${fx(u.y)}) {${u.type}};`, `\\node[font=\\footnotesize\\bfseries,text=kP] at (${fx(u.x)},${fx(u.y - lh - .3)}) {${texText(u.tag)}};`, `\\node[font=\\scriptsize] at (${fx(u.x)},${fx(u.y - lh - .7)}) {${texText(u.label)}};`);
		}
		for (const r of d.streams) {
			var _r$7, _r$8, _r$9;
			const a = byTag.get(((_r$7 = r[0]) !== null && _r$7 !== void 0 ? _r$7 : "").trim()), b = byTag.get(((_r$8 = r[1]) !== null && _r$8 !== void 0 ? _r$8 : "").trim());
			if (!a || !b) continue;
			const kind = ((_r$9 = r[2]) !== null && _r$9 !== void 0 ? _r$9 : "main").trim();
			const style = kind === "utility" ? "utility stream" : kind === "secondary" ? "secondary stream" : "main stream";
			const pts = streamPts(a, b);
			body.push(`\\draw[${style}] ${pts.map(([x, y]) => `(${fx(x)},${fx(y)})`).join(" -- ")};`);
			if (r[3]) {
				const [mx, my] = [(pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2];
				body.push(`\\node[draw,fill=white,font=\\scriptsize,inner sep=1.5pt,minimum width=4mm] at (${fx(mx)},${fx(my + .26)}) {${texText(r[3])}};`);
			}
		}
		return `\\par\\medskip\\noindent\\begin{center}{\\definecolor{kP}{HTML}{${C}}\\sbox0{${`\\begin{tikzpicture}[x=1cm,y=1cm]\n${body.join("\n")}\n\\end{tikzpicture}`}}\\ifdim\\wd0>\\linewidth\\resizebox{\\linewidth}{!}{\\usebox0}\\else\\usebox0\\fi}\\end{center}`;
	}
	function streamTable(d) {
		const ss = list$1(d.streams).slice(0, 6);
		return {
			title: d.title,
			color: d.color,
			cols: [
				{ align: "l" },
				{ align: "l" },
				...ss.map(() => ({ align: "r" }))
			],
			header: [
				"Stream",
				"Unit",
				...ss
			],
			rows: d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim())).map((r) => {
				var _r$10, _r$11;
				return { cells: [
					(_r$10 = r[0]) !== null && _r$10 !== void 0 ? _r$10 : "",
					(_r$11 = r[1]) !== null && _r$11 !== void 0 ? _r$11 : "",
					...ss.map((_, i) => {
						var _r;
						return (_r = r[2 + i]) !== null && _r !== void 0 ? _r : "";
					})
				] };
			})
		};
	}
	function massBalance(d) {
		const ins = list$1(d.ins).slice(0, 3), outs = list$1(d.outs).slice(0, 3);
		const v = (s) => {
			const n = num$1(s);
			return Number.isFinite(n) ? n : 0;
		};
		return {
			ins,
			outs,
			rows: d.rows.filter((r) => {
				var _r$12;
				return ((_r$12 = r[0]) !== null && _r$12 !== void 0 ? _r$12 : "").trim();
			}).map((r) => {
				const i = ins.map((_, k) => v(r[1 + k])), o = outs.map((_, k) => v(r[4 + k]));
				const tin = i.reduce((a, b) => a + b, 0), tout = o.reduce((a, b) => a + b, 0);
				return {
					name: r[0],
					i,
					o,
					tin,
					tout
				};
			})
		};
	}
	function massBalanceTable(d) {
		const { ins, outs, rows } = massBalance(d);
		const closure = (tin, tout) => tin > 0 ? tout / tin * 100 : NaN;
		const col = (c) => !Number.isFinite(c) ? void 0 : Math.abs(c - 100) <= 2 ? GOOD$1 : BAD$1;
		const line = (name, i, o, tin, tout, style) => {
			const c = closure(tin, tout);
			const cells = [
				name,
				...i.map(fmt),
				fmt(tin),
				...o.map(fmt),
				fmt(tout),
				Number.isFinite(c) ? `${c.toFixed(1)}%` : ""
			];
			const colors = cells.map(() => void 0);
			colors[cells.length - 1] = col(c);
			return {
				cells,
				style,
				colors
			};
		};
		const sum = (f) => rows.reduce((a, r) => a + f(r), 0);
		const T = rows.map((r) => line(r.name, r.i, r.o, r.tin, r.tout));
		T.push(line("Total", ins.map((_, k) => sum((r) => r.i[k])), outs.map((_, k) => sum((r) => r.o[k])), sum((r) => r.tin), sum((r) => r.tout), "total"));
		return {
			title: d.title,
			color: d.color,
			note: `Flows in ${d.unit}. Closure = out / in: green within 2%, red outside it.`,
			cols: [
				{ align: "l" },
				...ins.map(() => ({ align: "r" })),
				{ align: "r" },
				...outs.map(() => ({ align: "r" })),
				{ align: "r" },
				{ align: "r" }
			],
			header: [
				"Component",
				...ins.map((n) => `In: ${n}`),
				"Total in",
				...outs.map((n) => `Out: ${n}`),
				"Total out",
				"Closure"
			],
			rows: T
		};
	}
	function mccabe(d) {
		const a = Math.max(1.01, d.alpha), xD = Math.min(.999, Math.max(.001, d.xD)), xB = Math.min(xD - .001, Math.max(.001, d.xB));
		const xF = Math.min(xD - .001, Math.max(xB + .001, d.xF)), R = Math.max(.01, d.R), q = d.q;
		const eq = (x) => a * x / (1 + (a - 1) * x);
		const xOf = (y) => y / (a - (a - 1) * y);
		const rect = (x) => R / (R + 1) * x + xD / (R + 1);
		let xi;
		if (Math.abs(q - 1) < 1e-6) xi = xF;
		else {
			const m = q / (q - 1);
			xi = (-xF / (q - 1) - xD / (R + 1)) / (R / (R + 1) - m);
		}
		xi = Math.min(xD, Math.max(xB, xi));
		const yi = rect(xi);
		const strip = (x) => xB + (yi - xB) / (xi - xB) * (x - xB);
		const steps = [[xD, xD]];
		let y = xD, n = 0, feed = 0;
		while (n < 60) {
			const nx = xOf(y);
			steps.push([nx, y]);
			n++;
			if (nx <= xB) break;
			if (!feed && nx < xi) feed = n;
			y = nx >= xi ? rect(nx) : strip(nx);
			steps.push([nx, y]);
		}
		return {
			a,
			xD,
			xB,
			xF,
			R,
			q,
			xi,
			yi,
			eq,
			steps,
			stages: n,
			feed: feed || n,
			pinch: n >= 60
		};
	}
	function mccabeDrawing(d) {
		const C = hex$3(d.color), m = mccabe(d), S = 8, O = 1;
		const P = (x, y) => [O + x * S, O + y * S];
		const s = [{
			t: "rect",
			x: O,
			y: O,
			w: S,
			h: S,
			stroke: INK$3,
			lw: .6
		}];
		for (let k = 1; k < 10; k++) s.push({
			t: "line",
			pts: [P(k / 10, 0), P(k / 10, 1)],
			stroke: "EEEEEE",
			lw: .3
		}, {
			t: "line",
			pts: [P(0, k / 10), P(1, k / 10)],
			stroke: "EEEEEE",
			lw: .3
		});
		for (let k = 0; k <= 10; k += 2) s.push(text$2(O + k / 10 * S, .65, String(k / 10), { size: 7 }), text$2(.7, O + k / 10 * S, String(k / 10), {
			size: 7,
			anchor: "east"
		}));
		s.push({
			t: "line",
			pts: [P(0, 0), P(1, 1)],
			stroke: GREY$2,
			lw: .5
		});
		s.push({
			t: "line",
			pts: Array.from({ length: 51 }, (_, i) => P(i / 50, m.eq(i / 50))),
			stroke: C,
			lw: 1.2
		});
		s.push({
			t: "line",
			pts: [P(m.xi, m.yi), P(m.xD, m.xD)],
			stroke: INK$3,
			lw: .7
		}, {
			t: "line",
			pts: [P(m.xB, m.xB), P(m.xi, m.yi)],
			stroke: INK$3,
			lw: .7
		});
		s.push({
			t: "line",
			pts: [P(m.xF, m.xF), P(m.xi, m.yi)],
			stroke: GREY$2,
			lw: .6,
			dash: true
		});
		s.push({
			t: "line",
			pts: m.steps.map(([x, y]) => P(x, y)),
			stroke: BAD$1,
			lw: .6
		});
		for (const [x, l] of [
			[m.xB, "x_B"],
			[m.xF, "x_F"],
			[m.xD, "x_D"]
		]) s.push({
			t: "circle",
			x: P(x, x)[0],
			y: P(x, x)[1],
			r: .07,
			fill: INK$3
		}, text$2(P(x, x)[0] + .15, P(x, x)[1] - .3, l.replace("_", ""), {
			size: 7,
			anchor: "west",
			tex: `$${l}$`
		}));
		s.push(text$2(5, .15000000000000002, "x (liquid, light component)", { size: 8 }), text$2(.15000000000000002, 5, "y (vapour)", {
			size: 8,
			rotate: 90
		}));
		s.push(text$2(5, 9.4, `${m.stages} theoretical stages, feed on stage ${m.feed}${m.pinch ? " (pinch: R too low)" : ""}  ·  α = ${m.a}, R = ${m.R}, q = ${m.q}`, {
			size: 8,
			bold: true
		}));
		return {
			w: 9.6,
			h: 9.9,
			shapes: s
		};
	}
	function mccabeLatex(d) {
		const C = hex$3(d.color), m = mccabe(d);
		const co = (pts) => pts.map(([x, y]) => `(${fx(x)},${fx(y)})`).join(" ");
		return [
			`\\par\\medskip\\noindent\\begin{center}{\\definecolor{kM}{HTML}{${C}}`,
			"\\begin{tikzpicture}\\begin{axis}[width=8.5cm,height=8.5cm,xmin=0,xmax=1,ymin=0,ymax=1,grid=both,grid style={gray!15},",
			`xlabel={$x$ (liquid, light component)},ylabel={$y$ (vapour)},title={\\small\\bfseries ${m.stages} theoretical stages, feed on stage ${m.feed}${m.pinch ? " (pinch)" : ""}},`,
			"tick label style={font=\\scriptsize},label style={font=\\small}]",
			"\\addplot[gray,thin,domain=0:1] {x};",
			`\\addplot[kM,thick,domain=0:1,samples=80] {${fx(m.a)}*x/(1+${fx(m.a - 1)}*x)};`,
			`\\addplot[black] coordinates {${co([[m.xi, m.yi], [m.xD, m.xD]])}};`,
			`\\addplot[black] coordinates {${co([[m.xB, m.xB], [m.xi, m.yi]])}};`,
			`\\addplot[gray,dashed] coordinates {${co([[m.xF, m.xF], [m.xi, m.yi]])}};`,
			`\\addplot[red!75!black] coordinates {${co(m.steps)}};`,
			`\\addplot[only marks,mark size=1.5pt] coordinates {${co([
				[m.xB, m.xB],
				[m.xF, m.xF],
				[m.xD, m.xD]
			])}};`,
			`\\node[anchor=north west,font=\\scriptsize] at (axis cs:${fx(m.xB)},${fx(m.xB)}) {$x_B$};`,
			`\\node[anchor=north west,font=\\scriptsize] at (axis cs:${fx(m.xF)},${fx(m.xF)}) {$x_F$};`,
			`\\node[anchor=north west,font=\\scriptsize] at (axis cs:${fx(m.xD)},${fx(m.xD)}) {$x_D$};`,
			`\\node[anchor=south east,font=\\scriptsize,fill=white] at (axis cs:1,0) {$\\alpha=${fx(m.a)}$, $R=${fx(m.R)}$, $q=${fx(m.q)}$};`,
			"\\end{axis}\\end{tikzpicture}}\\end{center}"
		].join("\n");
	}
	function ternaryPoints(d) {
		return d.rows.map((r) => {
			var _r$13;
			const a = num$1(r[1]), b = num$1(r[2]), c = num$1(r[3]), t = a + b + c;
			return {
				label: (_r$13 = r[0]) !== null && _r$13 !== void 0 ? _r$13 : "",
				a: a / t,
				b: b / t,
				c: c / t
			};
		}).filter((p) => Number.isFinite(p.a) && Number.isFinite(p.b) && Number.isFinite(p.c));
	}
	function ternaryDrawing(d) {
		const C = hex$3(d.color), S = 8, H = S * Math.sqrt(3) / 2, X = 1.5, Y = 1;
		const P = (a, b, c) => {
			const t = a + b + c;
			return [X + a / t * S / 2 + c / t * S, Y + a / t * H];
		};
		const s = [];
		for (let k = 1; k < 10; k++) {
			const f = k / 10;
			s.push({
				t: "line",
				pts: [P(f, 1 - f, 0), P(f, 0, 1 - f)],
				stroke: "E4E4E4",
				lw: .3
			}, {
				t: "line",
				pts: [P(1 - f, f, 0), P(0, f, 1 - f)],
				stroke: "E4E4E4",
				lw: .3
			}, {
				t: "line",
				pts: [P(1 - f, 0, f), P(0, 1 - f, f)],
				stroke: "E4E4E4",
				lw: .3
			});
		}
		s.push({
			t: "line",
			pts: [
				P(1, 0, 0),
				P(0, 1, 0),
				P(0, 0, 1),
				P(1, 0, 0)
			],
			stroke: INK$3,
			lw: .8
		});
		s.push(text$2(P(1, 0, 0)[0], P(1, 0, 0)[1] + .3, d.a, {
			anchor: "south",
			size: 8.5,
			bold: true
		}), text$2(P(0, 1, 0)[0], P(0, 1, 0)[1] - .4, d.b, {
			anchor: "north",
			size: 8.5,
			bold: true
		}), text$2(P(0, 0, 1)[0], P(0, 0, 1)[1] - .4, d.c, {
			anchor: "north",
			size: 8.5,
			bold: true
		}));
		for (const p of ternaryPoints(d)) {
			const [x, y] = P(p.a, p.b, p.c);
			s.push({
				t: "circle",
				x,
				y,
				r: .09,
				fill: C
			}, text$2(x + .15, y + .12, p.label, {
				anchor: "south west",
				size: 7.5
			}));
		}
		return {
			w: 11,
			h: H + 2,
			shapes: s
		};
	}
	function ternaryLatex(d) {
		const C = hex$3(d.color), pts = ternaryPoints(d);
		return [
			`\\par\\medskip\\noindent\\begin{center}{\\definecolor{kT}{HTML}{${C}}`,
			"\\begin{tikzpicture}\\begin{ternaryaxis}[width=9cm,height=9cm,xmin=0,xmax=100,ymin=0,ymax=100,zmin=0,zmax=100,",
			"clip=false,tick label style={font=\\tiny},major grid style={gray!25},grid=major]",
			`\\node[anchor=south,font=\\small\\bfseries] at (axis cs:100,0,0) [yshift=10pt] {${texText(d.a)}};`,
			`\\node[anchor=north east,font=\\small\\bfseries] at (axis cs:0,100,0) [yshift=-10pt] {${texText(d.b)}};`,
			`\\node[anchor=north west,font=\\small\\bfseries] at (axis cs:0,0,100) [yshift=-10pt] {${texText(d.c)}};`,
			pts.length ? `\\addplot3[only marks,mark=*,mark size=2pt,kT,nodes near coords,point meta=explicit symbolic,every node near coord/.style={font=\\scriptsize,text=black,anchor=south west}] coordinates {${pts.map((p) => `(${fx(p.a * 100)},${fx(p.b * 100)},${fx(p.c * 100)}) [${texText(p.label)}]`).join(" ")}};` : "",
			"\\end{ternaryaxis}\\end{tikzpicture}}\\end{center}"
		].join("\n");
	}
	function roseBins(d) {
		const bin = [
			5,
			10,
			15,
			20,
			30,
			45
		].includes(d.bin) ? d.bin : 15;
		const vals = d.values.split(/[\s,;]+/).map(num$1).filter(Number.isFinite).map((v) => (v % 360 + 360) % 360);
		const all = d.bidirectional ? [...vals, ...vals.map((v) => (v + 180) % 360)] : vals;
		const counts = Array(Math.round(360 / bin)).fill(0);
		for (const v of all) counts[Math.floor(v / bin) % counts.length]++;
		return {
			bin,
			counts,
			n: vals.length
		};
	}
	function roseDrawing(d) {
		const C = hex$3(d.color), { bin, counts, n } = roseBins(d), R = 3.6, cx = 4.6, cy = 4.4;
		const max = Math.max(1, ...counts);
		const s = [];
		for (let k = 1; k <= 4; k++) s.push({
			t: "circle",
			x: cx,
			y: cy,
			r: R * k / 4,
			stroke: LIGHT,
			lw: .4
		});
		for (let a = 0; a < 360; a += 30) {
			const t = (90 - a) * Math.PI / 180;
			s.push({
				t: "line",
				pts: [[cx, cy], [cx + R * Math.cos(t), cy + R * Math.sin(t)]],
				stroke: "E6E6E6",
				lw: .3
			});
		}
		counts.forEach((c, i) => {
			if (!c) return;
			const r = R * Math.sqrt(c / max);
			s.push({
				t: "wedge",
				x: cx,
				y: cy,
				r,
				a0: 90 - (i + 1) * bin,
				a1: 90 - i * bin,
				fill: C
			});
		});
		s.push({
			t: "circle",
			x: cx,
			y: cy,
			r: R,
			stroke: INK$3,
			lw: .7
		});
		for (const [l, a] of [
			["N", 0],
			["E", 90],
			["S", 180],
			["W", 270]
		]) {
			const t = (90 - a) * Math.PI / 180;
			s.push(text$2(cx + 3.95 * Math.cos(t), cy + 3.95 * Math.sin(t), l, {
				bold: true,
				size: 9
			}));
		}
		s.push(text$2(cx, .1, `n = ${n} · ${bin}° classes · outer circle = ${max}${d.bidirectional ? " · bidirectional" : ""}`, {
			size: 7.5,
			color: GREY$2,
			anchor: "south"
		}));
		return {
			w: 9.2,
			h: 8.6,
			shapes: s
		};
	}
	const LITHOLOGIES = {
		sandstone: {
			fill: "F3E2A0",
			pattern: "dots",
			w: 2.3
		},
		siltstone: {
			fill: "DCCFA4",
			pattern: "crosshatch dots",
			w: 2
		},
		shale: {
			fill: "B6BCC4",
			pattern: "horizontal lines",
			w: 1.6
		},
		mudstone: {
			fill: "A9A99A",
			pattern: "horizontal lines",
			w: 1.6
		},
		limestone: {
			fill: "AFCDE3",
			pattern: "bricks",
			w: 2.5
		},
		dolomite: {
			fill: "C3D9E6",
			pattern: "crosshatch",
			w: 2.5
		},
		conglomerate: {
			fill: "E9C59F",
			pattern: "sixpointed stars",
			w: 2.7
		},
		coal: {
			fill: "2B2B2B",
			w: 1.4
		},
		evaporite: {
			fill: "E6D8F2",
			pattern: "grid",
			w: 2.1
		},
		granite: {
			fill: "E9AFAF",
			pattern: "crosshatch",
			w: 2.8
		},
		basalt: {
			fill: "777777",
			pattern: "north east lines",
			w: 2.8
		}
	};
	function stratLayers(d) {
		const ls = d.rows.map((r) => {
			var _r$14, _r$15, _r$16, _r$17;
			return {
				name: (_r$14 = r[0]) !== null && _r$14 !== void 0 ? _r$14 : "",
				t: num$1(r[1]),
				lith: LITHOLOGIES[((_r$15 = r[2]) !== null && _r$15 !== void 0 ? _r$15 : "").trim().toLowerCase()] ? ((_r$16 = r[2]) !== null && _r$16 !== void 0 ? _r$16 : "").trim().toLowerCase() : "sandstone",
				age: (_r$17 = r[3]) !== null && _r$17 !== void 0 ? _r$17 : ""
			};
		}).filter((l) => Number.isFinite(l.t) && l.t > 0);
		const total = ls.reduce((a, l) => a + l.t, 0) || 1;
		const H = Math.min(12, Math.max(5, ls.length * 1.1)), k = H / total;
		let y = H + .4;
		return {
			H,
			total,
			layers: ls.map((l) => {
				const h = l.t * k;
				y -= h;
				return _objectSpread2(_objectSpread2({}, l), {}, {
					y,
					h
				});
			})
		};
	}
	function stratDrawing(d, forTikz = false) {
		var _find;
		const C = hex$3(d.color), { H, total, layers } = stratLayers(d), X = 3.4;
		const s = [];
		let lastAge = "";
		for (const l of layers) {
			const L = LITHOLOGIES[l.lith];
			s.push({
				t: "rect",
				x: X,
				y: l.y,
				w: L.w,
				h: l.h,
				fill: L.fill,
				stroke: INK$3,
				lw: .5
			});
			s.push(text$2(6.5, l.y + l.h / 2, `${l.name} (${fmt(l.t)} m)`, {
				anchor: "west",
				size: 8
			}));
			if (l.age && l.age !== lastAge) s.push(text$2(3, l.y + l.h, l.age, {
				anchor: "north east",
				size: 7.5,
				bold: true,
				color: C
			}));
			lastAge = l.age;
		}
		const step = (_find = [
			1,
			2,
			5,
			10,
			20,
			50,
			100,
			200,
			500
		].find((st) => total / st <= 6)) !== null && _find !== void 0 ? _find : 1e3;
		s.push({
			t: "line",
			pts: [[3.25, .4], [3.25, H + .4]],
			stroke: GREY$2,
			lw: .4
		});
		for (let m = 0; m <= total + 1e-9; m += step) {
			const y = .4 + m * (H / total);
			s.push({
				t: "line",
				pts: [[3.15, y], [3.25, y]],
				stroke: GREY$2,
				lw: .4
			});
		}
		s.push(text$2(3.25, .1, `0-${fmt(total)} m`, {
			size: 6.5,
			color: GREY$2,
			anchor: "north"
		}));
		if (d.title) s.push(text$2(4.8, H + .85, d.title, {
			bold: true,
			size: 9.5,
			color: C
		}));
		return {
			w: 11.5,
			h: H + 1.2,
			shapes: s
		};
	}
	function stratLatex(d) {
		const dr = stratDrawing(d, true), { layers } = stratLayers(d), X = 3.4;
		const pats = layers.map((l) => {
			const L = LITHOLOGIES[l.lith];
			return L.pattern ? `\\path[pattern=${L.pattern},pattern color=black!55] (${fx(X)},${fx(l.y)}) rectangle (${fx(X + L.w)},${fx(l.y + l.h)});` : "";
		}).filter(Boolean);
		return `\\par\\medskip\\noindent\\begin{center}\n${drawingTikz(dr).replace("\n\\end{tikzpicture}", `\n${pats.join("\n")}\n\\end{tikzpicture}`)}\n\\end{center}`;
	}
	const GREEK$1 = {
		alpha: "α",
		beta: "β",
		gamma: "γ",
		delta: "δ",
		theta: "θ",
		phi: "φ",
		psi: "ψ",
		pi: "π",
		lambda: "λ",
		mu: "μ",
		sigma: "σ",
		omega: "ω",
		Omega: "Ω",
		Phi: "Φ",
		Psi: "Ψ",
		Delta: "Δ",
		to: "→",
		mathbb: "",
		mathcal: "",
		otimes: "⊗",
		oplus: "⊕",
		times: "×",
		cong: "≅",
		circ: "∘",
		dagger: "†"
	};
	const plainMath = (s) => s.replace(/\$/g, "").replace(/\\([A-Za-z]+)\s*/g, (_m, w) => {
		var _GREEK$w;
		return (_GREEK$w = GREEK$1[w]) !== null && _GREEK$w !== void 0 ? _GREEK$w : w;
	}).replace(/[{}_^]/g, "");
	const UNI = {
		"θ": "\\theta ",
		"φ": "\\phi ",
		"ψ": "\\psi ",
		"π": "\\pi ",
		"α": "\\alpha ",
		"β": "\\beta ",
		"γ": "\\gamma ",
		"⟩": "\\rangle ",
		"⟨": "\\langle ",
		"→": "\\to ",
		"⊗": "\\otimes ",
		"†": "^\\dagger "
	};
	const mathOf = (s) => s.replace(/\$/g, "").replace(/[θφψπαβγ⟩⟨→⊗†]/g, (c) => UNI[c]).replace(/&/g, "").trim();
	function qcell(raw) {
		const c = (raw !== null && raw !== void 0 ? raw : "").trim();
		if (!c || c === "-") return { kind: "wire" };
		let m = /^[•@*]\s*(\d+)$/.exec(c);
		if (m) return {
			kind: "ctrl",
			to: Number(m[1])
		};
		if (c === "+" || c === "⊕") return { kind: "targ" };
		if (/^(M|meter)$/i.test(c)) return { kind: "meter" };
		m = /^[×x]\s*(\d+)$/.exec(c);
		if (m) return {
			kind: "swap",
			to: Number(m[1])
		};
		if (c === "×") return { kind: "swapx" };
		return {
			kind: "gate",
			name: c
		};
	}
	function quantumGrid(d) {
		const rows = d.rows.filter((r) => r.some((x) => (x !== null && x !== void 0 ? x : "").trim()));
		const cells = rows.map((r) => r.slice(1).map(qcell));
		let steps = 1;
		for (const r of cells) r.forEach((c, j) => {
			if (c.kind !== "wire") steps = Math.max(steps, j + 1);
		});
		return {
			labels: rows.map((r) => {
				var _r$18;
				return (_r$18 = r[0]) !== null && _r$18 !== void 0 ? _r$18 : "";
			}),
			cells: cells.map((r) => Array.from({ length: steps }, (_, j) => {
				var _r$j;
				return (_r$j = r[j]) !== null && _r$j !== void 0 ? _r$j : { kind: "wire" };
			})),
			steps
		};
	}
	function quantumLatex(d) {
		const { labels, cells } = quantumGrid(d);
		return `\\begin{center}\n\\begin{quantikz}\n${cells.map((row, i) => {
			return `${labels[i].trim() ? `\\lstick{$${mathOf(labels[i])}$}` : ""} & ${row.map((c) => {
				switch (c.kind) {
					case "gate": return `\\gate{${mathOf(c.name)}}`;
					case "ctrl": return `\\control{} \\vqw{${c.to - 1 - i}}`;
					case "targ": return "\\targ{}";
					case "meter": return "\\meter{}";
					case "swap": return `\\swap{${c.to - 1 - i}}`;
					case "swapx": return "\\targX{}";
					default: return "\\qw";
				}
			}).join(" & ")} & \\qw`;
		}).join(" \\\\\n")}\n\\end{quantikz}\n\\end{center}`;
	}
	function quantumDrawing(d) {
		const C = hex$3(d.color);
		const { labels, cells, steps } = quantumGrid(d);
		const n = cells.length, x0 = 1.4, dx = 1.2, dy = 1;
		const W = x0 + (steps + 1) * dx, H = n * dy;
		const y = (i) => H - dy / 2 - i * dy;
		const cx = (j) => x0 + (j + .5) * dx + .2;
		const shapes = [];
		cells.forEach((_row, i) => {
			shapes.push({
				t: "line",
				pts: [[x0, y(i)], [W, y(i)]],
				stroke: INK$3,
				lw: .9
			});
			if (labels[i].trim()) shapes.push(text$2(1.2999999999999998, y(i), plainMath(labels[i]), {
				anchor: "east",
				size: 10,
				tex: `$${mathOf(labels[i])}$`
			}));
		});
		cells.forEach((row, i) => row.forEach((c, j) => {
			if ((c.kind === "ctrl" || c.kind === "swap") && c.to >= 1 && c.to <= n) shapes.push({
				t: "line",
				pts: [[cx(j), y(i)], [cx(j), y(c.to - 1)]],
				stroke: INK$3,
				lw: .9
			});
		}));
		cells.forEach((row, i) => row.forEach((c, j) => {
			const x = cx(j), yy = y(i);
			if (c.kind === "gate") {
				const w = Math.max(.6, plainMath(c.name).length * .17 + .3);
				shapes.push({
					t: "rect",
					x: x - w / 2,
					y: yy - .3,
					w,
					h: .6,
					fill: "FFFFFF",
					stroke: C,
					lw: 1
				}, text$2(x, yy, plainMath(c.name), {
					size: 10,
					tex: `$${mathOf(c.name)}$`
				}));
			} else if (c.kind === "ctrl") shapes.push({
				t: "circle",
				x,
				y: yy,
				r: .09,
				fill: INK$3
			});
			else if (c.kind === "targ") shapes.push({
				t: "circle",
				x,
				y: yy,
				r: .18,
				fill: "FFFFFF",
				stroke: INK$3,
				lw: .9
			}, {
				t: "line",
				pts: [[x - .18, yy], [x + .18, yy]],
				stroke: INK$3,
				lw: .9
			}, {
				t: "line",
				pts: [[x, yy - .18], [x, yy + .18]],
				stroke: INK$3,
				lw: .9
			});
			else if (c.kind === "meter") shapes.push({
				t: "rect",
				x: x - .35,
				y: yy - .3,
				w: .7,
				h: .6,
				fill: "FFFFFF",
				stroke: C,
				lw: 1
			}, {
				t: "arc",
				x,
				y: yy - .15,
				r: .22,
				a0: 20,
				a1: 160,
				stroke: INK$3,
				lw: .8
			}, {
				t: "line",
				pts: [[x, yy - .15], [x + .2, yy + .18]],
				stroke: INK$3,
				lw: .8,
				arrow: true
			});
			else if (c.kind === "swap" || c.kind === "swapx") shapes.push({
				t: "line",
				pts: [[x - .13, yy - .13], [x + .13, yy + .13]],
				stroke: INK$3,
				lw: 1.1
			}, {
				t: "line",
				pts: [[x - .13, yy + .13], [x + .13, yy - .13]],
				stroke: INK$3,
				lw: 1.1
			});
		}));
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const cellAt = (s) => {
		const m = /(\d+)\s*[,;]\s*(\d+)/.exec(s !== null && s !== void 0 ? s : "");
		return m ? [Number(m[1]) - 1, Number(m[2]) - 1] : null;
	};
	const CD_STYLE = {
		"→": "",
		"hook": "hook",
		"↪": "hook",
		"onto": "two heads",
		"↠": "two heads",
		"dashed": "dashed",
		"⇢": "dashed",
		"equal": "equal",
		"=": "equal",
		"maps to": "mapsto",
		"↦": "mapsto"
	};
	const SIDES = {
		above: [0, 1],
		below: [0, -1],
		left: [-1, 0],
		right: [1, 0]
	};
	function labelSwapped(dr, dc, side) {
		var _SIDES$trim;
		const want = (_SIDES$trim = SIDES[(side !== null && side !== void 0 ? side : "").trim()]) !== null && _SIDES$trim !== void 0 ? _SIDES$trim : SIDES.above;
		return dr * want[0] + dc * want[1] < 0;
	}
	function commdiagLatex(d) {
		const rows = d.cells.filter((r) => r.some((x) => (x !== null && x !== void 0 ? x : "").trim()));
		const cols = Math.max(1, ...rows.map((r) => r.length));
		const out = rows.map((r) => Array.from({ length: cols }, (_, j) => {
			var _r$j2;
			return mathOf((_r$j2 = r[j]) !== null && _r$j2 !== void 0 ? _r$j2 : "");
		}));
		for (const a of d.arrows) {
			var _a$, _a$2;
			const f = cellAt(a[0]), t = cellAt(a[1]);
			if (!f || !t || !out[f[0]] || f[1] >= cols) continue;
			const dr = t[0] - f[0], dc = t[1] - f[1];
			const dir = (dr > 0 ? "d".repeat(dr) : "u".repeat(-dr)) + (dc > 0 ? "r".repeat(dc) : "l".repeat(-dc));
			if (!dir) continue;
			const opts = [dir];
			if (((_a$ = a[2]) !== null && _a$ !== void 0 ? _a$ : "").trim()) opts.push(`"${mathOf(a[2])}"${labelSwapped(dr, dc, a[4]) ? "'" : ""}`);
			const st = CD_STYLE[((_a$2 = a[3]) !== null && _a$2 !== void 0 ? _a$2 : "").trim()];
			if (st) opts.push(st);
			out[f[0]][f[1]] += ` \\arrow[${opts.join(", ")}]`;
		}
		return `\\begin{center}\n\\begin{tikzcd}[column sep=3.2em, row sep=2.8em]\n${out.map((r) => r.join(" & ")).join(" \\\\\n")}\n\\end{tikzcd}\n\\end{center}`;
	}
	function commdiagDrawing(d) {
		const C = hex$3(d.color);
		const rows = d.cells.filter((r) => r.some((x) => (x !== null && x !== void 0 ? x : "").trim()));
		const cols = Math.max(1, ...rows.map((r) => r.length));
		const sx = 2.6, sy = 2, H = (rows.length - 1) * sy + 1, W = (cols - 1) * sx + 1.6;
		const at = (r, c) => [.8 + c * sx, H - .5 - r * sy];
		const shapes = [];
		rows.forEach((r, i) => Array.from({ length: cols }, (_, j) => {
			var _r$j3;
			return (_r$j3 = r[j]) !== null && _r$j3 !== void 0 ? _r$j3 : "";
		}).forEach((s, j) => {
			if (s.trim()) {
				const [x, y] = at(i, j);
				shapes.push(text$2(x, y, plainMath(s), {
					size: 11,
					tex: `$${mathOf(s)}$`
				}));
			}
		}));
		for (const a of d.arrows) {
			var _CD_STYLE$trim, _a$3, _a$4;
			const f = cellAt(a[0]), t = cellAt(a[1]);
			if (!f || !t) continue;
			const [x1, y1] = at(f[0], f[1]), [x2, y2] = at(t[0], t[1]);
			const L = Math.hypot(x2 - x1, y2 - y1);
			if (L < 1e-6) continue;
			const ux = (x2 - x1) / L, uy = (y2 - y1) / L, gap = .42;
			const a1 = [x1 + ux * gap, y1 + uy * gap], a2 = [x2 - ux * gap, y2 - uy * gap];
			const st = (_CD_STYLE$trim = CD_STYLE[((_a$3 = a[3]) !== null && _a$3 !== void 0 ? _a$3 : "").trim()]) !== null && _CD_STYLE$trim !== void 0 ? _CD_STYLE$trim : "";
			if (st === "equal") {
				const ox = -uy * .04, oy = ux * .04;
				shapes.push({
					t: "line",
					pts: [[a1[0] + ox, a1[1] + oy], [a2[0] + ox, a2[1] + oy]],
					stroke: C,
					lw: .8
				}, {
					t: "line",
					pts: [[a1[0] - ox, a1[1] - oy], [a2[0] - ox, a2[1] - oy]],
					stroke: C,
					lw: .8
				});
			} else {
				shapes.push({
					t: "line",
					pts: [a1, a2],
					stroke: C,
					lw: .9,
					arrow: true,
					dash: st === "dashed"
				});
				if (st === "two heads") shapes.push({
					t: "line",
					pts: [a1, [a2[0] - ux * .12, a2[1] - uy * .12]],
					stroke: C,
					lw: .9,
					arrow: true
				});
				if (st === "hook") shapes.push({
					t: "arc",
					x: a1[0] - uy * .08,
					y: a1[1] + ux * .08,
					r: .08,
					a0: Math.atan2(uy, ux) * 180 / Math.PI + 90,
					a1: Math.atan2(uy, ux) * 180 / Math.PI + 270,
					stroke: C,
					lw: .9
				});
				if (st === "mapsto") shapes.push({
					t: "line",
					pts: [[a1[0] - uy * .1, a1[1] + ux * .1], [a1[0] + uy * .1, a1[1] - ux * .1]],
					stroke: C,
					lw: .9
				});
			}
			if (((_a$4 = a[2]) !== null && _a$4 !== void 0 ? _a$4 : "").trim()) {
				const side = labelSwapped(t[0] - f[0], t[1] - f[1], a[4]) ? -1 : 1;
				const mx = (a1[0] + a2[0]) / 2 - uy * .28 * side, my = (a1[1] + a2[1]) / 2 + ux * .28 * side;
				shapes.push(text$2(mx, my, plainMath(a[2]), {
					size: 9,
					tex: `$${mathOf(a[2])}$`
				}));
			}
		}
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const GRAY = (bits) => bits === 2 ? [
		0,
		1,
		3,
		2
	] : [0, 1];
	const terms = (s) => [...new Set((s !== null && s !== void 0 ? s : "").split(/[\s,;]+/).filter(Boolean).map(Number).filter((n) => Number.isInteger(n) && n >= 0))];
	function kmapShape(d) {
		const n = Math.min(4, Math.max(2, Math.round(d.vars) || 4));
		const names = (d.names || "A, B, C, D").split(/[\s,]+/).filter(Boolean).concat([
			"A",
			"B",
			"C",
			"D"
		]).slice(0, n);
		const ny = Math.floor(n / 2);
		return {
			n,
			nx: n - ny,
			ny,
			names,
			down: names.slice(0, ny).join(""),
			across: names.slice(ny).join(""),
			max: 2 ** n
		};
	}
	function kmapLatex(d) {
		const k = kmapShape(d);
		const ones = terms(d.ones).filter((m) => m < k.max), dc = terms(d.dontcare).filter((m) => m < k.max && !ones.includes(m));
		const labels = [...k.names].reverse().map((v) => `[$${v}$]`).join("");
		return `\\begin{center}\n\\begin{karnaugh-map}[${2 ** k.nx}][${2 ** k.ny}][1]${labels}\n` + (ones.length ? `\\minterms{${ones.join(",")}}\n` : "") + (dc.length ? `\\indeterminants{${dc.join(",")}}\n` : "") + `\\autoterms[0]\n\\end{karnaugh-map}\n\\end{center}`;
	}
	function kmapDrawing(d) {
		const C = hex$3(d.color);
		const k = kmapShape(d);
		const ones = terms(d.ones), dc = terms(d.dontcare);
		const cols = GRAY(k.nx), rows = GRAY(k.ny), s = .9, x0 = 1.4, top = 1.3;
		const W = x0 + cols.length * s + .3, H = top + rows.length * s + .2;
		const shapes = [];
		const bin = (v, b) => v.toString(2).padStart(b, "0");
		shapes.push(text$2(x0 + cols.length * s / 2, H - .3, k.across, {
			size: 10,
			tex: `$${k.across}$`
		}));
		shapes.push(text$2(.25, H - top - rows.length * s / 2, k.down, {
			size: 10,
			tex: `$${k.down}$`
		}));
		cols.forEach((cv, j) => shapes.push(text$2(x0 + (j + .5) * s, H - top + .3, bin(cv, k.nx), { size: 9 })));
		rows.forEach((rv, i) => {
			shapes.push(text$2(1.0999999999999999, H - top - (i + .5) * s, bin(rv, k.ny), { size: 9 }));
			cols.forEach((cv, j) => {
				const m = rv << k.nx | cv;
				const x = x0 + j * s, y = H - top - (i + 1) * s;
				const on = ones.includes(m);
				shapes.push({
					t: "rect",
					x,
					y,
					w: s,
					h: s,
					fill: on ? "E8F0FA" : "FFFFFF",
					stroke: "AAAAAA",
					lw: .6
				});
				shapes.push(text$2(x + s / 2, y + s / 2, on ? "1" : dc.includes(m) ? "-" : "0", {
					size: 10,
					bold: on,
					color: on ? C : INK$3
				}));
			});
		});
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function timingUnits(sig) {
		let s = sig.replace(/(\d+)\s*\{([^{}]*)\}/g, (_m, k, inner) => inner.repeat(Math.min(64, Number(k))));
		const out = [];
		for (const m of s.matchAll(/(\d*\.?\d*)\s*([HLZXCTDhlzxctd])(\{([^}]*)\})?/g)) out.push({
			c: m[2].toUpperCase(),
			n: Math.min(64, m[1] ? Number(m[1]) || 1 : 1),
			label: m[4]
		});
		s = "";
		return out;
	}
	function timingLatex(d) {
		return `\\begin{center}\n\\begin{tikztimingtable}[xscale=1.8, yscale=1.3]\n${d.rows.filter((r) => {
			var _r$19, _r$20;
			return ((_r$19 = r[0]) !== null && _r$19 !== void 0 ? _r$19 : "").trim() || ((_r$20 = r[1]) !== null && _r$20 !== void 0 ? _r$20 : "").trim();
		}).map((r) => {
			var _r$21, _r$22;
			return `${texText(((_r$21 = r[0]) !== null && _r$21 !== void 0 ? _r$21 : "").trim())} & ${((_r$22 = r[1]) !== null && _r$22 !== void 0 ? _r$22 : "").replace(/\\\\|&/g, "").trim() || "L"} \\\\`;
		}).join("\n")}\n\\end{tikztimingtable}\n\\end{center}`;
	}
	function timingDrawing(d) {
		const C = hex$3(d.color);
		const rows = d.rows.filter((r) => {
			var _r$23, _r$24;
			return ((_r$23 = r[0]) !== null && _r$23 !== void 0 ? _r$23 : "").trim() || ((_r$24 = r[1]) !== null && _r$24 !== void 0 ? _r$24 : "").trim();
		});
		const u = .45, hgt = .5, gap = .45, x0 = 1.8;
		const lens = rows.map((r) => {
			var _r$25;
			return timingUnits((_r$25 = r[1]) !== null && _r$25 !== void 0 ? _r$25 : "").reduce((a, b) => a + b.n, 0);
		});
		const W = x0 + Math.max(4, ...lens) * u + .3, H = rows.length * .95 + .1;
		const shapes = [];
		rows.forEach((r, i) => {
			var _r$26, _r$27;
			const y0 = H - (i + 1) * .95 + gap / 2;
			shapes.push(text$2(1.6, y0 + hgt / 2, ((_r$26 = r[0]) !== null && _r$26 !== void 0 ? _r$26 : "").trim(), {
				anchor: "east",
				size: 9
			}));
			let x = x0, level = null;
			for (const t of timingUnits((_r$27 = r[1]) !== null && _r$27 !== void 0 ? _r$27 : "")) {
				const w = t.n * u;
				if (t.c === "C" || t.c === "T") {
					for (let k = 0; k < t.n; k++) {
						const prev = level;
						const next = prev === null ? 0 : prev > .5 ? 0 : 1;
						if (prev !== null && prev !== next) shapes.push({
							t: "line",
							pts: [[x, y0 + prev * hgt], [x, y0 + next * hgt]],
							stroke: C,
							lw: 1
						});
						level = next;
						shapes.push({
							t: "line",
							pts: [[x, y0 + next * hgt], [x + u, y0 + next * hgt]],
							stroke: C,
							lw: 1
						});
						x += u;
					}
					continue;
				}
				if (t.c === "H" || t.c === "L" || t.c === "Z") {
					const next = t.c === "H" ? 1 : t.c === "L" ? 0 : .5;
					if (level !== null && level !== next) shapes.push({
						t: "line",
						pts: [[x, y0 + level * hgt], [x, y0 + next * hgt]],
						stroke: t.c === "Z" ? "1565C0" : C,
						lw: 1
					});
					shapes.push({
						t: "line",
						pts: [[x, y0 + next * hgt], [x + w, y0 + next * hgt]],
						stroke: t.c === "Z" ? "1565C0" : C,
						lw: 1
					});
					level = next;
				} else {
					const e = Math.min(.12, w / 4);
					shapes.push({
						t: "poly",
						pts: [
							[x, y0 + hgt / 2],
							[x + e, y0 + hgt],
							[x + w - e, y0 + hgt],
							[x + w, y0 + hgt / 2],
							[x + w - e, y0],
							[x + e, y0]
						],
						fill: t.c === "X" ? "F6D6D6" : "FFFFFF",
						stroke: t.c === "X" ? "C62828" : C,
						lw: .9
					});
					if (t.c === "D" && t.label) shapes.push(text$2(x + w / 2, y0 + hgt / 2, t.label, { size: 7.5 }));
					level = null;
				}
				x += w;
			}
		});
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function fieldRender(kind, data) {
		const d = data;
		switch (kind) {
			case "pfd": return {
				drawing: pfdDrawing(d),
				latex: pfdLatex(d)
			};
			case "streamtable": return { table: streamTable(d) };
			case "massbalance": return { table: massBalanceTable(d) };
			case "mccabe": return {
				drawing: mccabeDrawing(d),
				latex: mccabeLatex(d)
			};
			case "ternary": return {
				drawing: ternaryDrawing(d),
				latex: ternaryLatex(d)
			};
			case "rose": return { drawing: roseDrawing(d) };
			case "stratcol": return {
				drawing: stratDrawing(d),
				latex: stratLatex(d)
			};
			case "quantum": return {
				drawing: quantumDrawing(d),
				latex: quantumLatex(d)
			};
			case "commdiag": return {
				drawing: commdiagDrawing(d),
				latex: commdiagLatex(d)
			};
			case "kmap": return {
				drawing: kmapDrawing(d),
				latex: kmapLatex(d)
			};
			case "timing": return {
				drawing: timingDrawing(d),
				latex: timingLatex(d)
			};
		}
	}
	function fieldPackages(kinds) {
		const pkgs = [], defs = [];
		if (kinds.has("pfd")) pkgs.push("chemplants");
		if (kinds.has("mccabe") || kinds.has("ternary")) {
			pkgs.push("pgfplots");
			defs.push("\\pgfplotsset{compat=1.18}");
		}
		if (kinds.has("ternary")) defs.push("\\usepgfplotslibrary{ternary}");
		if (kinds.has("stratcol")) {
			pkgs.push("tikz");
			defs.push("\\usetikzlibrary{patterns}");
		}
		if (kinds.has("quantum")) pkgs.push("tikz", "quantikz");
		if (kinds.has("commdiag")) pkgs.push("amssymb", "tikz-cd");
		if (kinds.has("kmap")) pkgs.push("karnaugh-map");
		if (kinds.has("timing")) pkgs.push("tikz-timing");
		return {
			pkgs,
			defs
		};
	}
	// src/core/fancyAssets.ts
	const ORNAMENT_SIZES = {
		"1": [113.44, 89.29],
		"2": [113.39, 40.62],
		"3": [113.6, 57.43],
		"4": [116, 116],
		"5": [113.38, 128.33],
		"6": [115.13, 125.07],
		"7": [113.44, 112.95],
		"8": [113.39, 113.39],
		"11": [112.93, 61.95],
		"12": [113.44, 113.44],
		"13": [113.44, 196.7],
		"14": [112.93, 61.95],
		"15": [113.33, 57.38],
		"16": [113.33, 57.38],
		"17": [114.58, 91.78],
		"18": [114.57, 91.78],
		"19": [113.39, 113.39],
		"20": [115.2, 113.58],
		"21": [111.12, 92.43],
		"22": [114.71, 204.1],
		"23": [114.39, 95.14],
		"24": [113.03, 107.86],
		"25": [113.39, 124.72],
		"26": [114.68, 230.33],
		"33": [114.19, 114.36],
		"35": [113.39, 113.39],
		"37": [112.31, 112.31],
		"39": [113.39, 113.39],
		"41": [113.39, 115.43],
		"43": [113.38, 58.08],
		"44": [113.38, 58.08],
		"45": [113.49, 18.92],
		"46": [113.52, 24.28],
		"47": [113.57, 34.1],
		"48": [113.57, 34.1],
		"49": [113.13, 42.39],
		"50": [113.68, 86.52],
		"51": [113.68, 86.52],
		"55": [113.39, 48.9],
		"57": [114.2, 56.38],
		"58": [113.27, 57.61],
		"59": [116.09, 56.54],
		"60": [113.38, 47.52],
		"61": [113.39, 113.39],
		"63": [113.39, 113.39],
		"64": [113.39, 113.39],
		"65": [114.9, 143.36],
		"69": [113.39, 57.45],
		"70": [113.79, 40.47],
		"71": [113.39, 20.73],
		"72": [113.39, 30.45],
		"73": [113.39, 30.45],
		"74": [113.39, 34.24],
		"75": [113.39, 36.48],
		"76": [113.39, 34.24],
		"77": [113.28, 48.97],
		"78": [113.38, 73.36],
		"79": [113.39, 55.55],
		"80": [113.28, 7.72],
		"81": [113.13, 29.22],
		"82": [113.39, 5.99],
		"83": [114.53, 5.02],
		"84": [113.39, 19.98],
		"85": [113.39, 5.51],
		"86": [113.28, 4.24],
		"87": [112.28, 14.17],
		"88": [113.39, 3.75],
		"89": [113.39, 2.5],
		"90": [114.7, 115.07],
		"91": [115.81, 76.28],
		"93": [115.87, 61.82],
		"94": [114.86, 57.84],
		"96": [120.66, 58.62],
		"97": [116.74, 63.82],
		"98": [116.74, 63.82],
		"99": [116.72, 43.65],
		"101": [113.42, 27.32],
		"104": [114.22, 75.62],
		"107": [115.46, 78.15],
		"117": [118.96, 115.11],
		"118": [116.26, 114.86],
		"119": [118.25, 76.75],
		"122": [113.23, 80.7],
		"123": [113.89, 58.8],
		"124": [114.03, 114.95],
		"127": [112.79, 78.66],
		"130": [132.63, 118.57],
		"131": [114.64, 112.21],
		"134": [123.36, 112.04],
		"137": [113.71, 56.94],
		"139": [112.87, 57.32],
		"163": [114.9, 73.02],
		"165": [116.6, 70.9],
		"168": [118.95, 60.53],
		"169": [114.4, 61.14],
		"173": [124.93, 180.81],
		"183": [118.68, 71.3],
		"190": [113.46, 74.19],
		"194": [113.75, 115.4],
		"196": [113.07, 25.34]
	};
	const ANIMAL_SIZES = {
		"anteater": [53.32, 62.14],
		"bat": [139.22, 64.29],
		"bear": [46.12, 60.38],
		"bee": [49.89, 65.2],
		"bug": [54.04, 67.63],
		"cat": [62.08, 60.09],
		"chicken": [54.43, 64.35],
		"coati": [73.73, 62.36],
		"duck": [57.18, 57.4],
		"elephant": [48.76, 61.51],
		"hippo": [35.43, 58.68],
		"koala": [49.89, 63.78],
		"marmot": [43.37, 58.68],
		"mouse": [65.22, 66.61],
		"owl": [43.01, 61.23],
		"panda": [35.15, 60.38],
		"penguin": [49.04, 56.13],
		"pig": [43.37, 61.51],
		"rhino": [35.43, 59.74],
		"sheep": [39.68, 63.78],
		"sloth": [39.68, 60.95],
		"snowman": [42.52, 60.38],
		"squirrel": [47.57, 59.17]
	};
	// src/core/chem3d.ts
	const ELEMENTS = {
		H: ["FFFFFF", .31],
		He: ["D9FFFF", .28],
		Li: ["CC80FF", 1.28],
		Be: ["C2FF00", .96],
		B: ["FFB5B5", .84],
		C: ["505050", .76],
		N: ["3050F8", .71],
		O: ["FF0D0D", .66],
		F: ["90E050", .57],
		Ne: ["B3E3F5", .58],
		Na: ["AB5CF2", 1.66],
		Mg: ["8AFF00", 1.41],
		Al: ["BFA6A6", 1.21],
		Si: ["F0C8A0", 1.11],
		P: ["FF8000", 1.07],
		S: ["FFC832", 1.05],
		Cl: ["1FF01F", 1.02],
		Ar: ["80D1E3", 1.06],
		K: ["8F40D4", 2.03],
		Ca: ["3DFF00", 1.76],
		Ti: ["BFC2C7", 1.6],
		Cr: ["8A99C7", 1.39],
		Mn: ["9C7AC7", 1.39],
		Fe: ["E06633", 1.32],
		Co: ["F090A0", 1.26],
		Ni: ["50D050", 1.24],
		Cu: ["C88033", 1.32],
		Zn: ["7D80B0", 1.22],
		Ga: ["C28F8F", 1.22],
		Ge: ["668F8F", 1.2],
		As: ["BD80E3", 1.19],
		Se: ["FFA100", 1.2],
		Br: ["A62929", 1.2],
		Sr: ["00FF00", 1.95],
		Zr: ["94E0E0", 1.75],
		Ag: ["C0C0C0", 1.45],
		Sn: ["668080", 1.39],
		I: ["940094", 1.39],
		Cs: ["57178F", 2.44],
		Ba: ["00C900", 2.15],
		Pt: ["D0D0E0", 1.36],
		Au: ["FFD123", 1.36],
		Pb: ["575961", 1.46],
		Po: ["AB5C00", 1.4],
		U: ["008FFF", 1.96]
	};
	const elem = (s) => {
		var _ref, _ELEMENTS$s;
		return (_ref = (_ELEMENTS$s = ELEMENTS[s]) !== null && _ELEMENTS$s !== void 0 ? _ELEMENTS$s : ELEMENTS[s.charAt(0).toUpperCase() + s.slice(1).toLowerCase()]) !== null && _ref !== void 0 ? _ref : ["FF1493", 1];
	};
	const ring = (n, r, el, z = 0) => Array.from({ length: n }, (_, i) => `${el} ${(r * Math.cos(2 * Math.PI * i / n)).toFixed(3)} ${(r * Math.sin(2 * Math.PI * i / n)).toFixed(3)} ${z}`);
	const MOLECULES = [
		["Water", "O 0 0 0\nH 0.757 0.586 0\nH -0.757 0.586 0"],
		["Carbon dioxide", "C 0 0 0\nO 1.16 0 0\nO -1.16 0 0"],
		["Ammonia", "N 0 0 0\nH 0.94 0 -0.38\nH -0.47 0.814 -0.38\nH -0.47 -0.814 -0.38"],
		["Methane", "C 0 0 0\nH 0.629 0.629 0.629\nH -0.629 -0.629 0.629\nH -0.629 0.629 -0.629\nH 0.629 -0.629 -0.629"],
		["Ethylene", "C 0.667 0 0\nC -0.667 0 0\nH 1.23 0.92 0\nH 1.23 -0.92 0\nH -1.23 0.92 0\nH -1.23 -0.92 0"],
		["Acetylene", "C 0.60 0 0\nC -0.60 0 0\nH 1.66 0 0\nH -1.66 0 0"],
		["Methanol", "C -0.75 0 0\nO 0.68 0 0\nH 1.0 0.9 0\nH -1.10 -1.03 0\nH -1.10 0.51 0.89\nH -1.10 0.51 -0.89"],
		["Ethanol", "C -1.17 -0.40 0\nC 0.17 0.35 0\nO 1.21 -0.60 0\nH 2.03 -0.10 0\nH -1.99 0.32 0\nH -1.25 -1.03 0.89\nH -1.25 -1.03 -0.89\nH 0.24 0.99 0.89\nH 0.24 0.99 -0.89"],
		["Benzene", [...ring(6, 1.39, "C"), ...ring(6, 2.47, "H")].join("\n")],
		["Sulfur hexafluoride", "S 0 0 0\nF 1.56 0 0\nF -1.56 0 0\nF 0 1.56 0\nF 0 -1.56 0\nF 0 0 1.56\nF 0 0 -1.56"],
		["Phosphorus pentachloride", [
			"P 0 0 0",
			"Cl 0 0 2.14",
			"Cl 0 0 -2.14",
			...ring(3, 2.02, "Cl")
		].join("\n")],
		["Hydrogen peroxide", "O 0.73 0 0\nO -0.73 0 0\nH 0.97 0.90 0.30\nH -0.97 -0.30 0.90"]
	];
	function parseXyz(src) {
		const out = [];
		for (const line of src.split("\n")) {
			const m = /^\s*([A-Za-z]{1,2})\s+(-?[\d.]+(?:e-?\d+)?)\s+(-?[\d.]+(?:e-?\d+)?)\s+(-?[\d.]+(?:e-?\d+)?)/.exec(line);
			if (m) out.push({
				el: m[1].charAt(0).toUpperCase() + m[1].slice(1).toLowerCase(),
				p: [
					Number(m[2]),
					Number(m[3]),
					Number(m[4])
				]
			});
		}
		return out;
	}
	function bondsOf(atoms) {
		const out = [];
		for (let i = 0; i < atoms.length; i++) for (let j = i + 1; j < atoms.length; j++) {
			const d = dist$1(atoms[i].p, atoms[j].p);
			if (d > .4 && d < (elem(atoms[i].el)[1] + elem(atoms[j].el)[1]) * 1.2) out.push([i, j]);
		}
		return out;
	}
	const dist$1 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
	function symop(op) {
		const terms = op.replace(/['"\s]/g, "").toLowerCase().split(",").map((p) => {
			var _p$match;
			return ((_p$match = p.match(/[+-]?[^+-]+/g)) !== null && _p$match !== void 0 ? _p$match : []).map((t) => {
				const m = /^([+-]?)([\d.]*(?:\/[\d.]+)?)\*?([xyz]?)$/.exec(t);
				if (!m) return {
					k: -1,
					v: 0
				};
				const sign = m[1] === "-" ? -1 : 1;
				let v = 1;
				if (m[2]) {
					const [n, d] = m[2].split("/");
					v = Number(n) / (d ? Number(d) : 1);
				}
				return {
					k: m[3] ? "xyz".indexOf(m[3]) : -1,
					v: sign * v
				};
			});
		});
		return (f) => [
			0,
			1,
			2
		].map((i) => {
			var _terms$i;
			return ((_terms$i = terms[i]) !== null && _terms$i !== void 0 ? _terms$i : []).reduce((s, t) => s + (t.k < 0 ? t.v : t.v * f[t.k]), 0);
		});
	}
	function symGen(sites, ops) {
		const out = [];
		const seen = /* @__PURE__ */ new Set();
		const wrap = (x) => {
			const w = x - Math.floor(x);
			return w > .9999 ? 0 : w;
		};
		for (const op of ops.length ? ops : ["x,y,z"]) {
			const g = symop(op);
			for (const [el, f] of sites) {
				const p = g(f).map(wrap);
				const k = el + p.map((x) => x.toFixed(3)).join(",");
				if (seen.has(k)) continue;
				seen.add(k);
				out.push([el, p]);
			}
		}
		return out;
	}
	const FC = [
		[
			0,
			0,
			0
		],
		[
			0,
			.5,
			.5
		],
		[
			.5,
			0,
			.5
		],
		[
			.5,
			.5,
			0
		]
	];
	const fcAll = (el, ps) => symGen(ps.map((p) => [el, p]), FC.map((t) => `x+${t[0]},y+${t[1]},z+${t[2]}`));
	const U = .2624;
	const SPINEL = [
		...fcAll("Mg", [[
			1 / 8,
			1 / 8,
			1 / 8
		], [
			7 / 8,
			3 / 8,
			3 / 8
		]]),
		...fcAll("Al", [
			[
				.5,
				.5,
				.5
			],
			[
				.25,
				.75,
				0
			],
			[
				.75,
				0,
				.25
			],
			[
				0,
				.25,
				.75
			]
		]),
		...fcAll("O", [
			[
				U,
				U,
				U
			],
			[
				.4876,
				-.012400000000000022,
				.7624
			],
			[
				-.012400000000000022,
				.7624,
				.4876
			],
			[
				.7624,
				.4876,
				-.012400000000000022
			],
			[
				1.0124,
				.5124,
				.23759999999999998
			],
			[
				-.2624,
				-.2624,
				-.2624
			],
			[
				.5124,
				.23759999999999998,
				1.0124
			],
			[
				.23759999999999998,
				1.0124,
				.5124
			]
		])
	];
	const ANATASE_TI = [
		[
			0,
			0,
			0
		],
		[
			0,
			.5,
			.25
		],
		[
			.5,
			.5,
			.5
		],
		[
			.5,
			0,
			.75
		]
	];
	const ANATASE = symGen([...ANATASE_TI.map((p) => ["Ti", p]), ...ANATASE_TI.flatMap((p) => [-.2081, .2081].map((dz) => ["O", [
		p[0],
		p[1],
		p[2] + dz
	]]))], []);
	const CRYSTALS = [
		[
			"Simple cubic (Po)",
			"cubic",
			[["Po", [
				0,
				0,
				0
			]]],
			3.35,
			false
		],
		[
			"Body-centred cubic (Fe)",
			"cubic",
			[["Fe", [
				0,
				0,
				0
			]], ["Fe", [
				.5,
				.5,
				.5
			]]],
			2.87,
			false
		],
		[
			"Face-centred cubic (Cu)",
			"cubic",
			[
				["Cu", [
					0,
					0,
					0
				]],
				["Cu", [
					.5,
					.5,
					0
				]],
				["Cu", [
					.5,
					0,
					.5
				]],
				["Cu", [
					0,
					.5,
					.5
				]]
			],
			3.61,
			false
		],
		[
			"Rock salt (NaCl)",
			"cubic",
			[
				["Na", [
					0,
					0,
					0
				]],
				["Na", [
					.5,
					.5,
					0
				]],
				["Na", [
					.5,
					0,
					.5
				]],
				["Na", [
					0,
					.5,
					.5
				]],
				["Cl", [
					.5,
					0,
					0
				]],
				["Cl", [
					0,
					.5,
					0
				]],
				["Cl", [
					0,
					0,
					.5
				]],
				["Cl", [
					.5,
					.5,
					.5
				]]
			],
			5.64,
			true
		],
		[
			"Caesium chloride (CsCl)",
			"cubic",
			[["Cs", [
				0,
				0,
				0
			]], ["Cl", [
				.5,
				.5,
				.5
			]]],
			4.12,
			true
		],
		[
			"Diamond (C, Si)",
			"cubic",
			[
				["C", [
					0,
					0,
					0
				]],
				["C", [
					.5,
					.5,
					0
				]],
				["C", [
					.5,
					0,
					.5
				]],
				["C", [
					0,
					.5,
					.5
				]],
				["C", [
					.25,
					.25,
					.25
				]],
				["C", [
					.75,
					.75,
					.25
				]],
				["C", [
					.75,
					.25,
					.75
				]],
				["C", [
					.25,
					.75,
					.75
				]]
			],
			3.57,
			true
		],
		[
			"Zinc blende (ZnS)",
			"cubic",
			[
				["Zn", [
					0,
					0,
					0
				]],
				["Zn", [
					.5,
					.5,
					0
				]],
				["Zn", [
					.5,
					0,
					.5
				]],
				["Zn", [
					0,
					.5,
					.5
				]],
				["S", [
					.25,
					.25,
					.25
				]],
				["S", [
					.75,
					.75,
					.25
				]],
				["S", [
					.75,
					.25,
					.75
				]],
				["S", [
					.25,
					.75,
					.75
				]]
			],
			5.41,
			true
		],
		[
			"Fluorite (CaF₂)",
			"cubic",
			[
				["Ca", [
					0,
					0,
					0
				]],
				["Ca", [
					.5,
					.5,
					0
				]],
				["Ca", [
					.5,
					0,
					.5
				]],
				["Ca", [
					0,
					.5,
					.5
				]],
				...[.25, .75].flatMap((x) => [.25, .75].flatMap((y) => [.25, .75].map((z) => ["F", [
					x,
					y,
					z
				]])))
			],
			5.46,
			true
		],
		[
			"Perovskite (CaTiO₃)",
			"cubic",
			[
				["Ca", [
					0,
					0,
					0
				]],
				["Ti", [
					.5,
					.5,
					.5
				]],
				["O", [
					.5,
					.5,
					0
				]],
				["O", [
					.5,
					0,
					.5
				]],
				["O", [
					0,
					.5,
					.5
				]]
			],
			3.84,
			true
		],
		[
			"Hexagonal close-packed (Mg)",
			"hex",
			[["Mg", [
				0,
				0,
				0
			]], ["Mg", [
				1 / 3,
				2 / 3,
				.5
			]]],
			3.21,
			false
		],
		[
			"Wurtzite (ZnO)",
			"hexcell",
			[
				["Zn", [
					0,
					0,
					0
				]],
				["Zn", [
					1 / 3,
					2 / 3,
					.5
				]],
				["O", [
					0,
					0,
					.382
				]],
				["O", [
					1 / 3,
					2 / 3,
					.882
				]]
			],
			3.25,
			true,
			1.602
		],
		[
			"Graphite (C)",
			"hexcell",
			[
				["C", [
					0,
					0,
					.25
				]],
				["C", [
					0,
					0,
					.75
				]],
				["C", [
					1 / 3,
					2 / 3,
					.25
				]],
				["C", [
					2 / 3,
					1 / 3,
					.75
				]]
			],
			2.46,
			true,
			2.725
		],
		[
			"Nickel arsenide (NiAs)",
			"hexcell",
			[
				["Ni", [
					0,
					0,
					0
				]],
				["Ni", [
					0,
					0,
					.5
				]],
				["As", [
					1 / 3,
					2 / 3,
					.25
				]],
				["As", [
					2 / 3,
					1 / 3,
					.75
				]]
			],
			3.62,
			true,
			1.392
		],
		[
			"Rutile (TiO₂)",
			"tetragonal",
			[
				["Ti", [
					0,
					0,
					0
				]],
				["Ti", [
					.5,
					.5,
					.5
				]],
				["O", [
					.305,
					.305,
					0
				]],
				["O", [
					.695,
					.695,
					0
				]],
				["O", [
					.805,
					.195,
					.5
				]],
				["O", [
					.195,
					.805,
					.5
				]]
			],
			4.59,
			true,
			.644
		],
		[
			"Anatase (TiO₂)",
			"tetragonal",
			ANATASE,
			3.78,
			true,
			2.514
		],
		[
			"Spinel (MgAl₂O₄)",
			"cubic",
			SPINEL,
			8.08,
			true
		],
		[
			"Antifluorite (Li₂O)",
			"cubic",
			[
				["O", [
					0,
					0,
					0
				]],
				["O", [
					.5,
					.5,
					0
				]],
				["O", [
					.5,
					0,
					.5
				]],
				["O", [
					0,
					.5,
					.5
				]],
				...[.25, .75].flatMap((x) => [.25, .75].flatMap((y) => [.25, .75].map((z) => ["Li", [
					x,
					y,
					z
				]])))
			],
			4.61,
			true
		],
		[
			"Cristobalite (SiO₂)",
			"cubic",
			[...[
				"0 0 0",
				"0.5 0.5 0",
				"0.5 0 0.5",
				"0 0.5 0.5",
				"0.25 0.25 0.25",
				"0.75 0.75 0.25",
				"0.75 0.25 0.75",
				"0.25 0.75 0.75"
			].map((t) => ["Si", t.split(" ").map(Number)]), ...[
				[
					.125,
					.125,
					.125
				],
				[
					.375,
					.375,
					.125
				],
				[
					.375,
					.125,
					.375
				],
				[
					.125,
					.375,
					.375
				],
				[
					.625,
					.625,
					.125
				],
				[
					.875,
					.875,
					.125
				],
				[
					.875,
					.625,
					.375
				],
				[
					.625,
					.875,
					.375
				],
				[
					.625,
					.125,
					.625
				],
				[
					.875,
					.375,
					.625
				],
				[
					.875,
					.125,
					.875
				],
				[
					.625,
					.375,
					.875
				],
				[
					.125,
					.625,
					.625
				],
				[
					.375,
					.875,
					.625
				],
				[
					.375,
					.625,
					.875
				],
				[
					.125,
					.875,
					.875
				]
			].map((f) => ["O", f])],
			7.16,
			true
		]
	];
	const crystalOf = (name) => {
		var _CRYSTALS$find;
		return (_CRYSTALS$find = CRYSTALS.find((c) => c[0] === name)) !== null && _CRYSTALS$find !== void 0 ? _CRYSTALS$find : CRYSTALS[3];
	};
	function cellMatrix(L) {
		const r = Math.PI / 180;
		const ca = Math.cos(L.alpha * r), cb = Math.cos(L.beta * r), cg = Math.cos(L.gamma * r), sg = Math.sin(L.gamma * r);
		const cx = cb, cy = (ca - cb * cg) / sg, cz = Math.sqrt(Math.max(0, 1 - cx * cx - cy * cy));
		const A = [
			L.a,
			0,
			0
		], B = [
			L.b * cg,
			L.b * sg,
			0
		], C = [
			L.c * cx,
			L.c * cy,
			L.c * cz
		];
		const near = (x) => Math.abs(x) < 1e-9 ? 0 : x;
		return (f) => [
			0,
			1,
			2
		].map((k) => near(A[k] * f[0] + B[k] * f[1] + C[k] * f[2]));
	}
	function parseCif(src) {
		const num = (s) => s === void 0 ? NaN : parseFloat(s.replace(/\(.*\)/, ""));
		const lines = src.split(/\r?\n/);
		const tokens = (l) => {
			var _l$match$map, _l$match;
			return (_l$match$map = (_l$match = l.match(/'[^']*'|"[^"]*"|\S+/g)) === null || _l$match === void 0 ? void 0 : _l$match.map((t) => t.replace(/^['"]|['"]$/g, ""))) !== null && _l$match$map !== void 0 ? _l$match$map : [];
		};
		const tags = /* @__PURE__ */ new Map();
		const loops = [];
		for (let i = 0; i < lines.length; i++) {
			const l = lines[i].trim();
			if (!l || l.startsWith("#")) continue;
			if (/^loop_/i.test(l)) {
				const heads = [];
				while (i + 1 < lines.length && lines[i + 1].trim().startsWith("_")) heads.push(lines[++i].trim().split(/\s+/)[0].toLowerCase());
				const vals = [];
				while (i + 1 < lines.length) {
					const n = lines[i + 1].trim();
					if (/^(loop_|_|data_)/i.test(n)) break;
					i++;
					if (!n || n.startsWith("#") || n.startsWith(";")) continue;
					vals.push(...tokens(n));
				}
				const rows = [];
				for (let k = 0; k + heads.length <= vals.length; k += heads.length) rows.push(vals.slice(k, k + heads.length));
				loops.push({
					heads,
					rows
				});
			} else if (l.startsWith("_")) {
				var _v;
				const t = tokens(l);
				let v = t[1];
				if (v === void 0 && i + 1 < lines.length && !lines[i + 1].trim().startsWith("_")) v = tokens(lines[++i])[0];
				tags.set(t[0].toLowerCase(), (_v = v) !== null && _v !== void 0 ? _v : "");
			}
		}
		const g = (k, d) => {
			const v = num(tags.get(k));
			return Number.isFinite(v) ? v : d;
		};
		const a = g("_cell_length_a", 1);
		const cell = {
			a,
			b: g("_cell_length_b", a),
			c: g("_cell_length_c", a),
			alpha: g("_cell_angle_alpha", 90),
			beta: g("_cell_angle_beta", 90),
			gamma: g("_cell_angle_gamma", 90)
		};
		const sites = [];
		const ops = [];
		for (const L of loops) {
			const ix = (k) => L.heads.indexOf(k);
			const fx = ix("_atom_site_fract_x");
			if (fx >= 0) {
				const sym = ix("_atom_site_type_symbol"), lab = ix("_atom_site_label"), fy = ix("_atom_site_fract_y"), fz = ix("_atom_site_fract_z");
				for (const r of L.rows) {
					var _exec, _r$lab, _r$lab2;
					const m = (_exec = /^([A-Z][a-z]?)/.exec(sym >= 0 ? r[sym] : (_r$lab = r[lab]) !== null && _r$lab !== void 0 ? _r$lab : "")) !== null && _exec !== void 0 ? _exec : /^([a-zA-Z]{1,2})/.exec((_r$lab2 = r[lab]) !== null && _r$lab2 !== void 0 ? _r$lab2 : "");
					const f = [
						num(r[fx]),
						num(r[fy]),
						num(r[fz])
					];
					if (m && f.every(Number.isFinite)) sites.push([m[1].charAt(0).toUpperCase() + m[1].slice(1).toLowerCase(), f]);
				}
			}
			const op = [ix("_symmetry_equiv_pos_as_xyz"), ix("_space_group_symop_operation_xyz")].find((k) => k >= 0);
			if (op !== void 0) for (const r of L.rows) ops.push(r[op]);
		}
		return {
			cell,
			sites,
			ops
		};
	}
	function millerPolygon(hkl) {
		const n = hkl.trim().split(/[\s,]+/).map(Number);
		if (n.length !== 3 || !n.every(Number.isFinite) || n.every((x) => x === 0)) return [];
		const pts = [];
		const push = (p) => {
			if (!pts.some((q) => dist$1(p, q) < 1e-6)) pts.push(p);
		};
		const f = (p) => n[0] * p[0] + n[1] * p[1] + n[2] * p[2] - 1;
		for (const [P, Q] of cellEdges()) {
			const fp = f(P), fq = f(Q);
			if (Math.abs(fp) < 1e-9) push(P);
			if (Math.abs(fq) < 1e-9) push(Q);
			if (fp * fq < 0) {
				const t = fp / (fp - fq);
				push([
					0,
					1,
					2
				].map((k) => P[k] + t * (Q[k] - P[k])));
			}
		}
		if (pts.length < 3) return [];
		const c = [
			0,
			1,
			2
		].map((k) => pts.reduce((s, p) => s + p[k], 0) / pts.length);
		const u = sub(pts[0], c);
		const w = cross$1(n, u);
		return pts.sort((p, q) => Math.atan2(dot3$1(sub(p, c), w), dot3$1(sub(p, c), u)) - Math.atan2(dot3$1(sub(q, c), w), dot3$1(sub(q, c), u)));
	}
	const sub = (a, b) => [
		a[0] - b[0],
		a[1] - b[1],
		a[2] - b[2]
	];
	const dot3$1 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
	const cross$1 = (a, b) => [
		a[1] * b[2] - a[2] * b[1],
		a[2] * b[0] - a[0] * b[2],
		a[0] * b[1] - a[1] * b[0]
	];
	function cellEdges() {
		const E = [];
		const k = [0, 1];
		for (const y of k) for (const z of k) E.push([[
			0,
			y,
			z
		], [
			1,
			y,
			z
		]]);
		for (const x of k) for (const z of k) E.push([[
			x,
			0,
			z
		], [
			x,
			1,
			z
		]]);
		for (const x of k) for (const y of k) E.push([[
			x,
			y,
			0
		], [
			x,
			y,
			1
		]]);
		return E;
	}
	function crystalAtoms(d) {
		var _d$cif, _d$miller;
		let cell, basis, lattice;
		const cif = ((_d$cif = d.cif) === null || _d$cif === void 0 ? void 0 : _d$cif.trim()) ? parseCif(d.cif) : null;
		if (cif && cif.sites.length) {
			lattice = "cubic";
			cell = cif.cell;
			basis = symGen(cif.sites, cif.ops);
		} else {
			const [, lat, bs, a0, , ca] = crystalOf(d.structure);
			const a = Number(d.a) > 0 ? Number(d.a) : a0;
			lattice = lat;
			basis = bs;
			const hexa = lat === "hex" || lat === "hexcell";
			cell = {
				a,
				b: a,
				c: a * (ca !== null && ca !== void 0 ? ca : lat === "hex" ? 1.624 : 1),
				alpha: 90,
				beta: 90,
				gamma: hexa ? 120 : 90
			};
		}
		const cart = cellMatrix(cell);
		const atoms = [];
		const seen = /* @__PURE__ */ new Set();
		const add = (el, f) => {
			const k = f.map((x) => x.toFixed(3)).join(",") + el;
			if (seen.has(k)) return;
			seen.add(k);
			atoms.push({
				el,
				p: cart(f)
			});
		};
		const poly = ((_d$miller = d.miller) === null || _d$miller === void 0 ? void 0 : _d$miller.trim()) ? millerPolygon(d.miller).map(cart) : [];
		if (lattice === "hex") {
			const H = (x, y) => [
				x,
				y,
				0
			];
			const corners = [
				H(1, 0),
				H(1, 1),
				H(0, 1),
				H(-1, 0),
				H(-1, -1),
				H(0, -1)
			];
			for (const z of [0, 1]) {
				add(basis[0][0], [
					0,
					0,
					z
				]);
				for (const p of corners) add(basis[0][0], [
					p[0],
					p[1],
					z
				]);
			}
			for (const f of [
				[1 / 3, 2 / 3],
				[1 / 3, -1 / 3],
				[-2 / 3, -1 / 3]
			]) add(basis[1][0], [
				f[0],
				f[1],
				.5
			]);
			const edges = [];
			for (let i = 0; i < 6; i++) {
				const p = corners[i], q = corners[(i + 1) % 6];
				edges.push([cart([
					p[0],
					p[1],
					0
				]), cart([
					q[0],
					q[1],
					0
				])], [cart([
					p[0],
					p[1],
					1
				]), cart([
					q[0],
					q[1],
					1
				])], [cart([
					p[0],
					p[1],
					0
				]), cart([
					p[0],
					p[1],
					1
				])]);
			}
			return {
				atoms,
				edges,
				plane: poly
			};
		}
		for (const [el, f] of basis) {
			const opts = f.map((x) => Math.abs(x) < 1e-4 ? [0, 1] : [x]);
			for (const x of opts[0]) for (const y of opts[1]) for (const z of opts[2]) add(el, [
				x,
				y,
				z
			]);
		}
		return {
			atoms,
			edges: cellEdges().map(([p, q]) => [cart(p), cart(q)]),
			plane: poly
		};
	}
	function crystalBonds(atoms) {
		const one = new Set(atoms.map((x) => x.el)).size === 1;
		let min = Infinity;
		for (let i = 0; i < atoms.length; i++) for (let j = i + 1; j < atoms.length; j++) {
			if (!one && atoms[i].el === atoms[j].el) continue;
			min = Math.min(min, dist$1(atoms[i].p, atoms[j].p));
		}
		const out = [];
		for (let i = 0; i < atoms.length; i++) for (let j = i + 1; j < atoms.length; j++) {
			if (!one && atoms[i].el === atoms[j].el) continue;
			if (dist$1(atoms[i].p, atoms[j].p) < min * 1.05) out.push([i, j]);
		}
		return out;
	}
	function project$1(theta, phi) {
		const t = theta * Math.PI / 180, p = phi * Math.PI / 180;
		const ex = [
			Math.cos(p),
			Math.sin(p),
			0
		], ey = [
			-Math.cos(t) * Math.sin(p),
			Math.cos(t) * Math.cos(p),
			Math.sin(t)
		];
		const view = [
			Math.sin(p) * Math.sin(t),
			-Math.cos(p) * Math.sin(t),
			Math.cos(t)
		];
		const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
		return {
			P: (v) => [dot(v, ex), dot(v, ey)],
			depth: (v) => dot(v, view)
		};
	}
	const mix$1 = (hexc, w, to = "FFFFFF") => {
		const a = parseInt(hexc, 16), b = parseInt(to, 16);
		const ch = (s) => Math.round((a >> s & 255) * (1 - w) + (b >> s & 255) * w);
		return [
			16,
			8,
			0
		].map((s) => ch(s).toString(16).padStart(2, "0")).join("").toUpperCase();
	};
	const lightness = (hex) => {
		const v = parseInt(hex, 16);
		return (.299 * (v >> 16 & 255) + .587 * (v >> 8 & 255) + .114 * (v & 255)) / 255;
	};
	function elementColours(atoms, mono) {
		if (!mono) return (el) => elem(el)[0];
		const els = [...new Set(atoms.map((a) => a.el))].sort((a, b) => lightness(elem(b)[0]) - lightness(elem(a)[0]));
		const grey = new Map(els.map((el, i) => {
			const l = els.length === 1 ? .6 : .97 - .75 * (i / (els.length - 1));
			const h = Math.round(l * 255).toString(16).padStart(2, "0").toUpperCase();
			return [el, h + h + h];
		}));
		return (el) => {
			var _grey$get;
			return (_grey$get = grey.get(el)) !== null && _grey$get !== void 0 ? _grey$get : "888888";
		};
	}
	const drawnRadius = (el, style) => {
		const r = elem(el)[1];
		return style === "spacefill" ? r * 1.35 + .35 : style === "sticks" ? .12 : style === "wireframe" ? .06 : r * .38 + .12;
	};
	function scene(atoms, bonds, edges, o, plane = []) {
		const colorOf = elementColours(atoms, !!o.mono);
		const { P, depth } = project$1(Number(o.theta) || 0, Number(o.phi) || 0);
		if (!atoms.length) return {
			w: 4,
			h: 1,
			shapes: [{
				t: "text",
				x: 2,
				y: .5,
				s: "No atoms: element x y z, a line each",
				size: 8,
				color: "888888"
			}]
		};
		const mid = [
			0,
			1,
			2
		].map((k) => atoms.reduce((s, a) => s + a.p[k], 0) / atoms.length);
		const rel = (v) => [
			v[0] - mid[0],
			v[1] - mid[1],
			v[2] - mid[2]
		];
		const pts = atoms.map((a) => P(rel(a.p)));
		const rad = atoms.map((a) => drawnRadius(a.el, o.style));
		let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
		pts.forEach(([x, y], i) => {
			x0 = Math.min(x0, x - rad[i]);
			x1 = Math.max(x1, x + rad[i]);
			y0 = Math.min(y0, y - rad[i]);
			y1 = Math.max(y1, y + rad[i]);
		});
		for (const [a, b] of edges) for (const v of [a, b]) {
			const [x, y] = P(rel(v));
			x0 = Math.min(x0, x);
			x1 = Math.max(x1, x);
			y0 = Math.min(y0, y);
			y1 = Math.max(y1, y);
		}
		const W = Math.max(2, Math.min(16, Number(o.size) || 7));
		const s = W / Math.max(1e-6, x1 - x0, (y1 - y0) * .9);
		const legendH = o.legend ? .8 : 0;
		const X = (x) => (x - x0) * s, Y = (y) => (y - y0) * s + legendH;
		const items = [];
		const pt = 28.35;
		for (const [a, b] of edges) {
			const [ax, ay] = P(rel(a)), [bx, by] = P(rel(b));
			items.push({
				z: Math.min(depth(rel(a)), depth(rel(b))) - 100,
				shapes: [{
					t: "line",
					pts: [[X(ax), Y(ay)], [X(bx), Y(by)]],
					stroke: "777777",
					lw: .6
				}]
			});
		}
		if (plane.length >= 3) {
			var _o$color;
			const col = o.mono ? "555555" : /^[0-9A-Fa-f]{6}$/.test((_o$color = o.color) !== null && _o$color !== void 0 ? _o$color : "") ? o.color.toUpperCase() : "1F6FB5";
			const zc = plane.reduce((t, v) => t + depth(rel(v)), 0) / plane.length;
			items.push({
				z: zc,
				shapes: [{
					t: "poly",
					pts: plane.map((v) => {
						const [x, y] = P(rel(v));
						return [X(x), Y(y)];
					}),
					fill: mix$1(col, .72),
					stroke: col,
					lw: .6
				}]
			});
		}
		const wire = o.style === "wireframe";
		const stick = wire ? 2 : (o.style === "sticks" ? .12 : .09) * s * pt * 2;
		const tube = (ax, ay, bx, by, c) => {
			const L = Math.hypot(bx - ax, by - ay) || 1;
			let nx = -(by - ay) / L, ny = (bx - ax) / L;
			if (nx - ny > 0) {
				nx = -nx;
				ny = -ny;
			}
			const w = stick / pt;
			const layer = (k, off, col) => ({
				t: "line",
				pts: [[ax + nx * w * off, ay + ny * w * off], [bx + nx * w * off, by + ny * w * off]],
				stroke: col,
				lw: stick * k
			});
			return [
				{
					t: "line",
					pts: [[ax, ay], [bx, by]],
					stroke: mix$1(c, .6, "000000"),
					lw: stick + .5
				},
				layer(1, 0, mix$1(c, .25, "000000")),
				layer(.8, .06, c),
				layer(.55, .12, mix$1(c, .25)),
				layer(.32, .17, mix$1(c, .5)),
				layer(.12, .2, mix$1(c, .8))
			];
		};
		for (const [i, j] of bonds) {
			if (o.style === "spacefill") break;
			const z = (depth(rel(atoms[i].p)) + depth(rel(atoms[j].p))) / 2;
			const [ax, ay] = pts[i], [bx, by] = pts[j];
			const mx = (ax + bx) / 2, my = (ay + by) / 2;
			const half = (x, y, el) => wire ? [{
				t: "line",
				pts: [[X(x), Y(y)], [X(mx), Y(my)]],
				stroke: lightness(colorOf(el)) > .85 ? "B4B4B4" : colorOf(el),
				lw: stick
			}] : tube(X(x), Y(y), X(mx), Y(my), colorOf(el) === "FFFFFF" ? "E8E8E8" : colorOf(el));
			items.push({
				z,
				shapes: [...half(ax, ay, atoms[i].el), ...half(bx, by, atoms[j].el)]
			});
		}
		const bonded = new Set(bonds.flat());
		atoms.forEach((a, i) => {
			const c = colorOf(a.el);
			const x = X(pts[i][0]), y = Y(pts[i][1]), r = rad[i] * s;
			if (wire) {
				const ink = lightness(c) > .85 ? "8C8C8C" : c;
				const sh = [];
				if (!bonded.has(i)) sh.push({
					t: "circle",
					x,
					y,
					r: Math.max(r, .05),
					fill: ink
				});
				if (o.labels) sh.push({
					t: "circle",
					x,
					y,
					r: .2,
					fill: "FFFFFF"
				}, {
					t: "text",
					x,
					y,
					s: a.el,
					size: 10,
					bold: true,
					color: lightness(ink) > .6 ? "555555" : ink
				});
				items.push({
					z: depth(rel(a.p)) + .01,
					shapes: sh
				});
				return;
			}
			const shapes = [{
				t: "circle",
				x,
				y,
				r,
				fill: c,
				stroke: mix$1(c, .6, "000000"),
				lw: .3,
				ball: true
			}];
			if (o.labels && r > .12) shapes.push({
				t: "text",
				x,
				y,
				s: a.el,
				size: Math.max(5, Math.min(10, r * 14)),
				bold: true,
				color: (o.mono ? lightness(c) > .55 : [
					"FFFFFF",
					"FFC832",
					"F0C8A0",
					"90E050",
					"1FF01F",
					"D9FFFF",
					"8AFF00",
					"3DFF00",
					"FFD123",
					"C0C0C0",
					"BFC2C7"
				].includes(c)) ? "222222" : "FFFFFF"
			});
			items.push({
				z: depth(rel(a.p)),
				shapes
			});
		});
		items.sort((p, q) => p.z - q.z);
		const shapes = items.flatMap((it) => it.shapes);
		if (o.legend) {
			const els = [...new Set(atoms.map((a) => a.el))];
			let x = .2;
			for (const el of els) {
				const c = colorOf(el);
				shapes.push({
					t: "circle",
					x: x + .18,
					y: .35,
					r: .16,
					fill: c,
					stroke: mix$1(c, .6, "000000"),
					lw: .3,
					ball: true
				}, {
					t: "text",
					x: x + .45,
					y: .35,
					s: el,
					size: 8,
					color: "333333",
					anchor: "west"
				});
				x += .55 + el.length * .18 + .4;
			}
		}
		return {
			w: W,
			h: (y1 - y0) * s + legendH,
			shapes
		};
	}
	function moleculeAtoms(d) {
		return parseXyz(d.xyz);
	}
	function moleculeDrawing(d) {
		const atoms = moleculeAtoms(d);
		return scene(atoms, bondsOf(atoms), [], d);
	}
	function crystalDrawing(d) {
		const { atoms, edges, plane } = crystalAtoms(d);
		return scene(atoms, d.bonds ? crystalBonds(atoms) : [], edges, d, plane);
	}
	const MOLECULE_DEFAULT = {
		name: "Ethanol",
		xyz: MOLECULES.find((m) => m[0] === "Ethanol")[1],
		style: "ballstick",
		theta: 65,
		phi: 20,
		size: 6,
		labels: false,
		legend: true,
		color: "1F6FB5"
	};
	const CRYSTAL_DEFAULT = {
		structure: "Rock salt (NaCl)",
		a: 5.64,
		style: "ballstick",
		bonds: true,
		theta: 70,
		phi: 25,
		size: 6,
		labels: false,
		legend: true,
		color: "1F6FB5"
	};
	// src/core/fancy.ts
	const FANCY_KINDS = [
		"wordart",
		"ornament",
		"dirtree",
		"sheet",
		"barcode",
		"mindmap",
		"tree",
		"annoteq",
		"construct",
		"solid3d",
		"umlclass",
		"sequence",
		"chess",
		"animals",
		"molecule3d",
		"crystal"
	];
	const FANCY_NAMES = {
		wordart: "Text Effects",
		ornament: "Ornament",
		dirtree: "Folder Tree",
		sheet: "Spreadsheet",
		barcode: "Barcode",
		mindmap: "Mind Map",
		tree: "Tree Diagram",
		annoteq: "Annotated Equation",
		construct: "Compass Construction",
		solid3d: "3D Shapes",
		umlclass: "UML Class Diagram",
		sequence: "Sequence Diagram",
		chess: "Chess Board",
		animals: "Cute",
		molecule3d: "3D Molecule",
		crystal: "Unit Cell"
	};
	const FANCY_DEFAULTS = {
		wordart: {
			text: "Summer Festival",
			style: "shadow",
			font: "sans",
			bold: true,
			italic: false,
			size: 36,
			color: "1F6FB5",
			color2: "C62828",
			align: "center"
		},
		ornament: {
			style: "divider",
			design: 88,
			width: 8,
			corner: 63,
			text: "You are invited\nto our garden party\nSaturday 14 June, 3 pm",
			color: "1F6FB5"
		},
		dirtree: {
			color: "1F6FB5",
			tree: "thesis/\n  main.tex -- the whole thesis\n  chapters/\n    introduction.tex\n    results.tex\n  figures/\n    plot.pdf\n  references.bib"
		},
		sheet: {
			title: "Lab supplies",
			header: true,
			decimals: 2,
			color: "1F6FB5",
			rows: [
				[
					"Item",
					"Qty",
					"Unit price",
					"Cost"
				],
				[
					"Beakers",
					"12",
					"2.40",
					"=B2*C2"
				],
				[
					"Pipettes",
					"30",
					"0.85",
					"=B3*C3"
				],
				[
					"Gloves (box)",
					"4",
					"7.99",
					"=B4*C4"
				],
				[
					"Total",
					"=SUM(B2:B4)",
					"",
					"=SUM(D2:D4)"
				]
			]
		},
		barcode: {
			kind: "isbn",
			code: "978-3-16-148410-0",
			height: 15,
			caption: "",
			align: "center"
		},
		mindmap: {
			color: "1F6FB5",
			text: "Thesis\n- Literature\n-- Reviews\n-- Key papers\n- Methods\n-- Synthesis\n-- XPS\n-- Modelling\n- Results\n-- Figures\n-- Tables\n- Writing\n-- Draft\n-- Proofread"
		},
		tree: {
			style: "top",
			color: "1F6FB5",
			text: "Sentence\n  Noun phrase\n    The\n    cat\n  Verb phrase\n    sat\n    on the mat"
		},
		annoteq: {
			id: "",
			color: "1F6FB5",
			rows: [
				[
					"E",
					"energy",
					"above"
				],
				[
					"=",
					"",
					""
				],
				[
					"m",
					"mass",
					"below"
				],
				[
					"c^2",
					"speed of light, squared",
					"above"
				]
			]
		},
		construct: {
			kind: "perpbisector",
			arcs: true,
			labels: true,
			color: "1F6FB5"
		},
		molecule3d: _objectSpread2({}, MOLECULE_DEFAULT),
		crystal: _objectSpread2({}, CRYSTAL_DEFAULT),
		solid3d: {
			shape: "cuboid",
			a: 4,
			b: 3,
			c: 2,
			theta: 70,
			phi: 120,
			labels: true,
			hidden: true,
			axes: false,
			color: "1F6FB5"
		},
		umlclass: {
			color: "1F6FB5",
			rows: [
				[
					"Shape",
					"name: String",
					"area(): float; draw()"
				],
				[
					"Circle",
					"radius: float",
					"area(): float"
				],
				[
					"Rectangle",
					"width: float; height: float",
					"area(): float"
				],
				[
					"Canvas",
					"shapes: List",
					"add(s: Shape)"
				]
			],
			links: [
				[
					"Circle",
					"Shape",
					"inherits",
					""
				],
				[
					"Rectangle",
					"Shape",
					"inherits",
					""
				],
				[
					"Canvas",
					"Shape",
					"aggregation",
					"holds"
				]
			]
		},
		sequence: {
			participants: "User, Browser, Server",
			color: "1F6FB5",
			rows: [
				[
					"User",
					"Browser",
					"click Save",
					"call"
				],
				[
					"Browser",
					"Server",
					"POST /save",
					"call"
				],
				[
					"Server",
					"Server",
					"write file",
					"self"
				],
				[
					"Server",
					"Browser",
					"200 OK",
					"return"
				],
				[
					"Browser",
					"User",
					"Saved",
					"return"
				]
			]
		},
		chess: {
			fen: "",
			moves: "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6",
			flip: false,
			coords: true,
			highlight: true,
			size: 6,
			caption: "The Ruy Lopez, after 3...a6"
		},
		animals: {
			animals: "bear, duck, penguin, owl",
			size: 2.5,
			caption: ""
		}
	};
	const hex$2 = (c) => (/^#?[0-9a-fA-F]{6}$/.test(c !== null && c !== void 0 ? c : "") ? c.replace("#", "") : "1F6FB5").toUpperCase();
	const INK$2 = "333333";
	const GREY$1 = "888888";
	const PT = 1 / 28.4528;
	const f = (n) => String(Math.round(n * 1e3) / 1e3);
	const text$1 = (x, y, s, o = {}) => _objectSpread2({
		t: "text",
		x,
		y,
		s,
		size: 9.5,
		color: INK$2
	}, o);
	const textWidth$1 = (s, pt = 10, bold = false) => [...s].length * pt * PT * (bold ? .56 : .5);
	const lines$1 = (s) => (s !== null && s !== void 0 ? s : "").split("\n").map((l) => l.replace(/\s+$/, "")).filter((l) => l.trim());
	function wrap$1(s, n) {
		const out = [];
		let cur = "";
		for (const w of s.split(/\s+/).filter(Boolean)) if (cur && (cur + " " + w).length > n) {
			out.push(cur);
			cur = w;
		} else cur = cur ? cur + " " + w : w;
		if (cur) out.push(cur);
		return out.length ? out : [""];
	}
	function tint(c, t) {
		const h = hex$2(c);
		return [
			0,
			2,
			4
		].map((i) => Math.round(255 - (255 - parseInt(h.slice(i, i + 2), 16)) * t).toString(16).padStart(2, "0")).join("").toUpperCase();
	}
	function mix(a, b, t) {
		const A = hex$2(a), B = hex$2(b);
		return [
			0,
			2,
			4
		].map((i) => Math.round(parseInt(A.slice(i, i + 2), 16) * (1 - t) + parseInt(B.slice(i, i + 2), 16) * t).toString(16).padStart(2, "0")).join("").toUpperCase();
	}
	const PALETTE = [
		"1F6FB5",
		"2E7D32",
		"E65100",
		"6A1B9A",
		"C62828",
		"00838F",
		"AD1457",
		"558B2F"
	];
	const centred = (tikz) => `\\par\\medskip\\noindent\\begin{center}\n${tikz}\n\\end{center}`;
	const ALIGN = {
		center: ["\\begin{center}", "\\end{center}"],
		left: ["\\par\\noindent", "\\par"],
		right: ["\\begin{flushright}", "\\end{flushright}"]
	};
	function outline(s) {
		return lines$1(s).map((l) => {
			const m = /^([ \t]*)(.*)$/.exec(l);
			return [Math.floor(m[1].replace(/\t/g, "  ").length / 2), m[2].trim()];
		});
	}
	function wordArtFont(d) {
		const s = Math.max(8, Math.min(96, Number(d.size) || 36));
		return `\\fontsize{${f(s)}}{${f(s * 1.2)}}\\selectfont${d.font === "sans" ? "\\sffamily" : "\\rmfamily"}${d.bold ? "\\bfseries" : ""}${d.italic ? "\\itshape" : ""}`;
	}
	const wordArtText = (d) => {
		var _d$text;
		return ((_d$text = d.text) !== null && _d$text !== void 0 ? _d$text : "").replace(/\s+/g, " ").trim() || " ";
	};
	const gradientColors = (d) => {
		const cs = [...wordArtText(d)];
		return cs.map((_, i) => mix(d.color, d.color2, cs.length > 1 ? i / (cs.length - 1) : 0));
	};
	const arcRadius = (d) => Math.max(2, textWidth$1(wordArtText(d), d.size, d.bold) / (Math.PI * .7));
	function wordArtLatex(d) {
		var _ALIGN$d$align;
		const C = hex$2(d.color), T = wordArtText(d), F = wordArtFont(d);
		const defs = `\\definecolor{kWA}{HTML}{${C}}\\definecolor{kWAb}{HTML}{${hex$2(d.color2)}}`;
		let body;
		switch (d.style) {
			case "outline":
				body = `{${F}\\contourlength{1.3pt}\\contour{kWA}{\\textcolor{white}{${texText(T)}}}}`;
				break;
			case "glow":
				body = `{${F}\\definecolor{kWAg}{HTML}{${tint(C, .3)}}\\contourlength{3pt}\\contour{kWAg}{\\textcolor{kWA}{${texText(T)}}}}`;
				break;
			case "shadow":
				body = `{${F}\\definecolor{kWAs}{HTML}{${tint(INK$2, .45)}}\\shadowcolor{kWAs}\\shadowoffset{2pt}\\color{kWA}\\shadowtext{${texText(T)}}}`;
				break;
			case "gradient": {
				const cs = gradientColors(d);
				body = `{${F}${[...T].map((ch, i) => ch === " " ? " " : `\\textcolor[HTML]{${cs[i]}}{${texText(ch)}}`).join("")}}`;
				break;
			}
			case "arc": {
				const R = arcRadius(d);
				body = `\\begin{tikzpicture}\\path[decorate,decoration={text along path,text={|${F}\\color{kWA}|${texText(T.replace(/[{}|$\\]/g, ""))}},text align=center}] (${f(-R)},0) arc (180:0:${f(R)});\\end{tikzpicture}`;
				break;
			}
			default: body = `{${F}\\color{kWA}${texText(T)}}`;
		}
		const [a, b] = (_ALIGN$d$align = ALIGN[d.align]) !== null && _ALIGN$d$align !== void 0 ? _ALIGN$d$align : ALIGN.center;
		return `\\begingroup${defs}${a}\n${body}\n${b}\\endgroup`;
	}
	function wordArtDrawing(d) {
		const T = wordArtText(d), size = Math.max(8, Math.min(96, Number(d.size) || 36));
		const w = textWidth$1(T, size, d.bold) * 1.08, h = size * 1.25 * PT;
		const base = {
			pt: size,
			font: d.font,
			bold: d.bold,
			italic: d.italic
		};
		if (d.style === "arc") {
			const R = arcRadius(d);
			return {
				w: 2 * R + h,
				h: R + h,
				shapes: [text$1(R + h / 2, h * .3, T, _objectSpread2(_objectSpread2({}, base), {}, {
					color: hex$2(d.color),
					fx: { arc: R }
				}))]
			};
		}
		const W = Math.max(w, 1);
		const x = d.align === "left" ? 0 : d.align === "right" ? W : W / 2;
		const anchor = d.align === "left" ? "west" : d.align === "right" ? "east" : "center";
		const t = (o) => text$1(x, h / 2, T, _objectSpread2(_objectSpread2({}, base), {}, { anchor }, o));
		switch (d.style) {
			case "outline": return {
				w: W,
				h,
				shapes: [t({
					color: "FFFFFF",
					fx: { outline: hex$2(d.color) }
				})]
			};
			case "glow": return {
				w: W,
				h,
				shapes: [t({
					color: hex$2(d.color),
					fx: {
						outline: tint(d.color, .3),
						outlineW: 6
					}
				})]
			};
			case "shadow": return {
				w: W,
				h,
				shapes: [t({
					color: hex$2(d.color),
					fx: { shadow: tint(INK$2, .45) }
				})]
			};
			case "gradient": return {
				w: W,
				h,
				shapes: [t({
					color: hex$2(d.color),
					fx: { colors: gradientColors(d) }
				})]
			};
			default: return {
				w: W,
				h,
				shapes: [t({ color: hex$2(d.color) })]
			};
		}
	}
	const ORNAMENT_DIVIDERS = [
		[88, "Fine line, swelling in the middle"],
		[84, "Thin line, a dot in the middle"],
		[87, "Line with a leafy centre"],
		[89, "Long hairline"],
		[82, "Line with a small knot"],
		[81, "Line with a lozenge"],
		[85, "Plain hairline"],
		[86, "Line with a twist"],
		[83, "Line with a jewel"],
		[80, "Pointed spindle"],
		[73, "Long swash"],
		[74, "Swash lines"],
		[75, "Swirling waves"],
		[76, "Flowing double waves"],
		[72, "Curls joined"],
		[71, "Chain of curls"],
		[50, "Knot with dotted ends"],
		[51, "Knot with dotted ends, mirrored"],
		[46, "Fleur-de-lis on a long scroll"],
		[45, "Crown on a long scroll"],
		[49, "Small looped scroll"],
		[47, "Arched scroll"],
		[48, "Arched scroll, mirrored"],
		[43, "Curled leaf"],
		[44, "Curled leaf, mirrored"],
		[70, "Garland of flowers"],
		[64, "Band of flowers"],
		[60, "Spray of leaves"],
		[58, "Leaf rosette"],
		[59, "Scroll with a flower"],
		[57, "Feathered branch"],
		[69, "Swags and dots"],
		[15, "Scrolled arch"],
		[16, "Scrolled arch, mirrored"],
		[77, "Holly sprig"],
		[78, "Holly branch"],
		[79, "Holly and berries"],
		[3, "Leaf scroll"],
		[2, "Bold paisley"],
		[11, "Arrow flourish"],
		[14, "Arrow flourish, to the left"],
		[6, "Fleur-de-lis"],
		[97, "Swash to the right"],
		[98, "Swash with curls"],
		[99, "Calligraphic loops"],
		[101, "Wings"],
		[196, "Winged face"],
		[137, "Eagle with spread wings"],
		[165, "Cushion of curls"],
		[168, "Scrolled shelf"],
		[169, "Scrolled bracket"],
		[93, "Feather strokes"],
		[94, "Single feather"],
		[96, "Double curl"]
	].map((x) => x[0]);
	const ORNAMENT_CORNERS = [
		[63, "Leafy corner"],
		[41, "Scroll corner"],
		[39, "Knotwork corner"],
		[61, "Flourished corner"],
		[131, "Cherub corner"],
		[37, "Calligraphic corner"],
		[33, "Interlaced loops corner"],
		[35, "Star and swirl corner"],
		[55, "Curling vine corner"],
		[194, "Winged corner"]
	].map((x) => x[0]);
	const ORNAMENT_MOTIFS = [
		[6, "Fleur-de-lis"],
		[21, "Fleur-de-lis on its side"],
		[22, "Small dark fleuron"],
		[1, "Bold leaf"],
		[5, "Bold heart leaf"],
		[24, "Triskelion"],
		[25, "Heart fleuron"],
		[17, "Spade with fleurons"],
		[18, "Heart with fleurons"],
		[20, "Lily in a heart"],
		[19, "Flowering branch"],
		[8, "Rose"],
		[4, "Wheel"],
		[7, "Tile in a frame"],
		[12, "Snowflake"],
		[13, "Four-pointed star"],
		[23, "Ivy leaf"],
		[26, "Pendant"],
		[65, "Hanging lantern"],
		[117, "Rosette"],
		[118, "Daisy"],
		[130, "Looped heart"],
		[139, "Winged cherub"],
		[163, "Scales of justice"],
		[134, "Shield with stars"],
		[122, "Butterfly"],
		[123, "Owl"],
		[124, "Eagle"],
		[90, "Rooster"],
		[91, "Cow"],
		[107, "Elephant"],
		[104, "Leaping goat"],
		[190, "Songbird"],
		[127, "Sailing ship"],
		[173, "Harp"],
		[119, "Hand with a quill"],
		[183, "Swirl of feathers"]
	].map((x) => x[0]);
	const ornH = (n, w) => {
		var _ORNAMENT_SIZES$n;
		const s = (_ORNAMENT_SIZES$n = ORNAMENT_SIZES[n]) !== null && _ORNAMENT_SIZES$n !== void 0 ? _ORNAMENT_SIZES$n : [113.4, 30];
		return w * s[1] / s[0];
	};
	function frameLayout(d) {
		const W = Math.max(6, Math.min(16, Number(d.width) || 12)), C = Math.min(3, W / 4);
		const ls = lines$1(d.text);
		const sizes = ls.map((_, i) => i === 0 ? 17 : 11);
		const lh = sizes.map((s) => s * 1.6 * PT);
		const textH = lh.reduce((a, b) => a + b, 0);
		const H = Math.max(2 * C * .9, textH + 2 * C * .75);
		let y = H / 2 + textH / 2;
		return {
			W,
			H,
			C,
			rows: ls.map((l, i) => {
				y -= lh[i];
				return {
					s: l,
					pt: sizes[i],
					y: y + lh[i] / 2
				};
			})
		};
	}
	function ornamentLatex(d) {
		const col = `\\definecolor{kOR}{HTML}{${hex$2(d.color)}}`;
		if (d.style === "motif") {
			var _d$motif;
			const n = ORNAMENT_MOTIFS.includes((_d$motif = d.motif) !== null && _d$motif !== void 0 ? _d$motif : 0) ? d.motif : 21;
			return `\\begingroup${col}\\begin{center}\\pgfornament[width=${f(Math.max(.5, Math.min(16, Number(d.width) || 3)))}cm,color=kOR]{${n}}\\end{center}\\endgroup`;
		}
		if (d.style === "divider") {
			const n = ORNAMENT_DIVIDERS.includes(d.design) ? d.design : 88;
			return `\\begingroup${col}\\begin{center}\\pgfornament[width=${f(Math.max(1, Math.min(16, Number(d.width) || 8)))}cm,color=kOR]{${n}}\\end{center}\\endgroup`;
		}
		const n = ORNAMENT_CORNERS.includes(d.corner) ? d.corner : 63;
		const { W, H, C, rows } = frameLayout(d);
		const orn = (sym) => `\\pgfornament[width=${f(C)}cm,color=kOR${sym ? `,symmetry=${sym}` : ""}]{${n}}`;
		return `\\begingroup${col}\\begin{center}\\begin{tikzpicture}\n\\useasboundingbox (0,0) rectangle (${f(W)},${f(H)});\n\\node[anchor=north west,inner sep=0pt] at (0,${f(H)}) {${orn("")}};\n\\node[anchor=north east,inner sep=0pt] at (${f(W)},${f(H)}) {${orn("v")}};\n\\node[anchor=south west,inner sep=0pt] at (0,0) {${orn("h")}};\n\\node[anchor=south east,inner sep=0pt] at (${f(W)},0) {${orn("c")}};\n` + rows.map((r, i) => `\\node[inner sep=0pt,font=\\fontsize{${r.pt}}{${f(r.pt * 1.2)}}\\selectfont${i === 0 ? "\\bfseries\\color{kOR}" : ""}] at (${f(W / 2)},${f(r.y)}) {${texText(r.s)}};`).join("\n") + "\n\\end{tikzpicture}\\end{center}\\endgroup";
	}
	function ornamentDrawing(d) {
		const C = hex$2(d.color);
		if (d.style === "motif") {
			var _d$motif2;
			const n = ORNAMENT_MOTIFS.includes((_d$motif2 = d.motif) !== null && _d$motif2 !== void 0 ? _d$motif2 : 0) ? d.motif : 21;
			const w = Math.max(.5, Math.min(16, Number(d.width) || 3)), h = ornH(n, w);
			return {
				w,
				h,
				shapes: [{
					t: "image",
					x: 0,
					y: 0,
					w,
					h,
					href: `ornaments/${n}.svg`,
					tint: C
				}]
			};
		}
		if (d.style === "divider") {
			const n = ORNAMENT_DIVIDERS.includes(d.design) ? d.design : 88;
			const w = Math.max(1, Math.min(16, Number(d.width) || 8)), h = ornH(n, w);
			return {
				w,
				h,
				shapes: [{
					t: "image",
					x: 0,
					y: 0,
					w,
					h,
					href: `ornaments/${n}.svg`,
					tint: C
				}]
			};
		}
		const n = ORNAMENT_CORNERS.includes(d.corner) ? d.corner : 63;
		const { W, H, C: c, rows } = frameLayout(d);
		const h = ornH(n, c);
		const img = (x, y, flipX, flipY) => ({
			t: "image",
			x,
			y,
			w: c,
			h,
			href: `ornaments/${n}.svg`,
			tint: C,
			flipX,
			flipY
		});
		return {
			w: W,
			h: H,
			shapes: [
				img(0, H - h, false, false),
				img(W - c, H - h, true, false),
				img(0, 0, false, true),
				img(W - c, 0, true, true),
				...rows.map((r, i) => text$1(W / 2, r.y, r.s, {
					pt: r.pt,
					bold: i === 0,
					color: i === 0 ? C : "000000"
				}))
			]
		};
	}
	const DT = {
		em: 10 * PT,
		skip: 13 * PT,
		offset: .2,
		width: 1,
		sep: .2
	};
	function dirItems(d) {
		const items = outline(d.tree);
		const min = Math.min(...items.map((i) => i[0]), 0);
		return items.map(([lv, s]) => {
			const [name, comment] = s.split(/\s+--\s+/);
			return {
				level: lv - min + 1,
				name: name.trim(),
				comment: (comment !== null && comment !== void 0 ? comment : "").trim()
			};
		});
	}
	function dirTreeLatex(d) {
		const items = dirItems(d);
		let prev = 0;
		const body = items.map((it) => {
			const lv = Math.min(it.level, prev + 1);
			prev = lv;
			return `.${lv} ${it.name.endsWith("/") ? `\\textbf{${texText(it.name)}}` : texText(it.name)}${it.comment ? `\\quad{\\color{kDTc}\\itshape ${texText(it.comment)}}` : ""}.`;
		});
		return `\\begingroup\\definecolor{kDTc}{HTML}{${GREY$1}}\\fontsize{10}{13}\\selectfont\\renewcommand*\\DTstyle{\\sffamily}\\setlength{\\DTbaselineskip}{13pt}\n\\par\\medskip\\dirtree{%\n${body.join("\n")}\n}\\par\\medskip\\endgroup`;
	}
	function dirTreeDrawing(d) {
		const items = dirItems(d);
		const all = (DT.offset + DT.width + DT.sep) * DT.em;
		const H = items.length * DT.skip + .15;
		const shapes = [];
		let prev = 0;
		const levels = items.map((it) => prev = Math.min(it.level, prev + 1));
		const yOf = (i) => H - (i + .5) * DT.skip - .05;
		let W = 1;
		items.forEach((it, i) => {
			const lv = levels[i], y = yOf(i);
			const x = (lv - 1) * all;
			if (lv > 1) {
				const x0 = (lv - 2) * all + DT.offset * DT.em;
				shapes.push({
					t: "line",
					pts: [[x0, y], [x0 + DT.width * DT.em, y]],
					stroke: "000000",
					lw: .4
				});
				let p = i - 1;
				while (p >= 0 && levels[p] >= lv) p--;
				if (p >= 0) shapes.push({
					t: "line",
					pts: [[x0, yOf(p) - .25 * DT.skip], [x0, y]],
					stroke: "000000",
					lw: .4
				});
			}
			const nameX = lv > 1 ? x : 0;
			const bold = it.name.endsWith("/");
			shapes.push(text$1(nameX, y, it.name, {
				anchor: "west",
				pt: 10,
				font: "sans",
				bold,
				color: "000000"
			}));
			let end = nameX + textWidth$1(it.name, 10, bold);
			if (it.comment) {
				shapes.push(text$1(end + .35, y, it.comment, {
					anchor: "west",
					pt: 10,
					italic: true,
					color: GREY$1
				}));
				end += .35 + textWidth$1(it.comment);
			}
			W = Math.max(W, end + .2);
		});
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function cellKind(raw) {
		const s = (raw !== null && raw !== void 0 ? raw : "").trim();
		if (!s) return { kind: "empty" };
		if (s.startsWith("=")) return {
			kind: "formula",
			f: s.slice(1)
		};
		if (/^-?\d+(\.\d+)?$/.test(s)) return {
			kind: "num",
			v: Number(s)
		};
		return {
			kind: "text",
			s
		};
	}
	const colIndex = (c) => c.toUpperCase().charCodeAt(0) - 65;
	const REF = /\b([A-Za-z])(\d{1,3})\b/g;
	function rangeCells(a, b) {
		const [c0, r0] = [colIndex(a[0]), Number(a.slice(1))], [c1, r1] = [colIndex(b[0]), Number(b.slice(1))];
		const out = [];
		for (let r = Math.min(r0, r1); r <= Math.max(r0, r1); r++) for (let c = Math.min(c0, c1); c <= Math.max(c0, c1); c++) out.push(String.fromCharCode(65 + c) + r);
		return out;
	}
	function expandRanges(fm) {
		return fm.replace(/\b(SUM|AVERAGE|MIN|MAX)\s*\(\s*([A-Za-z]\d{1,3})\s*:\s*([A-Za-z]\d{1,3})\s*\)/gi, (_m, fn, a, b) => {
			const cells = rangeCells(a.toUpperCase(), b.toUpperCase());
			const F = fn.toUpperCase();
			if (F === "SUM") return `(${cells.join("+")})`;
			if (F === "AVERAGE") return `((${cells.join("+")})/${cells.length})`;
			return `${F.toLowerCase()}(${cells.join(",")})`;
		});
	}
	function sheetFormula(fm) {
		return expandRanges(fm).replace(/;/g, ",").replace(/\bROUND\b|\bABS\b|\bSQRT\b|\bMIN\b|\bMAX\b/gi, (m) => m.toLowerCase()).replace(REF, (_m, c, r) => c.toLowerCase() + r);
	}
	function evalFormula(fm, value) {
		const src = sheetFormula(fm);
		let i = 0;
		const peek = () => {
			while (src[i] === " ") i++;
			return src[i];
		};
		const num = () => {
			const c = peek();
			if (c === "(") {
				i++;
				const v = expr();
				peek();
				i++;
				return v;
			}
			if (c === "-") {
				i++;
				return -factor();
			}
			if (c === "+") {
				i++;
				return factor();
			}
			const m = /^(\d+(?:\.\d+)?)/.exec(src.slice(i));
			if (m) {
				i += m[1].length;
				return Number(m[1]);
			}
			const w = /^([a-z]+)(\d*)/.exec(src.slice(i));
			if (!w) throw new Error("bad formula");
			i += w[0].length;
			if (w[2]) return value(w[1].toUpperCase() + w[2]);
			peek();
			i++;
			const args = [];
			if (peek() !== ")") {
				args.push(expr());
				while (peek() === ",") {
					i++;
					args.push(expr());
				}
			}
			peek();
			i++;
			switch (w[1]) {
				case "min": return Math.min(...args);
				case "max": return Math.max(...args);
				case "abs": return Math.abs(args[0]);
				case "sqrt": return Math.sqrt(args[0]);
				case "round": {
					var _args$;
					const k = 10 ** ((_args$ = args[1]) !== null && _args$ !== void 0 ? _args$ : 0);
					return Math.round(args[0] * k) / k;
				}
				default: throw new Error(`unknown function ${w[1]}`);
			}
		};
		const factor = () => {
			const b = num();
			if (peek() === "^") {
				i++;
				return b ** factor();
			}
			return b;
		};
		const term = () => {
			let v = factor();
			for (;;) {
				const c = peek();
				if (c === "*") {
					i++;
					v *= factor();
				} else if (c === "/") {
					i++;
					v /= factor();
				} else return v;
			}
		};
		const expr = () => {
			let v = term();
			for (;;) {
				const c = peek();
				if (c === "+") {
					i++;
					v += term();
				} else if (c === "-") {
					i++;
					v -= term();
				} else return v;
			}
		};
		const v = expr();
		if (i < src.length && peek() !== void 0) throw new Error("bad formula");
		return v;
	}
	function sheetValues(d) {
		const rows = d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim()));
		const ncol = Math.min(6, Math.max(1, ...rows.map((r) => r.length)));
		const dp = Math.max(0, Math.min(6, Math.round(Number(d.decimals) || 0)));
		const cache = /* @__PURE__ */ new Map(), busy = /* @__PURE__ */ new Set();
		const value = (ref) => {
			var _rows$r$c, _rows$r;
			if (cache.has(ref)) return cache.get(ref);
			const c = colIndex(ref[0]), r = Number(ref.slice(1)) - 1;
			const k = cellKind((_rows$r$c = (_rows$r = rows[r]) === null || _rows$r === void 0 ? void 0 : _rows$r[c]) !== null && _rows$r$c !== void 0 ? _rows$r$c : "");
			if (busy.has(ref)) throw new Error("circular");
			busy.add(ref);
			let v = 0;
			if (k.kind === "num") v = k.v;
			else if (k.kind === "formula") {
				const x = evalFormula(k.f, value);
				v = Math.round(x * 10 ** dp) / 10 ** dp;
			}
			busy.delete(ref);
			cache.set(ref, v);
			return v;
		};
		return rows.map((r, ri) => Array.from({ length: ncol }, (_, ci) => {
			var _r$ci;
			const k = cellKind((_r$ci = r[ci]) !== null && _r$ci !== void 0 ? _r$ci : "");
			if (k.kind === "text") return k.s;
			if (k.kind === "empty") return "";
			try {
				return String(value(String.fromCharCode(65 + ci) + (ri + 1)));
			} catch (_unused) {
				return "#";
			}
		}));
	}
	function sheetCols(d) {
		const rows = d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim())).slice(d.header ? 1 : 0);
		const ncol = Math.min(6, Math.max(1, ...d.rows.map((r) => r.length)));
		return Array.from({ length: ncol }, (_, c) => {
			const ks = rows.map((r) => {
				var _r$c;
				return cellKind((_r$c = r[c]) !== null && _r$c !== void 0 ? _r$c : "").kind;
			}).filter((k) => k !== "empty");
			return ks.length && ks.filter((k) => k === "num" || k === "formula").length * 2 >= ks.length ? "r" : "l";
		});
	}
	function sheetTable(d) {
		const vals = sheetValues(d);
		const cols = sheetCols(d);
		return {
			title: d.title || void 0,
			cols: cols.map((a) => ({ align: a })),
			header: d.header ? vals[0] : void 0,
			rows: (d.header ? vals.slice(1) : vals).map((cells) => ({ cells })),
			color: hex$2(d.color)
		};
	}
	function sheetLatex(d) {
		const rows = d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim()));
		const cols = sheetCols(d);
		const dp = Math.max(0, Math.min(6, Math.round(Number(d.decimals) || 0)));
		const cell = (raw, head) => {
			const k = cellKind(raw);
			if (head || k.kind === "text") return `@${head ? `\\textbf{${texText(k.kind === "text" ? k.s : (raw !== null && raw !== void 0 ? raw : "").trim())}}` : texText(k.s)}`;
			if (k.kind === "empty") return "@";
			if (k.kind === "num") return String(k.v);
			return `round(${sheetFormula(k.f)},${dp})`;
		};
		const out = [`\\begingroup\\definecolor{kO}{HTML}{${hex$2(d.color)}}\\STmessage{false}\\par\\medskip\\noindent\\begin{minipage}{\\linewidth}`];
		if (d.title) out.push(`{\\large\\bfseries\\color{kO}${texText(d.title)}}\\par\\smallskip\\noindent`);
		out.push(`{\\small\\setlength{\\tabcolsep}{5pt}\\renewcommand{\\arraystretch}{1.15}\\begin{spreadtab}{{tabular}{${cols.join("")}}}`, "\\toprule");
		rows.forEach((r, i) => {
			const head = d.header && i === 0;
			out.push(`${head ? "\\rowcolor{kO!12}" : ""}${cols.map((_, c) => {
				var _r$c2;
				return cell((_r$c2 = r[c]) !== null && _r$c2 !== void 0 ? _r$c2 : "", head);
			}).join(" & ")} \\\\${head ? " \\midrule" : ""}`);
		});
		out.push("\\bottomrule", "\\end{spreadtab}}\\par", "\\end{minipage}\\par\\medskip\\endgroup");
		return out.join("\n");
	}
	function eanDigits(d) {
		var _d$code;
		let s = ((_d$code = d.code) !== null && _d$code !== void 0 ? _d$code : "").replace(/[^0-9Xx]/g, "");
		if (d.kind === "isbn" && s.length === 10) s = "978" + s.slice(0, 9);
		s = s.replace(/[Xx]/g, "").slice(0, 12).padEnd(12, "0");
		const sum = [...s].reduce((a, ch, i) => a + Number(ch) * (i % 2 ? 3 : 1), 0);
		return s + (10 - sum % 10) % 10;
	}
	const L_CODE = [
		"0001101",
		"0011001",
		"0010011",
		"0111101",
		"0100011",
		"0110001",
		"0101111",
		"0111011",
		"0110111",
		"0001011"
	];
	const G_CODE = L_CODE.map((c) => [...c].reverse().map((b) => b === "1" ? "0" : "1").join(""));
	const R_CODE = L_CODE.map((c) => [...c].map((b) => b === "1" ? "0" : "1").join(""));
	const PARITY = [
		"LLLLLL",
		"LLGLGG",
		"LLGGLG",
		"LLGGGL",
		"LGLLGG",
		"LGGLLG",
		"LGGGLL",
		"LGLGLG",
		"LGLGGL",
		"LGGLGL"
	];
	function eanModules(digits) {
		const p = PARITY[Number(digits[0])];
		let m = "202";
		for (let i = 1; i <= 6; i++) m += (p[i - 1] === "L" ? L_CODE : G_CODE)[Number(digits[i])];
		m += "02020";
		for (let i = 7; i <= 12; i++) m += R_CODE[Number(digits[i])];
		return m + "202";
	}
	const MOD = .033;
	function barcodeLatex(d) {
		var _d$code2, _ALIGN$d$align2;
		const ds = eanDigits(d);
		const h = Math.max(5, Math.min(40, Number(d.height) || 15));
		const cap = d.caption.trim() || (d.kind === "isbn" ? `ISBN ${((_d$code2 = d.code) !== null && _d$code2 !== void 0 ? _d$code2 : "").trim()}` : "");
		const [a, b] = (_ALIGN$d$align2 = ALIGN[d.align]) !== null && _ALIGN$d$align2 !== void 0 ? _ALIGN$d$align2 : ALIGN.center;
		return `${a}\n${`\\begin{tabular}{@{}c@{}}${cap ? `{\\sffamily\\footnotesize ${texText(cap)}}\\\\[1pt]` : ""}\\EANBarcode[module_width=0.33mm,module_height=${h}mm]{${ds}}\\end{tabular}`}\n${b}`;
	}
	function barcodeDrawing(d) {
		var _d$code3;
		const ds = eanDigits(d);
		const h = Math.max(5, Math.min(40, Number(d.height) || 15)) / 10;
		const cap = d.caption.trim() || (d.kind === "isbn" ? `ISBN ${((_d$code3 = d.code) !== null && _d$code3 !== void 0 ? _d$code3 : "").trim()}` : "");
		const x0 = 7 * MOD, digitH = .32, capH = cap ? .42 : 0;
		const W = 3.466, H = h + digitH + capH;
		const shapes = [];
		const m = eanModules(ds);
		for (let i = 0; i < m.length; i++) {
			if (m[i] === "0") continue;
			const long = m[i] === "2";
			shapes.push({
				t: "rect",
				x: x0 + i * MOD,
				y: long ? .16 : digitH,
				w: MOD,
				h: long ? h + .16 : h,
				fill: "000000"
			});
		}
		const dt = (x, s) => text$1(x, digitH / 2 - .02, s, {
			pt: 8.5,
			font: "sans",
			color: "000000"
		});
		shapes.push(dt(.11100000000000002, ds[0]), dt(1.0230000000000001, ds.slice(1, 7).split("").join(" ")), dt(2.574, ds.slice(7).split("").join(" ")));
		if (cap) shapes.push(text$1(W / 2, H - capH / 2, cap, {
			pt: 8,
			font: "sans",
			color: "000000"
		}));
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function mindLayout(d) {
		var _ls$;
		const ls = lines$1(d.text);
		const centre = ((_ls$ = ls[0]) !== null && _ls$ !== void 0 ? _ls$ : "Topic").replace(/^-+\s*/, "");
		const branches = [];
		for (const l of ls.slice(1)) {
			const m = /^\s*(-+)\s*(.*)$/.exec(l);
			const depth = m ? m[1].length : /^\s{2,}/.test(l) ? 2 : 1;
			const s = (m ? m[2] : l).trim();
			if (depth <= 1 || !branches.length) branches.push({
				s,
				ideas: []
			});
			else branches[branches.length - 1].ideas.push(s);
		}
		const bubbles = [{
			x: 0,
			y: 0,
			r: 1.55,
			s: centre,
			pt: 12,
			fill: hex$2(d.color),
			color: "FFFFFF",
			bold: true
		}];
		const bars = [];
		const n = Math.max(1, branches.length);
		branches.forEach((br, i) => {
			const C = i === 0 && hex$2(d.color) !== PALETTE[0] ? PALETTE[0] : PALETTE[(i + 1) % PALETTE.length];
			const a = (90 - i * 360 / n) * Math.PI / 180;
			const b = {
				x: 4.1 * Math.cos(a),
				y: 4.1 * Math.sin(a),
				r: 1.05,
				s: br.s,
				pt: 10,
				fill: C,
				color: "FFFFFF",
				bold: true
			};
			bars.push({
				a: bubbles[0],
				b,
				color: tint(C, .75),
				w0: .55,
				w1: .3
			});
			bubbles.push(b);
			const m = br.ideas.length;
			const spread = Math.min(150, m * 42) * Math.PI / 180;
			br.ideas.forEach((s, k) => {
				const t = m > 1 ? a - spread / 2 + spread * k / (m - 1) : a;
				const leaf = {
					x: b.x + 2.55 * Math.cos(t),
					y: b.y + 2.55 * Math.sin(t),
					r: .78,
					s,
					pt: 8,
					fill: tint(C, .22),
					color: INK$2,
					bold: false
				};
				bars.push({
					a: b,
					b: leaf,
					color: tint(C, .45),
					w0: .25,
					w1: .14
				});
				bubbles.push(leaf);
			});
		});
		return {
			bubbles,
			bars
		};
	}
	function mindMapDrawing(d) {
		const { bubbles, bars } = mindLayout(d);
		const minX = Math.min(...bubbles.map((b) => b.x - b.r)) - .1, minY = Math.min(...bubbles.map((b) => b.y - b.r)) - .1;
		const maxX = Math.max(...bubbles.map((b) => b.x + b.r)) + .1, maxY = Math.max(...bubbles.map((b) => b.y + b.r)) + .1;
		const X = (x) => x - minX, Y = (y) => y - minY;
		const shapes = [];
		for (const bar of bars) {
			const dx = bar.b.x - bar.a.x, dy = bar.b.y - bar.a.y, L = Math.hypot(dx, dy) || 1;
			const nx = -dy / L, ny = dx / L;
			const p = (b, w, s) => [X(b.x + nx * w * s / 2), Y(b.y + ny * w * s / 2)];
			shapes.push({
				t: "poly",
				pts: [
					p(bar.a, bar.w0, 1),
					p(bar.b, bar.w1, 1),
					p(bar.b, bar.w1, -1),
					p(bar.a, bar.w0, -1)
				],
				fill: bar.color
			});
		}
		for (const b of bubbles) {
			shapes.push({
				t: "circle",
				x: X(b.x),
				y: Y(b.y),
				r: b.r,
				fill: b.fill
			});
			const ls = wrap$1(b.s, Math.max(4, Math.floor(b.r * 1.7 / (b.pt * PT * (b.bold ? .56 : .5)))));
			const lh = b.pt * 1.2 * PT;
			ls.forEach((l, i) => shapes.push(text$1(X(b.x), Y(b.y) + (ls.length - 1) * lh / 2 - i * lh, l, {
				pt: b.pt,
				bold: b.bold,
				color: b.color
			})));
		}
		return {
			w: maxX - minX,
			h: maxY - minY,
			shapes
		};
	}
	function treeOf(d) {
		const items = outline(d.text);
		if (!items.length) return null;
		const mk = (raw) => {
			let s = raw, edge = "";
			const m = /^\[([^\]]*)\]\s*(.*)$/.exec(s);
			if (m) {
				edge = m[1];
				s = m[2];
			}
			let sub = "";
			const y = /^(.*?)\s*\(([^)]*)\)\s*$/.exec(s);
			if (d.style === "family" && y) {
				s = y[1];
				sub = y[2];
			}
			return {
				s,
				sub,
				edge,
				kids: [],
				w: 0,
				h: 0,
				x: 0,
				y: 0,
				span: 0
			};
		};
		const root = mk(items[0][1]);
		const stack = [[items[0][0], root]];
		for (const [lv, s] of items.slice(1)) {
			const node = mk(s);
			while (stack.length > 1 && stack[stack.length - 1][0] >= lv) stack.pop();
			stack[stack.length - 1][1].kids.push(node);
			stack.push([lv, node]);
		}
		return root;
	}
	function treeDrawing(d) {
		const root = treeOf(d);
		if (!root) return {
			w: 1,
			h: 1,
			shapes: []
		};
		const C = hex$2(d.color), plain = d.style === "plain", left = d.style === "left";
		const PTS = 9.5;
		const size = (n) => {
			n.w = Math.max(textWidth$1(n.s, PTS, !plain), n.sub ? textWidth$1(n.sub, 8) : 0) + (plain ? .2 : .5);
			n.h = plain ? .5 : n.sub ? 1 : .7;
			n.kids.forEach(size);
		};
		size(root);
		const gap = plain ? .5 : .45, step = left ? 0 : 1.6;
		const along = (n) => left ? n.h : n.w;
		const measure = (n) => {
			const k = n.kids.map(measure);
			n.span = Math.max(along(n), k.reduce((a, b) => a + b, 0) + gap * Math.max(0, k.length - 1));
			return n.span;
		};
		measure(root);
		const colW = [];
		const widths = (n, lv) => {
			var _colW$lv;
			colW[lv] = Math.max((_colW$lv = colW[lv]) !== null && _colW$lv !== void 0 ? _colW$lv : 0, n.w);
			n.kids.forEach((k) => widths(k, lv + 1));
		};
		widths(root, 0);
		const colX = colW.map((_, i) => colW.slice(0, i).reduce((a, b) => a + b, 0) + i * 1.5);
		const place = (n, start, lv) => {
			const mid = start + n.span / 2;
			if (left) {
				n.x = colX[lv] + n.w / 2;
				n.y = -mid;
			} else {
				n.x = mid;
				n.y = -lv * step;
			}
			let s = start + (n.span - (n.kids.reduce((a, k) => a + k.span, 0) + gap * Math.max(0, n.kids.length - 1))) / 2;
			for (const k of n.kids) {
				place(k, s, lv + 1);
				s += k.span + gap;
			}
		};
		place(root, 0, 0);
		const all = [];
		const walk = (n) => {
			all.push(n);
			n.kids.forEach(walk);
		};
		walk(root);
		const minX = Math.min(...all.map((n) => n.x - n.w / 2)) - .1, maxX = Math.max(...all.map((n) => n.x + n.w / 2)) + .1;
		const minY = Math.min(...all.map((n) => n.y - n.h / 2)) - .1, maxY = Math.max(...all.map((n) => n.y + n.h / 2)) + .1;
		const X = (x) => x - minX, Y = (y) => y - minY;
		const shapes = [];
		for (const n of all) for (const k of n.kids) if (d.style === "family") {
			const yMid = (n.y - n.h / 2 + k.y + k.h / 2) / 2;
			shapes.push({
				t: "line",
				pts: [
					[X(n.x), Y(n.y - n.h / 2)],
					[X(n.x), Y(yMid)],
					[X(k.x), Y(yMid)],
					[X(k.x), Y(k.y + k.h / 2)]
				],
				stroke: GREY$1,
				lw: .7
			});
		} else {
			const a = left ? [X(n.x + n.w / 2), Y(n.y)] : [X(n.x), Y(n.y - n.h / 2)];
			const b = left ? [X(k.x - k.w / 2), Y(k.y)] : [X(k.x), Y(k.y + k.h / 2)];
			shapes.push({
				t: "line",
				pts: [a, b],
				stroke: plain ? INK$2 : GREY$1,
				lw: .7
			});
			if (k.edge) shapes.push(text$1((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .2, k.edge, {
				pt: 8,
				italic: true,
				color: C
			}));
		}
		for (const n of all) {
			const isRoot = n === root;
			if (!plain) shapes.push({
				t: "rect",
				x: X(n.x - n.w / 2),
				y: Y(n.y - n.h / 2),
				w: n.w,
				h: n.h,
				r: .12,
				fill: isRoot ? C : n.kids.length ? tint(C, .18) : "FFFFFF",
				stroke: C,
				lw: .8
			});
			const col = !plain && isRoot ? "FFFFFF" : INK$2;
			if (n.sub) shapes.push(text$1(X(n.x), Y(n.y) + .17, n.s, {
				pt: PTS,
				bold: true,
				color: col
			}), text$1(X(n.x), Y(n.y) - .22, n.sub, {
				pt: 8,
				color: isRoot ? "FFFFFF" : GREY$1
			}));
			else shapes.push(text$1(X(n.x), Y(n.y), n.s, {
				pt: PTS,
				bold: !plain || isRoot,
				italic: plain && !n.kids.length,
				color: col
			}));
		}
		return {
			w: maxX - minX,
			h: maxY - minY,
			shapes
		};
	}
	function eqParts(d) {
		let x = 0, colorIx = 0, upN = 0, downN = 0;
		return {
			parts: d.rows.filter((r) => {
				var _r$;
				return ((_r$ = r[0]) !== null && _r$ !== void 0 ? _r$ : "").trim();
			}).map((r) => {
				var _r$2, _r$3, _r$4;
				const tx = ((_r$2 = r[0]) !== null && _r$2 !== void 0 ? _r$2 : "").trim(), label = ((_r$3 = r[1]) !== null && _r$3 !== void 0 ? _r$3 : "").trim();
				const shown = plainTex(tx);
				const w = textWidth$1(shown, 13) + (label ? .3 : .15);
				const above = ((_r$4 = r[2]) !== null && _r$4 !== void 0 ? _r$4 : "above").trim() !== "below";
				const color = label ? colorIx++ === 0 ? hex$2(d.color) : PALETTE[colorIx % PALETTE.length] : INK$2;
				const level = label ? above ? upN++ : downN++ : 0;
				const p = {
					tex: tx,
					label,
					above,
					color,
					x,
					w,
					level
				};
				x += w + .12;
				return p;
			}),
			W: Math.max(1, x),
			up: upN,
			down: downN
		};
	}
	const GREEK = {
		alpha: "α",
		beta: "β",
		gamma: "γ",
		delta: "δ",
		epsilon: "ε",
		theta: "θ",
		lambda: "λ",
		mu: "μ",
		nu: "ν",
		pi: "π",
		rho: "ρ",
		sigma: "σ",
		tau: "τ",
		phi: "φ",
		psi: "ψ",
		omega: "ω",
		Delta: "Δ",
		Sigma: "Σ",
		Omega: "Ω",
		hbar: "ħ",
		cdot: "·",
		times: "×",
		partial: "∂",
		nabla: "∇",
		infty: "∞",
		sum: "Σ",
		int: "∫",
		le: "≤",
		ge: "≥",
		ne: "≠",
		approx: "≈",
		to: "→"
	};
	const SUP = {
		0: "⁰",
		1: "¹",
		2: "²",
		3: "³",
		4: "⁴",
		5: "⁵",
		6: "⁶",
		7: "⁷",
		8: "⁸",
		9: "⁹",
		n: "ⁿ",
		"-": "⁻",
		"+": "⁺"
	};
	function plainTex(s) {
		return s.replace(/\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g, "$1/$2").replace(/\^\{?([0-9n+-]+)\}?/g, (_m, e) => [...e].map((c) => {
			var _SUP$c;
			return (_SUP$c = SUP[c]) !== null && _SUP$c !== void 0 ? _SUP$c : c;
		}).join("")).replace(/\\([A-Za-z]+)\s*/g, (_m, w) => {
			var _GREEK$w;
			return (_GREEK$w = GREEK[w]) !== null && _GREEK$w !== void 0 ? _GREEK$w : "";
		}).replace(/[{}]/g, "").replace(/_/g, "").replace(/\s+/g, " ").trim();
	}
	const LEVEL = .55;
	function annotEqLatex(d) {
		const { parts } = eqParts(d);
		const defs = parts.map((p, i) => p.label ? `\\definecolor{kAEc${i}}{HTML}{${p.color}}` : "").join("");
		const nodes = parts.map((p, i) => {
			return `\\node[${p.label ? `fill=kAEc${i}!15,draw=kAEc${i},rounded corners=2pt,inner sep=2pt` : "inner sep=2pt"},anchor=base west] (n${i}) at ${i ? `([xshift=2pt]n${i - 1}.base east)` : "(0,0)"} {$\\displaystyle ${p.tex}$};`;
		});
		const notes = parts.map((p, i) => {
			if (!p.label) return "";
			const sgn = p.above ? 1 : -1, side = p.above ? "north" : "south";
			const y = sgn * (.45 + p.level * LEVEL);
			return `\\node[anchor=${p.above ? "south" : "north"} west,inner sep=1pt,text=kAEc${i},font=\\footnotesize] (l${i}) at ([shift={(0.25,${f(y)})}]n${i}.${side}) {${texText(p.label)}};\n\\draw[kAEc${i},line width=0.6pt,-{Latex[length=1.6mm]}] (l${i}.${p.above ? "south" : "north"} west) -| (n${i}.${side});`;
		}).filter(Boolean);
		return `\\begingroup${defs}\\par\\medskip\\begin{center}\\begin{tikzpicture}[baseline=(n0.base)]\n${nodes.join("\n")}\n${notes.join("\n")}\n\\end{tikzpicture}\\end{center}\\par\\medskip\\endgroup`;
	}
	function annotEqDrawing(d) {
		const { parts, W, up, down } = eqParts(d);
		const top = up * LEVEL + (up ? .6 : .1), bottom = down * LEVEL + (down ? .6 : .1);
		const maxLabel = Math.max(0, ...parts.filter((p) => p.label).map((p) => p.x + .25 + textWidth$1(p.label, 8)));
		const H = top + bottom + .6, y0 = bottom + .3;
		const shapes = [];
		for (const p of parts) {
			const s = plainTex(p.tex);
			if (p.label) {
				shapes.push({
					t: "rect",
					x: p.x,
					y: y0 - .28,
					w: p.w,
					h: .56,
					r: .07,
					fill: tint(p.color, .15),
					stroke: p.color,
					lw: .4
				});
				const sgn = p.above ? 1 : -1;
				const edge = p.above ? y0 + .28 : y0 - .28;
				const ly = edge + sgn * (.45 + p.level * LEVEL);
				const lx = p.x + p.w / 2 + .25;
				shapes.push(text$1(lx, ly + sgn * .17, p.label, {
					anchor: "west",
					pt: 8,
					color: p.color
				}), {
					t: "line",
					pts: [
						[lx, ly],
						[p.x + p.w / 2, ly],
						[p.x + p.w / 2, edge]
					],
					stroke: p.color,
					lw: .6,
					arrow: true
				});
			}
			shapes.push(text$1(p.x + p.w / 2, y0, s, {
				pt: 13,
				italic: /^[A-Za-z]+$/.test(s),
				color: "000000"
			}));
		}
		return {
			w: Math.max(W, maxLabel) + .2,
			h: H,
			shapes
		};
	}
	const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
	const ang = (c, p) => Math.atan2(p[1] - c[1], p[0] - c[0]) * 180 / Math.PI;
	const pol = (c, r, deg) => [c[0] + r * Math.cos(deg * Math.PI / 180), c[1] + r * Math.sin(deg * Math.PI / 180)];
	function meet(c1, r1, c2, r2) {
		const d = dist(c1, c2), a = (r1 * r1 - r2 * r2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, r1 * r1 - a * a));
		const mx = c1[0] + a * (c2[0] - c1[0]) / d, my = c1[1] + a * (c2[1] - c1[1]) / d;
		return [[mx - h * (c2[1] - c1[1]) / d, my + h * (c2[0] - c1[0]) / d], [mx + h * (c2[1] - c1[1]) / d, my - h * (c2[0] - c1[0]) / d]];
	}
	const arcAt = (c, p, spread = 14) => {
		const a = ang(c, p);
		return [
			c,
			dist(c, p),
			a - spread,
			a + spread
		];
	};
	function construction(kind) {
		const g = {
			pts: {},
			segs: [],
			circles: [],
			arcs: [],
			right: [],
			labels: {}
		};
		const tri = () => {
			g.pts.A = [0, 0];
			g.pts.B = [6, 0];
			g.pts.C = [1.8, 3.6];
			g.segs.push(["A", "B"], ["B", "C"], ["C", "A"]);
		};
		switch (kind) {
			case "perpbisector": {
				const A = [0, 0], B = [5, 0], r = 3.4;
				const [P, Q] = meet(A, r, B, r);
				Object.assign(g.pts, {
					A,
					B,
					P,
					Q,
					M: [2.5, 0]
				});
				g.segs.push(["A", "B"], ["P", "Q"]);
				g.arcs.push(arcAt(A, P), arcAt(A, Q), arcAt(B, P), arcAt(B, Q));
				g.right.push([
					"B",
					"M",
					"P"
				]);
				break;
			}
			case "anglebisector": {
				const O = [0, 0], A = pol(O, 5.5, 0), B = pol(O, 5.5, 64), r = 2.2;
				const P = pol(O, r, 0), Q = pol(O, r, 64);
				const R = meet(P, 2, Q, 2)[0][0] > 0 && meet(P, 2, Q, 2)[0][1] > 0 ? meet(P, 2, Q, 2)[0] : meet(P, 2, Q, 2)[1];
				const S = pol(O, 5.8, 32);
				Object.assign(g.pts, {
					O,
					A,
					B,
					P,
					Q,
					R,
					S
				});
				g.segs.push(["O", "A"], ["O", "B"], ["O", "S"]);
				g.arcs.push([
					O,
					r,
					-6,
					70
				], arcAt(P, R), arcAt(Q, R));
				g.labels.S = "";
				break;
			}
			case "perpendicular": {
				const A = [-.5, 0], B = [6, 0], P = [2.6, 3];
				const r = 3.7, h = Math.sqrt(r * r - 9);
				const Q1 = [2.6 - h, 0], Q2 = [2.6 + h, 0];
				const R = [2.6, -3];
				Object.assign(g.pts, {
					A,
					B,
					P,
					Q1,
					Q2,
					R,
					F: [2.6, 0]
				});
				g.segs.push(["A", "B"], [
					"P",
					"R",
					true
				]);
				g.arcs.push([
					P,
					r,
					ang(P, Q1) - 8,
					ang(P, Q2) + 8
				], arcAt(Q1, R), arcAt(Q2, R));
				g.right.push([
					"B",
					"F",
					"P"
				]);
				g.labels = {
					Q1: "Q",
					Q2: "Q′",
					R: ""
				};
				break;
			}
			case "equilateral": {
				const A = [0, 0], B = [4.5, 0], C = meet(A, 4.5, B, 4.5)[0];
				Object.assign(g.pts, {
					A,
					B,
					C
				});
				g.segs.push(["A", "B"], ["B", "C"], ["C", "A"]);
				g.arcs.push([
					A,
					4.5,
					40,
					75
				], [
					B,
					4.5,
					105,
					140
				]);
				break;
			}
			case "circumcircle": {
				tri();
				const [A, B, C] = [
					g.pts.A,
					g.pts.B,
					g.pts.C
				];
				const D = 2 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1]) + C[0] * (A[1] - B[1]));
				const sq = (p) => p[0] * p[0] + p[1] * p[1];
				const O = [(sq(A) * (B[1] - C[1]) + sq(B) * (C[1] - A[1]) + sq(C) * (A[1] - B[1])) / D, (sq(A) * (C[0] - B[0]) + sq(B) * (A[0] - C[0]) + sq(C) * (B[0] - A[0])) / D];
				const M = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], N = [(A[0] + C[0]) / 2, (A[1] + C[1]) / 2];
				g.pts.O = O;
				g.pts.M = M;
				g.pts.N = N;
				g.segs.push([
					"M",
					"O",
					true
				], [
					"N",
					"O",
					true
				]);
				g.circles.push(["O", dist(O, A)]);
				g.right.push([
					"B",
					"M",
					"O"
				], [
					"C",
					"N",
					"O"
				]);
				g.labels = {
					M: "",
					N: ""
				};
				break;
			}
			case "incircle": {
				tri();
				const [A, B, C] = [
					g.pts.A,
					g.pts.B,
					g.pts.C
				];
				const a = dist(B, C), b = dist(C, A), c = dist(A, B), s = a + b + c;
				const I = [(a * A[0] + b * B[0] + c * C[0]) / s, (a * A[1] + b * B[1] + c * C[1]) / s];
				g.pts.I = I;
				g.pts.T = [I[0], 0];
				g.segs.push([
					"A",
					"I",
					true
				], [
					"B",
					"I",
					true
				], [
					"C",
					"I",
					true
				], [
					"I",
					"T",
					true
				]);
				g.circles.push(["I", I[1]]);
				g.right.push([
					"B",
					"T",
					"I"
				]);
				g.labels = { T: "" };
				break;
			}
			case "hexagon": {
				const O = [0, 0], r = 2.6;
				g.pts.O = O;
				const names = [
					"A",
					"B",
					"C",
					"D",
					"E",
					"F"
				];
				names.forEach((n, i) => {
					g.pts[n] = pol(O, r, i * 60);
				});
				g.circles.push(["O", r]);
				names.forEach((n, i) => {
					g.segs.push([n, names[(i + 1) % 6]]);
					g.arcs.push(arcAt(g.pts[n], g.pts[names[(i + 1) % 6]], 10));
				});
				break;
			}
		}
		return g;
	}
	function constructParts(d) {
		const g = construction(d.kind);
		const ps = Object.values(g.pts);
		const minX = Math.min(...ps.map((p) => p[0]), ...g.circles.map(([o, r]) => g.pts[o][0] - r)) - .6;
		const maxX = Math.max(...ps.map((p) => p[0]), ...g.circles.map(([o, r]) => g.pts[o][0] + r)) + .6;
		const minY = Math.min(...ps.map((p) => p[1]), ...g.circles.map(([o, r]) => g.pts[o][1] - r)) - .6;
		const maxY = Math.max(...ps.map((p) => p[1]), ...g.circles.map(([o, r]) => g.pts[o][1] + r)) + .6;
		const sh = (p) => [p[0] - minX, p[1] - minY];
		const centre = [(minX + maxX) / 2, (minY + maxY) / 2];
		const labelAt = (p) => {
			const a = Math.atan2(p[1] - centre[1], p[0] - centre[0]);
			return [p[0] + .32 * Math.cos(a), p[1] + .32 * Math.sin(a)];
		};
		return {
			g,
			W: maxX - minX,
			H: maxY - minY,
			sh,
			labelAt
		};
	}
	function rightMark(a, v, b, s = .25) {
		const u1 = [(a[0] - v[0]) / dist(a, v), (a[1] - v[1]) / dist(a, v)], u2 = [(b[0] - v[0]) / dist(b, v), (b[1] - v[1]) / dist(b, v)];
		return [
			[v[0] + u1[0] * s, v[1] + u1[1] * s],
			[v[0] + (u1[0] + u2[0]) * s, v[1] + (u1[1] + u2[1]) * s],
			[v[0] + u2[0] * s, v[1] + u2[1] * s]
		];
	}
	function constructDrawing(d) {
		const { g, W, H, sh, labelAt } = constructParts(d);
		const C = hex$2(d.color);
		const shapes = [];
		if (d.arcs) for (const [c, r, a0, a1] of g.arcs) {
			const p = sh(c);
			shapes.push({
				t: "arc",
				x: p[0],
				y: p[1],
				r,
				a0,
				a1,
				stroke: GREY$1,
				lw: .5
			});
		}
		for (const [o, r] of g.circles) {
			const p = sh(g.pts[o]);
			shapes.push({
				t: "circle",
				x: p[0],
				y: p[1],
				r,
				stroke: C,
				lw: .8
			});
		}
		for (const [a, b, dash] of g.segs) shapes.push({
			t: "line",
			pts: [sh(g.pts[a]), sh(g.pts[b])],
			stroke: dash ? C : INK$2,
			lw: dash ? .8 : .9
		});
		for (const [a, v, b] of g.right) shapes.push({
			t: "line",
			pts: rightMark(sh(g.pts[a]), sh(g.pts[v]), sh(g.pts[b])),
			stroke: INK$2,
			lw: .5
		});
		for (const [n, p] of Object.entries(g.pts)) {
			var _g$labels$n;
			const q = sh(p);
			shapes.push({
				t: "circle",
				x: q[0],
				y: q[1],
				r: .05,
				fill: INK$2
			});
			const name = (_g$labels$n = g.labels[n]) !== null && _g$labels$n !== void 0 ? _g$labels$n : n;
			if (d.labels && name) {
				const l = sh(labelAt(p));
				shapes.push(text$1(l[0], l[1], name, {
					pt: 10,
					italic: true,
					color: "000000"
				}));
			}
		}
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function constructLatex(d) {
		const { g, W, H, sh, labelAt } = constructParts(d);
		const name = (n) => n.replace(/[^A-Za-z0-9]/g, "");
		const out = [
			`\\definecolor{kGC}{HTML}{${hex$2(d.color)}}\\definecolor{kGg}{HTML}{${GREY$1}}\\definecolor{kGi}{HTML}{${INK$2}}`,
			"\\begin{tikzpicture}",
			`\\useasboundingbox (0,0) rectangle (${f(W)},${f(H)});`,
			`\\tkzDefPoints{${Object.entries(g.pts).map(([n, p]) => `${f(sh(p)[0])}/${f(sh(p)[1])}/${name(n)}`).join(",")}}`
		];
		if (d.arcs) for (const [c, r, a0, a1] of g.arcs) {
			const p = sh(c);
			out.push(`\\draw[kGg,line width=0.5pt] (${f(p[0])},${f(p[1])}) ++(${f(a0)}:${f(r)}) arc[start angle=${f(a0)},end angle=${f(a1)},radius=${f(r)}];`);
		}
		for (const [o, r] of g.circles) out.push(`\\tkzDefPoint(${f(sh(g.pts[o])[0] + r)},${f(sh(g.pts[o])[1])}){kGr}\\tkzDrawCircle[kGC,line width=0.8pt](${name(o)},kGr)`);
		const solid = g.segs.filter((s) => !s[2]).map(([a, b]) => `${name(a)},${name(b)}`), dashed = g.segs.filter((s) => s[2]).map(([a, b]) => `${name(a)},${name(b)}`);
		if (solid.length) out.push(`\\tkzDrawSegments[kGi,line width=0.9pt](${solid.join(" ")})`);
		if (dashed.length) out.push(`\\tkzDrawSegments[kGC,line width=0.8pt](${dashed.join(" ")})`);
		for (const [a, v, b] of g.right) out.push(`\\draw[kGi,line width=0.5pt] ${rightMark(sh(g.pts[a]), sh(g.pts[v]), sh(g.pts[b])).map((p) => `(${f(p[0])},${f(p[1])})`).join(" -- ")};`);
		for (const [n, p] of Object.entries(g.pts)) {
			var _g$labels$n2;
			const q = sh(p);
			out.push(`\\fill[kGi] (${f(q[0])},${f(q[1])}) circle (0.05);`);
			const nm = (_g$labels$n2 = g.labels[n]) !== null && _g$labels$n2 !== void 0 ? _g$labels$n2 : n;
			if (d.labels && nm) {
				const l = sh(labelAt(p));
				out.push(`\\node[inner sep=1pt,font=\\normalsize\\itshape] at (${f(l[0])},${f(l[1])}) {${texText(nm)}};`);
			}
		}
		out.push("\\end{tikzpicture}");
		return centred(`{${out.join("\n")}}`);
	}
	function project(theta, phi) {
		const t = theta * Math.PI / 180, p = phi * Math.PI / 180;
		const ex = [
			Math.cos(p),
			Math.sin(p),
			0
		], ey = [
			-Math.cos(t) * Math.sin(p),
			Math.cos(t) * Math.cos(p),
			Math.sin(t)
		];
		const view = [
			Math.sin(p) * Math.sin(t),
			-Math.cos(p) * Math.sin(t),
			Math.cos(t)
		];
		const P = (v) => [v[0] * ex[0] + v[1] * ex[1] + v[2] * ex[2], v[0] * ey[0] + v[1] * ey[1] + v[2] * ey[2]];
		return {
			P,
			view
		};
	}
	const dot3 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
	const sub3 = (a, b) => [
		a[0] - b[0],
		a[1] - b[1],
		a[2] - b[2]
	];
	const cross3 = (a, b) => [
		a[1] * b[2] - a[2] * b[1],
		a[2] * b[0] - a[0] * b[2],
		a[0] * b[1] - a[1] * b[0]
	];
	function solidDrawing(d) {
		const C = hex$2(d.color);
		const { P, view } = project(Number(d.theta) || 70, Number(d.phi) || 120);
		const a = Math.max(.5, Number(d.a) || 3), b = Math.max(.5, Number(d.b) || 3), c = Math.max(.5, Number(d.c) || 3);
		const shapes = [], hiddenL = [], visibleL = [];
		const line = (pts, hidden) => (hidden ? hiddenL : visibleL).push({
			t: "line",
			pts,
			stroke: hidden ? GREY$1 : INK$2,
			lw: hidden ? .6 : .9,
			dash: hidden
		});
		const labels = [];
		let mid = [0, 0];
		const label = (p, s, off = [0, 0]) => {
			const q = P(p), dx = q[0] - mid[0], dy = q[1] - mid[1], L = Math.hypot(dx, dy) || 1;
			labels.push(text$1(q[0] + off[0] + dx / L * .38, q[1] + off[1] + dy / L * .32, s, {
				pt: 9,
				color: C
			}));
		};
		const outer = (edges, s) => {
			const m = edges.map(([p, q]) => [
				(p[0] + q[0]) / 2,
				(p[1] + q[1]) / 2,
				(p[2] + q[2]) / 2
			]);
			const dOut = (v) => {
				const q = P(v);
				return Math.hypot(q[0] - mid[0], q[1] - mid[1]);
			};
			label(m.reduce((b, v) => dOut(v) > dOut(b) ? v : b), s);
		};
		const centre = (V) => {
			const ps = V.map(P);
			mid = [ps.reduce((a, q) => a + q[0], 0) / ps.length, ps.reduce((a, q) => a + q[1], 0) / ps.length];
		};
		const fmt = (v) => String(Math.round(v * 100) / 100);
		const poly = (V, faces) => {
			centre(V);
			const seen = faces.map((fc) => {
				const nrm = cross3(sub3(V[fc[1]], V[fc[0]]), sub3(V[fc[2]], V[fc[0]]));
				return dot3(nrm, view) > 1e-9;
			});
			faces.forEach((fc, i) => {
				if (!seen[i]) return;
				const nrm = cross3(sub3(V[fc[1]], V[fc[0]]), sub3(V[fc[2]], V[fc[0]]));
				const lit = Math.abs(dot3(nrm, view)) / Math.hypot(...nrm);
				shapes.push({
					t: "poly",
					pts: fc.map((k) => P(V[k])),
					fill: tint(C, .1 + .25 * (1 - lit))
				});
			});
			const edges = /* @__PURE__ */ new Map();
			faces.forEach((fc, i) => fc.forEach((k, j) => {
				var _edges$get;
				const m = fc[(j + 1) % fc.length];
				const key = k < m ? `${k}-${m}` : `${m}-${k}`;
				edges.set(key, [...(_edges$get = edges.get(key)) !== null && _edges$get !== void 0 ? _edges$get : [], i]);
			}));
			for (const [key, fs] of edges) {
				const [k, m] = key.split("-").map(Number);
				const hidden = !fs.some((i) => seen[i]);
				if (hidden && !d.hidden) continue;
				line([P(V[k]), P(V[m])], hidden);
			}
		};
		const alpha = Math.atan2(view[1], view[0]);
		const arc3 = (r, z, a0, a1, n = 48) => Array.from({ length: n + 1 }, (_, i) => {
			const t = a0 + (a1 - a0) * i / n;
			return [
				r * Math.cos(t),
				r * Math.sin(t),
				z
			];
		});
		const near = (r, z) => arc3(r, z, alpha - Math.PI / 2, alpha + Math.PI / 2);
		const far = (r, z) => arc3(r, z, alpha + Math.PI / 2, alpha + 3 * Math.PI / 2);
		const side = P([
			Math.cos(alpha + Math.PI / 2),
			Math.sin(alpha + Math.PI / 2),
			0
		])[0] > 0 ? alpha + Math.PI / 2 : alpha - Math.PI / 2;
		const rim = (r, z, k = 1) => [
			k * r * Math.cos(side),
			k * r * Math.sin(side),
			z
		];
		switch (d.shape) {
			case "cube":
			case "cuboid": {
				const [x, y, z] = d.shape === "cube" ? [
					a,
					a,
					a
				] : [
					a,
					b,
					c
				];
				const V = [
					[
						0,
						0,
						0
					],
					[
						x,
						0,
						0
					],
					[
						x,
						y,
						0
					],
					[
						0,
						y,
						0
					],
					[
						0,
						0,
						z
					],
					[
						x,
						0,
						z
					],
					[
						x,
						y,
						z
					],
					[
						0,
						y,
						z
					]
				];
				poly(V, [
					[
						0,
						3,
						2,
						1
					],
					[
						4,
						5,
						6,
						7
					],
					[
						0,
						1,
						5,
						4
					],
					[
						1,
						2,
						6,
						5
					],
					[
						2,
						3,
						7,
						6
					],
					[
						3,
						0,
						4,
						7
					]
				]);
				if (d.labels) {
					const E = (i, j) => [V[i], V[j]];
					outer([
						E(0, 1),
						E(3, 2),
						E(4, 5),
						E(7, 6)
					], fmt(x));
					outer([
						E(1, 2),
						E(0, 3),
						E(5, 6),
						E(4, 7)
					], fmt(y));
					outer([
						E(0, 4),
						E(1, 5),
						E(2, 6),
						E(3, 7)
					], fmt(z));
				}
				break;
			}
			case "pyramid": {
				const V = [
					[
						0,
						0,
						0
					],
					[
						a,
						0,
						0
					],
					[
						a,
						a,
						0
					],
					[
						0,
						a,
						0
					],
					[
						a / 2,
						a / 2,
						c
					]
				];
				poly(V, [
					[
						0,
						3,
						2,
						1
					],
					[
						0,
						1,
						4
					],
					[
						1,
						2,
						4
					],
					[
						2,
						3,
						4
					],
					[
						3,
						0,
						4
					]
				]);
				if (d.labels) {
					outer([
						[V[0], V[1]],
						[V[1], V[2]],
						[V[2], V[3]],
						[V[3], V[0]]
					], fmt(a));
					line([P([
						a / 2,
						a / 2,
						0
					]), P([
						a / 2,
						a / 2,
						c
					])], true);
					labels.push(text$1(P([
						a / 2,
						a / 2,
						c / 2
					])[0] + .5, P([
						a / 2,
						a / 2,
						c / 2
					])[1], `h = ${fmt(c)}`, {
						pt: 9,
						color: C
					}));
				}
				break;
			}
			case "prism": {
				const h3 = a * Math.sqrt(3) / 2;
				const V = [
					[
						0,
						0,
						0
					],
					[
						a,
						0,
						0
					],
					[
						a / 2,
						h3,
						0
					],
					[
						0,
						0,
						b
					],
					[
						a,
						0,
						b
					],
					[
						a / 2,
						h3,
						b
					]
				].map(([x, y, z]) => [
					x,
					z,
					y
				]);
				poly(V, [
					[
						0,
						1,
						2
					],
					[
						3,
						5,
						4
					],
					[
						0,
						3,
						4,
						1
					],
					[
						1,
						4,
						5,
						2
					],
					[
						2,
						5,
						3,
						0
					]
				]);
				if (d.labels) {
					outer([[V[0], V[1]], [V[3], V[4]]], fmt(a));
					outer([
						[V[0], V[3]],
						[V[1], V[4]],
						[V[2], V[5]]
					], fmt(b));
				}
				break;
			}
			case "cylinder": {
				const r = a, h = c;
				mid = P([
					0,
					0,
					h / 2
				]);
				shapes.push({
					t: "poly",
					pts: [...near(r, 0).map(P), ...near(r, h).map(P).reverse()],
					fill: tint(C, .25)
				});
				const top = arc3(r, h, 0, 2 * Math.PI, 96).map(P);
				shapes.push({
					t: "poly",
					pts: top,
					fill: tint(C, .12)
				});
				line(near(r, 0).map(P), false);
				if (d.hidden) line(far(r, 0).map(P), true);
				visibleL.push({
					t: "line",
					pts: top,
					stroke: INK$2,
					lw: .9
				});
				for (const t of [alpha - Math.PI / 2, alpha + Math.PI / 2]) line([P([
					r * Math.cos(t),
					r * Math.sin(t),
					0
				]), P([
					r * Math.cos(t),
					r * Math.sin(t),
					h
				])], false);
				if (d.labels) {
					line([P([
						0,
						0,
						h
					]), P(rim(r, h))], false);
					const q = P(rim(r, h, .5));
					labels.push(text$1(q[0], q[1] + .22, `r = ${fmt(r)}`, {
						pt: 9,
						color: C
					}));
					const sx = P(rim(r, h / 2));
					labels.push(text$1(sx[0] + .6, sx[1], `h = ${fmt(h)}`, {
						pt: 9,
						color: C
					}));
				}
				break;
			}
			case "cone": {
				const r = a, h = c;
				mid = P([
					0,
					0,
					h / 2
				]);
				const apex = P([
					0,
					0,
					h
				]);
				const ring = arc3(r, 0, 0, 2 * Math.PI, 144);
				const ringP = ring.map(P);
				let inside = false;
				for (let i = 0, j = ringP.length - 1; i < ringP.length; j = i++) {
					const [xi, yi] = ringP[i], [xj, yj] = ringP[j];
					if (yi > apex[1] !== yj > apex[1] && apex[0] < (xj - xi) * (apex[1] - yi) / (yj - yi) + xi) inside = !inside;
				}
				if (inside) {
					shapes.push({
						t: "poly",
						pts: ringP,
						fill: tint(C, .2)
					});
					visibleL.push({
						t: "line",
						pts: ringP,
						stroke: INK$2,
						lw: .9
					});
					for (const k of [
						0,
						36,
						72,
						108
					]) line([apex, ringP[k]], false);
				} else {
					const ang2 = (q) => Math.atan2(q[1] - apex[1], q[0] - apex[0]);
					const ref = ang2(P([
						0,
						0,
						0
					]));
					const rel = (q) => {
						let d2 = ang2(q) - ref;
						while (d2 > Math.PI) d2 -= 2 * Math.PI;
						while (d2 < -Math.PI) d2 += 2 * Math.PI;
						return d2;
					};
					let iMin = 0, iMax = 0;
					ringP.forEach((q, i) => {
						if (rel(q) < rel(ringP[iMin])) iMin = i;
						if (rel(q) > rel(ringP[iMax])) iMax = i;
					});
					const n = ringP.length - 1;
					const walk = (i0, i1) => {
						const out = [];
						for (let i = i0;; i = (i + 1) % n) {
							out.push(ringP[i]);
							if (i === i1) break;
						}
						return out;
					};
					const A1 = walk(iMin, iMax), A2 = walk(iMax, iMin);
					const depth = (pts) => {
						const k = Math.floor(pts.length / 2);
						const q = ring[(ringP.indexOf(pts[k]) + n) % n];
						return dot3(q, view);
					};
					const [front, back] = depth(A1) >= depth(A2) ? [A1, A2] : [A2, A1];
					shapes.push({
						t: "poly",
						pts: [apex, ...front],
						fill: tint(C, .25)
					});
					line(front, false);
					if (d.hidden) line(back, true);
					line([apex, ringP[iMin]], false);
					line([apex, ringP[iMax]], false);
				}
				if (d.labels) {
					line([P([
						0,
						0,
						0
					]), P(rim(r, 0))], true);
					const q = P(rim(r, 0, .5));
					labels.push(text$1(q[0], q[1] - .22, `r = ${fmt(r)}`, {
						pt: 9,
						color: C
					}));
					line([P([
						0,
						0,
						0
					]), apex], true);
					labels.push(text$1(apex[0] - .55, (apex[1] + P([
						0,
						0,
						0
					])[1]) / 2, `h = ${fmt(h)}`, {
						pt: 9,
						color: C
					}));
				}
				break;
			}
			case "sphere": {
				const r = a;
				mid = [0, 0];
				shapes.push({
					t: "circle",
					x: 0,
					y: 0,
					r,
					fill: tint(C, .15),
					stroke: INK$2,
					lw: .9
				});
				line(near(r, 0).map(P), false);
				if (d.hidden) line(far(r, 0).map(P), true);
				if (d.labels) {
					line([P([
						0,
						0,
						0
					]), P(rim(r, 0))], false);
					const q = P(rim(r, 0, .5));
					labels.push(text$1(q[0], q[1] + .22, `r = ${fmt(r)}`, {
						pt: 9,
						color: C
					}));
				}
				break;
			}
		}
		if (d.axes) {
			const L = Math.max(a, b, c) * 1.3;
			for (const [v, s] of [
				[[
					L,
					0,
					0
				], "x"],
				[[
					0,
					L,
					0
				], "y"],
				[[
					0,
					0,
					L
				], "z"]
			]) {
				visibleL.push({
					t: "line",
					pts: [P([
						0,
						0,
						0
					]), P(v)],
					stroke: GREY$1,
					lw: .6,
					arrow: true
				});
				const q = P(v);
				labels.push(text$1(q[0] + .2, q[1] + .15, s, {
					pt: 9,
					italic: true,
					color: GREY$1
				}));
			}
		}
		const all = [
			...shapes,
			...hiddenL,
			...visibleL,
			...labels
		];
		const xs = [], ys = [];
		for (const s of all) if (s.t === "line" || s.t === "poly") s.pts.forEach(([x, y]) => {
			xs.push(x);
			ys.push(y);
		});
		else if (s.t === "circle") {
			xs.push(s.x - s.r, s.x + s.r);
			ys.push(s.y - s.r, s.y + s.r);
		} else if (s.t === "text") {
			xs.push(s.x - textWidth$1(s.s, 9) / 2, s.x + textWidth$1(s.s, 9) / 2);
			ys.push(s.y - .2, s.y + .2);
		}
		const mx = Math.min(...xs) - .2, my = Math.min(...ys) - .2;
		const move = (s) => s.t === "line" || s.t === "poly" ? _objectSpread2(_objectSpread2({}, s), {}, { pts: s.pts.map(([x, y]) => [x - mx, y - my]) }) : s.t === "path" ? s : _objectSpread2(_objectSpread2({}, s), {}, {
			x: s.x - mx,
			y: s.y - my
		});
		return {
			w: Math.max(...xs) - mx + .2,
			h: Math.max(...ys) - my + .2,
			shapes: all.map(move)
		};
	}
	const items = (s) => (s !== null && s !== void 0 ? s : "").split(/[;\n]/).map((x) => x.trim()).filter(Boolean);
	function umlLayout(d) {
		var _ref, _levels$_ref;
		const boxes = d.rows.filter((r) => {
			var _r$5;
			return ((_r$5 = r[0]) !== null && _r$5 !== void 0 ? _r$5 : "").trim();
		}).map((r) => {
			const attrs = items(r[1]), meths = items(r[2]), name = r[0].trim();
			const w = Math.max(textWidth$1(name, 10, true), ...attrs.map((a) => textWidth$1(a, 8.5)), ...meths.map((m) => textWidth$1(m, 8.5))) + .5;
			return {
				name,
				attrs,
				meths,
				x: 0,
				y: 0,
				w: Math.max(2.4, w),
				h: .76 + Math.max(1, attrs.length) * .4 + .16 + Math.max(1, meths.length) * .4 + .1
			};
		});
		const lv = new Map(boxes.map((b) => [b.name, 0]));
		for (let pass = 0; pass < boxes.length; pass++) {
			var _l$;
			for (const l of d.links) if (/inherits|implements/.test((_l$ = l[2]) !== null && _l$ !== void 0 ? _l$ : "") && lv.has(l[0]) && lv.has(l[1])) lv.set(l[0], Math.max(lv.get(l[0]), lv.get(l[1]) + 1));
		}
		const levels = [];
		for (const b of boxes) ((_levels$_ref = levels[_ref = lv.get(b.name)]) !== null && _levels$_ref !== void 0 ? _levels$_ref : levels[_ref] = []).push(b);
		let y = 0;
		for (const row of levels.filter(Boolean)) {
			let x = -(row.reduce((a, b) => a + b.w, 0) + 1.2 * (row.length - 1)) / 2;
			const h = Math.max(...row.map((b) => b.h));
			for (const b of row) {
				b.x = x + b.w / 2;
				b.y = y - b.h / 2;
				x += b.w + 1.2;
			}
			y -= h + 1.6;
		}
		return boxes;
	}
	function boxEdge(b, p) {
		const dx = p[0] - b.x, dy = p[1] - b.y;
		const s = Math.min(Math.abs(dx) > 1e-9 ? b.w / 2 / Math.abs(dx) : Infinity, Math.abs(dy) > 1e-9 ? b.h / 2 / Math.abs(dy) : Infinity);
		return [b.x + dx * s, b.y + dy * s];
	}
	function umlClassDrawing(d) {
		const C = hex$2(d.color);
		const boxes = umlLayout(d);
		if (!boxes.length) return {
			w: 1,
			h: 1,
			shapes: []
		};
		const minX = Math.min(...boxes.map((b) => b.x - b.w / 2)) - .3, maxX = Math.max(...boxes.map((b) => b.x + b.w / 2)) + .3;
		const minY = Math.min(...boxes.map((b) => b.y - b.h / 2)) - .3, maxY = Math.max(...boxes.map((b) => b.y + b.h / 2)) + .3;
		const S = (p) => [p[0] - minX, p[1] - minY];
		const shapes = [];
		const by = new Map(boxes.map((b) => [b.name, b]));
		for (const [from, to, kind, lab] of d.links) {
			const A = by.get((from !== null && from !== void 0 ? from : "").trim()), B = by.get((to !== null && to !== void 0 ? to : "").trim());
			if (!A || !B) continue;
			const p = S(boxEdge(A, [B.x, B.y])), q = S(boxEdge(B, [A.x, A.y]));
			const L = dist(p, q) || 1, ux = (q[0] - p[0]) / L, uy = (q[1] - p[1]) / L;
			const k = (kind !== null && kind !== void 0 ? kind : "").trim();
			const dashed = k === "implements" || k === "dependency";
			const head = k === "inherits" || k === "implements" ? .32 : k === "aggregation" || k === "composition" ? .44 : 0;
			shapes.push({
				t: "line",
				pts: [p, [q[0] - ux * head, q[1] - uy * head]],
				stroke: INK$2,
				lw: .7,
				dash: dashed
			});
			const back = (t, side) => [q[0] - ux * t - uy * side, q[1] - uy * t + ux * side];
			if (head === .32) shapes.push({
				t: "poly",
				pts: [
					q,
					back(.32, .17),
					back(.32, -.17)
				],
				fill: "FFFFFF",
				stroke: INK$2,
				lw: .7
			});
			else if (head) shapes.push({
				t: "poly",
				pts: [
					q,
					back(.22, .12),
					back(.44, 0),
					back(.22, -.12)
				],
				fill: k === "composition" ? INK$2 : "FFFFFF",
				stroke: INK$2,
				lw: .7
			});
			else shapes.push({
				t: "line",
				pts: [
					back(.25, .12),
					q,
					back(.25, -.12)
				],
				stroke: INK$2,
				lw: .7
			});
			if ((lab !== null && lab !== void 0 ? lab : "").trim()) shapes.push(text$1((p[0] + q[0]) / 2 - uy * .25, (p[1] + q[1]) / 2 + ux * .25, lab.trim(), {
				pt: 8,
				italic: true,
				color: GREY$1
			}));
		}
		for (const b of boxes) {
			const [x0, y0] = S([b.x - b.w / 2, b.y - b.h / 2]), top = y0 + b.h;
			shapes.push({
				t: "rect",
				x: x0,
				y: y0,
				w: b.w,
				h: b.h,
				fill: "FFFFFF",
				stroke: C,
				lw: .9
			}, {
				t: "rect",
				x: x0,
				y: top - .6,
				w: b.w,
				h: .6,
				fill: tint(C, .18),
				stroke: C,
				lw: .9
			}, text$1(x0 + b.w / 2, top - .3, b.name, {
				pt: 10,
				bold: true,
				color: "000000"
			}));
			let y = top - .6 - .16 - .2;
			for (const a of b.attrs) {
				shapes.push(text$1(x0 + .2, y, a, {
					anchor: "west",
					pt: 8.5,
					color: INK$2
				}));
				y -= .4;
			}
			if (!b.attrs.length) y -= .4;
			const ySep = y + .2 - .08;
			shapes.push({
				t: "line",
				pts: [[x0, ySep], [x0 + b.w, ySep]],
				stroke: C,
				lw: .6
			});
			y = ySep - .16 - .2;
			for (const m of b.meths) {
				shapes.push(text$1(x0 + .2, y, m, {
					anchor: "west",
					pt: 8.5,
					color: INK$2
				}));
				y -= .4;
			}
		}
		return {
			w: maxX - minX,
			h: maxY - minY,
			shapes
		};
	}
	function sequenceDrawing(d) {
		const C = hex$2(d.color);
		const names = d.participants.split(",").map((s) => s.trim()).filter(Boolean);
		const msgs = d.rows.filter((r) => {
			var _r$6, _r$7;
			return ((_r$6 = r[0]) !== null && _r$6 !== void 0 ? _r$6 : "").trim() && ((_r$7 = r[1]) !== null && _r$7 !== void 0 ? _r$7 : "").trim();
		});
		for (const r of msgs) for (const n of [r[0].trim(), r[1].trim()]) if (!names.includes(n)) names.push(n);
		const colW = Math.max(3.2, ...names.map((n) => textWidth$1(n, 10, true) + .8), ...msgs.map((r) => {
			var _r$8;
			return textWidth$1((_r$8 = r[2]) !== null && _r$8 !== void 0 ? _r$8 : "", 8.5) + .6;
		}));
		const step = .85, headH = .7;
		const H = 1.2 + msgs.length * step + .3;
		const W = names.length * colW;
		const xOf = (n) => (names.indexOf(n) + .5) * colW;
		const shapes = [];
		names.forEach((n) => {
			const x = xOf(n), bw = Math.max(1.6, textWidth$1(n, 10, true) + .5);
			shapes.push({
				t: "line",
				pts: [[x, H - headH], [x, .1]],
				stroke: GREY$1,
				lw: .6,
				dash: true
			}, {
				t: "rect",
				x: x - bw / 2,
				y: H - headH,
				w: bw,
				h: .6499999999999999,
				r: .08,
				fill: tint(C, .18),
				stroke: C,
				lw: .9
			}, text$1(x, H - headH / 2, n, {
				pt: 10,
				bold: true,
				color: "000000"
			}));
		});
		msgs.forEach((r, i) => {
			var _r$9, _r$10;
			const y = H - headH - .5 - i * step, a = xOf(r[0].trim()), b = xOf(r[1].trim()), k = ((_r$9 = r[3]) !== null && _r$9 !== void 0 ? _r$9 : "call").trim();
			const label = ((_r$10 = r[2]) !== null && _r$10 !== void 0 ? _r$10 : "").trim();
			if (k === "self" || a === b) {
				shapes.push({
					t: "line",
					pts: [
						[a, y + .15],
						[a + .7, y + .15],
						[a + .7, y - .3],
						[a + .04, y - .3]
					],
					stroke: INK$2,
					lw: .7,
					arrow: true
				});
				if (label) shapes.push(text$1(a + .85, y - .07, label, {
					anchor: "west",
					pt: 8.5,
					color: INK$2
				}));
				return;
			}
			const dir = Math.sign(b - a);
			if (k === "call") shapes.push({
				t: "line",
				pts: [[a, y], [b - dir * .04, y]],
				stroke: INK$2,
				lw: .7,
				arrow: true
			});
			else {
				shapes.push({
					t: "line",
					pts: [[a, y], [b, y]],
					stroke: INK$2,
					lw: .7,
					dash: k === "return"
				});
				shapes.push({
					t: "line",
					pts: [
						[b - dir * .22, y + .1],
						[b, y],
						[b - dir * .22, y - .1]
					],
					stroke: INK$2,
					lw: .7
				});
			}
			if (label) shapes.push(text$1((a + b) / 2, y + .2, label, {
				pt: 8.5,
				color: INK$2
			}));
		});
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function parseFen(fen) {
		const [rows, side, castle, ep] = (fen.trim() || "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1").split(/\s+/);
		const b = (rows !== null && rows !== void 0 ? rows : "").split("/").slice(0, 8).map((r) => {
			const out = [];
			for (const ch of r) if (/\d/.test(ch)) for (let i = 0; i < Number(ch); i++) out.push(null);
			else out.push(ch);
			while (out.length < 8) out.push(null);
			return out.slice(0, 8);
		});
		while (b.length < 8) b.push(Array(8).fill(null));
		return {
			b,
			white: side !== "b",
			castle: castle !== null && castle !== void 0 ? castle : "-",
			ep: ep && ep !== "-" ? ep : null
		};
	}
	const sq = (s) => [8 - Number(s[1]), s.charCodeAt(0) - 97];
	const isWhite = (p) => p === p.toUpperCase();
	function attacks(b, r, c, byWhite) {
		const at = (rr, cc) => rr >= 0 && rr < 8 && cc >= 0 && cc < 8 ? b[rr][cc] : void 0;
		const own = (p, t) => !!p && isWhite(p) === byWhite && p.toLowerCase() === t;
		const pr = byWhite ? r + 1 : r - 1;
		if (own(at(pr, c - 1), "p") || own(at(pr, c + 1), "p")) return true;
		for (const [dr, dc] of [
			[1, 2],
			[2, 1],
			[-1, 2],
			[-2, 1],
			[1, -2],
			[2, -1],
			[-1, -2],
			[-2, -1]
		]) if (own(at(r + dr, c + dc), "n")) return true;
		for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) if ((dr || dc) && own(at(r + dr, c + dc), "k")) return true;
		for (const [dr, dc, t] of [
			[
				1,
				0,
				"r"
			],
			[
				-1,
				0,
				"r"
			],
			[
				0,
				1,
				"r"
			],
			[
				0,
				-1,
				"r"
			],
			[
				1,
				1,
				"b"
			],
			[
				1,
				-1,
				"b"
			],
			[
				-1,
				1,
				"b"
			],
			[
				-1,
				-1,
				"b"
			]
		]) {
			let rr = r + dr, cc = c + dc;
			while (at(rr, cc) === null) {
				rr += dr;
				cc += dc;
			}
			const p = at(rr, cc);
			if (own(p, t) || own(p, "q")) return true;
		}
		return false;
	}
	function inCheck(b, white) {
		for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) if (b[r][c] === (white ? "K" : "k")) return attacks(b, r, c, !white);
		return false;
	}
	function reaches(b, r, c, tr, tc, ep) {
		const p = b[r][c];
		const t = p.toLowerCase(), dr = tr - r, dc = tc - c, white = isWhite(p);
		const target = b[tr][tc];
		if (target && isWhite(target) === white) return false;
		const clear = () => {
			const sr = Math.sign(dr), sc = Math.sign(dc);
			let rr = r + sr, cc = c + sc;
			while (rr !== tr || cc !== tc) {
				if (b[rr][cc]) return false;
				rr += sr;
				cc += sc;
			}
			return true;
		};
		switch (t) {
			case "n": return Math.abs(dr) === 1 && Math.abs(dc) === 2 || Math.abs(dr) === 2 && Math.abs(dc) === 1;
			case "b": return Math.abs(dr) === Math.abs(dc) && dr !== 0 && clear();
			case "r": return dr === 0 !== (dc === 0) && clear();
			case "q": return (dr === 0 !== (dc === 0) || Math.abs(dr) === Math.abs(dc) && dr !== 0) && clear();
			case "k": return Math.max(Math.abs(dr), Math.abs(dc)) === 1;
			case "p": {
				const fwd = white ? -1 : 1;
				if (dc === 0 && !target) return dr === fwd || dr === 2 * fwd && r === (white ? 6 : 1) && !b[r + fwd][c];
				const epSq = ep ? sq(ep) : null;
				return Math.abs(dc) === 1 && dr === fwd && (!!target || !!epSq && epSq[0] === tr && epSq[1] === tc);
			}
		}
		return false;
	}
	function playMove(pos, san) {
		var _x$;
		const m = san.replace(/[+#!?]+$/, "").replace(/0/g, "O");
		const b = pos.b.map((r) => [...r]), w = pos.white;
		const home = w ? 7 : 0;
		let castle = pos.castle, ep = null, from, to;
		if (m === "O-O" || m === "O-O-O") {
			const long = m === "O-O-O";
			b[home][4] = null;
			b[home][long ? 0 : 7] = null;
			b[home][long ? 2 : 6] = w ? "K" : "k";
			b[home][long ? 3 : 5] = w ? "R" : "r";
			castle = castle.replace(w ? /[KQ]/g : /[kq]/g, "") || "-";
			from = [home, 4];
			to = [home, long ? 2 : 6];
			return {
				b,
				white: !w,
				castle,
				ep: null,
				from,
				to
			};
		}
		const x = /^([KQRBN])?([a-h])?([1-8])?x?([a-h][1-8])(?:=?([QRBN]))?$/.exec(m);
		if (!x) throw new Error(`Cannot read the move "${san}"`);
		const piece = (_x$ = x[1]) !== null && _x$ !== void 0 ? _x$ : "P", want = w ? piece : piece.toLowerCase();
		to = sq(x[4]);
		const cands = [];
		for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
			if (b[r][c] !== want) continue;
			if (x[2] && c !== x[2].charCodeAt(0) - 97) continue;
			if (x[3] && r !== 8 - Number(x[3])) continue;
			if (!reaches(b, r, c, to[0], to[1], pos.ep)) continue;
			const t = b.map((row) => [...row]);
			t[to[0]][to[1]] = t[r][c];
			t[r][c] = null;
			if (inCheck(t, w)) continue;
			cands.push([r, c]);
		}
		if (cands.length !== 1) throw new Error(cands.length ? `The move "${san}" could be made by two pieces` : `The move "${san}" is not possible here`);
		from = cands[0];
		const [fr, fc] = from;
		if (piece === "P" && fc !== to[1] && !b[to[0]][to[1]]) b[fr][to[1]] = null;
		if (piece === "P" && Math.abs(to[0] - fr) === 2) ep = String.fromCharCode(97 + fc) + (8 - (fr + to[0]) / 2);
		b[to[0]][to[1]] = x[5] ? w ? x[5] : x[5].toLowerCase() : b[fr][fc];
		b[fr][fc] = null;
		if (piece === "K") castle = castle.replace(w ? /[KQ]/g : /[kq]/g, "");
		const lost = (r, c, k) => {
			if (fr === r && fc === c || to[0] === r && to[1] === c) castle = castle.replace(k, "");
		};
		lost(7, 7, "K");
		lost(7, 0, "Q");
		lost(0, 7, "k");
		lost(0, 0, "q");
		return {
			b,
			white: !w,
			castle: castle || "-",
			ep,
			from,
			to
		};
	}
	function chessPosition(d) {
		var _d$moves;
		let pos = parseFen(d.fen);
		const moves = ((_d$moves = d.moves) !== null && _d$moves !== void 0 ? _d$moves : "").replace(/\{[^}]*\}/g, " ").replace(/\d+\.(\.\.)?/g, " ").split(/\s+/).filter((t) => t && !/^(1-0|0-1|1\/2-1\/2|\*)$/.test(t));
		try {
			for (const mv of moves) pos = playMove(pos, mv);
		} catch (e) {
			return {
				pos,
				error: e.message
			};
		}
		return {
			pos,
			error: ""
		};
	}
	function pieceShapes(p, x, y, s) {
		const white = isWhite(p), t = p.toLowerCase();
		const F = white ? "FFFFFF" : "262626", S = "1A1A1A", D = white ? "1A1A1A" : "FFFFFF";
		const P = (u, v) => [x + u * s, y + v * s];
		const seg = (pts) => pts.map(([u, v], i) => [
			i ? "L" : "M",
			x + u * s,
			y + v * s
		]);
		const lw = .7;
		const base = {
			t: "path",
			segs: [
				["M", ...P(.2, .1)],
				["L", ...P(.8, .1)],
				[
					"C",
					...P(.82, .17),
					...P(.78, .2),
					...P(.72, .2)
				],
				["L", ...P(.28, .2)],
				[
					"C",
					...P(.22, .2),
					...P(.18, .17),
					...P(.2, .1)
				],
				["Z"]
			],
			fill: F,
			stroke: S,
			lw
		};
		switch (t) {
			case "p": return [
				base,
				{
					t: "path",
					segs: [
						["M", ...P(.3, .2)],
						[
							"C",
							...P(.32, .38),
							...P(.4, .46),
							...P(.42, .52)
						],
						["L", ...P(.58, .52)],
						[
							"C",
							...P(.6, .46),
							...P(.68, .38),
							...P(.7, .2)
						],
						["Z"]
					],
					fill: F,
					stroke: S,
					lw
				},
				_objectSpread2(_objectSpread2({ t: "rect" }, {
					x: x + .36 * s,
					y: y + .5 * s,
					w: .28 * s,
					h: .06 * s
				}), {}, {
					r: .02 * s,
					fill: F,
					stroke: S,
					lw
				}),
				{
					t: "circle",
					x: x + .5 * s,
					y: y + .66 * s,
					r: .12 * s,
					fill: F,
					stroke: S,
					lw
				}
			];
			case "r": return [
				base,
				{
					t: "path",
					segs: seg([
						[.3, .2],
						[.34, .62],
						[.66, .62],
						[.7, .2]
					]).concat([["Z"]]),
					fill: F,
					stroke: S,
					lw
				},
				{
					t: "path",
					segs: seg([
						[.27, .62],
						[.27, .82],
						[.37, .82],
						[.37, .74],
						[.45, .74],
						[.45, .82],
						[.55, .82],
						[.55, .74],
						[.63, .74],
						[.63, .82],
						[.73, .82],
						[.73, .62]
					]).concat([["Z"]]),
					fill: F,
					stroke: S,
					lw
				},
				{
					t: "line",
					pts: [P(.33, .3), P(.67, .3)],
					stroke: D,
					lw: .5
				}
			];
			case "b": return [
				base,
				{
					t: "path",
					segs: [
						["M", ...P(.32, .2)],
						[
							"C",
							...P(.36, .3),
							...P(.4, .34),
							...P(.4, .38)
						],
						[
							"C",
							...P(.3, .48),
							...P(.36, .7),
							...P(.5, .8)
						],
						[
							"C",
							...P(.64, .7),
							...P(.7, .48),
							...P(.6, .38)
						],
						[
							"C",
							...P(.6, .34),
							...P(.64, .3),
							...P(.68, .2)
						],
						["Z"]
					],
					fill: F,
					stroke: S,
					lw
				},
				{
					t: "circle",
					x: x + .5 * s,
					y: y + .86 * s,
					r: .05 * s,
					fill: F,
					stroke: S,
					lw
				},
				{
					t: "line",
					pts: [P(.46, .54), P(.58, .66)],
					stroke: D,
					lw: .8
				},
				{
					t: "line",
					pts: [P(.4, .38), P(.6, .38)],
					stroke: D,
					lw: .5
				}
			];
			case "n": return [
				base,
				{
					t: "path",
					segs: [
						["M", ...P(.3, .2)],
						[
							"C",
							...P(.3, .38),
							...P(.46, .44),
							...P(.42, .52)
						],
						["L", ...P(.24, .48)],
						["L", ...P(.2, .56)],
						[
							"C",
							...P(.3, .7),
							...P(.42, .78),
							...P(.48, .84)
						],
						["L", ...P(.52, .9)],
						["L", ...P(.56, .82)],
						[
							"C",
							...P(.74, .76),
							...P(.8, .5),
							...P(.72, .2)
						],
						["Z"]
					],
					fill: F,
					stroke: S,
					lw
				},
				{
					t: "circle",
					x: x + .43 * s,
					y: y + .68 * s,
					r: .025 * s,
					fill: D
				}
			];
			case "q": return [
				base,
				{
					t: "path",
					segs: seg([
						[.28, .2],
						[.2, .68],
						[.36, .42],
						[.42, .74],
						[.5, .44],
						[.58, .74],
						[.64, .42],
						[.8, .68],
						[.72, .2]
					]).concat([["Z"]]),
					fill: F,
					stroke: S,
					lw
				},
				...[
					[.2, .7],
					[.42, .77],
					[.58, .77],
					[.8, .7]
				].map(([u, v]) => ({
					t: "circle",
					x: x + u * s,
					y: y + v * s,
					r: .045 * s,
					fill: F,
					stroke: S,
					lw
				})),
				{
					t: "line",
					pts: [P(.3, .3), P(.7, .3)],
					stroke: D,
					lw: .5
				}
			];
			case "k": return [
				base,
				{
					t: "path",
					segs: [
						["M", ...P(.28, .2)],
						[
							"C",
							...P(.2, .4),
							...P(.22, .62),
							...P(.34, .64)
						],
						[
							"C",
							...P(.42, .66),
							...P(.46, .6),
							...P(.5, .56)
						],
						[
							"C",
							...P(.54, .6),
							...P(.58, .66),
							...P(.66, .64)
						],
						[
							"C",
							...P(.78, .62),
							...P(.8, .4),
							...P(.72, .2)
						],
						["Z"]
					],
					fill: F,
					stroke: S,
					lw
				},
				{
					t: "line",
					pts: [P(.5, .58), P(.5, .9)],
					stroke: S,
					lw: 1.2
				},
				{
					t: "line",
					pts: [P(.42, .8), P(.58, .8)],
					stroke: S,
					lw: 1.2
				},
				{
					t: "line",
					pts: [P(.32, .3), P(.68, .3)],
					stroke: D,
					lw: .5
				}
			];
		}
		return [];
	}
	function chessDrawing(d) {
		const { pos, error } = chessPosition(d);
		const s = Math.max(3, Math.min(14, Number(d.size) || 6)) / 8;
		const cap = error || d.caption.trim();
		const capH = cap ? .5 : 0, fileH = d.coords ? .35 : 0, m = d.coords ? .35 : 0;
		const y0 = capH + fileH;
		const shapes = [];
		const at = (r, c) => {
			const rr = d.flip ? 7 - r : r, cc = d.flip ? 7 - c : c;
			return [m + cc * s, y0 + (7 - rr) * s];
		};
		for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
			const [x, y] = at(r, c);
			const moved = d.highlight && (pos.from && pos.from[0] === r && pos.from[1] === c || pos.to && pos.to[0] === r && pos.to[1] === c);
			shapes.push({
				t: "rect",
				x,
				y,
				w: s,
				h: s,
				fill: moved ? (r + c) % 2 ? "BACA44" : "F6F669" : (r + c) % 2 ? "B58863" : "F0D9B5"
			});
		}
		shapes.push({
			t: "rect",
			x: m,
			y: y0,
			w: 8 * s,
			h: 8 * s,
			stroke: "5A4632",
			lw: .8
		});
		for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
			const p = pos.b[r][c];
			if (p) {
				const [x, y] = at(r, c);
				shapes.push(...pieceShapes(p, x, y, s));
			}
		}
		if (d.coords) for (let i = 0; i < 8; i++) {
			shapes.push(text$1(m + (i + .5) * s, capH + fileH / 2, String.fromCharCode(97 + (d.flip ? 7 - i : i)), {
				pt: 8,
				color: GREY$1
			}));
			shapes.push(text$1(m / 2, y0 + (7.5 - i) * s, String(d.flip ? i + 1 : 8 - i), {
				pt: 8,
				color: GREY$1
			}));
		}
		if (cap) shapes.push(text$1(m + 4 * s, capH / 2, cap, {
			pt: 9,
			italic: !error,
			color: error ? "C62828" : INK$2
		}));
		return {
			w: m + 8 * s + .05,
			h: y0 + 8 * s + .05,
			shapes
		};
	}
	const ANIMALS = Object.keys(ANIMAL_SIZES);
	const animalList = (d) => d.animals.split(/[,;\s]+/).map((a) => a.trim().toLowerCase()).filter((a) => ANIMALS.includes(a)).slice(0, 8);
	const ANIMAL_GAP = .4;
	function animalsLatex(d) {
		const h = Math.max(1, Math.min(8, Number(d.size) || 2.5));
		const list = animalList(d);
		return `\\begin{center}\n${(list.length ? list : ["bear"]).map((a) => `\\scalebox{${f(h / (ANIMAL_SIZES[a][1] * PT))}}{\\begin{tikzpicture}\\${a}\\end{tikzpicture}}`).join(`\\hspace{${ANIMAL_GAP}cm}`)}${d.caption.trim() ? `\\\\[4pt]{\\small\\itshape ${texText(d.caption.trim())}}` : ""}\n\\end{center}`;
	}
	function animalsDrawing(d) {
		const h = Math.max(1, Math.min(8, Number(d.size) || 2.5));
		const list = animalList(d);
		const shapes = [];
		let x = 0;
		const capH = d.caption.trim() ? .55 : 0;
		for (const a of list.length ? list : ["bear"]) {
			const [w0, h0] = ANIMAL_SIZES[a];
			const w = h * w0 / h0;
			shapes.push({
				t: "image",
				x,
				y: capH,
				w,
				h,
				href: `animals/${a}.svg`
			});
			x += w + ANIMAL_GAP;
		}
		const W = Math.max(1, x - ANIMAL_GAP);
		if (capH) shapes.push(text$1(W / 2, .22, d.caption.trim(), {
			pt: 9.5,
			italic: true,
			color: "000000"
		}));
		return {
			w: W,
			h: h + capH,
			shapes
		};
	}
	function fancyRender(kind, data) {
		const d = data;
		switch (kind) {
			case "wordart": return {
				drawing: wordArtDrawing(d),
				latex: wordArtLatex(d)
			};
			case "ornament": return {
				drawing: ornamentDrawing(d),
				latex: ornamentLatex(d)
			};
			case "dirtree": return {
				drawing: dirTreeDrawing(d),
				latex: dirTreeLatex(d)
			};
			case "sheet": return {
				table: sheetTable(d),
				latex: sheetLatex(d)
			};
			case "barcode": return {
				drawing: barcodeDrawing(d),
				latex: barcodeLatex(d)
			};
			case "mindmap": return { drawing: mindMapDrawing(d) };
			case "tree": return { drawing: treeDrawing(d) };
			case "annoteq": return {
				drawing: annotEqDrawing(d),
				latex: annotEqLatex(d)
			};
			case "construct": return {
				drawing: constructDrawing(d),
				latex: constructLatex(d)
			};
			case "solid3d": return { drawing: solidDrawing(d) };
			case "molecule3d": return { drawing: moleculeDrawing(d) };
			case "crystal": return { drawing: crystalDrawing(d) };
			case "umlclass": return { drawing: umlClassDrawing(d) };
			case "sequence": return { drawing: sequenceDrawing(d) };
			case "chess": return { drawing: chessDrawing(d) };
			case "animals": return {
				drawing: animalsDrawing(d),
				latex: animalsLatex(d)
			};
		}
	}
	function fancyPackages(kinds) {
		const pkgs = [], defs = [];
		const has = (k) => kinds.has(k);
		if (FANCY_KINDS.some(has)) pkgs.push("xcolor", "tikz", "graphicx");
		if (has("wordart")) {
			pkgs.push("contour", "shadowtext");
			defs.push("\\usetikzlibrary{decorations.text}");
		}
		if (has("ornament")) pkgs.push("pgfornament");
		if (has("dirtree")) pkgs.push("dirtree");
		if (has("sheet")) pkgs.push("booktabs", "colortbl", "[xfp]spreadtab");
		if (has("barcode")) pkgs.push("GS1");
		if (has("annoteq")) {
			pkgs.push("amsmath");
			defs.push("\\usetikzlibrary{arrows.meta}");
		}
		if (has("construct")) pkgs.push("tkz-euclide");
		if (has("animals")) pkgs.push("tikzlings", "tikzducks");
		return {
			pkgs,
			defs
		};
	}
	// src/core/office.ts
	const OFFICE_KINDS = [
		"letterhead",
		"signature",
		"formfields",
		"agenda",
		"actions",
		"certificate",
		"stamp",
		"calendar",
		"contactline",
		"cvsection",
		"fintable",
		"invoice",
		"budget",
		"loan",
		"kpi",
		"waterfall",
		"quote",
		"expenses",
		"timesheet",
		"orgchart",
		"swot",
		"compare",
		"labels",
		"envelope",
		"cards",
		"mailmerge",
		"memo",
		"purchase",
		"pricelist",
		"tickets",
		"infographic",
		"rota",
		"dayjournal",
		"weekjournal",
		"lessonplan",
		"worksheet",
		"rubric",
		"gradebook",
		"seating",
		"classtimetable",
		"reportcomments",
		"moduleoutline",
		"assessbrief",
		"markscheme",
		"readinglist",
		"attendance",
		"exampaper",
		"quiz",
		"reportcards",
		"autotimetable",
		"epigraph",
		"poem",
		"chaptoc",
		"endnotes",
		"floorplan",
		"titleblock",
		"scalebar",
		"rooms",
		"revisions",
		...FIELD_KINDS,
		...FANCY_KINDS
	];
	const OFFICE_NAMES = _objectSpread2(_objectSpread2({
		letterhead: "Letterhead",
		signature: "Signature Block",
		formfields: "Fillable Form",
		agenda: "Meeting Agenda",
		actions: "Action Items",
		certificate: "Certificate",
		stamp: "Stamp",
		calendar: "Calendar",
		contactline: "Contact Line",
		cvsection: "CV Section",
		fintable: "Financial Statement",
		invoice: "Invoice",
		budget: "Budget vs Actual",
		loan: "Loan Schedule",
		kpi: "KPI Cards",
		waterfall: "Waterfall Chart",
		quote: "Quote / Estimate",
		expenses: "Expense Claim",
		timesheet: "Timesheet",
		orgchart: "Org Chart",
		swot: "SWOT Matrix",
		compare: "Comparison Table",
		labels: "Address Labels",
		envelope: "Envelope",
		cards: "Business Cards & Badges",
		mailmerge: "Mail Merge",
		memo: "Memo / Fax Cover",
		purchase: "Purchase Order",
		pricelist: "Price List & Catalogue",
		tickets: "Event & Raffle Tickets",
		rota: "Rota / Shift Schedule",
		dayjournal: "Daily Journal",
		weekjournal: "Weekly Journal",
		lessonplan: "Lesson Plan",
		worksheet: "Worksheet Questions",
		rubric: "Marking Rubric",
		gradebook: "Grade Book",
		seating: "Seating Plan",
		classtimetable: "Class Timetable",
		reportcomments: "Report Comments",
		moduleoutline: "Module Outline",
		assessbrief: "Assessment Brief",
		markscheme: "Marking Scheme",
		readinglist: "Reading List",
		attendance: "Attendance Sheet",
		exampaper: "Exam Paper",
		quiz: "Quiz with Answers",
		reportcards: "Report Cards",
		autotimetable: "Timetable from a list",
		infographic: "Infographic",
		epigraph: "Epigraph",
		poem: "Poem",
		chaptoc: "Chapter TOC",
		endnotes: "Endnotes",
		floorplan: "Floor Plan",
		titleblock: "Title Block",
		scalebar: "Scale & North",
		rooms: "Room Schedule",
		revisions: "Revisions"
	}, FIELD_NAMES), FANCY_NAMES);
	const OFFICE_DEFAULTS = _objectSpread2(_objectSpread2(_objectSpread2({}, FIELD_DEFAULTS), FANCY_DEFAULTS), {}, {
		letterhead: {
			org: "Northbridge Consulting Ltd",
			tagline: "Engineering · Surveys · Advice",
			address: "12 Harbour Street, Bristol BS1 4QA",
			contact: "0117 496 0123 · hello@northbridge.example · northbridge.example",
			style: "bar",
			color: "1F6FB5"
		},
		signature: {
			rows: [["Jane Smith", "Managing Director"], ["Omar Haddad", "Finance Director"]],
			date: true,
			color: "333333"
		},
		formfields: {
			title: "Registration form",
			color: "1F6FB5",
			rows: [
				[
					"Full name",
					"Text",
					""
				],
				[
					"Email",
					"Text",
					""
				],
				[
					"Department",
					"Choice",
					"Finance, Operations, Sales, Research"
				],
				[
					"Attending the dinner",
					"Checkbox",
					""
				],
				[
					"Comments",
					"Multi-line",
					""
				]
			]
		},
		agenda: {
			title: "Board meeting",
			info: "Thursday 4 December 2026 · 10:00 · Room 2.14",
			color: "1F6FB5",
			rows: [
				[
					"10:00",
					"Welcome and apologies",
					"Chair"
				],
				[
					"10:05",
					"Minutes of the last meeting",
					"Secretary"
				],
				[
					"10:15",
					"Quarterly accounts",
					"Finance Director"
				],
				[
					"10:45",
					"New office lease",
					"Operations"
				],
				[
					"11:15",
					"Any other business",
					"All"
				]
			]
		},
		actions: {
			title: "Action items",
			color: "1F6FB5",
			rows: [
				[
					"Circulate the revised budget",
					"Omar",
					"8 Dec",
					"Done"
				],
				[
					"Get three quotes for the lease",
					"Priya",
					"15 Dec",
					"In progress"
				],
				[
					"Book the auditors",
					"Jane",
					"9 Jan",
					"Open"
				]
			]
		},
		certificate: {
			title: "Certificate of Achievement",
			presented: "This certificate is presented to",
			name: "Alex Morgan",
			reason: "for completing the Advanced Health and Safety course with distinction",
			date: "24 November 2026",
			signer: "Jane Smith, Director",
			color: "1F6FB5"
		},
		stamp: {
			text: "APPROVED",
			sub: "24 Nov 2026",
			angle: -12,
			color: "C62828"
		},
		calendar: {
			year: 2026,
			month: 12,
			monday: true,
			color: "1F6FB5",
			rows: [
				["4", "Board meeting"],
				["15", "Lease quotes"],
				["24", "Office closes"]
			]
		},
		fintable: {
			title: "Statement of profit or loss",
			currency: "£",
			years: "2026, 2025",
			brackets: true,
			color: "1F6FB5",
			rows: [
				[
					"Heading",
					"Revenue",
					"",
					""
				],
				[
					"Line",
					"Sales",
					"482000",
					"431500"
				],
				[
					"Line",
					"Other income",
					"12400",
					"9800"
				],
				[
					"Subtotal",
					"Total revenue",
					"",
					""
				],
				[
					"Heading",
					"Expenses",
					"",
					""
				],
				[
					"Line",
					"Cost of sales",
					"-211000",
					"-198300"
				],
				[
					"Line",
					"Staff costs",
					"-148500",
					"-139200"
				],
				[
					"Line",
					"Rent and rates",
					"-36000",
					"-36000"
				],
				[
					"Line",
					"Depreciation",
					"-14200",
					"-12900"
				],
				[
					"Subtotal",
					"Total expenses",
					"",
					""
				],
				[
					"Total",
					"Profit before tax",
					"",
					""
				]
			]
		},
		invoice: {
			from: "Northbridge Consulting Ltd\n12 Harbour Street\nBristol BS1 4QA",
			to: "Harbourside Developments\n3 Quay Road\nBristol BS1 5TT",
			number: "INV-2026-0142",
			date: "24 Nov 2026",
			due: "24 Dec 2026",
			currency: "£",
			vat: 20,
			color: "1F6FB5",
			notes: "Payment by bank transfer within 30 days. Thank you for your business.",
			rows: [
				[
					"Site survey (days)",
					"3",
					"650"
				],
				[
					"Structural report",
					"1",
					"1800"
				],
				[
					"Travel",
					"1",
					"120"
				]
			]
		},
		budget: {
			title: "Department budget, Q3",
			currency: "£",
			color: "1F6FB5",
			rows: [
				[
					"Salaries",
					"120000",
					"118400"
				],
				[
					"Equipment",
					"15000",
					"19250"
				],
				[
					"Travel",
					"8000",
					"5100"
				],
				[
					"Training",
					"6000",
					"6600"
				],
				[
					"Software",
					"9000",
					"8700"
				]
			]
		},
		loan: {
			principal: 25e4,
			rate: 4.5,
			years: 10,
			per: "monthly",
			currency: "£",
			color: "1F6FB5"
		},
		kpi: {
			color: "1F6FB5",
			rows: [
				[
					"Revenue",
					"£494k",
					"+11.4%"
				],
				[
					"Gross margin",
					"57.3%",
					"+1.8 pts"
				],
				[
					"Customers",
					"1,284",
					"+6.2%"
				],
				[
					"Churn",
					"3.1%",
					"-0.4 pts"
				]
			]
		},
		waterfall: {
			currency: "£k",
			start: "Opening cash: 120",
			end: "Closing cash",
			color: "1F6FB5",
			rows: [
				["Sales receipts", "310"],
				["Supplier payments", "-165"],
				["Salaries", "-118"],
				["Loan", "40"],
				["Tax", "-22"]
			]
		},
		memo: {
			kind: "Memo",
			to: "All site staff",
			from: "Jane Smith, Operations Manager",
			cc: "Health and Safety Committee",
			date: "4 December 2026",
			subject: "Fire drill on Thursday",
			pages: "1",
			urgent: false,
			color: "1F6FB5"
		},
		purchase: {
			number: "PO-2026-118",
			supplier: "Northgate Office Supplies Ltd\n12 Mill Lane\nLeeds LS1 4AB",
			deliver: "Northbridge Consulting Ltd\n12 Harbour Street\nBristol BS1 4QA",
			date: "4 Dec 2026",
			needed: "11 Dec 2026",
			currency: "£",
			vat: 20,
			color: "1F6FB5",
			notes: "Please quote this order number on your invoice.",
			rows: [
				[
					"CH-40",
					"Office chair, mesh back",
					"6",
					"129"
				],
				[
					"DK-16",
					"Desk, height-adjustable",
					"2",
					"349"
				],
				[
					"PP-A4",
					"Copier paper, A4 (box of 5 reams)",
					"10",
					"21.50"
				]
			]
		},
		pricelist: {
			title: "Price list 2027",
			currency: "£",
			color: "1F6FB5",
			note: "Prices include VAT. Free delivery on orders over £50.",
			rows: [
				["Coffee"],
				[
					"C-01",
					"Espresso",
					"Single shot, Brazilian blend",
					"2.20"
				],
				[
					"C-02",
					"Flat white",
					"Double shot with steamed milk",
					"3.10"
				],
				["Cakes"],
				[
					"K-01",
					"Carrot cake",
					"With cream-cheese icing",
					"3.50"
				],
				[
					"K-02",
					"Lemon drizzle",
					"A slice",
					"2.90"
				]
			]
		},
		tickets: {
			style: "event",
			event: "Winter Concert",
			when: "Saturday 12 December 2026, 7.30 pm",
			where: "St Mary's Hall, Riverside",
			price: "£8",
			first: 1,
			count: 10,
			color: "1F6FB5"
		},
		rota: {
			title: "Rota - week of 7 December 2026",
			days: "Mon, Tue, Wed, Thu, Fri, Sat, Sun",
			key: "E early 7-15, L late 14-22, N night 22-7, - off",
			color: "1F6FB5",
			rows: [
				[
					"Amira",
					"E",
					"E",
					"L",
					"L",
					"-",
					"-",
					"N"
				],
				[
					"Ben",
					"L",
					"L",
					"-",
					"E",
					"E",
					"N",
					"-"
				],
				[
					"Chloe",
					"-",
					"N",
					"N",
					"-",
					"L",
					"E",
					"E"
				],
				[
					"Dev",
					"N",
					"-",
					"E",
					"E",
					"N",
					"L",
					"L"
				]
			]
		},
		dayjournal: {
			date: "Friday 4 December 2026",
			start: 7,
			end: 20,
			priorities: 3,
			habits: "Water, Exercise, Read, Sleep 8 h",
			color: "1F6FB5"
		},
		weekjournal: {
			week: "Week of 7 December 2026",
			goals: 3,
			habits: "Exercise, Read, No phone after 10",
			color: "1F6FB5"
		},
		lessonplan: {
			title: "Lesson plan: Photosynthesis",
			info: "Year 8 Science · 60 minutes · Room S2 · Mrs Patel",
			color: "2E7D32",
			objectives: "Name what a plant needs for photosynthesis\nWrite the word equation\nExplain why leaves are green",
			rows: [
				[
					"0-10",
					"Starter: what do plants eat? Think, pair, share",
					"Slide 1"
				],
				[
					"10-25",
					"Demonstration: pondweed in light and in the dark",
					"Lamp, pondweed, test tubes"
				],
				[
					"25-45",
					"Pairs: label the leaf diagram and write the equation",
					"Worksheet 3"
				],
				[
					"45-55",
					"Quiz: five questions on mini whiteboards",
					"Whiteboards"
				],
				[
					"55-60",
					"Plenary: exit ticket",
					"Sticky notes"
				]
			]
		},
		worksheet: {
			title: "Fractions - practice",
			lines: 2,
			color: "1F6FB5",
			rows: [
				["Write three fifths as a decimal.", "1"],
				["Simplify 12/18.", "1"],
				["Which is larger, 3/4 or 5/8? Explain how you know.", "2"],
				["A cake is cut into 8 slices. Sam eats 3. What fraction is left?", "2"]
			]
		},
		rubric: {
			title: "Marking rubric: persuasive essay",
			levels: "Excellent (4), Good (3), Developing (2), Beginning (1)",
			color: "6A1B9A",
			rows: [
				[
					"Argument",
					"Clear, convincing position all through",
					"Clear position, mostly supported",
					"Position stated but weakly supported",
					"No clear position"
				],
				[
					"Evidence",
					"Strong, varied and well explained",
					"Relevant, some explanation",
					"Little or loosely related",
					"None"
				],
				[
					"Organisation",
					"Logical, with smooth links",
					"Mostly logical",
					"Hard to follow in places",
					"No clear order"
				],
				[
					"Language",
					"Precise and persuasive; no errors",
					"Clear; few errors",
					"Plain; several errors",
					"Errors get in the way"
				]
			]
		},
		gradebook: {
			title: "Grade book - 9B Mathematics",
			tasks: "Test 1, Homework, Project, Test 2",
			outOf: "40, 20, 50, 40",
			color: "1F6FB5",
			rows: [
				[
					"Ali Khan",
					"34",
					"18",
					"42",
					"36"
				],
				[
					"Bea Jones",
					"28",
					"15",
					"38",
					"31"
				],
				[
					"Chen Wei",
					"39",
					"20",
					"47",
					"38"
				],
				[
					"Dara O'Neill",
					"22",
					"12",
					"35",
					"27"
				]
			]
		},
		seating: {
			title: "Seating plan - 9B, Room 12",
			cols: 3,
			rowsN: 3,
			color: "1F6FB5",
			names: "Ali, Bea, Chen, Dara, Eve, Finn, Gita, Hugo, Isla, Jay, Kemi, Leo, Mia, Noor, Oscar, Pia, Raj, Sara"
		},
		classtimetable: {
			title: "Timetable - 9B",
			days: "Monday, Tuesday, Wednesday, Thursday, Friday",
			color: "00838F",
			rows: [
				[
					"1  8:50",
					"Maths",
					"English",
					"Science",
					"Maths",
					"History"
				],
				[
					"2  9:50",
					"English",
					"French",
					"Maths",
					"Science",
					"English"
				],
				[
					"Break",
					"",
					"",
					"",
					"",
					""
				],
				[
					"3  11:10",
					"Science",
					"PE",
					"Geography",
					"English",
					"Art"
				],
				[
					"4  12:10",
					"History",
					"Maths",
					"Music",
					"Computing",
					"PE"
				]
			]
		},
		reportcomments: {
			title: "End-of-term reports - 9B Science",
			color: "1F6FB5",
			rows: [[
				"Ali Khan",
				"A",
				"Ali works with care and asks thoughtful questions. Next step: show every step of his working."
			], [
				"Bea Jones",
				"B",
				"Bea has grown in confidence in practicals. Next step: revise the key terms each week."
			]]
		},
		moduleoutline: {
			title: "Module outline: CHEM2041 Surface Science",
			info: "Semester 1 · 20 credits · Dr G. Kerherve · Lectures Mon 10:00, Lab Thu 14:00",
			color: "1F6FB5",
			rows: [
				[
					"1",
					"Introduction: why surfaces matter",
					"Attard & Barnes, ch. 1",
					""
				],
				[
					"2",
					"Ultra-high vacuum and clean surfaces",
					"ch. 2",
					"Problem sheet 1"
				],
				[
					"3",
					"Surface structure and LEED",
					"ch. 3",
					""
				],
				[
					"4",
					"Photoelectron spectroscopy (XPS)",
					"ch. 4; Watts & Wolstenholme",
					"Lab report 1 due"
				],
				[
					"5",
					"Adsorption and catalysis",
					"ch. 5",
					"Problem sheet 2"
				],
				[
					"6",
					"Reading week",
					"",
					""
				]
			]
		},
		assessbrief: {
			title: "Assessment brief: Lab report 1",
			module: "CHEM2041 Surface Science",
			weight: "30 %",
			deadline: "Friday 30 October 2026, 16:00",
			length: "2,000 words",
			submit: "Online, as a PDF",
			color: "1F6FB5",
			outcomes: "Interpret XPS spectra of oxidised metal surfaces\nRelate binding energy shifts to chemical state\nReport results clearly with figures and references",
			task: "Analyse the Ti 2p and O 1s spectra you recorded. Fit each spectrum, identify the oxidation states present, and discuss how the surface changed with annealing."
		},
		markscheme: {
			title: "Marking scheme: Lab report 1",
			color: "1F6FB5",
			rows: [
				[
					"Introduction",
					"Aim stated; context and theory with references",
					"10"
				],
				[
					"Method",
					"Enough detail to repeat the experiment",
					"10"
				],
				[
					"Results",
					"Spectra fitted and shown clearly, with uncertainties",
					"30"
				],
				[
					"Discussion",
					"Chemical states identified and justified",
					"35"
				],
				[
					"Presentation",
					"Clear figures, units, references",
					"15"
				]
			]
		},
		readinglist: {
			title: "Reading list: Surface Science",
			color: "1F6FB5",
			rows: [
				[
					"Essential",
					"Attard, G. and Barnes, C.",
					"Surfaces (Oxford Chemistry Primers)",
					"1998"
				],
				[
					"Essential",
					"Watts, J. F. and Wolstenholme, J.",
					"An Introduction to Surface Analysis by XPS and AES",
					"2019"
				],
				[
					"Recommended",
					"Kolasinski, K. W.",
					"Surface Science: Foundations of Catalysis and Nanoscience",
					"2020"
				],
				[
					"Further",
					"Hüfner, S.",
					"Photoelectron Spectroscopy",
					"2003"
				]
			]
		},
		exampaper: {
			school: "Riverside Academy",
			subject: "GCSE Chemistry",
			paper: "Paper 1: Atomic structure and bonding (Higher tier)",
			time: "1 hour",
			lines: 2,
			answerKey: false,
			color: "1F6FB5",
			instructions: "Use black ink or black ball-point pen.\nAnswer all questions in the spaces provided.\nYou may use a calculator.\nThe marks for each question are shown in brackets.",
			rows: [
				[
					"Give the relative charge and relative mass of a proton.",
					"2",
					"Charge +1; mass 1"
				],
				[
					"An atom of sodium has 11 protons and a mass number of 23. How many neutrons does it have?",
					"1",
					"12"
				],
				[
					"Explain why sodium chloride has a high melting point.",
					"3",
					"Giant ionic lattice; strong electrostatic forces between oppositely charged ions; much energy needed to overcome them"
				],
				[
					"Draw a dot-and-cross diagram for a molecule of water and name the type of bond.",
					"3",
					"Two shared pairs between O and each H, two lone pairs on O; covalent bonds"
				]
			]
		},
		quiz: {
			title: "Quiz: the water cycle",
			teacher: false,
			color: "00838F",
			rows: [
				[
					"Multiple choice",
					"What is the change from water vapour to liquid water called?",
					"Evaporation | Condensation | Precipitation | Transpiration",
					"B"
				],
				[
					"True-false",
					"Most of the water on Earth is fresh water.",
					"",
					"False"
				],
				[
					"Multiple choice",
					"Which process releases water vapour from the leaves of plants?",
					"Infiltration | Run-off | Transpiration | Melting",
					"C"
				],
				[
					"Matching",
					"Match each word to its meaning.",
					"Evaporation = liquid to gas | Condensation = gas to liquid | Precipitation = rain, snow or hail | Collection = water gathering in oceans and lakes",
					""
				],
				[
					"True-false",
					"The Sun's energy drives the water cycle.",
					"",
					"True"
				]
			]
		},
		reportcards: {
			school: "Riverside Academy",
			term: "Autumn term 2026 · Year 9",
			perPage: true,
			signatures: "Form tutor, Head of Year, Parent or carer",
			color: "1F6FB5",
			rows: [
				[
					"Ali Khan",
					"English",
					"B",
					"Thoughtful reader; writes with growing confidence."
				],
				[
					"",
					"Mathematics",
					"72 %",
					"Accurate and quick; show every step of the working."
				],
				[
					"",
					"Science",
					"A",
					"Careful in practicals and asks good questions."
				],
				[
					"",
					"History",
					"B",
					"Uses evidence well in extended answers."
				],
				[
					"Bea Jones",
					"English",
					"A",
					"An excellent, imaginative writer."
				],
				[
					"",
					"Mathematics",
					"58 %",
					"Revise fractions and percentages each week."
				],
				[
					"",
					"Science",
					"B",
					"Has grown in confidence in practical work."
				],
				[
					"",
					"History",
					"A",
					"Clear, well-argued essays."
				]
			]
		},
		autotimetable: {
			title: "Timetable - Physics, Year 2, Semester 1",
			days: "Monday, Tuesday, Wednesday, Thursday, Friday",
			periods: 6,
			times: "9:00, 10:00, 11:00, 12:00, 14:00, 15:00",
			color: "00838F",
			rows: [
				[
					"PHYS2010 Quantum Mechanics",
					"Dr Evans",
					"LT1",
					"3",
					"1"
				],
				[
					"PHYS2020 Electromagnetism",
					"Prof. Ahmed",
					"LT1",
					"2",
					"1"
				],
				[
					"PHYS2030 Thermal Physics",
					"Dr Evans",
					"LT2",
					"2",
					"1"
				],
				[
					"PHYS2040 Lab",
					"Dr Kerherve",
					"Lab B",
					"2",
					"3"
				],
				[
					"PHYS2050 Maths Methods",
					"Dr Li",
					"LT2",
					"2",
					"1"
				],
				[
					"PHYS2060 Computing",
					"Dr Li",
					"PC Lab",
					"1",
					"2"
				],
				[
					"Tutorials",
					"Prof. Ahmed",
					"Room 214",
					"1",
					"1"
				]
			]
		},
		infographic: {
			title: "Riverside Academy in numbers",
			cols: 3,
			color: "1F6FB5",
			rows: [
				[
					"users",
					"1,240",
					"students"
				],
				[
					"graduation-cap",
					"94 %",
					"pass rate at GCSE"
				],
				[
					"book",
					"18,000",
					"books in the library"
				],
				[
					"star",
					"Good",
					"Ofsted rating"
				],
				[
					"globe",
					"32",
					"languages spoken"
				],
				[
					"flask",
					"6",
					"science labs"
				]
			]
		},
		attendance: {
			title: "Attendance - CHEM2041 labs",
			sessions: "Wk 1, Wk 2, Wk 3, Wk 4, Wk 5, Wk 6, Wk 7, Wk 8",
			color: "1F6FB5",
			rows: [
				["Ali Khan"],
				["Bea Jones"],
				["Chen Wei"],
				["Dara O'Neill"],
				["Eve Smith"]
			]
		},
		quote: {
			kind: "Quote",
			from: "Northbridge Consulting Ltd\n12 Harbour Street\nBristol BS1 4QA",
			to: "Harbourside Developments\n3 Quay Road\nBristol BS1 5TT",
			number: "Q-2026-031",
			date: "24 Nov 2026",
			valid: "24 Dec 2026",
			currency: "£",
			vat: 20,
			accept: true,
			color: "1F6FB5",
			notes: "Prices are fixed until the date above. Work starts within two weeks of acceptance.",
			rows: [
				[
					"Site survey (days)",
					"3",
					"650"
				],
				[
					"Structural report",
					"1",
					"1800"
				],
				[
					"Planning drawings",
					"1",
					"950"
				]
			]
		},
		expenses: {
			name: "Priya Shah",
			period: "November 2026",
			currency: "£",
			color: "1F6FB5",
			rows: [
				[
					"03 Nov",
					"Train to Leeds, return",
					"Travel",
					"86.40"
				],
				[
					"03 Nov",
					"Hotel, one night",
					"Accommodation",
					"112.00"
				],
				[
					"04 Nov",
					"Lunch with client",
					"Meals",
					"38.50"
				],
				[
					"12 Nov",
					"Conference fee",
					"Training",
					"195.00"
				]
			]
		},
		timesheet: {
			name: "Alex Morgan",
			period: "Week of 23 Nov 2026",
			rate: "45",
			currency: "£",
			color: "1F6FB5",
			rows: [
				[
					"Mon 23",
					"Harbourside: site survey",
					"7.5"
				],
				[
					"Tue 24",
					"Harbourside: report",
					"6"
				],
				[
					"Tue 24",
					"Internal: training",
					"1.5"
				],
				[
					"Wed 25",
					"Quay Road: drawings",
					"8"
				],
				[
					"Thu 26",
					"Quay Road: drawings",
					"7"
				],
				[
					"Fri 27",
					"Admin and planning",
					"4"
				]
			]
		},
		orgchart: {
			color: "1F6FB5",
			rows: [
				[
					"Jane Smith",
					"Managing Director",
					""
				],
				[
					"Omar Haddad",
					"Finance Director",
					"Jane Smith"
				],
				[
					"Priya Shah",
					"Head of Engineering",
					"Jane Smith"
				],
				[
					"Leo Brandt",
					"Head of Sales",
					"Jane Smith"
				],
				[
					"Ana Costa",
					"Accountant",
					"Omar Haddad"
				],
				[
					"Alex Morgan",
					"Senior Engineer",
					"Priya Shah"
				],
				[
					"Sam Okafor",
					"Engineer",
					"Priya Shah"
				],
				[
					"Mia Russo",
					"Account Manager",
					"Leo Brandt"
				]
			]
		},
		swot: {
			color: "1F6FB5",
			titles: [
				"Strengths",
				"Weaknesses",
				"Opportunities",
				"Threats"
			],
			items: [
				"Experienced survey team\nStrong local reputation\nOwn drone equipment",
				"Small sales team\nFew repeat contracts",
				"New harbour redevelopment\nGreen-building grants\nDigital twin services",
				"Larger national firms\nRising insurance costs"
			]
		},
		compare: {
			title: "Plans compared",
			options: "Basic, Standard, Premium",
			color: "1F6FB5",
			rows: [
				[
					"Price per month",
					"£9",
					"£19",
					"£39"
				],
				[
					"Users",
					"1",
					"5",
					"Unlimited"
				],
				[
					"Cloud storage",
					"10 GB",
					"100 GB",
					"1 TB"
				],
				[
					"Email support",
					"yes",
					"yes",
					"yes"
				],
				[
					"Phone support",
					"no",
					"yes",
					"yes"
				],
				[
					"Custom domain",
					"no",
					"no",
					"yes"
				]
			]
		},
		labels: {
			sheet: "L7160",
			fill: false,
			outline: true,
			color: "333333",
			addresses: "Harbourside Developments\n3 Quay Road\nBristol BS1 5TT\n\nDr Ana Costa\n14 Elm Grove\nBath BA1 2PQ\n\nMr Leo Brandt\nFlat 2, 9 Park Row\nLeeds LS1 5HD"
		},
		envelope: {
			size: "DL",
			color: "333333",
			from: "Northbridge Consulting Ltd\n12 Harbour Street\nBristol BS1 4QA",
			to: "Harbourside Developments\n3 Quay Road\nBristol BS1 5TT"
		},
		cards: {
			style: "card",
			org: "Northbridge Consulting Ltd",
			address: "12 Harbour Street, Bristol BS1 4QA · northbridge.example",
			fill: true,
			outline: true,
			color: "1F6FB5",
			rows: [[
				"Jane Smith",
				"Managing Director",
				"0117 496 0123",
				"jane@northbridge.example"
			], [
				"Omar Haddad",
				"Finance Director",
				"0117 496 0124",
				"omar@northbridge.example"
			]]
		},
		mailmerge: {
			fields: "Name, Address, Amount",
			newpage: true,
			color: "1F6FB5",
			rows: [
				[
					"Dr Ana Costa",
					"14 Elm Grove | Bath BA1 2PQ",
					"£120"
				],
				[
					"Mr Leo Brandt",
					"Flat 2, 9 Park Row | Leeds LS1 5HD",
					"£85"
				],
				[
					"Ms Priya Shah",
					"7 Mill Lane | York YO1 7HU",
					"£240"
				]
			]
		},
		contactline: {
			phone: "0117 496 0123",
			email: "hello@northbridge.example",
			web: "northbridge.example",
			address: "12 Harbour Street, Bristol BS1 4QA",
			linkedin: "",
			align: "center",
			color: "1F6FB5"
		},
		cvsection: {
			title: "Experience",
			rows: [[
				"2021–",
				"Project Manager",
				"Northbridge Consulting, Bristol. Surveys and planning applications for clients across the South West."
			], [
				"2017–2021",
				"Assistant Surveyor",
				"Harbour & Co., Plymouth."
			]]
		},
		epigraph: {
			quote: "The good thing about science is that it is true whether or not you believe in it.",
			source: "Neil deGrasse Tyson",
			color: "333333"
		},
		poem: {
			title: "The Tide",
			color: "333333",
			text: "The tide comes in along the sand,\nand slowly smooths what we had planned;\n\nit leaves a shell, it takes a stone,\nand leaves the shore once more alone."
		},
		chaptoc: {
			title: "In this chapter",
			color: "333333"
		},
		endnotes: { color: "333333" },
		floorplan: {
			dims: true,
			areas: true,
			color: "333333",
			rooms: [
				[
					"Living room",
					"0",
					"0",
					"5",
					"4"
				],
				[
					"Kitchen",
					"5",
					"0",
					"3.5",
					"4"
				],
				[
					"Bedroom",
					"0",
					"4",
					"4",
					"3.2"
				],
				[
					"Bathroom",
					"4",
					"4",
					"2",
					"3.2"
				],
				[
					"Hall",
					"6",
					"4",
					"2.5",
					"3.2"
				]
			],
			openings: [
				[
					"Door",
					"6.5",
					"0",
					"0.9",
					"h"
				],
				[
					"Window",
					"1.5",
					"0",
					"1.8",
					"h"
				],
				[
					"Window",
					"8.5",
					"1",
					"1.4",
					"v"
				],
				[
					"Door",
					"6",
					"4.8",
					"0.8",
					"v"
				],
				[
					"Door",
					"4.5",
					"4",
					"0.8",
					"h"
				],
				[
					"Window",
					"1",
					"7.2",
					"1.6",
					"h"
				]
			]
		},
		titleblock: {
			firm: "Morgan & Reid Architects",
			project: "Harbourside House",
			client: "Harbourside Developments",
			title: "Ground floor plan",
			number: "HH-A-101",
			scale: "1:100 @ A3",
			date: "Nov 2026",
			drawn: "AM",
			checked: "JR",
			revision: "B",
			color: "333333"
		},
		scalebar: {
			scale: "1:100",
			length: 5,
			north: true,
			angle: 0,
			color: "333333"
		},
		rooms: {
			color: "1F6FB5",
			rows: [
				[
					"Living room",
					"5",
					"4",
					"Oak boards",
					""
				],
				[
					"Kitchen",
					"3.5",
					"4",
					"Porcelain tiles",
					"Underfloor heating"
				],
				[
					"Bedroom",
					"4",
					"3.2",
					"Carpet",
					""
				],
				[
					"Bathroom",
					"2",
					"3.2",
					"Porcelain tiles",
					"Wet room"
				],
				[
					"Hall",
					"2.5",
					"3.2",
					"Oak boards",
					""
				]
			]
		},
		revisions: {
			color: "1F6FB5",
			rows: [[
				"A",
				"02 Oct 2026",
				"First issue for planning",
				"AM"
			], [
				"B",
				"24 Nov 2026",
				"Kitchen window enlarged; hall door moved",
				"AM"
			]]
		}
	});
	const hex$1 = (c) => (/^#?[0-9a-fA-F]{6}$/.test(c) ? c.replace("#", "") : "1F6FB5").toUpperCase();
	const INK$1 = "333333";
	const GREY = "888888";
	const GOOD = "2E7D32";
	const BAD = "C62828";
	const num = (s) => {
		const v = parseFloat(String(s !== null && s !== void 0 ? s : "").replace(/[£$€¥,\s]/g, "").replace(/^\((.*)\)$/, "-$1"));
		return Number.isFinite(v) ? v : NaN;
	};
	const has = (s) => Number.isFinite(num(s));
	const lines = (s) => s.split("\n").map((l) => l.trim()).filter(Boolean);
	function money(n, cur = "", dp = 0, brackets = true) {
		if (!Number.isFinite(n)) return "";
		const a = Math.abs(n).toFixed(dp).split(".");
		const s = a[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (a[1] ? "." + a[1] : "");
		if (n < 0 && Math.abs(n) >= .5 * 10 ** -dp) return brackets ? `(${cur}${s})` : `-${cur}${s}`;
		return cur + s;
	}
	function tex$1(s) {
		return String(s).replace(/[\\{}$&#^_%~]/g, (c) => c === "\\" ? "\\textbackslash{}" : c === "^" ? "\\^{}" : c === "~" ? "\\~{}" : "\\" + c);
	}
	const text = (x, y, s, o = {}) => _objectSpread2({
		t: "text",
		x,
		y,
		s,
		size: 9.5,
		color: INK$1
	}, o);
	function tableLatex(t) {
		const C = hex$1(t.color);
		const n = t.cols.length;
		const wide = t.cols.some((c) => c.width) ? (c) => !!c.width : (c) => c === t.cols.find((x) => x.align === "l");
		const spec = t.cols.map((c) => wide(c) ? ">{\\raggedright\\arraybackslash}X" : c.align).join("");
		const out = [`\\begingroup\\definecolor{kO}{HTML}{${C}}\\par\\medskip\\noindent\\begin{minipage}{\\linewidth}`];
		if (t.title) out.push(`{\\Large\\bfseries\\color{kO}${tex$1(t.title)}}\\par\\bigskip\\noindent`);
		if (t.info) {
			const block = (ls, align) => ls.length ? `\\begin{minipage}[t]{0.48\\linewidth}${align}${ls.map((l, i) => i === 0 ? `\\textbf{${tex$1(l)}}` : tex$1(l)).join("\\\\")}\\end{minipage}` : `\\begin{minipage}[t]{0.48\\linewidth}\\mbox{}\\end{minipage}`;
			if (!t.info[1].length) out.push(`{\\raggedright ${t.info[0].map((l, i) => i === 0 ? `\\textbf{${tex$1(l)}}` : tex$1(l)).join("\\\\")}\\par}\\vspace{1.2cm}\\noindent`);
			else out.push(`${block(t.info[0], "\\raggedright ")}\\hfill${block(t.info[1], "\\raggedleft ")}\\par\\vspace{1.2cm}\\noindent`);
		}
		out.push(`{\\setlength{\\tabcolsep}{6pt}\\renewcommand{\\arraystretch}{1.45}\\begin{tabularx}{\\linewidth}{${spec}}`, "\\toprule");
		if (t.header) out.push(`\\rowcolor{kO!12}${t.header.map((h) => `\\textbf{${tex$1(h)}}`).join(" & ")} \\\\`, "\\midrule");
		for (const r of t.rows) {
			const cell = (s, i) => {
				var _r$colors;
				if (s === "✓") return `\\textcolor[HTML]{${GOOD}}{\\ensuremath{\\checkmark}}`;
				if (s === "✗") return `\\textcolor[HTML]{${BAD}}{\\ensuremath{\\boldsymbol{\\times}}}`;
				let v = (s === "✓" ? s : tex$1(s).replaceAll("✓", "\\ensuremath{\\checkmark}")).replaceAll("☐", "\\ensuremath{\\square}").replaceAll("○", "\\ensuremath{\\bigcirc}").replace(/(?:\\_){8,}/g, "\\hrulefill");
				const col = (_r$colors = r.colors) === null || _r$colors === void 0 ? void 0 : _r$colors[i];
				if (col) v = `\\textcolor[HTML]{${hex$1(col)}}{${v}}`;
				if (r.style === "subtotal" || r.style === "total" || r.style === "heading") v = `\\textbf{${v}}`;
				if (r.style === "muted") v = `\\textcolor{gray}{${v}}`;
				return v;
			};
			if (r.style === "heading") {
				var _r$cells$;
				out.push(`\\multicolumn{${n}}{l}{\\textbf{\\color{kO}${tex$1((_r$cells$ = r.cells[0]) !== null && _r$cells$ !== void 0 ? _r$cells$ : "")}}} \\\\`);
				continue;
			}
			if (r.style === "subtotal") out.push(`\\cmidrule(l){2-${n}}`);
			if (r.style === "total") out.push("\\midrule");
			out.push(`${r.cells.map(cell).join(" & ")} \\\\`);
			if (r.style === "total") out.push("\\midrule[0.8pt]");
		}
		out.push("\\bottomrule", "\\end{tabularx}}\\par");
		if (t.note) {
			const ls = t.note.split("\n");
			const sig = ls.filter((l) => /_{5,}/.test(l)), text = ls.filter((l) => !/_{5,}/.test(l));
			if (text.length) out.push(`\\vspace{0.8cm}\\noindent{\\small\\raggedright\\color{gray}${text.map(tex$1).join("\\\\[4pt]\n")}\\par}`);
			if (sig.length) out.push(`\\vspace{1.6cm}\\noindent{\\small\\raggedright ${sig.map(tex$1).join("\\\\[1cm]\n")}\\par}`);
		}
		out.push("\\end{minipage}\\par\\medskip\\endgroup");
		return out.join("\n");
	}
	const STATUS_COLOR = {
		done: GOOD,
		"in progress": "E65100",
		open: BAD,
		late: BAD
	};
	function finTable(d) {
		const years = d.years.split(",").map((y) => y.trim()).filter(Boolean).slice(0, 4);
		const nY = Math.max(1, years.length);
		const cur = d.currency;
		const fmt = (v) => money(v, cur, 0, d.brackets);
		let section = Array(nY).fill(0), subs = Array(nY).fill(0), anySub = false, lineSum = Array(nY).fill(0);
		const rows = [];
		for (const r of d.rows) {
			var _r$4;
			const type = (r[0] || "Line").toLowerCase();
			const vals = Array.from({ length: nY }, (_, i) => {
				var _r;
				return (_r = r[2 + i]) !== null && _r !== void 0 ? _r : "";
			});
			if (type === "heading") {
				var _r$;
				rows.push({
					cells: [(_r$ = r[1]) !== null && _r$ !== void 0 ? _r$ : ""],
					style: "heading"
				});
				section = Array(nY).fill(0);
				continue;
			}
			if (type === "subtotal") {
				var _r$2;
				const v = vals.map((s, i) => has(s) ? num(s) : section[i]);
				v.forEach((x, i) => {
					subs[i] += x;
				});
				anySub = true;
				rows.push({
					cells: [(_r$2 = r[1]) !== null && _r$2 !== void 0 ? _r$2 : "", ...v.map(fmt)],
					style: "subtotal"
				});
				section = Array(nY).fill(0);
				continue;
			}
			if (type === "total") {
				var _r$3;
				const base = anySub ? subs : lineSum;
				const v = vals.map((s, i) => has(s) ? num(s) : base[i] + (anySub ? section[i] : 0));
				rows.push({
					cells: [(_r$3 = r[1]) !== null && _r$3 !== void 0 ? _r$3 : "", ...v.map(fmt)],
					style: "total"
				});
				subs = Array(nY).fill(0);
				lineSum = Array(nY).fill(0);
				section = Array(nY).fill(0);
				anySub = false;
				continue;
			}
			const v = vals.map(num);
			v.forEach((x, i) => {
				if (Number.isFinite(x)) {
					section[i] += x;
					lineSum[i] += x;
				}
			});
			rows.push({ cells: [(_r$4 = r[1]) !== null && _r$4 !== void 0 ? _r$4 : "", ...v.map((x) => Number.isFinite(x) ? fmt(x) : "")] });
		}
		return {
			title: d.title,
			cols: [{
				align: "l",
				width: 7
			}, ...years.map(() => ({ align: "r" }))],
			header: ["", ...years],
			rows,
			color: d.color,
			note: d.brackets ? "Figures in brackets are negative." : void 0
		};
	}
	function invoiceTotals(d) {
		const items = d.rows.map((r) => {
			var _r$5;
			return {
				desc: (_r$5 = r[0]) !== null && _r$5 !== void 0 ? _r$5 : "",
				qty: num(r[1]),
				price: num(r[2])
			};
		});
		const net = items.reduce((s, i) => s + (Number.isFinite(i.qty * i.price) ? i.qty * i.price : 0), 0);
		const vat = net * (Number(d.vat) || 0) / 100;
		return {
			items,
			net,
			vat,
			total: net + vat
		};
	}
	function invoiceTable(d) {
		const { items, net, vat, total } = invoiceTotals(d);
		const m = (v) => money(v, d.currency, 2, false);
		const rows = items.map((i) => ({ cells: [
			i.desc,
			Number.isFinite(i.qty) ? String(i.qty) : "",
			m(i.price),
			m(i.qty * i.price)
		] }));
		rows.push({
			cells: [
				"",
				"",
				"Subtotal",
				m(net)
			],
			style: "subtotal"
		});
		rows.push({
			cells: [
				"",
				"",
				`VAT ${Number(d.vat) || 0}%`,
				m(vat)
			],
			style: "muted"
		});
		rows.push({
			cells: [
				"",
				"",
				"Total due",
				m(total)
			],
			style: "total"
		});
		return {
			title: `Invoice ${d.number}`,
			info: [lines(d.to).length ? ["Bill to", ...lines(d.to)] : [], [
				...lines(d.from),
				`Date: ${d.date}`,
				`Due: ${d.due}`
			]],
			cols: [
				{
					align: "l",
					width: 7.5
				},
				{ align: "r" },
				{ align: "r" },
				{ align: "r" }
			],
			header: [
				"Description",
				"Qty",
				"Unit price",
				"Amount"
			],
			rows,
			note: d.notes || void 0,
			color: d.color
		};
	}
	function quoteTable(d) {
		const t = invoiceTable(_objectSpread2(_objectSpread2({}, d), {}, {
			due: "",
			number: d.number
		}));
		const word = d.kind === "Estimate" ? "Estimate" : "Quote";
		const notes = [d.notes, d.accept ? "Accepted by: ______________________   Date: ____________" : ""].filter(Boolean).join("\n");
		return _objectSpread2(_objectSpread2({}, t), {}, {
			title: `${word} ${d.number}`,
			info: [lines(d.to).length ? ["Prepared for", ...lines(d.to)] : [], [
				...lines(d.from),
				`Date: ${d.date}`,
				`Valid until: ${d.valid}`
			]],
			rows: t.rows.map((r) => r.style === "total" ? _objectSpread2(_objectSpread2({}, r), {}, { cells: [
				...r.cells.slice(0, 2),
				"Total",
				r.cells[3]
			] }) : r),
			note: notes || void 0
		});
	}
	function expensesTotal(d) {
		return d.rows.reduce((s, r) => s + (has(r[3]) ? num(r[3]) : 0), 0);
	}
	function expensesTable(d) {
		var _cats$get;
		const m = (v) => money(v, d.currency, 2, false);
		const rows = d.rows.map((r) => {
			var _r$6, _r$7, _r$8;
			return { cells: [
				(_r$6 = r[0]) !== null && _r$6 !== void 0 ? _r$6 : "",
				(_r$7 = r[1]) !== null && _r$7 !== void 0 ? _r$7 : "",
				(_r$8 = r[2]) !== null && _r$8 !== void 0 ? _r$8 : "",
				has(r[3]) ? m(num(r[3])) : ""
			] };
		});
		const cats = /* @__PURE__ */ new Map();
		for (const r of d.rows) if (has(r[3])) cats.set(r[2] || "Other", ((_cats$get = cats.get(r[2] || "Other")) !== null && _cats$get !== void 0 ? _cats$get : 0) + num(r[3]));
		if (cats.size > 1 && cats.size < d.rows.length) for (const [c, v] of cats) rows.push({
			cells: [
				"",
				"",
				c,
				m(v)
			],
			style: "muted"
		});
		rows.push({
			cells: [
				"",
				"",
				"Total claimed",
				m(expensesTotal(d))
			],
			style: "total"
		});
		return {
			title: "Expense claim",
			info: [[d.name, d.period], []],
			cols: [
				{ align: "l" },
				{
					align: "l",
					width: 6.5
				},
				{ align: "l" },
				{ align: "r" }
			],
			header: [
				"Date",
				"Item",
				"Category",
				"Amount"
			],
			rows,
			color: d.color,
			note: "Receipts attached.\nClaimed by: ______________________   Approved by: ______________________"
		};
	}
	function timesheetTotals(d) {
		const hours = d.rows.reduce((s, r) => s + (has(r[2]) ? num(r[2]) : 0), 0);
		const rate = num(d.rate);
		return {
			hours,
			rate,
			amount: Number.isFinite(rate) ? hours * rate : NaN
		};
	}
	function timesheetTable(d) {
		const { hours, rate, amount } = timesheetTotals(d);
		const h = (v) => Number.isInteger(v) ? String(v) : v.toFixed(2).replace(/0$/, "");
		const rows = d.rows.map((r) => {
			var _r$9, _r$10;
			return { cells: [
				(_r$9 = r[0]) !== null && _r$9 !== void 0 ? _r$9 : "",
				(_r$10 = r[1]) !== null && _r$10 !== void 0 ? _r$10 : "",
				has(r[2]) ? h(num(r[2])) : ""
			] };
		});
		rows.push({
			cells: [
				"",
				"Total hours",
				h(hours)
			],
			style: "total"
		});
		if (Number.isFinite(rate)) rows.push({
			cells: [
				"",
				`At ${money(rate, d.currency, 2, false)} an hour`,
				money(amount, d.currency, 2, false)
			],
			style: "subtotal"
		});
		return {
			title: "Timesheet",
			info: [[d.name, d.period], []],
			cols: [
				{ align: "l" },
				{
					align: "l",
					width: 8.5
				},
				{ align: "r" }
			],
			header: [
				"Day",
				"Task",
				"Hours"
			],
			rows,
			color: d.color,
			note: "Signed: ______________________   Approved: ______________________"
		};
	}
	function budgetTable(d) {
		const m = (v) => money(v, d.currency, 0, true);
		let tb = 0, ta = 0;
		const rows = d.rows.map((r) => {
			var _r$11;
			const b = num(r[1]), a = num(r[2]), v = b - a;
			if (Number.isFinite(b)) tb += b;
			if (Number.isFinite(a)) ta += a;
			const pc = b ? `${(a / b * 100).toFixed(0)}%` : "";
			return {
				cells: [
					(_r$11 = r[0]) !== null && _r$11 !== void 0 ? _r$11 : "",
					m(b),
					m(a),
					m(v),
					pc
				],
				colors: [
					void 0,
					void 0,
					void 0,
					v < 0 ? BAD : GOOD
				]
			};
		});
		rows.push({
			cells: [
				"Total",
				m(tb),
				m(ta),
				m(tb - ta),
				tb ? `${(ta / tb * 100).toFixed(0)}%` : ""
			],
			style: "total",
			colors: [
				void 0,
				void 0,
				void 0,
				tb - ta < 0 ? BAD : GOOD
			]
		});
		return {
			title: d.title,
			cols: [
				{
					align: "l",
					width: 5
				},
				{ align: "r" },
				{ align: "r" },
				{ align: "r" },
				{ align: "r" }
			],
			header: [
				"",
				"Budget",
				"Actual",
				"Variance",
				"Used"
			],
			rows,
			note: "Variance = budget - actual: green under budget, red over.",
			color: d.color
		};
	}
	function loanSchedule(d) {
		const k = d.per === "monthly" ? 12 : d.per === "quarterly" ? 4 : 1;
		const n = Math.max(1, Math.round((Number(d.years) || 1) * k)), r = (Number(d.rate) || 0) / 100 / k, P = Number(d.principal) || 0;
		const pay = r ? P * r / (1 - (1 + r) ** -n) : P / n;
		const years = [];
		let bal = P;
		for (let i = 1; i <= n; i++) {
			const int = bal * r, pr = pay - int;
			bal = Math.max(0, bal - pr);
			const y = Math.ceil(i / k);
			if (!years[y - 1]) years[y - 1] = {
				year: y,
				paid: 0,
				interest: 0,
				principal: 0,
				balance: 0
			};
			const Y = years[y - 1];
			Y.paid += pay;
			Y.interest += int;
			Y.principal += pr;
			Y.balance = bal;
		}
		return {
			pay,
			n,
			years,
			totalInterest: pay * n - P
		};
	}
	function loanTable(d) {
		const s = loanSchedule(d);
		const m = (v) => money(v, d.currency, 2, false);
		const rows = s.years.map((y) => ({ cells: [
			String(y.year),
			m(y.paid),
			m(y.interest),
			m(y.principal),
			m(y.balance)
		] }));
		rows.push({
			cells: [
				"Total",
				m(s.pay * s.n),
				m(s.totalInterest),
				m(d.principal),
				""
			],
			style: "total"
		});
		return {
			title: `Loan of ${money(d.principal, d.currency, 0)} at ${d.rate}% over ${d.years} years`,
			info: [[`${d.per[0].toUpperCase() + d.per.slice(1)} payment: ${m(s.pay)}`, `${s.n} payments`], ["Total interest", m(s.totalInterest)]],
			cols: [
				{ align: "c" },
				{ align: "r" },
				{ align: "r" },
				{ align: "r" },
				{ align: "r" }
			],
			header: [
				"Year",
				"Paid",
				"Interest",
				"Principal",
				"Balance"
			],
			rows,
			color: d.color
		};
	}
	function agendaTable(d) {
		return {
			title: d.title,
			info: d.info.trim() ? [[d.info], []] : void 0,
			cols: [
				{ align: "r" },
				{ align: "l" },
				{
					align: "l",
					width: 7.5
				},
				{ align: "l" }
			],
			header: [
				"",
				"Time",
				"Item",
				"Lead"
			],
			rows: d.rows.map((r, i) => {
				var _r$12, _r$13, _r$14;
				return { cells: [
					`${i + 1}.`,
					(_r$12 = r[0]) !== null && _r$12 !== void 0 ? _r$12 : "",
					(_r$13 = r[1]) !== null && _r$13 !== void 0 ? _r$13 : "",
					(_r$14 = r[2]) !== null && _r$14 !== void 0 ? _r$14 : ""
				] };
			}),
			color: d.color
		};
	}
	function actionsTable(d) {
		return {
			title: d.title,
			cols: [
				{
					align: "l",
					width: 7.5
				},
				{ align: "l" },
				{ align: "l" },
				{ align: "l" }
			],
			header: [
				"Action",
				"Owner",
				"Due",
				"Status"
			],
			rows: d.rows.map((r) => {
				var _r$15, _r$16, _r$17, _r$18, _r$19;
				return {
					cells: [
						(_r$15 = r[0]) !== null && _r$15 !== void 0 ? _r$15 : "",
						(_r$16 = r[1]) !== null && _r$16 !== void 0 ? _r$16 : "",
						(_r$17 = r[2]) !== null && _r$17 !== void 0 ? _r$17 : "",
						(_r$18 = r[3]) !== null && _r$18 !== void 0 ? _r$18 : ""
					],
					colors: [
						void 0,
						void 0,
						void 0,
						STATUS_COLOR[((_r$19 = r[3]) !== null && _r$19 !== void 0 ? _r$19 : "").toLowerCase()]
					]
				};
			}),
			color: d.color
		};
	}
	const roomArea = (r) => {
		const a = num(r[1]) * num(r[2]);
		return Number.isFinite(a) ? a : 0;
	};
	function roomsTable(d) {
		const f = (v) => Number.isFinite(v) ? v.toFixed(2) : "";
		const total = d.rows.reduce((s, r) => s + roomArea(r), 0);
		const rows = d.rows.map((r) => {
			var _r$20, _r$21, _r$22;
			return { cells: [
				(_r$20 = r[0]) !== null && _r$20 !== void 0 ? _r$20 : "",
				f(num(r[1])),
				f(num(r[2])),
				f(roomArea(r)),
				(_r$21 = r[3]) !== null && _r$21 !== void 0 ? _r$21 : "",
				(_r$22 = r[4]) !== null && _r$22 !== void 0 ? _r$22 : ""
			] };
		});
		rows.push({
			cells: [
				"Total floor area",
				"",
				"",
				f(total),
				"",
				""
			],
			style: "total"
		});
		return {
			title: "Room schedule",
			cols: [
				{ align: "l" },
				{ align: "r" },
				{ align: "r" },
				{ align: "r" },
				{ align: "l" },
				{
					align: "l",
					width: 3.5
				}
			],
			header: [
				"Room",
				"Width (m)",
				"Depth (m)",
				"Area (m²)",
				"Floor",
				"Notes"
			],
			rows,
			color: d.color
		};
	}
	function revisionsTable(d) {
		return {
			title: "Revisions",
			cols: [
				{ align: "c" },
				{ align: "l" },
				{
					align: "l",
					width: 8
				},
				{ align: "c" }
			],
			header: [
				"Rev",
				"Date",
				"Description",
				"By"
			],
			rows: d.rows.map((r) => {
				var _r$23, _r$24, _r$25, _r$26;
				return { cells: [
					(_r$23 = r[0]) !== null && _r$23 !== void 0 ? _r$23 : "",
					(_r$24 = r[1]) !== null && _r$24 !== void 0 ? _r$24 : "",
					(_r$25 = r[2]) !== null && _r$25 !== void 0 ? _r$25 : "",
					(_r$26 = r[3]) !== null && _r$26 !== void 0 ? _r$26 : ""
				] };
			}),
			color: d.color
		};
	}
	function kpiDrawing(d) {
		const C = hex$1(d.color), n = Math.max(1, Math.min(6, d.rows.length)), gap = .3, W = 16, w = (W - gap * (n - 1)) / n, h = 2.4;
		const shapes = [];
		d.rows.slice(0, n).forEach((r, i) => {
			var _r$27, _r$28, _r$29, _r$30;
			const x = i * (w + gap);
			const ch = ((_r$27 = r[2]) !== null && _r$27 !== void 0 ? _r$27 : "").trim(), up = !ch.startsWith("-") && !ch.startsWith("−");
			const good = ((_r$28 = r[0]) !== null && _r$28 !== void 0 ? _r$28 : "").startsWith("!") ? !up : up;
			shapes.push({
				t: "rect",
				x,
				y: 0,
				w,
				h,
				fill: "FFFFFF",
				stroke: "D0D0D0",
				lw: .6,
				r: .15
			}, {
				t: "rect",
				x,
				y: 2.28,
				w,
				h: .12,
				fill: C
			}, text(x + .3, 1.9, ((_r$29 = r[0]) !== null && _r$29 !== void 0 ? _r$29 : "").replace(/^!/, ""), {
				anchor: "west",
				size: 8.5,
				color: GREY
			}), text(x + .3, 1.15, (_r$30 = r[1]) !== null && _r$30 !== void 0 ? _r$30 : "", {
				anchor: "west",
				size: 16,
				bold: true,
				color: INK$1
			}));
			if (ch) {
				const col = good ? GOOD : BAD, ax = x + .45;
				shapes.push({
					t: "poly",
					pts: up ? [
						[ax - .15, .35],
						[ax + .15, .35],
						[ax, .6]
					] : [
						[ax - .15, .5700000000000001],
						[ax + .15, .5700000000000001],
						[ax, .32]
					],
					fill: col
				}, text(ax + .3, .45, ch, {
					anchor: "west",
					size: 8.5,
					color: col,
					bold: true
				}));
			}
		});
		return {
			w: W,
			h,
			shapes
		};
	}
	function waterfallDrawing(d) {
		const C = hex$1(d.color);
		const sm = /^(.*?):\s*(-?[\d.,]+)\s*$/.exec(d.start);
		const startLabel = sm ? sm[1] : d.start, start = sm ? num(sm[2]) : 0;
		const steps = d.rows.map((r) => {
			var _r$31;
			return {
				label: (_r$31 = r[0]) !== null && _r$31 !== void 0 ? _r$31 : "",
				v: num(r[1])
			};
		}).filter((s) => Number.isFinite(s.v));
		const bars = [{
			label: startLabel,
			a: 0,
			b: start,
			kind: "total"
		}];
		let run = start;
		for (const s of steps) {
			bars.push({
				label: s.label,
				a: run,
				b: run + s.v,
				kind: s.v >= 0 ? "up" : "down"
			});
			run += s.v;
		}
		bars.push({
			label: d.end || "End",
			a: 0,
			b: run,
			kind: "total"
		});
		const lo = Math.min(0, ...bars.map((b) => Math.min(b.a, b.b))), hi = Math.max(...bars.map((b) => Math.max(b.a, b.b)), 1), W = 16, bw = W / bars.length, y = (v) => 1.2 + (v - lo) / (hi - lo) * 4.2;
		const shapes = [{
			t: "line",
			pts: [[0, y(0)], [W, y(0)]],
			stroke: GREY,
			lw: .5
		}];
		bars.forEach((b, i) => {
			const x = i * bw + bw * .15, w = bw * .7;
			const fill = b.kind === "total" ? C : b.kind === "up" ? "43A047" : "E53935";
			shapes.push({
				t: "rect",
				x,
				y: y(Math.min(b.a, b.b)),
				w,
				h: Math.max(.02, Math.abs(y(b.b) - y(b.a))),
				fill
			});
			const v = b.kind === "total" ? b.b : b.b - b.a;
			shapes.push(text(x + w / 2, y(Math.max(b.a, b.b)) + .25, `${v > 0 && b.kind !== "total" ? "+" : ""}${money(v, "", 0, false)}`, {
				size: 8,
				bold: true
			}));
			shapes.push(text(x + w / 2, .55, b.label, {
				size: 7.5,
				color: INK$1
			}));
			if (i < bars.length - 1) shapes.push({
				t: "line",
				pts: [[x + w, y(b.b)], [x + bw, y(b.b)]],
				stroke: GREY,
				lw: .4,
				dash: true
			});
		});
		if (d.currency) shapes.push(text(0, 6.1, d.currency, {
			anchor: "west",
			size: 8,
			color: GREY
		}));
		return {
			w: W,
			h: 6.4,
			shapes
		};
	}
	function letterheadDrawing(d) {
		const C = hex$1(d.color), W = 16;
		const s = [];
		if (d.style === "centered") {
			s.push(text(W / 2, 2.3, d.org, {
				size: 16,
				bold: true,
				color: C
			}), text(W / 2, 1.7, d.tagline, {
				size: 8.5,
				color: GREY
			}), {
				t: "line",
				pts: [[2, 1.25], [14, 1.25]],
				stroke: C,
				lw: 1
			}, text(W / 2, .85, d.address, { size: 8 }), text(W / 2, .4, d.contact, {
				size: 8,
				color: GREY
			}));
			return {
				w: W,
				h: 2.8,
				shapes: s
			};
		}
		if (d.style === "side") {
			s.push({
				t: "rect",
				x: 0,
				y: 0,
				w: .25,
				h: 2.4,
				fill: C
			}, text(.6, 1.9, d.org, {
				anchor: "west",
				size: 16,
				bold: true,
				color: INK$1
			}), text(.6, 1.3, d.tagline, {
				anchor: "west",
				size: 8.5,
				color: C
			}), text(W, 1.9, d.address, {
				anchor: "east",
				size: 8
			}), text(W, 1.4, d.contact, {
				anchor: "east",
				size: 8,
				color: GREY
			}), {
				t: "line",
				pts: [[.6, .6], [W, .6]],
				stroke: "CCCCCC",
				lw: .5
			});
			return {
				w: W,
				h: 2.4,
				shapes: s
			};
		}
		s.push({
			t: "rect",
			x: 0,
			y: 1.2,
			w: W,
			h: 1.5,
			fill: C
		}, text(.4, 2.15, d.org, {
			anchor: "west",
			size: 16,
			bold: true,
			color: "FFFFFF"
		}), text(.4, 1.55, d.tagline, {
			anchor: "west",
			size: 8.5,
			color: "FFFFFF"
		}), text(0, .8, d.address, {
			anchor: "west",
			size: 8
		}), text(W, .8, d.contact, {
			anchor: "east",
			size: 8,
			color: GREY
		}));
		return {
			w: W,
			h: 2.7,
			shapes: s
		};
	}
	function signatureDrawing(d) {
		const n = Math.max(1, Math.min(4, d.rows.length)), W = 16, gap = 1, w = (W - gap * (n - 1)) / n, top = d.date ? 2.6 : 2;
		const s = [];
		d.rows.slice(0, n).forEach((r, i) => {
			var _r$32, _r$33;
			const x = i * (w + gap);
			s.push({
				t: "line",
				pts: [[x, top - .9], [x + w, top - .9]],
				stroke: INK$1,
				lw: .6
			}, text(x, top - 1.25, (_r$32 = r[0]) !== null && _r$32 !== void 0 ? _r$32 : "", {
				anchor: "west",
				bold: true
			}), text(x, top - 1.7, (_r$33 = r[1]) !== null && _r$33 !== void 0 ? _r$33 : "", {
				anchor: "west",
				size: 8.5,
				color: GREY
			}));
			if (d.date) s.push(text(x, .2, "Date:", {
				anchor: "west",
				size: 8.5
			}), {
				t: "line",
				pts: [[x + 1, .1], [x + w, .1]],
				stroke: GREY,
				lw: .4,
				dash: true
			});
		});
		return {
			w: W,
			h: top,
			shapes: s
		};
	}
	function formDrawing(d) {
		const C = hex$1(d.color), W = 16, rowH = .87;
		const rows = d.rows.filter((r) => {
			var _r$34;
			return ((_r$34 = r[0]) !== null && _r$34 !== void 0 ? _r$34 : "").trim();
		});
		const hgt = (r) => {
			var _r$35;
			const t = ((_r$35 = r[1]) !== null && _r$35 !== void 0 ? _r$35 : "").toLowerCase();
			return t.startsWith("multi") ? 1.62 : t === "checkbox" ? .74 : rowH;
		};
		const gap = formGap(d), after = (r) => (gap - 1.4 + (has(r[3]) ? Math.max(0, num(r[3])) : 0)) / 10;
		const H = rows.reduce((s, r) => s + hgt(r) + after(r), 0) + (d.title ? .85 : .1);
		const s = [];
		let y = H;
		if (d.title) {
			s.push(text(0, y - .35, d.title, {
				anchor: "west",
				size: 13,
				bold: true,
				color: C
			}));
			y -= .85;
		}
		for (const r of rows) {
			var _r$36;
			const h = hgt(r), type = ((_r$36 = r[1]) !== null && _r$36 !== void 0 ? _r$36 : "Text").toLowerCase();
			s.push(text(0, y - .38, r[0], {
				anchor: "west",
				size: 9.5
			}));
			if (type === "checkbox") s.push({
				t: "rect",
				x: 5,
				y: y - .62,
				w: .45,
				h: .45,
				fill: "FFFFFF",
				stroke: C,
				lw: .7
			});
			else {
				var _split$0$trim, _split$, _r$37;
				const bh = h - .3;
				s.push({
					t: "rect",
					x: 5,
					y: y - h + .1,
					w: 11,
					h: bh,
					fill: "F4F8FC",
					stroke: C,
					lw: .5
				});
				if (type === "choice") s.push({
					t: "poly",
					pts: [
						[15.45, y - .32],
						[15.8, y - .32],
						[15.625, y - .55]
					],
					fill: C
				}, text(5.2, y - .38, (_split$0$trim = (_split$ = ((_r$37 = r[2]) !== null && _r$37 !== void 0 ? _r$37 : "").split(",")[0]) === null || _split$ === void 0 ? void 0 : _split$.trim()) !== null && _split$0$trim !== void 0 ? _split$0$trim : "", {
					anchor: "west",
					size: 8.5,
					color: GREY
				}));
			}
			y -= h + after(r);
		}
		return {
			w: W,
			h: H,
			shapes: s
		};
	}
	const formGap = (d) => Number.isFinite(Number(d.gap)) && d.gap !== void 0 ? Math.max(0, Math.min(40, Number(d.gap))) : 1.4;
	function formLatex(d) {
		const out = [`\\begingroup\\definecolor{kO}{HTML}{${hex$1(d.color)}}\\par\\medskip\\noindent`];
		if (d.title) out.push(`{\\large\\bfseries\\color{kO}${tex$1(d.title)}}\\par\\medskip`);
		out.push("\\begin{Form}", "\\renewcommand{\\LayoutTextField}[2]{\\makebox[4.8cm][l]{#1}#2}", "\\renewcommand{\\LayoutChoiceField}[2]{\\makebox[4.8cm][l]{#1}#2}", "\\renewcommand{\\LayoutCheckField}[2]{\\makebox[4.8cm][l]{#1}#2}", "\\noindent\\begin{tabular}{@{}l@{}}");
		d.rows.filter((r) => {
			var _r$38;
			return ((_r$38 = r[0]) !== null && _r$38 !== void 0 ? _r$38 : "").trim();
		}).forEach((r, i) => {
			var _r$39;
			const type = ((_r$39 = r[1]) !== null && _r$39 !== void 0 ? _r$39 : "Text").toLowerCase(), label = tex$1(r[0]), name = `f${i}`;
			const sp = `\\\\[${Math.round((formGap(d) + (has(r[3]) ? Math.max(0, num(r[3])) : 0)) * 100) / 100}mm]`;
			const style = "bordercolor={0 0.3 0.6},backgroundcolor={0.95 0.97 0.99}";
			if (type === "checkbox") out.push(`\\CheckBox[name=${name},width=1.1em,height=1.1em,${style}]{${label}} ${sp}`);
			else if (type === "choice") {
				var _r$40;
				const opts = ((_r$40 = r[2]) !== null && _r$40 !== void 0 ? _r$40 : "").split(",").map((x) => tex$1(x.trim())).filter(Boolean);
				out.push(`\\ChoiceMenu[combo,name=${name},width=10cm,height=1.4em,${style}]{${label}}{${opts.join(",")}} ${sp}`);
			} else if (type.startsWith("multi")) out.push(`\\TextField[name=${name},multiline=true,width=10cm,height=3.2em,${style}]{${label}} ${sp}`);
			else out.push(`\\TextField[name=${name},width=10cm,height=1.4em,${style}]{${label}} ${sp}`);
		});
		out.push("\\end{tabular}", "\\end{Form}\\par\\medskip\\endgroup");
		return out.join("\n");
	}
	function certificateDrawing(d) {
		const C = hex$1(d.color), W = 16, H = 11;
		const s = [
			{
				t: "rect",
				x: 0,
				y: 0,
				w: W,
				h: H,
				fill: "FFFFFF",
				stroke: C,
				lw: 3
			},
			{
				t: "rect",
				x: .35,
				y: .35,
				w: 15.3,
				h: 10.3,
				stroke: C,
				lw: .8
			},
			...[
				[.35, .35],
				[15.65, .35],
				[.35, 10.65],
				[15.65, 10.65]
			].map(([x, y]) => ({
				t: "circle",
				x,
				y,
				r: .22,
				fill: C
			})),
			text(W / 2, 9, d.title, {
				size: 20,
				bold: true,
				color: C
			}),
			{
				t: "line",
				pts: [[W / 2 - 3, 8.3], [11, 8.3]],
				stroke: C,
				lw: .6
			},
			text(W / 2, 7.3, d.presented, {
				size: 10,
				color: GREY
			}),
			text(W / 2, 6.1, d.name, {
				size: 20,
				bold: true,
				color: INK$1
			})
		];
		const words = d.reason.split(/\s+/), rl = [];
		for (const w of words) if (rl.length && (rl[rl.length - 1] + " " + w).length <= 70) rl[rl.length - 1] += " " + w;
		else rl.push(w);
		rl.slice(0, 3).forEach((l, i) => s.push(text(W / 2, 4.9 - i * .55, l, { size: 10 })));
		s.push({
			t: "line",
			pts: [[1.8, 2.1], [6.3, 2.1]],
			stroke: INK$1,
			lw: .5
		}, text(4.05, 1.65, d.date, { size: 9 }), text(4.05, 1.15, "Date", {
			size: 8,
			color: GREY
		}), {
			t: "line",
			pts: [[9.7, 2.1], [14.2, 2.1]],
			stroke: INK$1,
			lw: .5
		}, text(11.95, 1.65, d.signer, { size: 9 }), text(11.95, 1.15, "Signature", {
			size: 8,
			color: GREY
		}), {
			t: "circle",
			x: W / 2,
			y: 2,
			r: 1,
			fill: C
		}, {
			t: "circle",
			x: W / 2,
			y: 2,
			r: .8,
			stroke: "FFFFFF",
			lw: .8
		}, {
			t: "poly",
			pts: [
				[W / 2 - .6, 1.2],
				[W / 2 - .9, .2],
				[W / 2 - .3, .5],
				[W / 2, 1.1]
			],
			fill: C
		}, {
			t: "poly",
			pts: [
				[8.6, 1.2],
				[8.9, .2],
				[8.3, .5],
				[W / 2, 1.1]
			],
			fill: C
		});
		return {
			w: W,
			h: H,
			shapes: s
		};
	}
	function stampDrawing(d) {
		const C = hex$1(d.color), a = (Number(d.angle) || 0) * Math.PI / 180;
		const w = Math.max(3, d.text.length * .55 + 1.2), h = d.sub ? 1.9 : 1.3, cx = 3.5, cy = 1.6;
		const rot = (x, y) => [cx + x * Math.cos(a) - y * Math.sin(a), cy + x * Math.sin(a) + y * Math.cos(a)];
		const box = (pw, ph) => [
			rot(-pw / 2, -ph / 2),
			rot(pw / 2, -ph / 2),
			rot(pw / 2, ph / 2),
			rot(-pw / 2, ph / 2),
			rot(-pw / 2, -ph / 2)
		];
		const deg = Number(d.angle) || 0;
		const s = [{
			t: "line",
			pts: box(w, h),
			stroke: C,
			lw: 2.4
		}, {
			t: "line",
			pts: box(w - .25, h - .25),
			stroke: C,
			lw: .7
		}];
		const [tx, ty] = rot(0, d.sub ? .22 : 0);
		s.push({
			t: "text",
			x: tx,
			y: ty,
			s: d.text,
			size: 20,
			bold: true,
			color: C,
			rotate: deg
		});
		if (d.sub) {
			const [sx, sy] = rot(0, -.55);
			s.push({
				t: "text",
				x: sx,
				y: sy,
				s: d.sub,
				size: 9,
				color: C,
				rotate: deg
			});
		}
		return {
			w: 7,
			h: 3.2,
			shapes: s
		};
	}
	const MONTHS = [
		"January",
		"February",
		"March",
		"April",
		"May",
		"June",
		"July",
		"August",
		"September",
		"October",
		"November",
		"December"
	];
	const WEEKDAYS = [
		"Sunday",
		"Monday",
		"Tuesday",
		"Wednesday",
		"Thursday",
		"Friday",
		"Saturday"
	];
	function timed(e) {
		const m = /^\s*(\d{1,2})[:.h](\d{2})(?:\s*[-–]\s*(\d{1,2})[:.h](\d{2}))?\s+(.*)$/.exec(e);
		if (!m) return {
			from: null,
			to: null,
			text: e.trim()
		};
		const from = Number(m[1]) + Number(m[2]) / 60;
		const to = m[3] ? Number(m[3]) + Number(m[4]) / 60 : from + 1;
		return {
			from,
			to: Math.max(to, from + .25),
			text: m[5].trim()
		};
	}
	function eventsByDay(d, days) {
		const ev = /* @__PURE__ */ new Map();
		for (const r of d.rows) {
			var _r$41, _ev$get;
			const k = Math.round(num(r[0]));
			if (k >= 1 && k <= days && ((_r$41 = r[1]) !== null && _r$41 !== void 0 ? _r$41 : "").trim()) ev.set(k, [...(_ev$get = ev.get(k)) !== null && _ev$get !== void 0 ? _ev$get : [], r[1].trim()]);
		}
		return ev;
	}
	const clip = (s, n) => s.length > n ? s.slice(0, n - 1) + "…" : s;
	const hh = (h) => `${String(Math.floor(h)).padStart(2, "0")}:00`;
	function calendarDrawing(d) {
		if (d.view === "week") return weekDrawing(d);
		if (d.view === "day") return dayDrawing(d);
		return monthDrawing(d);
	}
	function weekDrawing(d) {
		const C = hex$1(d.color), y0 = Number(d.year) || 2026, m0 = Math.max(1, Math.min(12, Number(d.month) || 1)) - 1;
		const days = new Date(Date.UTC(y0, m0 + 1, 0)).getUTCDate();
		const pick = Math.max(1, Math.min(days, Math.round(Number(d.day) || 1)));
		const at = new Date(Date.UTC(y0, m0, pick));
		const back = d.monday ? (at.getUTCDay() + 6) % 7 : at.getUTCDay();
		const start = /* @__PURE__ */ new Date(at.getTime() - back * 864e5);
		const dates = Array.from({ length: 7 }, (_, i) => new Date(start.getTime() + i * 864e5));
		const ev = eventsByDay(d, days);
		const H0 = 8, H1 = 19, rh = .62, lw = 1.1, cw = 14.9 / 7, allDay = .9;
		const grid = 11 * rh, head = .75;
		const H = 8.47 + .9;
		const top = 8.47;
		const t = new Date(Date.UTC(at.getUTCFullYear(), at.getUTCMonth(), at.getUTCDate()));
		t.setUTCDate(t.getUTCDate() + 4 - (t.getUTCDay() || 7));
		const week = Math.ceil(((t.getTime() - Date.UTC(t.getUTCFullYear(), 0, 1)) / 864e5 + 1) / 7);
		const last = dates[6];
		const span = `${dates[0].getUTCDate()} ${MONTHS[dates[0].getUTCMonth()]}${dates[0].getUTCFullYear() !== last.getUTCFullYear() ? " " + dates[0].getUTCFullYear() : ""} – ${last.getUTCDate()} ${MONTHS[last.getUTCMonth()]} ${last.getUTCFullYear()}`;
		const s = [text(0, 9.020000000000001, `Week ${week}`, {
			anchor: "west",
			size: 14,
			bold: true,
			color: C
		}), text(16, 9.020000000000001, span, {
			anchor: "east",
			size: 9.5,
			color: GREY
		})];
		dates.forEach((dt, i) => {
			var _ev$get2;
			const x = lw + i * cw;
			const wd = dt.getUTCDay(), weekend = wd === 0 || wd === 6;
			s.push({
				t: "rect",
				x,
				y: 7.720000000000001,
				w: cw,
				h: head,
				fill: C,
				stroke: "FFFFFF",
				lw: .5
			}, text(x + cw / 2, top - head / 2, `${WEEKDAYS[wd].slice(0, 3)} ${dt.getUTCDate()}`, {
				size: 8.5,
				bold: true,
				color: "FFFFFF"
			}));
			s.push({
				t: "rect",
				x,
				y: grid,
				w: cw,
				h: allDay,
				fill: weekend ? "F3F3F3" : "FAFAFA",
				stroke: "CCCCCC",
				lw: .4
			});
			s.push({
				t: "rect",
				x,
				y: 0,
				w: cw,
				h: grid,
				fill: weekend ? "F7F7F7" : "FFFFFF",
				stroke: "CCCCCC",
				lw: .4
			});
			if (dt.getUTCMonth() !== m0) return;
			const list = ((_ev$get2 = ev.get(dt.getUTCDate())) !== null && _ev$get2 !== void 0 ? _ev$get2 : []).map(timed);
			list.filter((e) => e.from === null).slice(0, 2).forEach((e, j) => {
				s.push({
					t: "rect",
					x: x + .05,
					y: 7.300000000000001 - j * .42,
					w: 2.0285714285714285,
					h: .36,
					fill: C,
					r: .05
				}, text(x + .1, 7.48 - j * .42, clip(e.text, 14), {
					anchor: "west",
					size: 6,
					color: "FFFFFF"
				}));
			});
			for (const e of list) {
				if (e.from === null) continue;
				const a = Math.max(H0, Math.min(H1, e.from)), b = Math.max(a + .25, Math.min(H1, e.to));
				if (a >= H1) continue;
				const yTop = grid - (a - H0) * rh, yBot = grid - (b - H0) * rh;
				s.push({
					t: "rect",
					x: x + .06,
					y: yBot + .03,
					w: 2.0085714285714285,
					h: yTop - yBot - .06,
					fill: "E3ECF8",
					stroke: C,
					lw: .6,
					r: .06
				}, text(x + .12, yTop - .2, clip(e.text, 14), {
					anchor: "west",
					size: 6,
					color: INK$1,
					bold: true
				}));
			}
		});
		s.push(text(lw / 2, 7.2700000000000005, "All day", {
			size: 6,
			color: GREY
		}));
		for (let h = H0; h < H1; h++) {
			const y = grid - (h - H0) * rh;
			s.push(text(1, y - .18, hh(h), {
				anchor: "east",
				size: 6,
				color: GREY
			}), {
				t: "line",
				pts: [[lw, y], [16, y]],
				stroke: "E0E0E0",
				lw: .3
			});
		}
		return {
			w: 16,
			h: H,
			shapes: s
		};
	}
	function dayDrawing(d) {
		var _eventsByDay$get;
		const C = hex$1(d.color), y0 = Number(d.year) || 2026, m0 = Math.max(1, Math.min(12, Number(d.month) || 1)) - 1;
		const days = new Date(Date.UTC(y0, m0 + 1, 0)).getUTCDate();
		const day = Math.max(1, Math.min(days, Math.round(Number(d.day) || 1)));
		const dt = new Date(Date.UTC(y0, m0, day));
		const list = ((_eventsByDay$get = eventsByDay(d, days).get(day)) !== null && _eventsByDay$get !== void 0 ? _eventsByDay$get : []).map(timed), H0 = 7, H1 = 20, rh = .72, lw = 1.2, sw = 9.4, px = 11.1, pw = 4.9;
		const grid = 13 * rh, H = 10.66;
		const s = [text(0, 10.26, `${WEEKDAYS[dt.getUTCDay()]} ${day} ${MONTHS[m0]} ${y0}`, {
			anchor: "west",
			size: 14,
			bold: true,
			color: C
		}), {
			t: "rect",
			x: lw,
			y: 0,
			w: sw,
			h: grid,
			fill: "FFFFFF",
			stroke: "CCCCCC",
			lw: .4
		}];
		for (let h = H0; h <= H1; h++) {
			const y = grid - (h - H0) * rh;
			if (h < H1) s.push(text(1.0999999999999999, y - .2, hh(h), {
				anchor: "east",
				size: 7,
				color: GREY
			}));
			s.push({
				t: "line",
				pts: [[lw, y], [10.6, y]],
				stroke: "D6D6D6",
				lw: .4
			});
			if (h < H1) s.push({
				t: "line",
				pts: [[lw, y - rh / 2], [10.6, y - rh / 2]],
				stroke: "EEEEEE",
				lw: .3
			});
		}
		for (const e of list) {
			if (e.from === null) continue;
			const a = Math.max(H0, Math.min(H1, e.from)), b = Math.max(a + .25, Math.min(H1, e.to));
			if (a >= H1) continue;
			const yTop = grid - (a - H0) * rh, yBot = grid - (b - H0) * rh;
			s.push({
				t: "rect",
				x: 1.28,
				y: yBot + .04,
				w: 9.24,
				h: yTop - yBot - .08,
				fill: "E3ECF8",
				stroke: C,
				lw: .7,
				r: .08
			}, text(1.4, yTop - .25, clip(e.text, 52), {
				anchor: "west",
				size: 7.5,
				color: INK$1,
				bold: true
			}));
		}
		s.push({
			t: "rect",
			x: px,
			y: 8.76,
			w: pw,
			h: .6,
			fill: C,
			stroke: C,
			lw: .4
		}, text(11.299999999999999, 9.059999999999999, "To do", {
			anchor: "west",
			size: 9,
			bold: true,
			color: "FFFFFF"
		}), {
			t: "rect",
			x: px,
			y: 4.68,
			w: pw,
			h: 4.08,
			fill: "FFFFFF",
			stroke: "CCCCCC",
			lw: .4
		});
		const todos = list.filter((e) => e.from === null);
		const rows = Math.floor(3.88 / .6);
		for (let i = 0; i < rows; i++) {
			const y = 8.31 - i * .6;
			s.push({
				t: "rect",
				x: 11.299999999999999,
				y: y - .12,
				w: .26,
				h: .26,
				fill: "FFFFFF",
				stroke: C,
				lw: .6
			}, {
				t: "line",
				pts: [[11.7, y - .16], [15.8, y - .16]],
				stroke: "E3E3E3",
				lw: .3
			});
			if (todos[i]) s.push(text(11.7, y, clip(todos[i].text, 34), {
				anchor: "west",
				size: 7.5,
				color: INK$1
			}));
		}
		s.push({
			t: "rect",
			x: px,
			y: 3.6799999999999993,
			w: pw,
			h: .6,
			fill: C,
			stroke: C,
			lw: .4
		}, text(11.299999999999999, 3.9799999999999995, "Notes", {
			anchor: "west",
			size: 9,
			bold: true,
			color: "FFFFFF"
		}), {
			t: "rect",
			x: px,
			y: 0,
			w: pw,
			h: 3.6799999999999993,
			fill: "FFFFFF",
			stroke: "CCCCCC",
			lw: .4
		});
		for (let y = 3.079999999999999; y > .2; y -= .6) s.push({
			t: "line",
			pts: [[11.299999999999999, y], [15.8, y]],
			stroke: "E3E3E3",
			lw: .3
		});
		return {
			w: 16,
			h: H,
			shapes: s
		};
	}
	function monthDrawing(d) {
		const C = hex$1(d.color), y0 = Number(d.year) || 2026, m0 = Math.max(1, Math.min(12, Number(d.month) || 1)) - 1;
		const days = new Date(Date.UTC(y0, m0 + 1, 0)).getUTCDate();
		let first = new Date(Date.UTC(y0, m0, 1)).getUTCDay();
		if (d.monday) first = (first + 6) % 7;
		const names = d.monday ? [
			"Mon",
			"Tue",
			"Wed",
			"Thu",
			"Fri",
			"Sat",
			"Sun"
		] : [
			"Sun",
			"Mon",
			"Tue",
			"Wed",
			"Thu",
			"Fri",
			"Sat"
		];
		const weeks = Math.ceil((first + days) / 7), cw = 16 / 7, ch = 1.6, H = weeks * ch + 1.4;
		const ev = /* @__PURE__ */ new Map();
		for (const r of d.rows) {
			var _r$42, _ev$get3;
			const k = Math.round(num(r[0]));
			if (k >= 1 && k <= days && ((_r$42 = r[1]) !== null && _r$42 !== void 0 ? _r$42 : "").trim()) ev.set(k, [...(_ev$get3 = ev.get(k)) !== null && _ev$get3 !== void 0 ? _ev$get3 : [], r[1].trim()]);
		}
		const s = [text(0, H - .35, `${MONTHS[m0]} ${y0}`, {
			anchor: "west",
			size: 14,
			bold: true,
			color: C
		})];
		names.forEach((n, i) => {
			s.push({
				t: "rect",
				x: i * cw,
				y: weeks * ch,
				w: cw,
				h: .6,
				fill: C,
				stroke: "FFFFFF",
				lw: .5
			}, text(i * cw + cw / 2, weeks * ch + .3, n, {
				size: 8.5,
				bold: true,
				color: "FFFFFF"
			}));
		});
		for (let k = 0; k < weeks * 7; k++) {
			const col = k % 7, row = Math.floor(k / 7), day = k - first + 1, x = col * cw, y = (weeks - 1 - row) * ch;
			const weekend = d.monday ? col >= 5 : col === 0 || col === 6;
			s.push({
				t: "rect",
				x,
				y,
				w: cw,
				h: ch,
				fill: day < 1 || day > days ? "F5F5F5" : weekend ? "FAFAFA" : "FFFFFF",
				stroke: "CCCCCC",
				lw: .4
			});
			if (day >= 1 && day <= days) {
				var _ev$get4;
				s.push(text(x + .15, y + ch - .25, String(day), {
					anchor: "west",
					size: 8.5,
					bold: true,
					color: ev.has(day) ? C : INK$1
				}));
				((_ev$get4 = ev.get(day)) !== null && _ev$get4 !== void 0 ? _ev$get4 : []).slice(0, 2).forEach((e, j) => {
					s.push({
						t: "rect",
						x: x + .08,
						y: y + ch - .85 - j * .45,
						w: 2.1257142857142854,
						h: .38,
						fill: C,
						r: .06
					}, text(x + .15, y + ch - .66 - j * .45, e.length > 16 ? e.slice(0, 15) + "…" : e, {
						anchor: "west",
						size: 6,
						color: "FFFFFF"
					}));
				});
			}
		}
		return {
			w: 16,
			h: H,
			shapes: s
		};
	}
	function floorPlanDrawing(d) {
		const C = hex$1(d.color);
		const rooms = d.rooms.map((r) => {
			var _r$43;
			return {
				name: (_r$43 = r[0]) !== null && _r$43 !== void 0 ? _r$43 : "",
				x: num(r[1]),
				y: num(r[2]),
				w: num(r[3]),
				d: num(r[4])
			};
		}).filter((r) => [
			r.x,
			r.y,
			r.w,
			r.d
		].every(Number.isFinite) && r.w > 0 && r.d > 0);
		if (!rooms.length) return {
			w: 6,
			h: 1,
			shapes: [text(3, .5, "No rooms yet: Edit… to add them.", { color: GREY })]
		};
		const X0 = Math.min(...rooms.map((r) => r.x)), Y0 = Math.min(...rooms.map((r) => r.y));
		const X1 = Math.max(...rooms.map((r) => r.x + r.w)), Y1 = Math.max(...rooms.map((r) => r.y + r.d));
		const k = Math.min(15 / (X1 - X0), 12 / (Y1 - Y0)), ox = d.dims ? 1 : .2, oy = .2;
		const P = (x, y) => [ox + (x - X0) * k, oy + (y - Y0) * k];
		const s = [];
		for (const r of rooms) {
			const [x, y] = P(r.x, r.y);
			s.push({
				t: "rect",
				x,
				y,
				w: r.w * k,
				h: r.d * k,
				fill: "FFFFFF",
				stroke: C,
				lw: 3
			});
		}
		for (const r of rooms) {
			const [cx, cy] = P(r.x + r.w / 2, r.y + r.d / 2);
			s.push(text(cx, cy + (d.areas ? .2 : 0), r.name, {
				size: 8.5,
				bold: true
			}));
			if (d.areas) s.push(text(cx, cy - .25, `${(r.w * r.d).toFixed(1)} m²`, {
				size: 7.5,
				color: GREY
			}));
		}
		for (const o of d.openings) {
			var _o$, _o$2;
			const type = ((_o$ = o[0]) !== null && _o$ !== void 0 ? _o$ : "").toLowerCase(), x = num(o[1]), y = num(o[2]), L = num(o[3]), vert = ((_o$2 = o[4]) !== null && _o$2 !== void 0 ? _o$2 : "h").toLowerCase().startsWith("v");
			if (![
				x,
				y,
				L
			].every(Number.isFinite)) continue;
			const [ax, ay] = P(x, y), Lk = L * k, t = .16;
			const gap = vert ? {
				t: "rect",
				x: ax - t,
				y: ay,
				w: 2 * t,
				h: Lk,
				fill: "FFFFFF"
			} : {
				t: "rect",
				x: ax,
				y: ay - t,
				w: Lk,
				h: 2 * t,
				fill: "FFFFFF"
			};
			s.push(gap);
			if (type.startsWith("door")) {
				if (vert) s.push({
					t: "line",
					pts: [[ax, ay], [ax + Lk, ay]],
					stroke: C,
					lw: .6
				}, {
					t: "arc",
					x: ax,
					y: ay,
					r: Lk,
					a0: 0,
					a1: 90,
					stroke: C,
					lw: .4
				});
				else s.push({
					t: "line",
					pts: [[ax, ay], [ax, ay + Lk]],
					stroke: C,
					lw: .6
				}, {
					t: "arc",
					x: ax,
					y: ay,
					r: Lk,
					a0: 0,
					a1: 90,
					stroke: C,
					lw: .4
				});
			} else if (vert) s.push({
				t: "line",
				pts: [[ax - t, ay], [ax - t, ay + Lk]],
				stroke: C,
				lw: .5
			}, {
				t: "line",
				pts: [[ax, ay], [ax, ay + Lk]],
				stroke: C,
				lw: .5
			}, {
				t: "line",
				pts: [[ax + t, ay], [ax + t, ay + Lk]],
				stroke: C,
				lw: .5
			});
			else s.push({
				t: "line",
				pts: [[ax, ay - t], [ax + Lk, ay - t]],
				stroke: C,
				lw: .5
			}, {
				t: "line",
				pts: [[ax, ay], [ax + Lk, ay]],
				stroke: C,
				lw: .5
			}, {
				t: "line",
				pts: [[ax, ay + t], [ax + Lk, ay + t]],
				stroke: C,
				lw: .5
			});
		}
		const [px0, py0] = P(X0, Y0), [px1, py1] = P(X1, Y1);
		if (d.dims) {
			const dy = py1 + .6, dx = px0 - .6;
			s.push({
				t: "line",
				pts: [[px0, dy], [px1, dy]],
				stroke: GREY,
				lw: .4
			}, {
				t: "line",
				pts: [[px0, dy - .15], [px0, dy + .15]],
				stroke: GREY,
				lw: .4
			}, {
				t: "line",
				pts: [[px1, dy - .15], [px1, dy + .15]],
				stroke: GREY,
				lw: .4
			}, text((px0 + px1) / 2, dy + .25, `${(X1 - X0).toFixed(2)} m`, { size: 8 }), {
				t: "line",
				pts: [[dx, py0], [dx, py1]],
				stroke: GREY,
				lw: .4
			}, {
				t: "line",
				pts: [[dx - .15, py0], [dx + .15, py0]],
				stroke: GREY,
				lw: .4
			}, {
				t: "line",
				pts: [[dx - .15, py1], [dx + .15, py1]],
				stroke: GREY,
				lw: .4
			}, text(dx - .3, (py0 + py1) / 2, `${(Y1 - Y0).toFixed(2)} m`, {
				size: 8,
				rotate: 90
			}));
		}
		return {
			w: px1 + .3,
			h: py1 + (d.dims ? 1.1 : .3),
			shapes: s
		};
	}
	function titleBlockDrawing(d) {
		const C = hex$1(d.color), W = 16, H = 3.6;
		const s = [{
			t: "rect",
			x: 0,
			y: 0,
			w: W,
			h: H,
			fill: "FFFFFF",
			stroke: C,
			lw: 1.2
		}];
		const cell = (x, y, w, h, label, value, big = false) => {
			s.push({
				t: "rect",
				x,
				y,
				w,
				h,
				stroke: C,
				lw: .4
			}, text(x + .12, y + h - .22, label.toUpperCase(), {
				anchor: "west",
				size: 6,
				color: GREY
			}), text(x + .12, y + (big ? h * .4 : h * .35), value, {
				anchor: "west",
				size: big ? 11 : 8.5,
				bold: big
			}));
		};
		s.push({
			t: "rect",
			x: 0,
			y: 0,
			w: 4.4,
			h: H,
			fill: C
		});
		const fl = [];
		for (const w of d.firm.split(/\s+/)) if (fl.length && (fl[fl.length - 1] + " " + w).length <= 20) fl[fl.length - 1] += " " + w;
		else fl.push(w);
		fl.slice(0, 3).forEach((l, i, a) => s.push(text(2.2, H / 2 + (a.length - 1) * .25 - i * .5, l, {
			size: 8.5,
			bold: true,
			color: "FFFFFF"
		})));
		cell(4.4, 2.4, 5.8, 1.2, "Project", d.project, true);
		cell(10.2, 2.4, 5.8, 1.2, "Client", d.client);
		cell(4.4, 1.2, 11.6, 1.2, "Drawing title", d.title, true);
		const w = 11.6 / 6;
		[
			["Drawing no.", d.number],
			["Scale", d.scale],
			["Date", d.date],
			["Drawn", d.drawn],
			["Checked", d.checked],
			["Rev", d.revision]
		].forEach(([l, v], i) => cell(4.4 + i * w, 0, w, 1.2, l, v));
		return {
			w: W,
			h: H,
			shapes: s
		};
	}
	function scaleBarDrawing(d) {
		var _exec;
		const C = hex$1(d.color);
		const ratio = num(((_exec = /1\s*:\s*([\d.]+)/.exec(d.scale)) !== null && _exec !== void 0 ? _exec : [])[1]) || 100;
		const L = Math.max(1, Number(d.length) || 5);
		const k = 100 / ratio;
		const segs = L <= 10 ? Math.round(L) : 5, segM = L / segs, segCm = segM * k;
		const s = [];
		for (let i = 0; i < segs; i++) s.push({
			t: "rect",
			x: i * segCm,
			y: .8,
			w: segCm,
			h: .25,
			fill: i % 2 ? "FFFFFF" : C,
			stroke: C,
			lw: .5
		});
		for (let i = 0; i <= segs; i++) s.push(text(i * segCm, .45, `${+(i * segM).toFixed(2)}`, { size: 7 }));
		s.push(text(segs * segCm + .25, .45, "m", {
			anchor: "west",
			size: 7
		}), text(0, 1.45, `Scale ${d.scale}`, {
			anchor: "west",
			size: 8,
			bold: true
		}));
		let W = segs * segCm + .8;
		if (d.north) {
			const cx = W + 1.2, cy = 1, a = (Number(d.angle) || 0) * Math.PI / 180;
			const r = (x, y) => [cx + x * Math.cos(a) + y * Math.sin(a), cy - x * Math.sin(a) + y * Math.cos(a)];
			s.push({
				t: "circle",
				x: cx,
				y: cy,
				r: .75,
				stroke: C,
				lw: .5
			}, {
				t: "poly",
				pts: [
					r(0, .7),
					r(-.3, -.5),
					r(0, -.25)
				],
				fill: C
			}, {
				t: "poly",
				pts: [
					r(0, .7),
					r(.3, -.5),
					r(0, -.25)
				],
				fill: "FFFFFF",
				stroke: C,
				lw: .5
			});
			const [nx, ny] = r(0, 1.05);
			s.push(text(nx, ny, "N", {
				size: 9,
				bold: true,
				color: C
			}));
			W = cx + 1.2;
		}
		return {
			w: W,
			h: 2.2,
			shapes: s
		};
	}
	function wrap(s, n) {
		const out = [];
		let line = "";
		for (const w of s.split(/\s+/).filter(Boolean)) if (line && (line + " " + w).length > n) {
			out.push(line);
			line = w;
		} else line = line ? line + " " + w : w;
		if (line) out.push(line);
		return out;
	}
	function orgLayout(rows) {
		const people = rows.filter((r) => {
			var _r$44;
			return ((_r$44 = r[0]) !== null && _r$44 !== void 0 ? _r$44 : "").trim();
		}).map((r) => {
			var _r$45, _r$46;
			return {
				name: r[0].trim(),
				role: ((_r$45 = r[1]) !== null && _r$45 !== void 0 ? _r$45 : "").trim(),
				boss: ((_r$46 = r[2]) !== null && _r$46 !== void 0 ? _r$46 : "").trim()
			};
		});
		const key = (s) => s.toLowerCase();
		const byName = new Map(people.map((p) => [key(p.name), p]));
		const kids = /* @__PURE__ */ new Map();
		const roots = [];
		for (const p of people) {
			const b = p.boss && byName.get(key(p.boss));
			if (b && b !== p) {
				var _kids$get;
				const k = (_kids$get = kids.get(key(b.name))) !== null && _kids$get !== void 0 ? _kids$get : [];
				k.push(p);
				kids.set(key(b.name), k);
			} else roots.push(p);
		}
		const pos = /* @__PURE__ */ new Map();
		let slot = 0;
		const seen = /* @__PURE__ */ new Set();
		const place = (p, depth) => {
			var _pos$get$x, _pos$get, _kids$get2;
			if (seen.has(key(p.name))) return (_pos$get$x = (_pos$get = pos.get(key(p.name))) === null || _pos$get === void 0 ? void 0 : _pos$get.x) !== null && _pos$get$x !== void 0 ? _pos$get$x : slot;
			seen.add(key(p.name));
			const ch = (_kids$get2 = kids.get(key(p.name))) !== null && _kids$get2 !== void 0 ? _kids$get2 : [];
			const x = ch.length ? ch.map((c) => place(c, depth + 1)).reduce((a, b) => a + b, 0) / ch.length : slot++;
			pos.set(key(p.name), {
				x,
				depth
			});
			return x;
		};
		for (const r of roots) place(r, 0);
		return {
			people,
			kids,
			pos,
			slots: Math.max(1, slot),
			depth: Math.max(0, ...[...pos.values()].map((v) => v.depth))
		};
	}
	function orgChartDrawing(d) {
		const C = hex$1(d.color);
		const L = orgLayout(d.rows);
		const bw = 3.3, bh = 1.25, gx = .35, gy = .9;
		const X = (x) => x * 3.65 + bw / 2;
		const Y = (depth) => (L.depth - depth) * 2.15;
		const shapes = [];
		for (const p of L.people) {
			var _L$kids$get;
			const at = L.pos.get(p.name.toLowerCase());
			if (!at) continue;
			const ch = ((_L$kids$get = L.kids.get(p.name.toLowerCase())) !== null && _L$kids$get !== void 0 ? _L$kids$get : []).map((c) => L.pos.get(c.name.toLowerCase())).filter(Boolean);
			if (ch.length) {
				const mid = Y(at.depth) - gy / 2;
				shapes.push({
					t: "line",
					pts: [[X(at.x), Y(at.depth)], [X(at.x), mid]],
					stroke: GREY,
					lw: .8
				});
				const xs = ch.map((c) => X(c.x));
				if (xs.length > 1) shapes.push({
					t: "line",
					pts: [[Math.min(...xs), mid], [Math.max(...xs), mid]],
					stroke: GREY,
					lw: .8
				});
				for (const c of ch) shapes.push({
					t: "line",
					pts: [[X(c.x), mid], [X(c.x), Y(c.depth) + bh]],
					stroke: GREY,
					lw: .8
				});
			}
		}
		for (const p of L.people) {
			const at = L.pos.get(p.name.toLowerCase());
			if (!at) continue;
			const x = X(at.x) - bw / 2, y = Y(at.depth), top = at.depth === 0;
			shapes.push({
				t: "rect",
				x,
				y,
				w: bw,
				h: bh,
				fill: top ? C : "FFFFFF",
				stroke: C,
				lw: .9,
				r: .12
			});
			if (!top) shapes.push({
				t: "rect",
				x,
				y: y + bh - .1,
				w: bw,
				h: .1,
				fill: C
			});
			shapes.push(text(x + bw / 2, y + bh * .6, clip(p.name, 24), {
				size: 8.5,
				bold: true,
				color: top ? "FFFFFF" : INK$1
			}));
			if (p.role) shapes.push(text(x + bw / 2, y + bh * .27, clip(p.role, 28), {
				size: 7.5,
				color: top ? "FFFFFF" : GREY
			}));
		}
		return {
			w: L.slots * 3.65 - gx,
			h: (L.depth + 1) * 2.15 - gy,
			shapes
		};
	}
	const SWOT_COLORS = [
		"2E7D32",
		"E65100",
		"1F6FB5",
		"C62828"
	];
	function swotDrawing(d) {
		const W = 16, gap = .25, w = 15.75 / 2, lh = .45, head = .7;
		const items = [
			0,
			1,
			2,
			3
		].map((i) => {
			var _d$items$i;
			return lines((_d$items$i = d.items[i]) !== null && _d$items$i !== void 0 ? _d$items$i : "").flatMap((l) => wrap(l, 44).map((t, k) => (k ? "   " : "• ") + t));
		});
		const rowH = [0, 1].map((r) => 1.0499999999999998 + Math.max(2, items[r * 2].length, items[r * 2 + 1].length) * lh);
		const H = rowH[0] + rowH[1] + gap;
		const shapes = [];
		for (let i = 0; i < 4; i++) {
			var _d$titles$i;
			const col = i % 2, row = Math.floor(i / 2);
			const x = col * 8.125, h = rowH[row], y = row === 0 ? H - h : 0;
			const C = SWOT_COLORS[i];
			shapes.push({
				t: "rect",
				x,
				y,
				w,
				h,
				fill: "FFFFFF",
				stroke: C,
				lw: .9,
				r: .12
			}, {
				t: "rect",
				x,
				y: y + h - head,
				w,
				h: head,
				fill: C,
				r: .12
			}, text(x + .3, y + h - head / 2, (_d$titles$i = d.titles[i]) !== null && _d$titles$i !== void 0 ? _d$titles$i : "", {
				anchor: "west",
				size: 11,
				bold: true,
				color: "FFFFFF"
			}));
			items[i].forEach((t, k) => shapes.push(text(x + .3, y + h - head - .4 - k * lh, t, {
				anchor: "west",
				size: 8.5,
				color: INK$1
			})));
		}
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const markOf = (s) => /^(yes|y|true|✓|✔|x)$/i.test(s.trim()) ? "✓" : /^(no|n|false|✗|✘|-|—)$/i.test(s.trim()) ? "✗" : s;
	function compareTable(d) {
		const opts = d.options.split(",").map((o) => o.trim()).filter(Boolean).slice(0, 5);
		const n = Math.max(1, opts.length);
		return {
			title: d.title || void 0,
			cols: [{
				align: "l",
				width: 5.5
			}, ...Array.from({ length: n }, () => ({ align: "c" }))],
			header: ["", ...opts],
			color: d.color,
			rows: d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim())).map((r) => {
				var _r$47;
				return { cells: [(_r$47 = r[0]) !== null && _r$47 !== void 0 ? _r$47 : "", ...Array.from({ length: n }, (_, i) => {
					var _r2;
					return markOf((_r2 = r[1 + i]) !== null && _r2 !== void 0 ? _r2 : "");
				})] };
			})
		};
	}
	const LABEL_SHEETS = {
		L7160: {
			name: "L7160: 21 a sheet (3 × 7), 63.5 × 38.1 mm",
			cols: 3,
			rows: 7,
			w: 63.5,
			h: 38.1,
			left: 7.2,
			top: 15.1,
			dx: 66,
			dy: 38.1
		},
		L7163: {
			name: "L7163: 14 a sheet (2 × 7), 99.1 × 38.1 mm",
			cols: 2,
			rows: 7,
			w: 99.1,
			h: 38.1,
			left: 4.65,
			top: 15.1,
			dx: 101.6,
			dy: 38.1
		},
		L7165: {
			name: "L7165: 8 a sheet (2 × 4), 99.1 × 67.7 mm",
			cols: 2,
			rows: 4,
			w: 99.1,
			h: 67.7,
			left: 4.65,
			top: 13.1,
			dx: 101.6,
			dy: 67.7
		},
		L7173: {
			name: "L7173: 10 a sheet (2 × 5), 99.1 × 57 mm",
			cols: 2,
			rows: 5,
			w: 99.1,
			h: 57,
			left: 4.65,
			top: 6,
			dx: 101.6,
			dy: 57
		},
		L7651: {
			name: "L7651: 65 a sheet (5 × 13), 38.1 × 21.2 mm",
			cols: 5,
			rows: 13,
			w: 38.1,
			h: 21.2,
			left: 4.75,
			top: 10.7,
			dx: 40.6,
			dy: 21.2
		}
	};
	const ENVELOPES = {
		DL: {
			name: "DL, 220 × 110 mm",
			w: 220,
			h: 110,
			x: 100,
			y: 50
		},
		C5: {
			name: "C5, 229 × 162 mm (A5 flat)",
			w: 229,
			h: 162,
			x: 110,
			y: 80
		},
		C6: {
			name: "C6, 162 × 114 mm (A4 folded twice)",
			w: 162,
			h: 114,
			x: 70,
			y: 55
		},
		US10: {
			name: "US #10, 241 × 105 mm",
			w: 241.3,
			h: 104.8,
			x: 110,
			y: 45
		}
	};
	const CARD = {
		cols: 2,
		rows: 5,
		w: 85,
		h: 55,
		left: 20,
		top: 11,
		dx: 85,
		dy: 55
	};
	const A4 = [210, 297];
	const mm = (n) => `${Math.round(n * 100) / 100}mm`;
	const at = (x, y, w, body, opts = "") => `\\node[anchor=north west,align=left,inner sep=0pt,text width=${mm(w)}${opts}] at ([xshift=${mm(x)},yshift=-${mm(y)}]current page.north west) {\\hyphenpenalty=10000 ${body}};`;
	function ownPages(wmm, hmm, pages) {
		const out = [
			"\\clearpage",
			"\\begingroup",
			"\\edef\\ktPW{\\the\\pdfpagewidth}\\edef\\ktPH{\\the\\pdfpageheight}\\edef\\ktW{\\the\\paperwidth}\\edef\\ktH{\\the\\paperheight}",
			`\\global\\pdfpagewidth=${mm(wmm)}\\global\\pdfpageheight=${mm(hmm)}\\global\\paperwidth=${mm(wmm)}\\global\\paperheight=${mm(hmm)}`
		];
		pages.forEach((nodes, i) => {
			if (i) out.push("\\clearpage");
			out.push("\\thispagestyle{empty}\\noindent\\begin{tikzpicture}[remember picture,overlay]", ...nodes, "\\end{tikzpicture}\\null");
		});
		out.push("\\clearpage", "\\global\\pdfpagewidth=\\ktPW\\global\\pdfpageheight=\\ktPH\\global\\paperwidth=\\ktW\\global\\paperheight=\\ktH", "\\endgroup");
		return out.join("\n");
	}
	const texLines = (ls) => ls.map(tex$1).join("\\\\");
	const blocks = (s) => s.split(/\n\s*\n/).map((b) => lines(b)).filter((b) => b.length);
	function labelPages(d) {
		var _LABEL_SHEETS$d$sheet;
		const S = (_LABEL_SHEETS$d$sheet = LABEL_SHEETS[d.sheet]) !== null && _LABEL_SHEETS$d$sheet !== void 0 ? _LABEL_SHEETS$d$sheet : LABEL_SHEETS.L7160;
		const per = S.cols * S.rows;
		let all = blocks(d.addresses);
		if (d.fill && all.length) all = Array.from({ length: per }, () => all[0]);
		const pages = [];
		for (let i = 0; i < Math.max(1, all.length); i += per) pages.push(all.slice(i, i + per));
		return pages;
	}
	function labelsLatex(d) {
		var _LABEL_SHEETS$d$sheet2;
		const S = (_LABEL_SHEETS$d$sheet2 = LABEL_SHEETS[d.sheet]) !== null && _LABEL_SHEETS$d$sheet2 !== void 0 ? _LABEL_SHEETS$d$sheet2 : LABEL_SHEETS.L7160;
		const pad = Math.min(5, S.h * .12), font = S.h < 30 ? "\\scriptsize" : "\\small";
		return ownPages(A4[0], A4[1], labelPages(d).map((sheet) => sheet.flatMap((addr, i) => {
			const c = i % S.cols, r = Math.floor(i / S.cols), x = S.left + c * S.dx, y = S.top + r * S.dy;
			return [...d.outline ? [`\\draw[gray!40,line width=0.3pt,rounded corners=1.5mm] ([xshift=${mm(x)},yshift=-${mm(y)}]current page.north west) rectangle ++(${mm(S.w)},-${mm(S.h)});`] : [], at(x + pad, y + pad, S.w - 2 * pad, texLines(addr), `,font=${font}`)];
		})));
	}
	function labelsDrawing(d) {
		var _LABEL_SHEETS$d$sheet3;
		const S = (_LABEL_SHEETS$d$sheet3 = LABEL_SHEETS[d.sheet]) !== null && _LABEL_SHEETS$d$sheet3 !== void 0 ? _LABEL_SHEETS$d$sheet3 : LABEL_SHEETS.L7160;
		const sheets = labelPages(d), W = A4[0] / 10, H = A4[1] / 10;
		const shapes = [{
			t: "rect",
			x: 0,
			y: 0,
			w: W,
			h: H,
			fill: "FFFFFF",
			stroke: "BBBBBB",
			lw: .5
		}];
		const size = S.h < 30 ? 5.5 : 7.5;
		for (let i = 0; i < S.cols * S.rows; i++) {
			const c = i % S.cols, r = Math.floor(i / S.cols), x = (S.left + c * S.dx) / 10, top = H - (S.top + r * S.dy) / 10;
			shapes.push({
				t: "rect",
				x,
				y: top - S.h / 10,
				w: S.w / 10,
				h: S.h / 10,
				stroke: "C8C8C8",
				lw: .4,
				r: .15
			});
			const addr = sheets[0][i];
			if (addr) addr.slice(0, 5).forEach((l, k) => shapes.push(text(x + .35, top - .45 - k * (size / 20), clip(l, Math.floor(S.w / 2.2)), {
				anchor: "west",
				size,
				color: INK$1
			})));
		}
		if (sheets.length > 1) shapes.push(text(W / 2, -.5, `${sheets.length} sheets`, {
			size: 8,
			color: GREY
		}));
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function envelopeLatex(d) {
		var _ENVELOPES$d$size;
		const E = (_ENVELOPES$d$size = ENVELOPES[d.size]) !== null && _ENVELOPES$d$size !== void 0 ? _ENVELOPES$d$size : ENVELOPES.DL;
		const from = lines(d.from), to = lines(d.to);
		return ownPages(E.w, E.h, [[...from.length ? [at(12, 10, 80, texLines(from), ",font=\\footnotesize")] : [], at(E.x, E.y, E.w - E.x - 12, texLines(to))]]);
	}
	function envelopeDrawing(d) {
		var _ENVELOPES$d$size2;
		const E = (_ENVELOPES$d$size2 = ENVELOPES[d.size]) !== null && _ENVELOPES$d$size2 !== void 0 ? _ENVELOPES$d$size2 : ENVELOPES.DL;
		const W = E.w / 10, H = E.h / 10;
		const shapes = [{
			t: "rect",
			x: 0,
			y: 0,
			w: W,
			h: H,
			fill: "FFFFFF",
			stroke: "999999",
			lw: .6
		}, {
			t: "line",
			pts: [
				[0, H],
				[W / 2, H * .55],
				[W, H]
			],
			stroke: "DDDDDD",
			lw: .5
		}];
		lines(d.from).forEach((l, k) => shapes.push(text(1.2, H - 1.2 - k * .42, l, {
			anchor: "west",
			size: 7.5,
			color: GREY
		})));
		lines(d.to).forEach((l, k) => shapes.push(text(E.x / 10, H - E.y / 10 - .2 - k * .55, l, {
			anchor: "west",
			size: 10,
			color: INK$1
		})));
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function cardPages(d) {
		const per = CARD.cols * CARD.rows;
		let all = d.rows.filter((r) => {
			var _r$48;
			return ((_r$48 = r[0]) !== null && _r$48 !== void 0 ? _r$48 : "").trim();
		});
		if (d.fill && all.length && all.length < per) {
			const each = Math.floor(per / all.length);
			all = all.flatMap((r) => Array.from({ length: each }, () => r));
		}
		const pages = [];
		for (let i = 0; i < Math.max(1, all.length); i += per) pages.push(all.slice(i, i + per));
		return pages;
	}
	function cardVCard(d, r) {
		var _r$49, _r$50, _r$51, _r$52;
		const esc = (s) => s.trim().replace(/\\/g, "\\\\").replace(/[,;]/g, (m) => "\\" + m);
		const name = ((_r$49 = r[0]) !== null && _r$49 !== void 0 ? _r$49 : "").trim(), parts = name.split(/\s+/);
		const bits = d.address.split("·").map((x) => x.trim()).filter(Boolean);
		const web = bits.find((b) => /^(https?:\/\/)?[\w-]+(\.[\w-]+)+(\/\S*)?$/.test(b)), adr = bits.filter((b) => b !== web).join(", ");
		return [
			"BEGIN:VCARD",
			"VERSION:3.0",
			`N:${esc(parts.length > 1 ? parts[parts.length - 1] : name)};${esc(parts.slice(0, -1).join(" "))};;;`,
			`FN:${esc(name)}`,
			d.org.trim() && `ORG:${esc(d.org)}`,
			((_r$50 = r[1]) !== null && _r$50 !== void 0 ? _r$50 : "").trim() && `TITLE:${esc(r[1])}`,
			((_r$51 = r[2]) !== null && _r$51 !== void 0 ? _r$51 : "").trim() && `TEL;TYPE=WORK,VOICE:${r[2].trim()}`,
			((_r$52 = r[3]) !== null && _r$52 !== void 0 ? _r$52 : "").trim() && `EMAIL;TYPE=INTERNET:${r[3].trim()}`,
			adr && `ADR;TYPE=WORK:;;${esc(adr)};;;;`,
			web && `URL:${web}`,
			"END:VCARD"
		].filter(Boolean).join("\n");
	}
	function qrModules(text) {
		const q = (0, import_qrcode.default)(0, "M");
		q.addData(text || " ", "Byte");
		q.make();
		const n = q.getModuleCount(), dark = [];
		for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (q.isDark(r, c)) dark.push([r, c]);
		return {
			n,
			dark
		};
	}
	const qrTex = (s) => s.replace(/[\\{}#%&$^_~]/g, (c) => "\\" + c).replace(/\n/g, "\\?");
	const QR_MM = 17;
	const LOGO = {
		w: 20,
		h: 13
	};
	function cardsLatex(d) {
		var _d$logo;
		const C = hex$1(d.color), logo = ((_d$logo = d.logo) !== null && _d$logo !== void 0 ? _d$logo : "").trim(), qr = !!d.qr && d.style !== "badge";
		const tw = (narrow) => CARD.w - 12 - (narrow ? 19 : 0);
		return ownPages(A4[0], A4[1], cardPages(d).map((sheet) => sheet.flatMap((r, i) => {
			const c = i % CARD.cols, row = Math.floor(i / CARD.cols), x = CARD.left + c * CARD.dx, y = CARD.top + row * CARD.dy;
			const corner = `([xshift=${mm(x)},yshift=-${mm(y)}]current page.north west)`;
			const out = d.outline ? [`\\draw[gray!35,line width=0.3pt] ${corner} rectangle ++(${mm(CARD.w)},-${mm(CARD.h)});`] : [];
			out.push(`\\fill[kOc] ${corner} rectangle ++(${mm(CARD.w)},-2mm);`);
			if (logo) out.push(`\\node[anchor=north east,inner sep=0pt] at ([xshift=${mm(x + CARD.w - 4)},yshift=-${mm(y + 4.5)}]current page.north west) {\\IfFileExists{${logo}}{\\includegraphics[width=${LOGO.w}mm,height=${LOGO.h}mm,keepaspectratio]{${logo}}}{\\fcolorbox{gray!50}{white}{\\makebox[${LOGO.w - 2}mm][c]{\\rule{0pt}{${LOGO.h - 3}mm}\\raisebox{4mm}{\\scriptsize\\color{gray}Logo}}}}};`);
			if (d.style === "badge") {
				var _r$53, _r$54;
				out.push(at(x + 6, y + 14, CARD.w - 12, `\\centering{\\LARGE\\bfseries ${tex$1((_r$53 = r[0]) !== null && _r$53 !== void 0 ? _r$53 : "")}}\\\\[2mm]{\\large ${tex$1((_r$54 = r[1]) !== null && _r$54 !== void 0 ? _r$54 : "")}}\\\\[4mm]{\\small\\color{kOc}${tex$1(d.org)}}`));
			} else {
				var _r$55, _r$56, _r$57, _r$58;
				out.push(at(x + 6, y + 8, tw(!!logo), `{\\large\\bfseries ${tex$1((_r$55 = r[0]) !== null && _r$55 !== void 0 ? _r$55 : "")}}\\\\{\\small ${tex$1((_r$56 = r[1]) !== null && _r$56 !== void 0 ? _r$56 : "")}}`), at(x + 6, y + (qr ? 24 : 27), tw(qr), `{\\small\\bfseries\\color{kOc}${tex$1(d.org)}}\\\\{\\footnotesize ${texLines([(_r$57 = r[2]) !== null && _r$57 !== void 0 ? _r$57 : "", (_r$58 = r[3]) !== null && _r$58 !== void 0 ? _r$58 : ""].filter(Boolean))}}\\\\{\\scriptsize\\color{gray}${tex$1(d.address)}}`));
				if (qr) out.push(`\\node[anchor=south east,inner sep=0pt] at ([xshift=${mm(x + CARD.w - 4)},yshift=-${mm(y + CARD.h - 4)}]current page.north west) {\\qrcode[height=${QR_MM}mm]{${qrTex(cardVCard(d, r))}}};`);
			}
			return out;
		}))).replace("\\begingroup", `\\begingroup\\definecolor{kOc}{HTML}{${C}}`);
	}
	function cardsDrawing(d) {
		var _d$logo2;
		const C = hex$1(d.color), W = A4[0] / 10, H = A4[1] / 10, logo = ((_d$logo2 = d.logo) !== null && _d$logo2 !== void 0 ? _d$logo2 : "").trim(), qr = !!d.qr && d.style !== "badge", up = qr ? .3 : 0;
		const sheet = cardPages(d)[0];
		const shapes = [{
			t: "rect",
			x: 0,
			y: 0,
			w: W,
			h: H,
			fill: "FFFFFF",
			stroke: "BBBBBB",
			lw: .5
		}];
		for (let i = 0; i < CARD.cols * CARD.rows; i++) {
			const c = i % CARD.cols, row = Math.floor(i / CARD.cols), x = (CARD.left + c * CARD.dx) / 10, top = H - (CARD.top + row * CARD.dy) / 10;
			shapes.push({
				t: "rect",
				x,
				y: top - CARD.h / 10,
				w: CARD.w / 10,
				h: CARD.h / 10,
				stroke: "D0D0D0",
				lw: .4
			}, {
				t: "rect",
				x,
				y: top - .2,
				w: CARD.w / 10,
				h: .2,
				fill: C
			});
			const r = sheet[i];
			if (!r) continue;
			if (logo) {
				const lx = x + (CARD.w - 4 - LOGO.w) / 10, ly = top - .45 - LOGO.h / 10;
				if (/^(https?:|data:)/.test(logo)) shapes.push({
					t: "image",
					x: lx,
					y: ly,
					w: LOGO.w / 10,
					h: LOGO.h / 10,
					href: logo
				});
				else shapes.push({
					t: "rect",
					x: lx,
					y: ly,
					w: LOGO.w / 10,
					h: LOGO.h / 10,
					fill: "FFFFFF",
					stroke: "BBBBBB",
					lw: .4
				}, text(lx + LOGO.w / 20, ly + LOGO.h / 20, "Logo", {
					size: 6,
					color: GREY
				}));
			}
			if (d.style === "badge") {
				var _r$59, _r$60;
				shapes.push(text(x + CARD.w / 20, top - 2, (_r$59 = r[0]) !== null && _r$59 !== void 0 ? _r$59 : "", {
					size: 13,
					bold: true,
					color: INK$1
				}), text(x + CARD.w / 20, top - 2.9, (_r$60 = r[1]) !== null && _r$60 !== void 0 ? _r$60 : "", {
					size: 9,
					color: INK$1
				}), text(x + CARD.w / 20, top - 3.9, d.org, {
					size: 8,
					color: C
				}));
			} else {
				var _r$61, _r$62;
				shapes.push(text(x + .6, top - 1.1, (_r$61 = r[0]) !== null && _r$61 !== void 0 ? _r$61 : "", {
					anchor: "west",
					size: 10,
					bold: true,
					color: INK$1
				}), text(x + .6, top - 1.6, (_r$62 = r[1]) !== null && _r$62 !== void 0 ? _r$62 : "", {
					anchor: "west",
					size: 8,
					color: INK$1
				}), text(x + .6, top - 3 + up, d.org, {
					anchor: "west",
					size: 8,
					bold: true,
					color: C
				}), text(x + .6, top - 3.45 + up, [r[2], r[3]].filter(Boolean).join("  ·  "), {
					anchor: "west",
					size: 6.5,
					color: INK$1
				}), text(x + .6, top - 3.95 + up, clip(d.address, qr ? 40 : 60), {
					anchor: "west",
					size: 5.5,
					color: GREY
				}));
				if (qr) {
					const { n, dark } = qrModules(cardVCard(d, r)), s = QR_MM / 10 / n, qx = x + (CARD.w - 4 - QR_MM) / 10, qy = top - (CARD.h - 4) / 10;
					shapes.push({
						t: "path",
						fill: "000000",
						segs: dark.flatMap(([rr, cc]) => {
							const px = qx + cc * s, py = qy + (n - rr) * s;
							return [
								[
									"M",
									px,
									py
								],
								[
									"L",
									px + s,
									py
								],
								[
									"L",
									px + s,
									py - s
								],
								[
									"L",
									px,
									py - s
								],
								["Z"]
							];
						})
					});
				}
			}
		}
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const list = (s) => s.split(",").map((x) => x.trim()).filter(Boolean);
	const W_ = (n) => "_".repeat(Math.max(8, n));
	function lessonPlanTable(d) {
		const rows = [
			{
				cells: ["Learning objectives"],
				style: "heading"
			},
			...lines(d.objectives).map((o, i) => {
				var _d$met;
				return {
					cells: [
						((_d$met = d.met) !== null && _d$met !== void 0 ? _d$met : []).includes(i) ? "✓" : "☐",
						o,
						""
					],
					src: TICK.lesson + i,
					toggles: [
						true,
						false,
						false
					]
				};
			}),
			{
				cells: ["Activities"],
				style: "heading"
			},
			...d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim())).map((r) => {
				var _r$63, _r$64, _r$65;
				return { cells: [
					(_r$63 = r[0]) !== null && _r$63 !== void 0 ? _r$63 : "",
					(_r$64 = r[1]) !== null && _r$64 !== void 0 ? _r$64 : "",
					(_r$65 = r[2]) !== null && _r$65 !== void 0 ? _r$65 : ""
				] };
			}),
			{
				cells: ["Reflection: what went well, what to change"],
				style: "heading"
			},
			{ cells: [
				"",
				W_(40),
				""
			] },
			{ cells: [
				"",
				W_(40),
				""
			] }
		];
		return {
			title: d.title,
			info: [[d.info], []],
			cols: [
				{ align: "l" },
				{
					align: "l",
					width: 9
				},
				{
					align: "l",
					width: 4.5
				}
			],
			header: [
				"Minutes",
				"Activity",
				"Resources"
			],
			rows,
			color: d.color
		};
	}
	function worksheetTable(d) {
		const rows = [];
		d.rows.filter((r) => {
			var _r$66;
			return ((_r$66 = r[0]) !== null && _r$66 !== void 0 ? _r$66 : "").trim();
		}).forEach((r, i) => {
			rows.push({ cells: [
				`${i + 1}.`,
				r[0],
				has(r[1]) ? `[${num(r[1])}]` : ""
			] });
			for (let k = 0; k < Math.max(0, Math.min(8, d.lines)); k++) rows.push({ cells: [
				"",
				W_(40),
				""
			] });
		});
		const total = d.rows.reduce((t, r) => t + (has(r[1]) ? num(r[1]) : 0), 0);
		return {
			title: d.title,
			info: [["Name: ______________________"], [`Date: ____________   Total: ____ / ${total}`]],
			cols: [
				{ align: "l" },
				{
					align: "l",
					width: 13
				},
				{ align: "r" }
			],
			rows,
			color: d.color
		};
	}
	const rubricPoints = (levels, i) => {
		var _levels$i;
		const m = /\((\d+(?:\.\d+)?)\)/.exec((_levels$i = levels[i]) !== null && _levels$i !== void 0 ? _levels$i : "");
		return m ? Number(m[1]) : levels.length - i;
	};
	function rubricTable(d) {
		var _d$scores, _d$student;
		const lv = list(d.levels).slice(0, 5);
		const sc = ((_d$scores = d.scores) !== null && _d$scores !== void 0 ? _d$scores : []).map((v) => typeof v === "number" && v >= 0 && v < lv.length ? v : null);
		const scored = sc.some((v) => v !== null);
		const crit = d.rows.map((r, src) => ({
			r,
			src
		})).filter(({ r }) => {
			var _r$67;
			return ((_r$67 = r[0]) !== null && _r$67 !== void 0 ? _r$67 : "").trim();
		});
		const rows = crit.map(({ r, src }) => {
			var _sc$src;
			const v = (_sc$src = sc[src]) !== null && _sc$src !== void 0 ? _sc$src : null;
			const cells = [r[0], ...lv.map((_, i) => {
				var _r3, _r4;
				return v === i ? `✓ ${(_r3 = r[i + 1]) !== null && _r3 !== void 0 ? _r3 : ""}`.trim() : (_r4 = r[i + 1]) !== null && _r4 !== void 0 ? _r4 : "";
			})];
			if (scored) cells.push(v === null ? "" : String(rubricPoints(lv, v)));
			return {
				cells,
				src,
				toggles: [
					false,
					...lv.map(() => true),
					...scored ? [false] : []
				],
				colors: [void 0, ...lv.map((_, i) => v === i ? GOOD : void 0)],
				tip: "Click to choose this level"
			};
		});
		if (scored) {
			const got = crit.reduce((t, { src }) => t + (sc[src] != null ? rubricPoints(lv, sc[src]) : 0), 0);
			const max = crit.length * Math.max(...lv.map((_, i) => rubricPoints(lv, i)));
			rows.push({
				cells: [
					"Total",
					...lv.map(() => ""),
					`${got} / ${max}`
				],
				style: "total"
			});
		}
		return _objectSpread2(_objectSpread2({ title: d.title }, ((_d$student = d.student) !== null && _d$student !== void 0 ? _d$student : "").trim() ? { info: [[`Student: ${d.student.trim()}`], []] } : {}), {}, {
			cols: [
				{
					align: "l",
					width: 2.8
				},
				...lv.map(() => ({
					align: "l",
					width: scored ? 2.9 : 3.2
				})),
				...scored ? [{ align: "r" }] : []
			],
			header: [
				"Criterion",
				...lv,
				...scored ? ["Score"] : []
			],
			rows,
			color: d.color
		});
	}
	function gradeBookTable(d) {
		const tasks = list(d.tasks).slice(0, 8), out = list(d.outOf).map(num);
		const total = out.slice(0, tasks.length).reduce((a, b) => a + (Number.isFinite(b) ? b : 0), 0);
		const rows = d.rows.filter((r) => {
			var _r$68;
			return ((_r$68 = r[0]) !== null && _r$68 !== void 0 ? _r$68 : "").trim();
		}).map((r) => {
			const got = tasks.map((_, i) => has(r[i + 1]) ? num(r[i + 1]) : NaN);
			const sum = got.reduce((a, b) => a + (Number.isFinite(b) ? b : 0), 0);
			const pct = total ? Math.round(sum / total * 100) : 0;
			return {
				cells: [
					r[0],
					...got.map((g) => Number.isFinite(g) ? String(g) : ""),
					String(sum),
					`${pct}%`
				],
				colors: [
					void 0,
					...got.map(() => void 0),
					void 0,
					pct >= 70 ? GOOD : pct < 50 ? BAD : void 0
				]
			};
		});
		const avg = (i) => {
			const v = rows.map((r) => num(r.cells[i])).filter(Number.isFinite);
			return v.length ? (Math.round(v.reduce((a, b) => a + b, 0) / v.length * 10) / 10).toString() : "";
		};
		rows.push({
			cells: [
				"Class average",
				...tasks.map((_, i) => avg(i + 1)),
				avg(tasks.length + 1),
				""
			],
			style: "total"
		});
		return {
			title: d.title,
			cols: [
				{ align: "l" },
				...tasks.map(() => ({ align: "r" })),
				{ align: "r" },
				{ align: "r" }
			],
			header: [
				"Student",
				...tasks.map((t, i) => Number.isFinite(out[i]) ? `${t} (/${out[i]})` : t),
				`Total (/${total})`,
				"%"
			],
			rows,
			color: d.color
		};
	}
	function classTimetableTable(d) {
		const days = list(d.days).slice(0, 7);
		return {
			title: d.title,
			cols: [{ align: "l" }, ...days.map(() => ({ align: "c" }))],
			header: ["", ...days],
			rows: d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim())).map((r) => days.every((_, i) => {
				var _r5;
				return !((_r5 = r[i + 1]) !== null && _r5 !== void 0 ? _r5 : "").trim();
			}) ? {
				cells: [r[0]],
				style: "heading"
			} : { cells: [r[0], ...days.map((_, i) => {
				var _r6;
				return (_r6 = r[i + 1]) !== null && _r6 !== void 0 ? _r6 : "";
			})] }),
			color: d.color
		};
	}
	function reportCommentsTable(d) {
		return {
			title: d.title,
			cols: [
				{ align: "l" },
				{ align: "c" },
				{
					align: "l",
					width: 11
				}
			],
			header: [
				"Student",
				"Grade",
				"Comment"
			],
			rows: d.rows.filter((r) => {
				var _r$69;
				return ((_r$69 = r[0]) !== null && _r$69 !== void 0 ? _r$69 : "").trim();
			}).map((r) => {
				var _r$70, _r$71;
				return { cells: [
					r[0],
					(_r$70 = r[1]) !== null && _r$70 !== void 0 ? _r$70 : "",
					(_r$71 = r[2]) !== null && _r$71 !== void 0 ? _r$71 : ""
				] };
			}),
			color: d.color
		};
	}
	function moduleOutlineTable(d) {
		return {
			title: d.title,
			info: [[d.info], []],
			cols: [
				{ align: "c" },
				{
					align: "l",
					width: 6.5
				},
				{
					align: "l",
					width: 4.5
				},
				{
					align: "l",
					width: 3.2
				}
			],
			header: [
				"Week",
				"Topic",
				"Reading",
				"Due"
			],
			rows: d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim())).map((r) => {
				var _r$72, _r$73, _r$74, _r$75;
				return { cells: [
					(_r$72 = r[0]) !== null && _r$72 !== void 0 ? _r$72 : "",
					(_r$73 = r[1]) !== null && _r$73 !== void 0 ? _r$73 : "",
					(_r$74 = r[2]) !== null && _r$74 !== void 0 ? _r$74 : "",
					(_r$75 = r[3]) !== null && _r$75 !== void 0 ? _r$75 : ""
				] };
			}),
			color: d.color
		};
	}
	function assessBriefTable(d) {
		const rows = [
			["Module", d.module],
			["Weighting", d.weight],
			["Deadline", d.deadline],
			["Length", d.length],
			["Submission", d.submit]
		].filter(([, v]) => (v !== null && v !== void 0 ? v : "").trim()).map(([k, v]) => ({ cells: [k, v] }));
		rows.push({
			cells: ["Learning outcomes assessed"],
			style: "heading"
		}, ...lines(d.outcomes).map((o, i) => ({ cells: [`LO${i + 1}`, o] })), {
			cells: ["The task"],
			style: "heading"
		}, { cells: ["", d.task] });
		return {
			title: d.title,
			cols: [{ align: "l" }, {
				align: "l",
				width: 12
			}],
			rows,
			color: d.color
		};
	}
	function markSchemeTable(d) {
		const rows = d.rows.filter((r) => {
			var _r$76;
			return ((_r$76 = r[0]) !== null && _r$76 !== void 0 ? _r$76 : "").trim();
		}).map((r) => {
			var _r$77, _r$78;
			return { cells: [
				r[0],
				(_r$77 = r[1]) !== null && _r$77 !== void 0 ? _r$77 : "",
				has(r[2]) ? String(num(r[2])) : (_r$78 = r[2]) !== null && _r$78 !== void 0 ? _r$78 : "",
				""
			] };
		});
		const total = d.rows.reduce((t, r) => t + (has(r[2]) ? num(r[2]) : 0), 0);
		rows.push({
			cells: [
				"",
				"Total",
				String(total),
				""
			],
			style: "total"
		});
		return {
			title: d.title,
			cols: [
				{ align: "l" },
				{
					align: "l",
					width: 8
				},
				{ align: "r" },
				{ align: "r" }
			],
			header: [
				"Criterion",
				"What earns the marks",
				"Marks",
				"Awarded"
			],
			rows,
			color: d.color
		};
	}
	function readingListTable(d) {
		const rows = [];
		let level = "";
		for (const r of d.rows.filter((r) => {
			var _r$79, _r$80;
			return ((_r$79 = r[1]) !== null && _r$79 !== void 0 ? _r$79 : "").trim() || ((_r$80 = r[2]) !== null && _r$80 !== void 0 ? _r$80 : "").trim();
		})) {
			var _r$81, _r$82, _r$83, _r$84;
			if (((_r$81 = r[0]) !== null && _r$81 !== void 0 ? _r$81 : "").trim() && r[0] !== level) {
				level = r[0];
				rows.push({
					cells: [level],
					style: "heading"
				});
			}
			rows.push({ cells: [
				(_r$82 = r[1]) !== null && _r$82 !== void 0 ? _r$82 : "",
				(_r$83 = r[2]) !== null && _r$83 !== void 0 ? _r$83 : "",
				(_r$84 = r[3]) !== null && _r$84 !== void 0 ? _r$84 : ""
			] });
		}
		return {
			title: d.title,
			cols: [
				{
					align: "l",
					width: 4.5
				},
				{
					align: "l",
					width: 8.5
				},
				{ align: "r" }
			],
			header: [
				"Author",
				"Title",
				"Year"
			],
			rows,
			color: d.color
		};
	}
	function examPaperTables(d) {
		const qs = d.rows.filter((r) => {
			var _r$85;
			return ((_r$85 = r[0]) !== null && _r$85 !== void 0 ? _r$85 : "").trim();
		});
		const total = qs.reduce((t, r) => t + (has(r[1]) ? num(r[1]) : 0), 0);
		const cover = {
			title: d.school,
			info: [[d.subject, d.paper], [`Time allowed: ${d.time}`, `Total marks: ${total}`]],
			cols: [{ align: "l" }, {
				align: "l",
				width: 12
			}],
			rows: [
				{ cells: ["Candidate name", W_(40)] },
				{ cells: ["Candidate number", W_(40)] },
				{ cells: ["Centre number", W_(40)] },
				{
					cells: ["Instructions"],
					style: "heading"
				},
				...lines(d.instructions).map((l) => ({ cells: ["•", l] })),
				{
					cells: ["For the examiner's use"],
					style: "heading"
				},
				{ cells: ["Total", `____ / ${total}`] }
			],
			color: d.color
		};
		const rows = [];
		qs.forEach((r, i) => {
			rows.push({ cells: [
				`${i + 1}.`,
				r[0],
				has(r[1]) ? `[${num(r[1])}]` : ""
			] });
			for (let k = 0; k < Math.max(0, Math.min(8, d.lines)); k++) rows.push({ cells: [
				"",
				W_(40),
				""
			] });
		});
		rows.push({
			cells: [
				"",
				"Total",
				String(total)
			],
			style: "total"
		});
		const paper = {
			title: `${d.subject} - ${d.paper}`,
			cols: [
				{ align: "l" },
				{
					align: "l",
					width: 13
				},
				{ align: "r" }
			],
			rows,
			note: "END OF QUESTIONS",
			color: d.color
		};
		if (!d.answerKey) return [cover, paper];
		return [
			cover,
			paper,
			{
				title: `ANSWER KEY - ${d.subject}`,
				info: [[d.paper], []],
				cols: [
					{ align: "l" },
					{
						align: "l",
						width: 6.5
					},
					{
						align: "l",
						width: 6.5
					},
					{ align: "r" }
				],
				header: [
					"",
					"Question",
					"Model answer",
					"Marks"
				],
				rows: [...qs.map((r, i) => {
					var _r$86;
					return { cells: [
						`${i + 1}.`,
						r[0],
						(_r$86 = r[2]) !== null && _r$86 !== void 0 ? _r$86 : "",
						has(r[1]) ? String(num(r[1])) : ""
					] };
				}), {
					cells: [
						"",
						"Total",
						"",
						String(total)
					],
					style: "total"
				}],
				color: d.color
			}
		];
	}
	const pagesOf = (ts) => ts.map(tableLatex).join("\n\\clearpage\n");
	const quizType = (s) => {
		const t = (s !== null && s !== void 0 ? s : "").toLowerCase();
		return t.startsWith("t") ? "tf" : t.startsWith("ma") ? "match" : "mc";
	};
	const strHash = (s) => {
		let h = 7;
		for (const c of s) h = h * 31 + c.codePointAt(0) >>> 0;
		return h;
	};
	const answerIndex = (ans, opts) => {
		const a = (ans !== null && ans !== void 0 ? ans : "").trim();
		if (/^[A-Ha-h]$/.test(a)) return a.toUpperCase().charCodeAt(0) - 65;
		return opts.findIndex((o) => o.toLowerCase() === a.toLowerCase());
	};
	function quizTable(d) {
		const rows = [];
		let marks = 0;
		d.rows.filter((r) => {
			var _r$87;
			return ((_r$87 = r[1]) !== null && _r$87 !== void 0 ? _r$87 : "").trim();
		}).forEach((r, i) => {
			var _r$88;
			const type = quizType(r[0]), opts = ((_r$88 = r[2]) !== null && _r$88 !== void 0 ? _r$88 : "").split("|").map((x) => x.trim()).filter(Boolean);
			rows.push({ cells: [
				`${i + 1}.`,
				r[1],
				""
			] });
			if (type === "mc" || type === "tf") {
				const os = type === "tf" ? ["True", "False"] : opts.slice(0, 6);
				const right = answerIndex(r[3], os);
				marks++;
				const L = (k) => type === "tf" ? "" : `${String.fromCharCode(65 + k)}  `;
				os.forEach((o, k) => rows.push({
					cells: [
						"",
						`${d.teacher && k === right ? "✓" : "○"}  ${L(k)}${o}`,
						""
					],
					colors: [void 0, d.teacher && k === right ? GOOD : void 0]
				}));
			} else {
				const pairs = opts.map((p) => {
					const [a, ...b] = p.split("=");
					return [a.trim(), b.join("=").trim()];
				}).filter((p) => p[0] || p[1]);
				const order = pairs.map((_, k) => k).sort((a, b) => strHash(pairs[a][1] + a) - strHash(pairs[b][1] + b));
				if (order.length > 1 && order.every((v, k) => v === k)) order.push(order.shift());
				marks += pairs.length;
				pairs.forEach((p, k) => {
					const letter = String.fromCharCode(65 + order.indexOf(k));
					rows.push({
						cells: [
							"",
							`(${k + 1}) ${p[0]}   ${d.teacher ? `✓ ${letter}` : "☐"}`,
							`${String.fromCharCode(65 + k)}  ${pairs[order[k]][1]}`
						],
						colors: [void 0, d.teacher ? GOOD : void 0]
					});
				});
			}
		});
		return {
			title: d.title + (d.teacher ? " - teacher's copy" : ""),
			info: [["Name: ________________"], [`Score: ____ / ${marks}`]],
			cols: [
				{ align: "l" },
				{
					align: "l",
					width: 8.5
				},
				{
					align: "l",
					width: 5.5
				}
			],
			rows,
			color: d.color
		};
	}
	function reportCards(d) {
		const studs = [];
		for (const r of d.rows) {
			var _r$89, _r$90, _r$91, _r$92;
			if (((_r$89 = r[0]) !== null && _r$89 !== void 0 ? _r$89 : "").trim()) studs.push({
				name: r[0].trim(),
				rows: []
			});
			if (studs.length && (((_r$90 = r[1]) !== null && _r$90 !== void 0 ? _r$90 : "").trim() || ((_r$91 = r[2]) !== null && _r$91 !== void 0 ? _r$91 : "").trim() || ((_r$92 = r[3]) !== null && _r$92 !== void 0 ? _r$92 : "").trim())) studs[studs.length - 1].rows.push(r);
		}
		const sig = list(d.signatures).map((s) => `${s}: ____________________   Date: __________`).join("\n");
		return studs.map((s) => ({
			title: `${d.school} - Report card`,
			info: [[s.name], [d.term]],
			cols: [
				{ align: "l" },
				{ align: "c" },
				{
					align: "l",
					width: 9.5
				}
			],
			header: [
				"Subject",
				"Result",
				"Comment"
			],
			rows: s.rows.map((r) => {
				var _r$93, _r$94, _r$95;
				return { cells: [
					(_r$93 = r[1]) !== null && _r$93 !== void 0 ? _r$93 : "",
					(_r$94 = r[2]) !== null && _r$94 !== void 0 ? _r$94 : "",
					(_r$95 = r[3]) !== null && _r$95 !== void 0 ? _r$95 : ""
				] };
			}),
			note: sig || void 0,
			color: d.color
		}));
	}
	function reportCardsLatex(d) {
		const cards = reportCards(d);
		return d.perPage ? `\\clearpage\n${pagesOf(cards)}\n\\clearpage` : cards.map(tableLatex).join("\n\\bigskip\n");
	}
	function autoTimetable(d) {
		const days = list(d.days).slice(0, 7).length || 5, P = Math.max(1, Math.min(12, Math.round(d.periods) || 6));
		const busy = /* @__PURE__ */ new Set();
		const key = (kind, name, day, p) => `${kind}|${name.trim().toLowerCase()}|${day}|${p}`;
		const sessions = [];
		d.rows.forEach((r, i) => {
			var _r$96;
			if (!((_r$96 = r[0]) !== null && _r$96 !== void 0 ? _r$96 : "").trim()) return;
			const n = Math.max(0, Math.min(10, Math.round(num(r[3])) || 1)), len = Math.max(1, Math.min(P, Math.round(num(r[4])) || 1));
			for (let k = 0; k < n; k++) sessions.push({
				row: i,
				len
			});
		});
		sessions.sort((a, b) => b.len - a.len || a.row - b.row);
		const placed = [], unplaced = [], load = Array(days).fill(0), used = Array.from({ length: days }, () => Array(P).fill(0));
		for (const s of sessions) {
			var _r$97, _r$98, _r$99;
			const r = d.rows[s.row];
			const res = [
				["c", (_r$97 = r[0]) !== null && _r$97 !== void 0 ? _r$97 : ""],
				["t", (_r$98 = r[1]) !== null && _r$98 !== void 0 ? _r$98 : ""],
				["r", (_r$99 = r[2]) !== null && _r$99 !== void 0 ? _r$99 : ""]
			].filter(([, n]) => n.trim());
			let best = null;
			for (let day = 0; day < days; day++) {
				const same = placed.some((p) => p.row === s.row && p.day === day);
				for (let p = 0; p + s.len <= P; p++) {
					const span = Array.from({ length: s.len }, (_, k) => p + k);
					if (span.some((q) => res.some(([k, n]) => busy.has(key(k, n, day, q))))) continue;
					const score = (same ? 1e3 : 0) + load[day] * 3 + span.reduce((t, q) => t + used[day][q] * 10, 0) + p;
					if (!best || score < best.score) best = {
						day,
						p,
						score
					};
				}
			}
			const done = !!best;
			if (best) {
				for (let q = best.p; q < best.p + s.len; q++) {
					res.forEach(([k, n]) => busy.add(key(k, n, best.day, q)));
					used[best.day][q]++;
				}
				placed.push({
					row: s.row,
					day: best.day,
					period: best.p,
					len: s.len
				});
				load[best.day] += s.len;
			}
			if (!done) unplaced.push(s.row);
		}
		return {
			placed,
			unplaced
		};
	}
	function autoTimetableTable(d) {
		const days = list(d.days).slice(0, 7), P = Math.max(1, Math.min(12, Math.round(d.periods) || 6)), times = list(d.times);
		const { placed, unplaced } = autoTimetable(d);
		const grid = Array.from({ length: P }, () => days.map(() => []));
		for (const p of placed) {
			const r = d.rows[p.row];
			for (let k = 0; k < p.len; k++) grid[p.period + k][p.day].push(`${r[0]}${k ? " (cont.)" : ""} · ${[r[1], r[2]].filter((x) => (x !== null && x !== void 0 ? x : "").trim()).join(", ")}`);
		}
		const miss = [...new Set(unplaced)].map((i) => `${d.rows[i][0]} (${unplaced.filter((x) => x === i).length})`);
		return {
			title: d.title,
			cols: [{ align: "l" }, ...days.map(() => ({
				align: "l",
				width: 2.9
			}))],
			header: ["", ...days],
			rows: grid.map((g, p) => {
				var _times$p;
				return { cells: [`${p + 1}  ${(_times$p = times[p]) !== null && _times$p !== void 0 ? _times$p : ""}`.trim(), ...g.map((c) => c.join("; "))] };
			}),
			note: miss.length ? `Could not be placed without a clash: ${miss.join(", ")}.` : "Every session placed: no teacher, room or class twice in one period.",
			color: d.color
		};
	}
	function moduleGantt(d) {
		const rows = d.rows.filter((r) => {
			var _r$100, _r$101;
			return ((_r$100 = r[1]) !== null && _r$100 !== void 0 ? _r$100 : "").trim() || ((_r$101 = r[3]) !== null && _r$101 !== void 0 ? _r$101 : "").trim();
		});
		const C = hex$1(d.color), n = Math.max(1, rows.length), LW = 6, W = 16, cw = 10 / n, rh = .55, H = (n + 1) * rh + .3;
		const shapes = [];
		rows.forEach((_, i) => {
			if (i % 2 === 0) shapes.push({
				t: "rect",
				x: LW + i * cw,
				y: .3,
				w: cw,
				h: H - .55,
				fill: "F4F6F9"
			});
		});
		rows.forEach((r, i) => {
			var _r$102;
			return shapes.push(text(LW + i * cw + cw / 2, H - .25, ((_r$102 = r[0]) !== null && _r$102 !== void 0 ? _r$102 : "").trim() || String(i + 1), {
				size: 7.5,
				bold: true,
				color: GREY
			}));
		});
		rows.forEach((r, i) => {
			var _r$103, _r$104;
			const y = H - .55 - (i + 1) * rh + rh / 2;
			shapes.push(text(5.85, y, clip(r[1] || r[3] || "", 38), {
				anchor: "east",
				size: 7.5,
				color: INK$1
			}));
			if (((_r$103 = r[1]) !== null && _r$103 !== void 0 ? _r$103 : "").trim()) shapes.push({
				t: "rect",
				x: LW + i * cw + .06,
				y: y - .16,
				w: cw - .12,
				h: .32,
				fill: C,
				r: .06
			});
			if (((_r$104 = r[3]) !== null && _r$104 !== void 0 ? _r$104 : "").trim()) {
				const x = LW + (i + 1) * cw, s = .2;
				shapes.push({
					t: "poly",
					pts: [
						[x, y + s],
						[x + s, y],
						[x, y - s],
						[x - s, y]
					],
					fill: "E65100"
				}, text(x + .3 > 14 ? x - .3 - cw + .1 : x + .3, y, clip(r[3], 26), {
					anchor: x + .3 > 14 ? "east" : "west",
					size: 6.5,
					color: "E65100"
				}));
			}
		});
		shapes.push({
			t: "line",
			pts: [[LW, .3], [W, .3]],
			stroke: "BBBBBB",
			lw: .5
		}, text(LW, .05, "Week", {
			anchor: "west",
			size: 6,
			color: GREY
		}), {
			t: "poly",
			pts: [
				[7.2, .17],
				[7.32, .05],
				[7.2, -.07],
				[7.08, .05]
			],
			fill: "E65100"
		}, text(7.4, .05, "due", {
			anchor: "west",
			size: 6,
			color: GREY
		}));
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const INFO_ICONS = [
		[
			"users",
			"People",
			"👥"
		],
		[
			"user",
			"Person",
			"👤"
		],
		[
			"graduation-cap",
			"Education",
			"🎓"
		],
		[
			"book",
			"Book",
			"📖"
		],
		[
			"star",
			"Star",
			"★"
		],
		[
			"heart",
			"Heart",
			"♥"
		],
		[
			"globe",
			"World",
			"🌐"
		],
		[
			"flask",
			"Science",
			"⚗"
		],
		[
			"atom",
			"Physics",
			"⚛"
		],
		[
			"chart-line",
			"Growth",
			"📈"
		],
		[
			"chart-bar",
			"Chart",
			"📊"
		],
		[
			"clock",
			"Time",
			"🕒"
		],
		[
			"check-circle",
			"Done",
			"✅"
		],
		[
			"trophy",
			"Award",
			"🏆"
		],
		[
			"lightbulb",
			"Idea",
			"💡"
		],
		[
			"home",
			"Home",
			"⌂"
		],
		[
			"briefcase",
			"Work",
			"💼"
		],
		[
			"phone",
			"Phone",
			"☎"
		],
		[
			"envelope",
			"Mail",
			"✉"
		],
		[
			"cog",
			"Settings",
			"⚙"
		],
		[
			"leaf",
			"Nature",
			"🌿"
		],
		[
			"pound-sign",
			"Money",
			"£"
		],
		[
			"laptop",
			"Computer",
			"💻"
		],
		[
			"calendar-alt",
			"Calendar",
			"📅"
		]
	];
	function infographicDrawing(d) {
		const C = hex$1(d.color), tiles = d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim()));
		const cols = Math.max(2, Math.min(4, Math.round(d.cols) || 3)), nr = Math.max(1, Math.ceil(tiles.length / cols));
		const W = 16, gap = .35, tw = (W - gap * (cols - 1)) / cols, th = 3.4, top = d.title.trim() ? .9 : 0, H = nr * th + (nr - 1) * gap + top;
		const shapes = [];
		if (top) shapes.push(text(W / 2, H - .35, d.title, {
			size: 13,
			bold: true,
			color: C
		}));
		tiles.forEach((r, i) => {
			var _r$105, _ic$, _r$106, _r$107;
			const c = i % cols, row = Math.floor(i / cols), x = c * (tw + gap), y = H - top - (row + 1) * th - row * gap;
			const name = ((_r$105 = r[0]) !== null && _r$105 !== void 0 ? _r$105 : "").trim(), ic = INFO_ICONS.find((k) => k[0] === name);
			shapes.push({
				t: "rect",
				x,
				y,
				w: tw,
				h: th,
				fill: "F5F7FA",
				stroke: "DDE3EA",
				lw: .5,
				r: .2
			}, {
				t: "circle",
				x: x + tw / 2,
				y: y + th - .85,
				r: .55,
				fill: C
			});
			if (name) shapes.push(text(x + tw / 2, y + th - .85, (_ic$ = ic === null || ic === void 0 ? void 0 : ic[2]) !== null && _ic$ !== void 0 ? _ic$ : "●", {
				pt: 13,
				color: "FFFFFF",
				tex: `\\faIcon{${name.replace(/[^a-z0-9-]/gi, "")}}`
			}));
			shapes.push(text(x + tw / 2, y + 1.35, (_r$106 = r[1]) !== null && _r$106 !== void 0 ? _r$106 : "", {
				pt: 20,
				bold: true,
				color: C
			}), text(x + tw / 2, y + .5, clip((_r$107 = r[2]) !== null && _r$107 !== void 0 ? _r$107 : "", 34), {
				size: 8.5,
				color: INK$1
			}));
		});
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const TICK = {
		priority: 0,
		habit: 100,
		goal: 200,
		day: 300,
		lesson: 400
	};
	const ATTEND_MARKS = [
		"",
		"✓",
		"A",
		"L"
	];
	function attendanceTable(d) {
		const ss = list(d.sessions).slice(0, 12);
		return {
			title: d.title,
			cols: [{ align: "l" }, ...ss.map(() => ({ align: "c" }))],
			header: ["Student", ...ss],
			rows: d.rows.flatMap((r, src) => {
				var _r$108;
				return ((_r$108 = r[0]) !== null && _r$108 !== void 0 ? _r$108 : "").trim() ? [{
					cells: [r[0], ...ss.map((_, i) => {
						var _r7, _r8, _r9;
						return ATTEND_MARKS.includes(((_r7 = r[i + 1]) !== null && _r7 !== void 0 ? _r7 : "").trim()) && ((_r8 = r[i + 1]) !== null && _r8 !== void 0 ? _r8 : "").trim() ? ((_r9 = r[i + 1]) !== null && _r9 !== void 0 ? _r9 : "").trim() : "☐";
					})],
					colors: [void 0, ...ss.map((_, i) => {
						var _r10;
						return {
							A: BAD,
							L: "E65100"
						}[((_r10 = r[i + 1]) !== null && _r10 !== void 0 ? _r10 : "").trim()];
					})],
					src,
					toggles: [false, ...ss.map(() => true)]
				}] : [];
			}),
			note: "Key: ✓ present, A absent, L late.",
			color: d.color
		};
	}
	function seatingDrawing(d) {
		const C = hex$1(d.color), cols = Math.max(1, Math.min(6, Math.round(d.cols))), rowsN = Math.max(1, Math.min(8, Math.round(d.rowsN)));
		const names = list(d.names);
		const dw = 4.4, dh = 1.3, gx = .8, gy = .7, W = cols * dw + (cols - 1) * gx, H = rowsN * dh + (rowsN - 1) * gy + 2.4;
		const shapes = [{
			t: "rect",
			x: W * .2,
			y: H - .6,
			w: W * .6,
			h: .45,
			fill: C
		}, text(W / 2, H - .38, "Board", {
			size: 8,
			bold: true,
			color: "FFFFFF"
		})];
		let k = 0;
		for (let r = 0; r < rowsN; r++) for (let c = 0; c < cols; c++) {
			var _names$k;
			const x = c * 5.2, y = H - 1.6 - (r + 1) * dh - r * gy;
			shapes.push({
				t: "rect",
				x,
				y,
				w: dw,
				h: dh,
				fill: "F7F9FC",
				stroke: "888888",
				lw: .5,
				r: .1
			}, {
				t: "line",
				pts: [[x + dw / 2, y], [x + dw / 2, y + dh]],
				stroke: "BBBBBB",
				lw: .4
			});
			for (const half of [0, 1]) shapes.push(text(x + dw / 4 + half * dw / 2, y + dh / 2, clip((_names$k = names[k++]) !== null && _names$k !== void 0 ? _names$k : "", 12), {
				size: 8,
				color: INK$1
			}));
		}
		shapes.push(text(W / 2, .15, d.title, {
			size: 9,
			bold: true,
			color: C
		}));
		return {
			w: W,
			h: H,
			shapes
		};
	}
	function memoTable(d) {
		const rows = [
			["To", d.to],
			["From", d.from],
			["CC", d.cc],
			["Date", d.date],
			...d.kind === "Fax" ? [["Pages", d.pages]] : [],
			["Subject", d.subject]
		].filter(([, v]) => (v !== null && v !== void 0 ? v : "").trim()).map(([k, v]) => ({
			cells: [k, v],
			style: k === "Subject" ? "subtotal" : "normal"
		}));
		return {
			title: d.urgent ? `${d.kind.toUpperCase()} - URGENT` : d.kind.toUpperCase(),
			cols: [{ align: "l" }, {
				align: "l",
				width: 12
			}],
			rows,
			color: d.color
		};
	}
	function purchaseTable(d) {
		return _objectSpread2(_objectSpread2({}, invoiceTable({
			from: d.deliver,
			to: d.supplier,
			number: d.number,
			date: d.date,
			due: "",
			currency: d.currency,
			vat: d.vat,
			notes: "",
			color: d.color,
			rows: d.rows.map((r) => {
				var _r$109, _r$110;
				return [
					[r[0], r[1]].filter((x) => (x !== null && x !== void 0 ? x : "").trim()).join(" - "),
					(_r$109 = r[2]) !== null && _r$109 !== void 0 ? _r$109 : "",
					(_r$110 = r[3]) !== null && _r$110 !== void 0 ? _r$110 : ""
				];
			})
		})), {}, {
			title: `Purchase order ${d.number}`,
			info: [lines(d.supplier).length ? ["Supplier", ...lines(d.supplier)] : [], [
				"Deliver to",
				...lines(d.deliver),
				`Order date: ${d.date}`,
				...d.needed ? [`Needed by: ${d.needed}`] : []
			]],
			note: [d.notes, "Authorised by: ______________________   Date: ____________"].filter(Boolean).join("\n")
		});
	}
	function priceListTable(d) {
		const rows = d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim())).map((r) => {
			var _r$111, _r$112, _r$113, _r$114, _r$115;
			return r.slice(1).every((c) => !(c !== null && c !== void 0 ? c : "").trim()) ? {
				cells: [(_r$111 = r[0]) !== null && _r$111 !== void 0 ? _r$111 : ""],
				style: "heading"
			} : { cells: [
				(_r$112 = r[0]) !== null && _r$112 !== void 0 ? _r$112 : "",
				(_r$113 = r[1]) !== null && _r$113 !== void 0 ? _r$113 : "",
				(_r$114 = r[2]) !== null && _r$114 !== void 0 ? _r$114 : "",
				has(r[3]) ? money(num(r[3]), d.currency, 2, false) : (_r$115 = r[3]) !== null && _r$115 !== void 0 ? _r$115 : ""
			] };
		});
		return {
			title: d.title,
			cols: [
				{ align: "l" },
				{ align: "l" },
				{
					align: "l",
					width: 7
				},
				{ align: "r" }
			],
			header: [
				"Code",
				"Item",
				"Description",
				"Price"
			],
			rows,
			note: d.note || void 0,
			color: d.color
		};
	}
	const SHIFT_COLOURS = [
		"1F6FB5",
		"E65100",
		"6A1B9A",
		"2E7D32",
		"C62828",
		"00838F"
	];
	function rotaDays(d) {
		return d.days.split(",").map((x) => x.trim()).filter(Boolean).slice(0, 10);
	}
	function rotaTable(d) {
		const days = rotaDays(d);
		const codes = [...new Set(d.rows.flatMap((r) => r.slice(1, days.length + 1)).map((c) => (c !== null && c !== void 0 ? c : "").trim()).filter((c) => c && c !== "-"))];
		const colour = (c) => c && c !== "-" ? SHIFT_COLOURS[codes.indexOf(c) % SHIFT_COLOURS.length] : GREY;
		const rows = d.rows.filter((r) => {
			var _r$116;
			return ((_r$116 = r[0]) !== null && _r$116 !== void 0 ? _r$116 : "").trim();
		}).map((r) => {
			const cells = [r[0], ...days.map((_, i) => {
				var _r11;
				return ((_r11 = r[i + 1]) !== null && _r11 !== void 0 ? _r11 : "").trim();
			})];
			return {
				cells,
				colors: cells.map((c, i) => i ? colour(c) : void 0)
			};
		});
		return {
			title: d.title,
			cols: [{ align: "l" }, ...days.map(() => ({ align: "c" }))],
			header: ["", ...days],
			rows,
			note: d.key ? `Key: ${d.key}` : void 0,
			color: d.color
		};
	}
	function dayJournalTable(d) {
		var _d$todo, _d$done, _d$hours, _d$notes;
		const rows = [{
			cells: ["Top priorities"],
			style: "heading"
		}];
		const todo = ((_d$todo = d.todo) !== null && _d$todo !== void 0 ? _d$todo : []).map((x) => x.trim());
		for (let i = 0; i < Math.max(1, Math.min(8, d.priorities, Math.max(d.priorities, todo.filter(Boolean).length))); i++) rows.push({
			cells: [((_d$done = d.done) !== null && _d$done !== void 0 ? _d$done : []).includes(i) ? "✓" : "☐", todo[i] || "_".repeat(60)],
			src: TICK.priority + i,
			toggles: [true, false]
		});
		rows.push({
			cells: ["Schedule"],
			style: "heading"
		});
		const a = Math.max(0, Math.min(23, Math.round(d.start))), b = Math.max(a + 1, Math.min(24, Math.round(d.end)));
		const notes = new Map(((_d$hours = d.hours) !== null && _d$hours !== void 0 ? _d$hours : []).map(([h, n]) => [Number.parseInt(h, 10), (n !== null && n !== void 0 ? n : "").trim()]));
		for (let h = a; h < b; h++) {
			const n = notes.get(h);
			rows.push({
				cells: [`${String(h).padStart(2, "0")}:00`, n || "_".repeat(60)],
				style: n ? "normal" : "muted"
			});
		}
		const habits = d.habits.split(",").map((x) => x.trim()).filter(Boolean);
		if (habits.length) {
			rows.push({
				cells: ["Habits"],
				style: "heading"
			});
			habits.forEach((x, i) => {
				var _d$habitsDone;
				return rows.push({
					cells: [((_d$habitsDone = d.habitsDone) !== null && _d$habitsDone !== void 0 ? _d$habitsDone : []).includes(x) ? "✓" : "☐", x],
					src: TICK.habit + i,
					toggles: [true, false]
				});
			});
		}
		rows.push({
			cells: ["Notes and gratitude"],
			style: "heading"
		});
		const nl = lines((_d$notes = d.notes) !== null && _d$notes !== void 0 ? _d$notes : "");
		for (const l of nl) rows.push({ cells: ["", l] });
		for (let i = nl.length; i < 2; i++) rows.push({ cells: ["", "_".repeat(60)] });
		return {
			title: d.date,
			cols: [{ align: "l" }, {
				align: "l",
				width: 13.5
			}],
			rows,
			color: d.color
		};
	}
	function weekJournalTable(d) {
		var _d$ticks;
		const habits = d.habits.split(",").map((x) => x.trim()).filter(Boolean).slice(0, 5);
		const days = [
			"Monday",
			"Tuesday",
			"Wednesday",
			"Thursday",
			"Friday",
			"Saturday",
			"Sunday"
		];
		const rows = [];
		const ticked = new Set((_d$ticks = d.ticks) !== null && _d$ticks !== void 0 ? _d$ticks : []);
		for (let i = 0; i < Math.max(0, Math.min(6, d.goals)); i++) rows.push({
			cells: [
				i ? "" : "Goals",
				`${ticked.has(`goal:${i}`) ? "✓" : "☐"} ${"_".repeat(34)}`,
				...habits.map(() => "")
			],
			src: TICK.goal + i,
			toggles: [
				false,
				true,
				...habits.map(() => false)
			]
		});
		days.forEach((day, di) => rows.push({
			cells: [
				day,
				"_".repeat(38),
				...habits.map((_, h) => ticked.has(`${di}:${h}`) ? "✓" : "☐")
			],
			src: TICK.day + di,
			toggles: [
				false,
				false,
				...habits.map(() => true)
			]
		}));
		rows.push({
			cells: [
				"Review",
				"_".repeat(38),
				...habits.map(() => "")
			],
			style: "muted"
		});
		return {
			title: d.week,
			cols: [
				{ align: "l" },
				{
					align: "l",
					width: 8.5
				},
				...habits.map(() => ({ align: "c" }))
			],
			header: [
				"",
				"Plans",
				...habits
			],
			rows,
			color: d.color
		};
	}
	const TICKET = {
		cols: 2,
		rows: 5,
		w: 95,
		h: 54,
		left: 10,
		top: 13.5,
		stub: 30
	};
	const ticketNumbers = (d) => Array.from({ length: Math.max(1, Math.min(500, Math.round(d.count))) }, (_, i) => Math.round(d.first) + i);
	const ticketNo = (n) => `No. ${String(n).padStart(3, "0")}`;
	function ticketsLatex(d) {
		const per = TICKET.cols * TICKET.rows, nums = ticketNumbers(d), pages = [];
		for (let p = 0; p < nums.length; p += per) pages.push(nums.slice(p, p + per).flatMap((n, i) => {
			const c = i % TICKET.cols, r = Math.floor(i / TICKET.cols), x = TICKET.left + c * TICKET.w, y = TICKET.top + r * TICKET.h;
			const corner = `([xshift=${mm(x)},yshift=-${mm(y)}]current page.north west)`;
			const stub = d.style === "raffle" ? `{\\bfseries\\color{kOt}${ticketNo(n)}}\\\\[2mm]{\\scriptsize Name\\\\[3mm]\\rule{24mm}{0.3pt}\\\\[1mm]Phone\\\\[3mm]\\rule{24mm}{0.3pt}}` : `{\\bfseries\\color{kOt}${ticketNo(n)}}\\\\[2mm]{\\scriptsize ${tex$1(d.event)}\\\\${tex$1(d.price)}}`;
			const main = d.style === "raffle" ? `{\\large\\bfseries\\color{kOt}${tex$1(d.event)}}\\\\[1mm]{\\small Raffle ticket ${ticketNo(n)}}\\\\[2mm]{\\footnotesize Draw: ${tex$1(d.when)}\\\\${tex$1(d.where)}}\\\\[2mm]{\\bfseries ${tex$1(d.price)}}` : `{\\large\\bfseries\\color{kOt}${tex$1(d.event)}}\\\\[2mm]{\\footnotesize ${tex$1(d.when)}\\\\${tex$1(d.where)}}\\\\[2mm]{\\bfseries ${tex$1(d.price)}}\\hfill{\\small ${ticketNo(n)}}`;
			return [
				`\\draw[gray!45,line width=0.3pt] ${corner} rectangle ++(${mm(TICKET.w)},-${mm(TICKET.h)});`,
				`\\fill[kOt] ${corner} rectangle ++(${mm(TICKET.w)},-2mm);`,
				`\\draw[gray!70,dashed,line width=0.4pt] ([xshift=${mm(x + TICKET.stub)},yshift=-${mm(y + 2)}]current page.north west) -- ++(0,-${mm(TICKET.h - 2)});`,
				at(x + 3, y + 6, TICKET.stub - 5, stub),
				at(x + TICKET.stub + 4, y + 7, TICKET.w - TICKET.stub - 8, main)
			];
		}));
		return ownPages(A4[0], A4[1], pages).replace("\\begingroup", `\\begingroup\\definecolor{kOt}{HTML}{${hex$1(d.color)}}`);
	}
	function ticketsDrawing(d) {
		const C = hex$1(d.color), W = A4[0] / 10, H = A4[1] / 10;
		const nums = ticketNumbers(d);
		const shapes = [{
			t: "rect",
			x: 0,
			y: 0,
			w: W,
			h: H,
			fill: "FFFFFF",
			stroke: "BBBBBB",
			lw: .5
		}];
		for (let i = 0; i < TICKET.cols * TICKET.rows; i++) {
			const n = nums[i];
			if (n === void 0) break;
			const c = i % TICKET.cols, r = Math.floor(i / TICKET.cols), x = (TICKET.left + c * TICKET.w) / 10, top = H - (TICKET.top + r * TICKET.h) / 10;
			const sx = x + TICKET.stub / 10;
			shapes.push({
				t: "rect",
				x,
				y: top - TICKET.h / 10,
				w: TICKET.w / 10,
				h: TICKET.h / 10,
				stroke: "C8C8C8",
				lw: .4
			}, {
				t: "rect",
				x,
				y: top - .2,
				w: TICKET.w / 10,
				h: .2,
				fill: C
			}, {
				t: "line",
				pts: [[sx, top - .2], [sx, top - TICKET.h / 10]],
				stroke: "999999",
				lw: .4,
				dash: true
			}, text(x + .3, top - .8, ticketNo(n), {
				anchor: "west",
				size: 8,
				bold: true,
				color: C
			}), text(x + .3, top - 1.3, d.style === "raffle" ? "Name ______" : clip(d.event, 16), {
				anchor: "west",
				size: 5.5,
				color: GREY
			}), text(sx + .4, top - .9, clip(d.event, 30), {
				anchor: "west",
				size: 10,
				bold: true,
				color: C
			}), text(sx + .4, top - 1.6, d.style === "raffle" ? `Raffle ticket ${ticketNo(n)}` : clip(d.when, 44), {
				anchor: "west",
				size: 6.5,
				color: INK$1
			}), text(sx + .4, top - 2.1, clip(d.style === "raffle" ? `Draw: ${d.when}` : d.where, 44), {
				anchor: "west",
				size: 6.5,
				color: INK$1
			}), text(sx + .4, top - 3.2, d.price, {
				anchor: "west",
				size: 9,
				bold: true,
				color: INK$1
			}));
		}
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const MERGE_MARK = "%kTeX-mail-merge\n";
	const mergeFields = (d) => d.fields.split(",").map((f) => f.trim()).filter(Boolean);
	const mergeRows = (d) => d.rows.filter((r) => r.some((c) => (c !== null && c !== void 0 ? c : "").trim()));
	function mailMergeDrawing(d) {
		const C = hex$1(d.color), f = mergeFields(d), rows = mergeRows(d), W = 16;
		const shown = rows.slice(0, 4);
		const H = 1.6 + shown.length * .45 + (rows.length > shown.length ? .45 : 0);
		const shapes = [
			{
				t: "rect",
				x: 0,
				y: 0,
				w: W,
				h: H,
				fill: "F7FAFE",
				stroke: C,
				lw: .8,
				r: .15
			},
			text(.35, H - .45, `Mail merge: ${rows.length} recipient${rows.length === 1 ? "" : "s"}`, {
				anchor: "west",
				size: 10,
				bold: true,
				color: C
			}),
			text(.35, H - .95, `Everything after this prints once for each, ${d.newpage ? "each on a new page" : "one after another"}. Fields: ${f.map((x) => `{{${x}}}`).join(" ")}`, {
				anchor: "west",
				size: 7.5,
				color: GREY
			})
		];
		shown.forEach((r, i) => shapes.push(text(.35, H - 1.45 - i * .45, clip(r.map((c) => (c !== null && c !== void 0 ? c : "").replace(/\s*\|\s*/g, ", ")).filter(Boolean).join("  ·  "), 110), {
			anchor: "west",
			size: 8,
			color: INK$1
		})));
		if (rows.length > shown.length) shapes.push(text(.35, H - 1.45 - shown.length * .45, `… and ${rows.length - shown.length} more`, {
			anchor: "west",
			size: 8,
			color: GREY
		}));
		return {
			w: W,
			h: H,
			shapes
		};
	}
	const CONTACT_ICONS = [
		[
			"phone",
			"\\faPhone",
			"☎"
		],
		[
			"email",
			"\\faEnvelope",
			"✉"
		],
		[
			"web",
			"\\faGlobe",
			"⊕"
		],
		[
			"address",
			"\\faMapMarker*",
			"⌖"
		],
		[
			"linkedin",
			"\\faLinkedin",
			"in"
		]
	];
	const contactItems = (d) => CONTACT_ICONS.filter(([k]) => {
		var _d$k;
		return String((_d$k = d[k]) !== null && _d$k !== void 0 ? _d$k : "").trim();
	});
	function contactLatex(d) {
		const items = contactItems(d).map(([k, icon]) => `\\mbox{{\\color{kO}${icon}}\\,${tex$1(String(d[k]))}}`);
		const align = d.align === "left" ? "\\raggedright" : d.align === "right" ? "\\raggedleft" : "\\centering";
		return `\\begingroup\\definecolor{kO}{HTML}{${hex$1(d.color)}}\\par\\smallskip\\noindent{${align}\\small ${items.join("\\quad\n")}\\par}\\smallskip\\endgroup`;
	}
	function contactDrawing(d) {
		const C = hex$1(d.color), W = 16, items = contactItems(d);
		const widths = items.map(([k]) => .55 + String(d[k]).length * .165);
		const total = widths.reduce((a, b) => a + b, 0) + Math.max(0, items.length - 1) * .5;
		let x = d.align === "left" ? 0 : d.align === "right" ? W - total : (W - total) / 2;
		const shapes = [];
		items.forEach(([k, , glyph], i) => {
			shapes.push(text(x, .3, glyph, {
				anchor: "west",
				size: 9,
				bold: true,
				color: C
			}), text(x + .45, .3, String(d[k]), {
				anchor: "west",
				size: 8.5,
				color: INK$1
			}));
			x += widths[i] + .5;
		});
		return {
			w: W,
			h: .6,
			shapes
		};
	}
	const cvRows = (d) => {
		var _d$rows3;
		return ((_d$rows3 = d.rows) !== null && _d$rows3 !== void 0 ? _d$rows3 : []).map((r) => [
			0,
			1,
			2
		].map((i) => {
			var _r$i;
			return String((_r$i = r[i]) !== null && _r$i !== void 0 ? _r$i : "").trim();
		})).filter((r) => r.some(Boolean));
	};
	function cvSectionLatex(d) {
		const entries = cvRows(d).map(([when, what, more]) => {
			return `\\entry*[${tex$1(when).replace(/–/g, "--").replace(/—/g, "---").replace(/[[\]]/g, (c) => `{${c}}`)}] ${[what && `\\textbf{${tex$1(what)}}`, more && tex$1(more)].filter(Boolean).join(", ")}`;
		});
		return `\\begin{rubric}{${tex$1(d.title.trim())}}\n${(entries.length ? entries : ["\\entry*[]~"]).join("\n")}\n\\end{rubric}`;
	}
	function cvSectionTable(d) {
		return {
			title: d.title.trim(),
			color: "333333",
			cols: [{ align: "l" }, {
				align: "l",
				width: 12
			}],
			rows: cvRows(d).map(([when, what, more]) => ({ cells: [when, [what, more].filter(Boolean).join(", ")] }))
		};
	}
	function epigraphLatex(d) {
		return `\\epigraph{${tex$1(d.quote.trim())}}{\\textit{${tex$1(d.source.trim())}}}`;
	}
	function epigraphDrawing(d) {
		const W = 16, x0 = W * .55, lines = wrap(d.quote, 40);
		const h = lines.length * .42 + 1.1;
		const shapes = lines.map((l, i) => text(x0, h - .3 - i * .42, l, {
			anchor: "west",
			size: 8.5,
			color: INK$1
		}));
		const ry = h - .3 - lines.length * .42;
		shapes.push({
			t: "line",
			pts: [[x0, ry], [W, ry]],
			stroke: "777777",
			lw: .4
		}, text(W, ry - .35, d.source, {
			anchor: "east",
			size: 8.5,
			color: GREY
		}));
		return {
			w: W,
			h,
			shapes
		};
	}
	const stanzas = (s) => s.split(/\n\s*\n/).map((b) => b.split("\n").map((l) => l.trim()).filter(Boolean)).filter((b) => b.length);
	function poemLatex(d) {
		const body = stanzas(d.text).map((st) => st.map(tex$1).join("\\\\\n") + "\\\\!").join("\n\n").replace(/\\\\!$/, "");
		return `${d.title.trim() ? `\\poemtitle*{${tex$1(d.title.trim())}}\n` : ""}\\begin{verse}\n${body}\n\\end{verse}`;
	}
	function poemDrawing(d) {
		const W = 16, st = stanzas(d.text), lh = .5;
		const rows = st.reduce((a, b) => a + b.length, 0) + Math.max(0, st.length - 1) * .6;
		const head = d.title.trim() ? .9 : 0;
		const h = head + rows * lh + .3;
		const shapes = [];
		if (head) shapes.push(text(W / 2, h - .35, d.title, {
			size: 11,
			bold: true,
			color: INK$1
		}));
		let y = h - head - .35;
		st.forEach((block, i) => {
			if (i) y -= .6 * lh;
			for (const l of block) {
				shapes.push(text(3, y, l, {
					anchor: "west",
					size: 10,
					color: INK$1
				}));
				y -= lh;
			}
		});
		return {
			w: W,
			h,
			shapes
		};
	}
	function chapTocLatex(d) {
		return `\\begingroup\\etocsettocstyle{${d.title.trim() ? `\\par\\noindent\\textbf{${tex$1(d.title.trim())}}\\par\\smallskip` : "\\par"}}{\\par\\medskip}\\localtableofcontents\\endgroup`;
	}
	function chapTocDrawing(d) {
		const W = 16;
		return {
			w: W,
			h: 1.6,
			shapes: [
				text(0, 1.3, d.title.trim() || "Contents", {
					anchor: "west",
					size: 10,
					bold: true,
					color: INK$1
				}),
				{
					t: "rect",
					x: 0,
					y: .1,
					w: W,
					h: .85,
					stroke: "BBBBBB",
					lw: .4,
					r: .1
				},
				text(.3, .52, "The sections of this chapter, with their pages, listed here by LaTeX (etoc).", {
					anchor: "west",
					size: 8.5,
					color: GREY
				})
			]
		};
	}
	function endnotesDrawing(_d) {
		const W = 16;
		return {
			w: W,
			h: 1.6,
			shapes: [
				text(0, 1.3, "Notes", {
					anchor: "west",
					size: 12,
					bold: true,
					color: INK$1
				}),
				{
					t: "rect",
					x: 0,
					y: .1,
					w: W,
					h: .85,
					stroke: "BBBBBB",
					lw: .4,
					r: .1
				},
				text(.3, .52, "The document's footnotes, numbered, printed here as endnotes (endnotes).", {
					anchor: "west",
					size: 8.5,
					color: GREY
				})
			]
		};
	}
	function officeRender(kind, data) {
		const d = data;
		if (FIELD_KINDS.includes(kind)) return fieldRender(kind, data);
		if (FANCY_KINDS.includes(kind)) return fancyRender(kind, data);
		switch (kind) {
			case "fintable": return { table: finTable(d) };
			case "invoice": return { table: invoiceTable(d) };
			case "quote": return { table: quoteTable(d) };
			case "memo": return { table: memoTable(d) };
			case "lessonplan": return { table: lessonPlanTable(d) };
			case "worksheet": return { table: worksheetTable(d) };
			case "rubric": return { table: rubricTable(d) };
			case "gradebook": return { table: gradeBookTable(d) };
			case "seating": return { drawing: seatingDrawing(d) };
			case "classtimetable": return { table: classTimetableTable(d) };
			case "reportcomments": return { table: reportCommentsTable(d) };
			case "moduleoutline": {
				const t = moduleOutlineTable(d);
				if (!d.gantt) return { table: t };
				const g = moduleGantt(d);
				return {
					table: t,
					drawing: g,
					latex: `${tableLatex(t)}\n\\par\\medskip\\noindent\\begin{center}\n${drawingTikz(g)}\n\\end{center}`
				};
			}
			case "exampaper": {
				const [cover, ...more] = examPaperTables(d);
				return {
					table: cover,
					more,
					latex: `\\clearpage\n${pagesOf([cover, ...more])}\n\\clearpage`
				};
			}
			case "quiz": return { table: quizTable(d) };
			case "reportcards": {
				var _cards$;
				const cards = reportCards(d);
				return {
					table: (_cards$ = cards[0]) !== null && _cards$ !== void 0 ? _cards$ : {
						cols: [{ align: "l" }],
						rows: [],
						color: d.color
					},
					latex: reportCardsLatex(d),
					viewNote: `${cards.length} report card${cards.length === 1 ? "" : "s"}${d.perPage ? ", each on a page of its own" : ""} - the first shown here`
				};
			}
			case "autotimetable": return { table: autoTimetableTable(d) };
			case "infographic": return { drawing: infographicDrawing(d) };
			case "assessbrief": return { table: assessBriefTable(d) };
			case "markscheme": return { table: markSchemeTable(d) };
			case "readinglist": return { table: readingListTable(d) };
			case "attendance": return { table: attendanceTable(d) };
			case "purchase": return { table: purchaseTable(d) };
			case "pricelist": return { table: priceListTable(d) };
			case "rota": return { table: rotaTable(d) };
			case "dayjournal": return { table: dayJournalTable(d) };
			case "weekjournal": return { table: weekJournalTable(d) };
			case "tickets": return {
				drawing: ticketsDrawing(d),
				latex: ticketsLatex(d)
			};
			case "expenses": return { table: expensesTable(d) };
			case "timesheet": return { table: timesheetTable(d) };
			case "orgchart": return { drawing: orgChartDrawing(d) };
			case "swot": return { drawing: swotDrawing(d) };
			case "compare": return { table: compareTable(d) };
			case "labels": return {
				drawing: labelsDrawing(d),
				latex: labelsLatex(d)
			};
			case "envelope": return {
				drawing: envelopeDrawing(d),
				latex: envelopeLatex(d)
			};
			case "cards": return {
				drawing: cardsDrawing(d),
				latex: cardsLatex(d)
			};
			case "epigraph": return {
				drawing: epigraphDrawing(d),
				latex: epigraphLatex(d)
			};
			case "cvsection": return {
				latex: cvSectionLatex(d),
				table: cvSectionTable(d)
			};
			case "poem": return {
				drawing: poemDrawing(d),
				latex: poemLatex(d)
			};
			case "chaptoc": return {
				drawing: chapTocDrawing(d),
				latex: chapTocLatex(d)
			};
			case "endnotes": return {
				drawing: endnotesDrawing(d),
				latex: "\\theendnotes"
			};
			case "contactline": return {
				drawing: contactDrawing(d),
				latex: contactLatex(d)
			};
			case "mailmerge": return {
				drawing: mailMergeDrawing(d),
				latex: MERGE_MARK
			};
			case "budget": return { table: budgetTable(d) };
			case "loan": return { table: loanTable(d) };
			case "agenda": return { table: agendaTable(d) };
			case "actions": return { table: actionsTable(d) };
			case "rooms": return { table: roomsTable(d) };
			case "revisions": return { table: revisionsTable(d) };
			case "kpi": return { drawing: kpiDrawing(d) };
			case "waterfall": return { drawing: waterfallDrawing(d) };
			case "letterhead": return { drawing: letterheadDrawing(d) };
			case "signature": return { drawing: signatureDrawing(d) };
			case "formfields": return {
				drawing: formDrawing(d),
				latex: formLatex(d)
			};
			case "certificate": return { drawing: certificateDrawing(d) };
			case "stamp": return { drawing: stampDrawing(d) };
			case "calendar": return { drawing: calendarDrawing(d) };
			case "floorplan": return { drawing: floorPlanDrawing(d) };
			case "titleblock": return { drawing: titleBlockDrawing(d) };
			case "scalebar": return { drawing: scaleBarDrawing(d) };
		}
		return {};
	}
	function officeLatex(kind, data) {
		const o = officeRender(kind, data);
		if (o.latex) return o.latex;
		if (o.table) return tableLatex(o.table);
		return `\\par\\medskip\\noindent\\begin{center}\n${drawingTikz(o.drawing)}\n\\end{center}`;
	}
	function officeDefs(kinds) {
		const defs = [...fieldPackages(kinds).defs, ...fancyPackages(kinds).defs];
		if (kinds.has("endnotes")) defs.push("\\let\\footnote=\\endnote");
		if (kinds.has("cvsection")) defs.push("\\ProvideDocumentCommand\\ktRubEntry{s o}{\\par\\noindent\\hangindent=2.6cm\\hangafter=1\\makebox[2.2cm][l]{\\IfValueT{#2}{#2}}\\makebox[0.4cm][l]{\\textbullet}}", "\\ProvideDocumentEnvironment{rubric}{m +b}{\\par\\bigskip{\\centering\\large\\bfseries #1\\par}\\medskip\\begingroup\\parindent=0pt\\let\\entry\\ktRubEntry #2\\par\\endgroup\\medskip}{}");
		return defs;
	}
	function officePackages(kinds) {
		const pk = [];
		const used = OFFICE_KINDS.filter((k) => kinds.has(k));
		if (!used.length) return pk;
		pk.push("xcolor");
		if (used.some((k) => officeRender(k, OFFICE_DEFAULTS[k]).table)) pk.push("booktabs", "array", "colortbl", "tabularx");
		if (used.some((k) => {
			const o = officeRender(k, OFFICE_DEFAULTS[k]);
			return o.drawing && !o.latex;
		}) || [
			"labels",
			"envelope",
			"cards",
			"tickets"
		].some((k) => kinds.has(k))) pk.push("tikz");
		if (kinds.has("formfields")) pk.push("hyperref");
		if (kinds.has("compare")) pk.push("amssymb", "amsmath");
		if ([
			"dayjournal",
			"weekjournal",
			"lessonplan",
			"attendance",
			"rubric",
			"quiz"
		].some((k) => kinds.has(k))) pk.push("amssymb");
		if (kinds.has("moduleoutline")) pk.push("tikz");
		if (kinds.has("cards")) pk.push("qrcode", "graphicx");
		if (kinds.has("infographic")) pk.push("fontawesome5");
		if (kinds.has("contactline")) pk.push("fontawesome5");
		if (kinds.has("epigraph")) pk.push("epigraph");
		if (kinds.has("poem")) pk.push("verse");
		if (kinds.has("chaptoc")) pk.push("etoc");
		if (kinds.has("endnotes")) pk.push("endnotes");
		pk.push(...fieldPackages(kinds).pkgs, ...fancyPackages(kinds).pkgs);
		return pk;
	}
	// src/core/widgets.ts
	const WIDGET_NAMES = _objectSpread2({
		checklist: "Checklist",
		progress: "Progress Bars",
		timeline: "Timeline",
		qrcode: "QR Code",
		code: "Code Listing",
		pullquote: "Pull Quote",
		sidebar: "Sidebar",
		rating: "Rating",
		gauge: "Gauge",
		steps: "Steps",
		gantt: "Gantt Chart",
		chart: "Chart",
		plot: "Data Plot",
		circuit: "Circuit",
		feynman: "Feynman Diagram",
		mo: "MO Diagram",
		bohr: "Bohr Model",
		element: "Element Tiles",
		hazard: "Hazard Labels",
		scheme: "Reaction Scheme",
		algorithm: "Algorithm",
		notebook: "Lab Notebook",
		risk: "Risk Matrix",
		signs: "Safety Signs",
		forces: "Free-body Diagram",
		optics: "Ray Diagram",
		wave: "Wave",
		levels: "Energy Levels",
		function: "Function Plot",
		numberline: "Number Line",
		venn: "Venn Diagram",
		triangle: "Triangle",
		stats: "Statistics",
		unitcircle: "Unit Circle",
		geometry: "Geometry"
	}, OFFICE_NAMES);
	const WIDGET_COLORS = [
		["1F6FB5", "Blue"],
		["2E7D32", "Green"],
		["00838F", "Teal"],
		["6A1B9A", "Purple"],
		["E65100", "Orange"],
		["C62828", "Red"],
		["37474F", "Slate"],
		["000000", "Black"]
	];
	const CODE_LANGUAGES = [
		["Python", "Python"],
		["C", "C"],
		["C++", "C++"],
		["Java", "Java"],
		["JavaScript", "JavaScript"],
		["MATLAB", "Matlab"],
		["R", "R"],
		["Bash", "bash"],
		["SQL", "SQL"],
		["HTML", "HTML"],
		["LaTeX", "[LaTeX]TeX"],
		["Fortran", "Fortran"],
		["Plain text", ""]
	];
	const DEFAULTS = _objectSpread2(_objectSpread2(_objectSpread2(_objectSpread2({
		checklist: {
			title: "Before you submit",
			style: "box",
			columns: 1,
			grey_done: true,
			color: "1F6FB5",
			items: [
				{
					text: "Title page and abstract",
					done: true
				},
				{
					text: "Figures numbered and captioned",
					done: true
				},
				{
					text: "References checked",
					done: false
				},
				{
					text: "Spelling checked",
					done: false
				}
			]
		},
		progress: {
			style: "rounded",
			length: "medium",
			percent: true,
			color: "1F6FB5",
			items: [
				{
					label: "Literature review",
					value: 100
				},
				{
					label: "Experiments",
					value: 70
				},
				{
					label: "Data analysis",
					value: 40
				},
				{
					label: "Writing",
					value: 15
				}
			]
		},
		timeline: {
			layout: "vertical",
			color: "1F6FB5",
			events: [
				{
					date: "2024",
					title: "Project starts",
					text: "Funding secured and team recruited."
				},
				{
					date: "2025",
					title: "First results",
					text: "Prototype tested in the laboratory."
				},
				{
					date: "2026",
					title: "Publication",
					text: "Results published and presented."
				}
			]
		},
		qrcode: {
			url: "https://www.latex-project.org",
			size: 3,
			align: "center",
			caption: "Scan for more",
			color: "000000"
		},
		code: {
			language: "Python",
			theme: "light",
			numbers: true,
			frame: true,
			title: "",
			code: "def mean(values):\n    \"\"\"The average of a list of numbers.\"\"\"\n    return sum(values) / len(values)\n\nprint(mean([2, 4, 9]))  # 5.0"
		}
	}, MORE_DEFAULTS), SCIENCE_DEFAULTS), SCIENCE2_DEFAULTS), {}, { geometry: GEOMETRY_DEFAULT }, OFFICE_DEFAULTS);
	const MARK_RE = new RegExp(String.raw`^%\s*kTeX\s+(checklist|progress|timeline|qrcode|code|pullquote|sidebar|rating|gauge|steps|gantt|chart|plot|circuit|feynman|mo|bohr|element|hazard|scheme|algorithm|notebook|risk|signs|forces|optics|wave|levels|function|numberline|venn|triangle|stats|unitcircle|geometry|${OFFICE_KINDS.join("|")})\s+(\{.*\})\s*$`);
	function parseWidget(text) {
		const nl = text.indexOf("\n");
		const m = MARK_RE.exec(nl < 0 ? text : text.slice(0, nl));
		if (!m) return null;
		try {
			const kind = m[1];
			return {
				kind,
				data: _objectSpread2(_objectSpread2({}, DEFAULTS[kind]), JSON.parse(m[2]))
			};
		} catch (_unused) {
			return null;
		}
	}
	function widgetText(kind, data) {
		return `% kTeX ${kind} ${JSON.stringify(data)}\n` + widgetLatex(kind, data);
	}
	function defaultWidgetText(kind) {
		return widgetText(kind, structuredClone(DEFAULTS[kind]));
	}
	function tex(s) {
		return s.replace(/[\\{}$&#^_%~]/g, (c) => c === "\\" ? "\\textbackslash{}" : c === "^" ? "\\^{}" : c === "~" ? "\\~{}" : "\\" + c);
	}
	const hex = (c) => (/^#?[0-9a-fA-F]{6}$/.test(c) ? c.replace("#", "") : "1F6FB5").toUpperCase();
	const pct = (v) => Math.max(0, Math.min(100, Math.round(Number(v) || 0)));
	function widgetLatex(kind, data) {
		if (OFFICE_KINDS.includes(kind)) return officeLatex(kind, data);
		switch (kind) {
			case "checklist": return checklistLatex(data);
			case "progress": return progressLatex(data);
			case "timeline": return timelineLatex(data);
			case "qrcode": return qrLatex(data);
			case "pullquote": return pullQuoteLatex(data);
			case "sidebar": return sidebarLatex(data);
			case "steps": return stepsLatex(data);
			case "rating": return drawnLatex(ratingDrawing(data));
			case "gauge": return drawnLatex(gaugeDrawing(data));
			case "gantt": return drawnLatex(ganttDrawing(data));
			case "chart": return drawnLatex(chartDrawing(data));
			case "plot": return scienceDrawn(plotDrawing(data));
			case "circuit": return circuitLatex(data);
			case "feynman": return feynmanLatex(data);
			case "mo": return moLatex(data);
			case "bohr": return scienceDrawn(bohrDrawing(data));
			case "element": return scienceDrawn(elementTilesDrawing(data));
			case "hazard": return hazardLatex(data);
			case "scheme": return schemeLatex(data);
			case "algorithm": return algorithmLatex(data);
			case "notebook": return notebookLatex(data);
			case "risk": return scienceDrawn(riskDrawing(data));
			case "signs": return scienceDrawn(signsDrawing(data));
			case "forces": return scienceDrawn(forcesDrawing(data));
			case "optics": return scienceDrawn(opticsDrawing(data));
			case "wave": return scienceDrawn(waveDrawing(data));
			case "levels": return scienceDrawn(levelsDrawing(data));
			case "function": return scienceDrawn(functionDrawing(data));
			case "numberline": return scienceDrawn(numberLineDrawing(data));
			case "venn": return scienceDrawn(vennDrawing(data));
			case "triangle": return scienceDrawn(triangleDrawing(data));
			case "stats": return scienceDrawn(statsDrawing(data));
			case "unitcircle": return scienceDrawn(unitCircleDrawing(data));
			case "geometry": return scienceDrawn(geometryDrawing(data));
			default: return codeLatex(data);
		}
	}
	function checklistLatex(d) {
		const shape = d.style === "circle" ? "(0.8ex,0) circle (0.8ex)" : "(0,-0.8ex) rectangle (1.6ex,0.8ex)";
		const corners = d.style === "circle" ? "" : ",rounded corners=1pt";
		const off = `\\tikz[baseline=-0.55ex]\\draw[kW,line width=0.7pt${corners}] ${shape};`;
		const on = `\\tikz[baseline=-0.55ex]{\\draw[kW,line width=0.7pt${corners},fill=kW!12] ${shape};\\draw[kW,line width=1.1pt,line cap=round,line join=round] (0.3ex,0) -- (0.7ex,-0.4ex) -- (1.35ex,0.5ex);}`;
		const cols = Math.max(1, Math.min(3, Math.round(d.columns) || 1));
		const out = [`\\begingroup\\definecolor{kW}{HTML}{${hex(d.color)}}`];
		if (d.title.trim()) out.push(`\\par\\noindent{\\bfseries\\color{kW}${tex(d.title.trim())}}\\par`);
		if (cols > 1) out.push(`\\begin{multicols}{${cols}}`);
		out.push("\\begin{list}{}{\\setlength{\\leftmargin}{1.9em}\\setlength{\\labelwidth}{1.4em}\\setlength{\\labelsep}{0.5em}\\setlength{\\itemsep}{2pt}\\setlength{\\topsep}{3pt}\\setlength{\\parsep}{0pt}}");
		for (const it of d.items.length ? d.items : [{
			text: "",
			done: false
		}]) {
			const txt = tex(it.text);
			out.push(`\\item[{${it.done ? on : off}}] ${it.done && d.grey_done ? `{\\color{gray}${txt}}` : txt}`);
		}
		out.push("\\end{list}");
		if (cols > 1) out.push("\\end{multicols}");
		out.push("\\endgroup");
		return out.join("\n") + "\n";
	}
	const PROGRESS_CM = {
		short: 4,
		medium: 7,
		long: 10
	};
	function progressLatex(d) {
		var _PROGRESS_CM$d$length;
		const L = (_PROGRESS_CM$d$length = PROGRESS_CM[d.length]) !== null && _PROGRESS_CM$d$length !== void 0 ? _PROGRESS_CM$d$length : 7;
		const h = d.style === "thin" ? .35 : .9;
		const rc = d.style === "square" ? "" : `,rounded corners=${h}ex`;
		const out = [`\\begingroup\\definecolor{kW}{HTML}{${hex(d.color)}}\\renewcommand{\\arraystretch}{1.5}`, `\\par\\noindent\\begin{tabular}{@{}l@{\\hspace{1em}}l${d.percent ? "@{\\hspace{0.6em}}r" : ""}@{}}`];
		for (const it of d.items) {
			const v = pct(it.value);
			const w = Math.round(L * v) / 100;
			const bar = `\\tikz[baseline=-0.6ex]{\\fill[kW!18${rc}] (0,-${h}ex) rectangle (${L}cm,${h}ex);` + (v > 0 ? `\\fill[kW${rc}] (0,-${h}ex) rectangle (${w}cm,${h}ex);` : "") + "}";
			out.push(`${tex(it.label)} & ${bar}${d.percent ? ` & ${v}\\%` : ""} \\\\`);
		}
		out.push("\\end{tabular}\\par", "\\endgroup");
		return out.join("\n") + "\n";
	}
	function timelineLatex(d) {
		const ev = d.events.length ? d.events : [{
			date: "",
			title: "",
			text: ""
		}];
		const out = [`\\begingroup\\definecolor{kW}{HTML}{${hex(d.color)}}`, "\\begin{center}"];
		const body = (e, sep) => (e.title.trim() ? `\\textbf{${tex(e.title)}}` : "") + (e.title.trim() && e.text.trim() ? sep : "") + (e.text.trim() ? `{\\small ${tex(e.text).replace(/\n/g, " ")}}` : "");
		if (d.layout === "horizontal") {
			const n = ev.length;
			const unit = (.98 / n).toFixed(4);
			out.push(`\\begin{tikzpicture}[x={${unit}\\linewidth}]`);
			out.push(`\\draw[kW!40,line width=1.2pt] (0,0) -- (${n},0);`);
			ev.forEach((e, i) => {
				const x = i + .5;
				out.push(`\\fill[kW] (${x},0) circle (3pt);`);
				out.push(`\\node[above=5pt,font=\\bfseries\\small,text=kW] at (${x},0) {${tex(e.date)}};`);
				out.push(`\\node[below=7pt,text width=${(.882 / n).toFixed(4)}\\linewidth,align=center] at (${x},0) {${body(e, "\\\\")}};`);
			});
		} else {
			out.push("\\begin{tikzpicture}[ev/.style={text width=0.6\\linewidth,anchor=north west,inner sep=0pt,align=left}]");
			ev.forEach((e, i) => {
				const at = i === 0 ? "(0,0)" : `([yshift=-5mm]e${i}.south west)`;
				out.push(`\\node[ev] (e${i + 1}) at ${at} {${body(e, "\\\\[1pt]") || "~"}};`);
			});
			const dot = (i) => `([xshift=-4mm,yshift=-1.1ex]e${i}.north west)`;
			if (ev.length > 1) out.push(`\\draw[kW!40,line width=1.2pt] ${dot(1)} -- ${dot(ev.length)};`);
			ev.forEach((e, i) => {
				out.push(`\\fill[kW] ${dot(i + 1)} circle (3pt);`);
				out.push(`\\node[anchor=north east,inner sep=0pt,font=\\bfseries,text=kW] at ([xshift=-8mm]e${i + 1}.north west) {${tex(e.date)}};`);
			});
		}
		out.push("\\end{tikzpicture}", "\\end{center}", "\\endgroup");
		return out.join("\n") + "\n";
	}
	const qrEscape = (s) => s.replace(/[\\{}#%&$^_~]/g, (c) => "\\" + c);
	function qrLatex(d) {
		const env = d.align === "left" ? "flushleft" : d.align === "right" ? "flushright" : "center";
		const size = Math.max(1, Math.min(12, Number(d.size) || 3));
		const out = [`\\begin{${env}}`, `{\\color[HTML]{${hex(d.color)}}\\qrcode[height=${size}cm]{${qrEscape(d.url.trim() || " ")}}}` + (d.caption.trim() ? "\\\\[3pt]" : "")];
		if (d.caption.trim()) out.push(`{\\small ${tex(d.caption.trim())}}`);
		out.push(`\\end{${env}}`);
		return out.join("\n") + "\n";
	}
	const CODE_THEMES = {
		light: {
			bg: "F6F8FA",
			text: "24292E",
			kw: "0550AE",
			comment: "6A737D",
			string: "0A7F3F",
			rule: "D0D7DE"
		},
		dark: {
			bg: "263238",
			text: "ECEFF1",
			kw: "82AAFF",
			comment: "8A9BA3",
			string: "C3E88D",
			rule: "263238"
		},
		plain: {
			bg: "FFFFFF",
			text: "000000",
			kw: "000000",
			comment: "555555",
			string: "000000",
			rule: "999999"
		}
	};
	function codeLatex(d) {
		var _CODE_THEMES$d$theme, _CODE_LANGUAGES$find$, _CODE_LANGUAGES$find;
		const th = (_CODE_THEMES$d$theme = CODE_THEMES[d.theme]) !== null && _CODE_THEMES$d$theme !== void 0 ? _CODE_THEMES$d$theme : CODE_THEMES.light;
		const lang = (_CODE_LANGUAGES$find$ = (_CODE_LANGUAGES$find = CODE_LANGUAGES.find(([n]) => n === d.language)) === null || _CODE_LANGUAGES$find === void 0 ? void 0 : _CODE_LANGUAGES$find[1]) !== null && _CODE_LANGUAGES$find$ !== void 0 ? _CODE_LANGUAGES$find$ : "";
		const opts = [
			...lang ? [`language=${lang}`] : [],
			`basicstyle={\\ttfamily\\small\\color[HTML]{${th.text}}}`,
			`keywordstyle={\\color[HTML]{${th.kw}}\\bfseries}`,
			`commentstyle={\\color[HTML]{${th.comment}}}`,
			`stringstyle={\\color[HTML]{${th.string}}}`,
			...d.theme !== "plain" ? [`backgroundcolor={\\color[HTML]{${th.bg}}}`] : [],
			...d.numbers ? [
				"numbers=left",
				"numberstyle=\\tiny\\color{gray}",
				"numbersep=8pt",
				"xleftmargin=1.6em",
				"framexleftmargin=1.6em"
			] : [],
			...d.frame ? [
				"frame=single",
				`rulecolor={\\color[HTML]{${th.rule}}}`,
				...d.theme === "dark" ? ["framerule=0pt"] : []
			] : ["frame=none"],
			"framesep=4pt",
			"breaklines=true",
			"showstringspaces=false",
			"columns=fullflexible",
			"keepspaces=true",
			"tabsize=4",
			"aboveskip=8pt",
			"belowskip=8pt",
			...d.title.trim() ? [`title={${tex(d.title.trim())}}`] : []
		];
		const code = d.code.replace(/\\end\{lstlisting\}/g, "\\end {lstlisting}");
		return `\\begin{lstlisting}[${opts.join(",")}]\n${code}\n\\end{lstlisting}\n`;
	}
	function rawTexts(node, out = []) {
		if (Array.isArray(node)) {
			for (const n of node) rawTexts(n, out);
			return out;
		}
		if (!node || typeof node !== "object") return out;
		const o = node;
		if (o.type === "RawLatex" && typeof o.text === "string") out.push(o.text);
		if (o.type === "InlineRaw" && typeof o.latex === "string") out.push(o.latex);
		for (const k of ["children", "items"]) if (o[k]) rawTexts(o[k], out);
		return out;
	}
	function widgetPreamble(texts) {
		const kinds = /* @__PURE__ */ new Set();
		let margin = false, drop = false, js = false, icons = false, keys = false;
		for (const t of texts) {
			const w = parseWidget(t);
			if (w) {
				kinds.add(w.kind);
				if (w.kind === "code" && w.data.language === "JavaScript") js = true;
			}
			if (t.includes("\\kMarginNote")) margin = true;
			if (/\\lettrine\b/.test(t)) drop = true;
			if (t.includes("\\kIcon")) icons = true;
			if (/\\(menu|keys|directory)\s*\{/.test(t)) keys = true;
		}
		const pkgs = [];
		const defs = [];
		if (kinds.size || margin) pkgs.push("xcolor");
		const TIKZ = [
			"checklist",
			"progress",
			"timeline",
			"rating",
			"gauge",
			"steps",
			"gantt",
			"chart",
			"pullquote",
			"sidebar",
			"plot",
			"circuit",
			"feynman",
			"mo",
			"bohr",
			"element",
			"notebook",
			"risk",
			"signs",
			"forces",
			"optics",
			"wave",
			"levels",
			"function",
			"numberline",
			"venn",
			"triangle",
			"stats",
			"unitcircle",
			"geometry"
		];
		if (kinds.has("signs")) pkgs.push("fontawesome5");
		if (kinds.has("notebook")) {
			pkgs.push("tcolorbox");
			defs.push("\\tcbuselibrary{breakable,skins}");
		}
		if (kinds.has("hazard")) pkgs.push("tikz", "fontawesome5");
		if (kinds.has("scheme")) pkgs.push("chemfig");
		if (kinds.has("algorithm")) pkgs.push("algorithm", "algpseudocode");
		if (TIKZ.some((k) => kinds.has(k))) pkgs.push("tikz");
		if (kinds.has("steps")) defs.push("\\usetikzlibrary{arrows.meta,positioning}");
		if (kinds.has("circuit")) pkgs.push("[european,cuteinductors]circuitikz");
		if (kinds.has("feynman")) pkgs.push("tikz-feynman");
		if (kinds.has("mo")) pkgs.push("modiagram");
		if (kinds.has("pullquote") || kinds.has("sidebar")) {
			pkgs.push("tcolorbox");
			defs.push("\\tcbuselibrary{breakable,skins}");
		}
		if (kinds.has("sidebar")) pkgs.push("wrapfig");
		if (icons) {
			pkgs.push("fontawesome5");
			defs.push(ICON_DEF);
		}
		pkgs.push(...officePackages(kinds));
		defs.push(...officeDefs(kinds));
		if (kinds.has("qrcode")) pkgs.push("qrcode");
		if (kinds.has("code")) pkgs.push("listings");
		if (margin) defs.push(MARGIN_NOTE_DEF);
		if (drop) pkgs.push("lettrine");
		if (keys) {
			pkgs.push("menukeys");
			if (kinds.has("quantum")) defs.push("\\makeatletter\\let\\ctrl\\relax\\tw@make@key@macro*{\\ctrl}\\makeatother");
		}
		if (js) defs.push("\\lstdefinelanguage{JavaScript}{morekeywords={break,case,catch,class,const,continue,default,delete,do,else,export,extends,false,finally,for,function,if,import,in,instanceof,let,new,null,return,switch,this,throw,true,try,typeof,var,void,while,yield,async,await},sensitive=true,morecomment=[l]{//},morecomment=[s]{/*}{*/},morestring=[b]\",morestring=[b]',morestring=[b]`}");
		return [pkgs, defs.join("\n")];
	}
	const MARGIN_NOTE_DEF = "\\AtBeginDocument{\\setlength{\\marginparsep}{4mm}\\setlength{\\marginparwidth}{\\dimexpr\\paperwidth-\\textwidth-\\oddsidemargin-1in-\\hoffset-\\marginparsep-5mm\\relax}}\n\\providecommand{\\kMarginNote}[3][1F6FB5]{\\marginpar{\\begingroup\\definecolor{kMN}{HTML}{#1}\\footnotesize\\raggedright\\csname kMN@#2\\endcsname{#3}\\endgroup}}\n\\makeatletter\n\\providecommand{\\kMN@plain}[1]{\\color{kMN}#1}\n\\providecommand{\\kMN@line}[1]{{\\color{kMN}\\vrule width 1.5pt}\\hspace{4pt}\\parbox[t]{\\dimexpr\\marginparwidth-6pt}{#1}}\n\\providecommand{\\kMN@box}[1]{\\fcolorbox{kMN}{kMN!8}{\\parbox[t]{\\dimexpr\\marginparwidth-2\\fboxsep-2\\fboxrule}{#1}}}\n\\makeatother";
	function untex(s) {
		return s.replace(/\\textbackslash\{\}/g, "\\").replace(/\\\^\{\}/g, "^").replace(/\\~\{\}/g, "~").replace(/\\([{}$&#_%])/g, "$1");
	}
	const NATIVE_NOTES = [
		"sidenote",
		"marginnote",
		"marginpar"
	];
	const NATIVE_NOTE_COLOR = "222222";
	const marginNoteLatex = (n) => {
		var _n$opt;
		return n.cmd ? `\\${n.cmd}${(_n$opt = n.opt) !== null && _n$opt !== void 0 ? _n$opt : ""}{${n.text.trim().replace(/\n\s*\n+/g, " ")}}` : `\\kMarginNote[${hex(n.color)}]{${n.style}}{${tex(n.text).replace(/\n+/g, " ")}}`;
	};
	const bracesBalanced = (s) => {
		let d = 0;
		for (let i = 0; i < s.length; i++) {
			if (s[i] === "\\") {
				i++;
				continue;
			}
			if (s[i] === "{") d++;
			else if (s[i] === "}" && --d < 0) return false;
		}
		return d === 0;
	};
	function parseMarginNote(latex) {
		const src = latex.trim();
		const m = /^\\kMarginNote\[([0-9A-Fa-f]{6})\]\{(plain|line|box)\}\{([\s\S]*)\}$/.exec(src);
		if (m) return {
			color: m[1].toUpperCase(),
			style: m[2],
			text: untex(m[3])
		};
		const n = /^\\(marginnote|sidenote|marginpar)((?:\*?\s*)(?:\[[^\]]*\]\s*){0,2})\{([\s\S]*)\}$/.exec(src);
		if (n && bracesBalanced(n[3])) return {
			color: NATIVE_NOTE_COLOR,
			style: "plain",
			text: n[3],
			cmd: n[1],
			opt: n[2].replace(/\s+/g, "")
		};
		return null;
	}
	function dropCapLatex(d) {
		const c = hex(d.color);
		const letter = c === "000000" ? tex(d.letter) : `\\textcolor[HTML]{${c}}{${tex(d.letter)}}`;
		return `\\lettrine[lines=${Math.max(2, Math.min(5, Math.round(d.lines) || 3))}${d.margin ? ",lhang=1" : ""}]{${letter}}{${d.smallcaps ? "" : "\\normalfont "}${tex(d.rest)}}`;
	}
	function parseDropCap(latex) {
		var _exec$, _exec, _m$, _m$2;
		const m = /^\\lettrine\[([^\]]*)\]\{(?:\\textcolor\[HTML\]\{([0-9A-Fa-f]{6})\}\{([^{}]+)\}|([^{}]+))\}\{(\\normalfont )?([^{}]*)\}$/.exec(latex.trim());
		if (!m) return null;
		const opts = m[1];
		return {
			lines: Number((_exec$ = (_exec = /lines=(\d)/.exec(opts)) === null || _exec === void 0 ? void 0 : _exec[1]) !== null && _exec$ !== void 0 ? _exec$ : 3),
			margin: /lhang=1/.test(opts),
			color: ((_m$ = m[2]) !== null && _m$ !== void 0 ? _m$ : "000000").toUpperCase(),
			letter: untex((_m$2 = m[3]) !== null && _m$2 !== void 0 ? _m$2 : m[4]),
			smallcaps: !m[5],
			rest: untex(m[6])
		};
	}
	const ICON_DEF = "\\providecommand{\\kIcon}[3][000000]{{\\color[HTML]{#1}\\csname #2\\endcsname\\faIcon{#3}}}";
	const ICONS = [
		[
			"phone",
			"Phone",
			"☎"
		],
		[
			"envelope",
			"E-mail",
			"✉"
		],
		[
			"map-marker-alt",
			"Location",
			"📍"
		],
		[
			"globe",
			"Web",
			"🌐"
		],
		[
			"link",
			"Link",
			"🔗"
		],
		[
			"home",
			"Home",
			"⌂"
		],
		[
			"user",
			"Person",
			"👤"
		],
		[
			"users",
			"People",
			"👥"
		],
		[
			"graduation-cap",
			"Education",
			"🎓"
		],
		[
			"briefcase",
			"Work",
			"💼"
		],
		[
			"calendar-alt",
			"Calendar",
			"📅"
		],
		[
			"clock",
			"Time",
			"🕒"
		],
		[
			"star",
			"Star",
			"★"
		],
		[
			"heart",
			"Heart",
			"♥"
		],
		[
			"check",
			"Tick",
			"✓"
		],
		[
			"check-circle",
			"Done",
			"✅"
		],
		[
			"times",
			"Cross",
			"✗"
		],
		[
			"exclamation-triangle",
			"Warning",
			"⚠"
		],
		[
			"info-circle",
			"Information",
			"ℹ"
		],
		[
			"question-circle",
			"Question",
			"❓"
		],
		[
			"lightbulb",
			"Idea",
			"💡"
		],
		[
			"cog",
			"Settings",
			"⚙"
		],
		[
			"search",
			"Search",
			"🔍"
		],
		[
			"book",
			"Book",
			"📖"
		],
		[
			"flask",
			"Chemistry",
			"⚗"
		],
		[
			"atom",
			"Physics",
			"⚛"
		],
		[
			"microscope",
			"Microscope",
			"🔬"
		],
		[
			"chart-bar",
			"Chart",
			"📊"
		],
		[
			"chart-line",
			"Trend",
			"📈"
		],
		[
			"file-alt",
			"Document",
			"📄"
		],
		[
			"download",
			"Download",
			"⬇"
		],
		[
			"lock",
			"Secure",
			"🔒"
		],
		[
			"car",
			"Car",
			"🚗"
		],
		[
			"plane",
			"Flight",
			"✈"
		],
		[
			"train",
			"Train",
			"🚆"
		],
		[
			"bicycle",
			"Bicycle",
			"🚲"
		],
		[
			"coffee",
			"Coffee",
			"☕"
		],
		[
			"music",
			"Music",
			"♪"
		],
		[
			"camera",
			"Camera",
			"📷"
		],
		[
			"leaf",
			"Nature",
			"🍃"
		],
		[
			"sun",
			"Sun",
			"☀"
		],
		[
			"cloud",
			"Cloud",
			"☁"
		],
		[
			"bolt",
			"Energy",
			"⚡"
		],
		[
			"fire",
			"Fire",
			"🔥"
		],
		[
			"trophy",
			"Award",
			"🏆"
		],
		[
			"flag",
			"Flag",
			"⚑"
		],
		[
			"bell",
			"Reminder",
			"🔔"
		],
		[
			"comment",
			"Comment",
			"💬"
		],
		[
			"thumbs-up",
			"Like",
			"👍"
		],
		[
			"rocket",
			"Launch",
			"🚀"
		],
		[
			"laptop",
			"Computer",
			"💻"
		],
		[
			"code",
			"Code",
			"</>"
		],
		[
			"github",
			"GitHub",
			"🐙"
		],
		[
			"linkedin",
			"LinkedIn",
			"in"
		]
	];
	const iconLatex = (i) => `\\kIcon[${hex(i.color)}]{${i.size}}{${i.name}}`;
	function parseIcon(latex) {
		const m = /^\\kIcon\[([0-9A-Fa-f]{6})\]\{(normalsize|large|Large|huge)\}\{([a-z0-9-]+)\}$/.exec(latex.trim());
		return m ? {
			color: m[1].toUpperCase(),
			size: m[2],
			name: m[3]
		} : null;
	}
	function widgetExport(w) {
		const d = w.data;
		if (OFFICE_KINDS.includes(w.kind)) {
			const o = officeRender(w.kind, w.data);
			if (o.table) return { table: o.table };
			if (o.drawing) return { drawing: o.drawing };
			return null;
		}
		switch (w.kind) {
			case "rating": return { drawing: ratingDrawing(d) };
			case "gauge": return { drawing: gaugeDrawing(d) };
			case "gantt": return { drawing: ganttDrawing(d) };
			case "chart": return { drawing: chartDrawing(d) };
			case "plot": return { drawing: plotDrawing(d) };
			case "bohr": return { drawing: bohrDrawing(d) };
			case "element": return { drawing: elementTilesDrawing(d) };
			case "risk": return { drawing: riskDrawing(d) };
			case "signs": return { drawing: signsDrawing(d) };
			case "forces": return { drawing: forcesDrawing(d) };
			case "optics": return { drawing: opticsDrawing(d) };
			case "wave": return { drawing: waveDrawing(d) };
			case "levels": return { drawing: levelsDrawing(d) };
			case "function": return { drawing: functionDrawing(d) };
			case "numberline": return { drawing: numberLineDrawing(d) };
			case "venn": return { drawing: vennDrawing(d) };
			case "triangle": return { drawing: triangleDrawing(d) };
			case "stats": return { drawing: statsDrawing(d) };
			case "unitcircle": return { drawing: unitCircleDrawing(d) };
			case "geometry": return { drawing: geometryDrawing(d) };
			case "checklist": {
				const c = w.data;
				return {
					title: c.title || void 0,
					lines: c.items.map((i) => `${i.done ? "☑" : "☐"} ${i.text}`)
				};
			}
			case "progress": return { lines: w.data.items.map((i) => `${i.label}: ${pct(i.value)}%`) };
			case "timeline": return { lines: w.data.events.map((e) => `${e.date} — ${e.title}${e.text ? `: ${e.text}` : ""}`) };
			case "steps": return { lines: w.data.steps.map((s, i) => `${i + 1}. ${s.title}${s.text ? ` — ${s.text}` : ""}`) };
			case "pullquote": {
				const q = w.data;
				return { lines: [`“${q.text}”`, ...q.author ? [`— ${q.author}`] : []] };
			}
			case "sidebar": {
				const s = w.data;
				return {
					title: s.title || void 0,
					lines: s.text.split("\n").filter(Boolean)
				};
			}
			case "qrcode": {
				const q = w.data;
				return { lines: [q.caption ? `${q.caption}: ${q.url}` : q.url] };
			}
			case "algorithm": {
				const a = w.data;
				return {
					title: a.title || void 0,
					lines: a.code.split("\n").filter((l) => l.trim())
				};
			}
			case "hazard": {
				const h = w.data;
				return {
					title: h.signal || void 0,
					lines: h.statements.split("\n").filter((l) => l.trim())
				};
			}
			case "notebook": {
				var _n$sections;
				const n = w.data;
				const r = notebookRefs(n);
				return {
					title: [r.right, r.left].filter(Boolean).join(" — ") || void 0,
					lines: [...r.author ? [`Author: ${r.author}`] : [], ...((_n$sections = n.sections) !== null && _n$sections !== void 0 ? _n$sections : []).flatMap((sec) => [sec.heading, sec.text].filter(Boolean))]
				};
			}
		}
		return { lines: [] };
	}
	// node_modules/.kslide_vendor/jsx-runtime.js
	const Fragment = "#frag";
	function jsx(type, props) {
		props = props || {};
		if (typeof type === "function") return type(props);
		return {
			t: type,
			p: props
		};
	}
	const jsxs = jsx;
	// \0@oxc-project+runtime@0.156.0/helpers/esm/objectWithoutPropertiesLoose.js
	function _objectWithoutPropertiesLoose(r, e) {
		if (null == r) return {};
		var t = {};
		for (var n in r) if ({}.hasOwnProperty.call(r, n)) {
			if (e.includes(n)) continue;
			t[n] = r[n];
		}
		return t;
	}
	// \0@oxc-project+runtime@0.156.0/helpers/esm/objectWithoutProperties.js
	function _objectWithoutProperties(e, t) {
		if (null == e) return {};
		var o, r, i = _objectWithoutPropertiesLoose(e, t);
		if (Object.getOwnPropertySymbols) {
			var s = Object.getOwnPropertySymbols(e);
			for (r = 0; r < s.length; r++) o = s[r], t.includes(o) || {}.propertyIsEnumerable.call(e, o) && (i[o] = e[o]);
		}
		return i;
	}
	// src/ui/icons.tsx
	const _excluded = ["mirror"];
	const _excluded2 = ["mirror"];
	const _excluded3 = [
		"s",
		"fs",
		"bold",
		"italic",
		"family"
	];
	const _excluded4 = ["arg"];
	const _excluded5 = ["arg"];
	const _excluded6 = ["inc"];
	const _excluded7 = ["arg"];
	const _excluded8 = ["widths"];
	const _excluded9 = ["up", "arrow"];
	const _excluded10 = ["n"];
	const _excluded11 = ["label"];
	const _excluded12 = ["foot"];
	const _excluded13 = ["up"];
	const _excluded14 = ["foot"];
	const _excluded15 = ["arg"];
	const _excluded16 = ["arg"];
	const _excluded17 = ["arg"];
	const _excluded18 = ["arg"];
	const _excluded19 = ["after"];
	const _excluded20 = ["arg"];
	const _excluded21 = ["arg"];
	const _excluded22 = ["arg"];
	const _excluded23 = ["arg"];
	const _excluded24 = ["children"];
	const _excluded25 = ["arg"];
	const _excluded26 = ["arg"];
	const _excluded28 = ["arg"];
	const INK = "var(--icon-ink)";
	const BLUE = "var(--icon-blue)";
	const PAPER = "var(--icon-paper)";
	const TINT = "var(--icon-tint)";
	const FG = "var(--icon-fg)";
	const ACCENT = "var(--icon-accent)";
	const ACCENT2 = "var(--icon-accent2)";
	const GREEN = "#107c10";
	const RED = "#c42b1c";
	const OVERLEAF_GREEN = "#138a36";
	const SANS = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif";
	const SERIF = "Georgia, serif";
	function Svg({ size = 24, width, height, view = 24, viewH, children }) {
		return /* @__PURE__ */ jsx("svg", {
			className: "kicon",
			width: width !== null && width !== void 0 ? width : size,
			height: height !== null && height !== void 0 ? height : size,
			viewBox: `0 0 ${view} ${viewH !== null && viewH !== void 0 ? viewH : view}`,
			"aria-hidden": "true",
			strokeLinecap: "round",
			strokeLinejoin: "round",
			children
		});
	}
	function L(x1, y1, x2, y2, color = INK, w = 1.5, dash) {
		return /* @__PURE__ */ jsx("line", {
			x1,
			y1,
			x2,
			y2,
			stroke: color,
			strokeWidth: w,
			strokeDasharray: dash,
			strokeLinecap: dash ? "butt" : "round"
		});
	}
	function R(x, y, w, h, o = {}) {
		var _o$r, _o$color, _o$lw, _o$fill;
		const r = (_o$r = o.r) !== null && _o$r !== void 0 ? _o$r : 1.5;
		return /* @__PURE__ */ jsx("rect", {
			x,
			y,
			width: w,
			height: h,
			rx: r,
			ry: r,
			stroke: (_o$color = o.color) !== null && _o$color !== void 0 ? _o$color : INK,
			strokeWidth: (_o$lw = o.lw) !== null && _o$lw !== void 0 ? _o$lw : 1.5,
			fill: (_o$fill = o.fill) !== null && _o$fill !== void 0 ? _o$fill : "none",
			strokeDasharray: o.dash
		});
	}
	function F(x, y, w, h, color) {
		return /* @__PURE__ */ jsx("rect", {
			x,
			y,
			width: w,
			height: h,
			fill: color
		});
	}
	function P(pts, o = {}) {
		var _o$color2, _o$lw2, _o$fill2;
		const d = pts.map(([x, y]) => `${x},${y}`).join(" ");
		const stroke = (_o$color2 = o.color) !== null && _o$color2 !== void 0 ? _o$color2 : INK;
		const sw = (_o$lw2 = o.lw) !== null && _o$lw2 !== void 0 ? _o$lw2 : 1.5;
		return o.closed === false ? /* @__PURE__ */ jsx("polyline", {
			points: d,
			stroke,
			strokeWidth: sw,
			fill: "none"
		}) : /* @__PURE__ */ jsx("polygon", {
			points: d,
			stroke,
			strokeWidth: sw,
			fill: (_o$fill2 = o.fill) !== null && _o$fill2 !== void 0 ? _o$fill2 : "none"
		});
	}
	function D(x, y, r = 1.4, color = INK) {
		return /* @__PURE__ */ jsx("circle", {
			cx: x,
			cy: y,
			r,
			fill: color
		});
	}
	function C(x, y, r, color = INK, w = 1.5, fill = "none") {
		return /* @__PURE__ */ jsx("circle", {
			cx: x,
			cy: y,
			r,
			stroke: color,
			strokeWidth: w,
			fill
		});
	}
	function T(rect, s, o = {}) {
		var _o$family, _o$size, _o$color3;
		const [x, y, w, h] = rect;
		const left = o.align === "left";
		return /* @__PURE__ */ jsx("text", {
			x: left ? x : x + w / 2,
			y: y + h / 2,
			textAnchor: left ? "start" : "middle",
			dominantBaseline: "central",
			fontFamily: (_o$family = o.family) !== null && _o$family !== void 0 ? _o$family : SANS,
			fontSize: (_o$size = o.size) !== null && _o$size !== void 0 ? _o$size : 15,
			fontWeight: o.bold ? 700 : 400,
			fontStyle: o.italic ? "italic" : "normal",
			fill: (_o$color3 = o.color) !== null && _o$color3 !== void 0 ? _o$color3 : INK,
			stroke: "none",
			children: s
		});
	}
	function Page(x = 5, y = 2.5, w = 14, h = 19, fold = 4) {
		return /* @__PURE__ */ jsxs("g", { children: [P([
			[x, y],
			[x + w - fold, y],
			[x + w, y + fold],
			[x + w, y + h],
			[x, y + h]
		], { fill: PAPER }), P([
			[x + w - fold, y],
			[x + w - fold, y + fold],
			[x + w, y + fold]
		], { closed: false })] });
	}
	function arcPath(cx, cy, rx, ry, start, span) {
		const rad = (a) => a * Math.PI / 180;
		const x1 = cx + rx * Math.cos(rad(start));
		const y1 = cy - ry * Math.sin(rad(start));
		const x2 = cx + rx * Math.cos(rad(start + span));
		const y2 = cy - ry * Math.sin(rad(start + span));
		return `M${x1},${y1} A${rx},${ry} 0 ${Math.abs(span) > 180 ? 1 : 0} ${span > 0 ? 0 : 1} ${x2},${y2}`;
	}
	function Arc(cx, cy, r, start, span, color, w) {
		return /* @__PURE__ */ jsx("path", {
			d: arcPath(cx, cy, r, r, start, span),
			stroke: color,
			strokeWidth: w,
			fill: "none"
		});
	}
	function FileNew(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(),
			L(16, 15, 16, 21, BLUE, 1.8),
			L(13, 18, 19, 18, BLUE, 1.8)
		] }));
	}
	function FileOpen(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [P([
			[2.5, 6],
			[8.5, 6],
			[10.5, 8],
			[20, 8],
			[20, 19.5],
			[2.5, 19.5]
		], { fill: "var(--icon-folder)" }), P([
			[2.5, 19.5],
			[5.5, 11.5],
			[22, 11.5],
			[19.5, 19.5]
		], { fill: "var(--icon-folder-front)" })] }));
	}
	function FileSave(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[3.5, 3.5],
				[17, 3.5],
				[20.5, 7],
				[20.5, 20.5],
				[3.5, 20.5]
			], {
				fill: BLUE,
				color: BLUE
			}),
			F(7, 4.5, 9, 5.5, PAPER),
			F(13, 5.3, 1.8, 3.6, BLUE),
			R(6.5, 13, 11, 7, {
				color: PAPER,
				fill: PAPER,
				r: .6,
				lw: .8
			})
		] }));
	}
	function ExportPdf(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(4, 2.5, 14, 19),
			R(9, 11, 13, 8, {
				color: "#c43e1c",
				fill: "#c43e1c",
				r: 1.2,
				lw: 1
			}),
			T([
				9,
				11,
				13,
				8
			], "PDF", {
				size: 6.5,
				bold: true,
				color: "white"
			})
		] }));
	}
	function ExportDocx(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(4, 2.5, 14, 19),
			R(9, 11, 13, 8, {
				color: "#2b579a",
				fill: "#2b579a",
				r: 1.2,
				lw: 1
			}),
			T([
				9,
				11,
				13,
				8
			], "W", {
				size: 7,
				bold: true,
				color: "white"
			})
		] }));
	}
	function printerParts() {
		return /* @__PURE__ */ jsxs("g", { children: [
			R(6.5, 3, 11, 6, { fill: PAPER }),
			R(2.5, 8.5, 19, 9, { fill: TINT }),
			R(6.5, 14, 11, 7, { fill: PAPER }),
			L(8.5, 17, 15.5, 17, INK, 1),
			L(8.5, 19, 13.5, 19, INK, 1),
			D(18.3, 11.3, .9, BLUE)
		] });
	}
	function Printer(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: printerParts() }));
	}
	function PrintPreview(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2.5, 13, 18),
			C(15, 15, 4, BLUE, 1.6, PAPER),
			L(18, 18, 21.5, 21.5, BLUE, 2)
		] }));
	}
	function ProjectOpen(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(8, 2.5, 12, 15, 3),
			Page(4, 6, 12, 15.5, 3),
			[
				12,
				14.5,
				17
			].map((y) => /* @__PURE__ */ jsx("g", { children: L(6.5, y, 13, y, BLUE, 1) }, y))
		] }));
	}
	function UndoArrow(_ref) {
		let { mirror } = _ref, p = _objectWithoutProperties(_ref, _excluded);
		const x = (v) => mirror ? 24 - v : v;
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
			d: `M${x(9)},9.5 L${x(13)},9.5 C${x(21.5)},9.5 ${x(21.5)},20 ${x(13)},20 L${x(10)},20`,
			stroke: BLUE,
			strokeWidth: 2,
			fill: "none"
		}), P([
			[x(9.5), 4],
			[x(3.5), 9.5],
			[x(9.5), 15]
		], {
			color: BLUE,
			fill: BLUE,
			lw: 1
		})] }));
	}
	function TbUndoArrow(_ref2) {
		let { mirror } = _ref2, p = _objectWithoutProperties(_ref2, _excluded2);
		const x = (v) => mirror ? 24 - v : v;
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
			d: `M${x(5)},10 L${x(14)},10 C${x(20)},10 ${x(20)},19 ${x(14)},19 L${x(10)},19`,
			stroke: "currentColor",
			strokeWidth: 1.8,
			fill: "none",
			strokeLinecap: "round"
		}), /* @__PURE__ */ jsx("path", {
			d: `M${x(9)},5.5 L${x(4.5)},10 L${x(9)},14.5`,
			stroke: "currentColor",
			strokeWidth: 1.8,
			fill: "none",
			strokeLinecap: "round",
			strokeLinejoin: "round"
		})] }));
	}
	function TbSave(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M4.5,4.5 H16.5 L19.5,7.5 V19.5 H4.5 Z",
				stroke: "currentColor",
				strokeWidth: 1.6,
				fill: "none",
				strokeLinejoin: "round"
			}),
			/* @__PURE__ */ jsx("path", {
				d: "M8,4.5 V9 H15 V4.5",
				stroke: "currentColor",
				strokeWidth: 1.6,
				fill: "none"
			}),
			/* @__PURE__ */ jsx("rect", {
				x: "7.5",
				y: "13",
				width: "9",
				height: "6.5",
				stroke: "currentColor",
				strokeWidth: 1.6,
				fill: "none"
			})
		] }));
	}
	function ModeEditing(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
			d: "M5,19 L6,15 L15.5,5.5 L18.5,8.5 L9,18 Z",
			stroke: "currentColor",
			strokeWidth: 1.6,
			fill: "none",
			strokeLinejoin: "round"
		}), /* @__PURE__ */ jsx("path", {
			d: "M13.5,7.5 L16.5,10.5",
			stroke: "currentColor",
			strokeWidth: 1.6
		})] }));
	}
	function ModeReviewing(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
			d: "M4,17 L5,13.5 L13,5.5 L15.5,8 L7.5,16 Z",
			stroke: "currentColor",
			strokeWidth: 1.5,
			fill: "none",
			strokeLinejoin: "round"
		}), /* @__PURE__ */ jsx("path", {
			d: "M12,19.5 H20 M16,15.5 V19.5",
			stroke: "#c43e1c",
			strokeWidth: 1.8,
			strokeLinecap: "round"
		})] }));
	}
	function ModeViewing(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
			d: "M2.5,12 C6,6 18,6 21.5,12 C18,18 6,18 2.5,12 Z",
			stroke: "currentColor",
			strokeWidth: 1.6,
			fill: "none",
			strokeLinejoin: "round"
		}), /* @__PURE__ */ jsx("circle", {
			cx: "12",
			cy: "12",
			r: "3.2",
			stroke: "currentColor",
			strokeWidth: 1.6,
			fill: "none"
		})] }));
	}
	function Repaginate(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(4, 3, 10, 13, 2),
			Page(10, 8, 10, 13, 2),
			/* @__PURE__ */ jsx("path", {
				d: "M19.5,5.5 A6,6 0 0 0 14,2.5",
				stroke: "#107c41",
				strokeWidth: 1.6,
				fill: "none"
			}),
			/* @__PURE__ */ jsx("path", {
				d: "M19.8,2.8 L19.6,5.8 L16.6,5.4",
				stroke: "#107c41",
				strokeWidth: 1.6,
				fill: "none",
				strokeLinejoin: "round"
			})
		] }));
	}
	function ShareIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
			d: "M8,9 H6 V20 H18 V9 H16",
			stroke: "currentColor",
			strokeWidth: 1.6,
			fill: "none",
			strokeLinejoin: "round"
		}), /* @__PURE__ */ jsx("path", {
			d: "M12,14 V3.5 M8.5,7 L12,3.5 L15.5,7",
			stroke: "currentColor",
			strokeWidth: 1.6,
			fill: "none",
			strokeLinecap: "round",
			strokeLinejoin: "round"
		})] }));
	}
	function TbDocx(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M7,3.5 H15 L19,7.5 V20.5 H7 Z",
				stroke: "currentColor",
				strokeWidth: 1.5,
				fill: "none",
				strokeLinejoin: "round"
			}),
			/* @__PURE__ */ jsx("rect", {
				x: "2.5",
				y: "9",
				width: "10",
				height: "8",
				rx: "1.5",
				fill: "#fff"
			}),
			/* @__PURE__ */ jsx("path", {
				d: "M4.2,10.8 L5.4,15.3 L7.5,11.6 L9.6,15.3 L10.8,10.8",
				stroke: "#2b579a",
				strokeWidth: 1.3,
				fill: "none",
				strokeLinejoin: "round"
			})
		] }));
	}
	function TbPdf(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M7,3.5 H15 L19,7.5 V20.5 H7 Z",
				stroke: "currentColor",
				strokeWidth: 1.5,
				fill: "none",
				strokeLinejoin: "round"
			}),
			/* @__PURE__ */ jsx("rect", {
				x: "2",
				y: "9",
				width: "12",
				height: "8",
				rx: "1.5",
				fill: "#fff"
			}),
			/* @__PURE__ */ jsx("text", {
				x: "8",
				y: "15.4",
				textAnchor: "middle",
				fontSize: "5.6",
				fontWeight: "700",
				fill: "#c43e1c",
				fontFamily: "Arial, sans-serif",
				children: "PDF"
			})
		] }));
	}
	function TbNew(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
			d: "M6,3.5 H14 L18.5,8 V20.5 H6 Z",
			stroke: "currentColor",
			strokeWidth: 1.6,
			fill: "none",
			strokeLinejoin: "round"
		}), /* @__PURE__ */ jsx("path", {
			d: "M13.5,3.5 V8.5 H18.5",
			stroke: "currentColor",
			strokeWidth: 1.6,
			fill: "none",
			strokeLinejoin: "round"
		})] }));
	}
	function TbOpen(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
			d: "M3.5,18.5 V6 H9 L11,8 H17.5 V10.5",
			stroke: "currentColor",
			strokeWidth: 1.6,
			fill: "none",
			strokeLinejoin: "round"
		}), /* @__PURE__ */ jsx("path", {
			d: "M3.5,18.5 L6.5,10.5 H21 L18,18.5 Z",
			stroke: "currentColor",
			strokeWidth: 1.6,
			fill: "none",
			strokeLinejoin: "round"
		})] }));
	}
	function TbPrint(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M7,9 V4.5 H17 V9",
				stroke: "currentColor",
				strokeWidth: 1.6,
				fill: "none",
				strokeLinejoin: "round"
			}),
			/* @__PURE__ */ jsx("rect", {
				x: "3.5",
				y: "9",
				width: "17",
				height: "7.5",
				rx: "1.5",
				stroke: "currentColor",
				strokeWidth: 1.6,
				fill: "none"
			}),
			/* @__PURE__ */ jsx("rect", {
				x: "7",
				y: "14",
				width: "10",
				height: "6",
				stroke: "currentColor",
				strokeWidth: 1.6,
				fill: "#2b579a"
			})
		] }));
	}
	function Undo(p) {
		return /* @__PURE__ */ jsx(UndoArrow, _objectSpread2(_objectSpread2({}, p), {}, { mirror: false }));
	}
	function Redo(p) {
		return /* @__PURE__ */ jsx(UndoArrow, _objectSpread2(_objectSpread2({}, p), {}, { mirror: true }));
	}
	function Letter(_ref3) {
		let { s, fs = 19, bold, italic, family } = _ref3;
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, _objectWithoutProperties(_ref3, _excluded3)), {}, { children: T([
			0,
			0,
			24,
			23
		], s, {
			size: fs,
			bold,
			italic,
			family
		}) }));
	}
	function Bold(p) {
		return /* @__PURE__ */ jsx(Letter, _objectSpread2(_objectSpread2({}, p), {}, {
			s: "B",
			bold: true
		}));
	}
	function Italic(p) {
		return /* @__PURE__ */ jsx(Letter, _objectSpread2(_objectSpread2({}, p), {}, {
			s: "I",
			italic: true
		}));
	}
	function Underline(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			0,
			24,
			20
		], "U", { size: 18 }), L(5.5, 21, 18.5, 21, INK, 1.6)] }));
	}
	function Strike(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			0,
			24,
			24
		], "ab", { size: 17 }), L(2.5, 13, 21.5, 13, INK, 1.4)] }));
	}
	function Subscript(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			0,
			17,
			22
		], "x", { size: 19 }), T([
			13,
			11,
			10,
			13
		], "2", {
			size: 11,
			bold: true,
			color: BLUE
		})] }));
	}
	function Superscript(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			2,
			17,
			22
		], "x", { size: 19 }), T([
			13,
			0,
			10,
			13
		], "2", {
			size: 11,
			bold: true,
			color: BLUE
		})] }));
	}
	function Smallcaps(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			0,
			15,
			23
		], "A", { size: 18 }), T([
			12,
			4,
			12,
			19
		], "A", { size: 12 })] }));
	}
	function Code(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[8.5, 6],
				[3.5, 12],
				[8.5, 18]
			], {
				closed: false,
				lw: 1.6
			}),
			P([
				[15.5, 6],
				[20.5, 12],
				[15.5, 18]
			], {
				closed: false,
				lw: 1.6
			}),
			L(13.3, 5, 10.7, 19, BLUE, 1.6)
		] }));
	}
	function Shapes(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("circle", {
			cx: 14.5,
			cy: 14.5,
			r: 7,
			fill: PAPER,
			stroke: INK,
			strokeWidth: 1.4
		}), F(3, 3, 10, 10, "#4a86d4")] }));
	}
	function SmartArt(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[2, 6],
				[11, 6],
				[15, 11],
				[11, 16],
				[2, 16],
				[6, 11]
			], {
				fill: "#8fd19e",
				color: "#2e7d32",
				lw: 1
			}),
			R(12, 9, 10, 11, {
				fill: PAPER,
				lw: 1.1,
				r: 1
			}),
			L(14, 12.5, 20, 12.5, INK, 1),
			L(14, 15, 20, 15, INK, 1),
			L(14, 17.5, 18, 17.5, INK, 1)
		] }));
	}
	function Chart(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			F(4, 11, 4, 10, "#9aa0a6"),
			F(10, 4, 4, 17, INK),
			F(16, 8, 4, 13, "#4a86d4"),
			L(2.5, 21.5, 21.5, 21.5, INK, 1)
		] }));
	}
	function Screenshot(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2, 2, 16, 14, {
				dash: "2 1.6",
				lw: 1.1
			}),
			R(5, 9, 12, 9, {
				fill: PAPER,
				lw: 1.3,
				r: 1.5
			}),
			/* @__PURE__ */ jsx("circle", {
				cx: 11,
				cy: 13.5,
				r: 2.4,
				fill: "none",
				stroke: INK,
				strokeWidth: 1.2
			}),
			L(19.5, 17, 19.5, 23, "#2e9e4a", 1.6),
			L(16.5, 20, 22.5, 20, "#2e9e4a", 1.6)
		] }));
	}
	function TrackChanges(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2, 14, 19, 3),
			L(6, 8, 13, 8, "#d32f2f", 1.2),
			L(6, 11, 11, 11, "#d32f2f", 1.2),
			L(6, 14, 12, 14, INK, 1.2),
			P([
				[20.5, 9],
				[22.5, 11],
				[13, 20.5],
				[10.5, 21],
				[11, 18.5]
			], {
				fill: "#9ec5f8",
				color: BLUE,
				lw: 1
			})
		] }));
	}
	function MarkupView(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(4, 3, 10, 13, 2.5),
			L(6, 8, 11, 8, "#d32f2f", 1.1),
			L(6, 11, 10, 11, INK, 1.1),
			Page(11, 9, 10, 13, 2.5),
			P([
				[13, 15],
				[16, 18],
				[19, 15]
			], {
				closed: false,
				lw: 1.2,
				color: BLUE
			})
		] }));
	}
	function MarkupOptions(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(5, 3, 13, 18, 3),
			L(8, 9, 14, 9, "#d32f2f", 1.2),
			L(8, 12, 12, 12, "#d32f2f", 1.2),
			L(8, 15, 14, 15, INK, 1.2)
		] }));
	}
	function GrowFont(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			3,
			17,
			21
		], "A", { size: 19 }), P([
			[16, 7],
			[19, 3.5],
			[22, 7]
		], {
			closed: false,
			lw: 1.3,
			color: BLUE
		})] }));
	}
	function ShrinkFont(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			5,
			16,
			19
		], "A", { size: 15 }), P([
			[16, 4],
			[19, 7.5],
			[22, 4]
		], {
			closed: false,
			lw: 1.3,
			color: BLUE
		})] }));
	}
	function ChangeCase(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			2,
			13,
			20
		], "A", { size: 16 }), T([
			11,
			5,
			13,
			18
		], "a", { size: 14 })] }));
	}
	function ClearFormat(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			0,
			18,
			20
		], "A", { size: 18 }), P([
			[13, 15],
			[18, 10.5],
			[22, 14.5],
			[17, 19]
		], {
			fill: "#c879d6",
			color: "#8e3fa0",
			lw: 1
		})] }));
	}
	function FontColor(_ref4) {
		let { arg = "#c00000" } = _ref4, p = _objectWithoutProperties(_ref4, _excluded4);
		const c = arg.startsWith("#") ? arg : `#${arg}`;
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			0,
			24,
			19
		], "A", { size: 17 }), F(3, 19.5, 18, 3.5, c)] }));
	}
	function UnderlineStyle(_ref5) {
		let { arg = "double" } = _ref5, p = _objectWithoutProperties(_ref5, _excluded5);
		const y = 12;
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			arg === "double" && /* @__PURE__ */ jsxs("#frag", { children: [L(2, 10.5, 22, 10.5, INK, 1.2), L(2, 13.5, 22, 13.5, INK, 1.2)] }),
			arg === "single" && L(2, y, 22, y, INK, 1.4),
			arg === "dotted" && L(2, y, 22, y, INK, 1.6, "0.1 2.6"),
			arg === "dashed" && L(2, y, 22, y, INK, 1.4, "3.5 2.2"),
			arg === "wave" && /* @__PURE__ */ jsx("path", {
				d: "M2 12 q2.5 -3 5 0 t5 0 t5 0 t5 0",
				fill: "none",
				stroke: INK,
				strokeWidth: 1.3
			})
		] }));
	}
	function Highlight(p) {
		const yellow = "#ffe600";
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[15, 2.5],
				[20, 7.5],
				[11.5, 16],
				[6.5, 11]
			], {
				fill: PAPER,
				lw: 1.3
			}),
			P([
				[6.5, 11],
				[11.5, 16],
				[9, 17.5],
				[5, 13.5]
			], {
				fill: INK,
				lw: 1
			}),
			P([
				[5, 13.5],
				[9, 17.5],
				[3.5, 17.5]
			], {
				color: yellow,
				fill: yellow,
				lw: .5
			}),
			F(2.5, 19.5, 19, 3, yellow)
		] }));
	}
	function BulletList(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			6,
			12,
			18
		].map((y) => /* @__PURE__ */ jsxs("g", { children: [D(4.5, y, 1.8, BLUE), L(9, y, 21, y, INK, 1.4)] }, y)) }));
	}
	function NumberedList(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			5.5,
			12,
			18.5
		].map((y, k) => /* @__PURE__ */ jsxs("g", { children: [T([
			0,
			y - 5,
			8,
			10
		], String(k + 1), {
			size: 8,
			bold: true,
			color: BLUE
		}), L(9, y, 21, y, INK, 1.4)] }, y)) }));
	}
	function MultilevelList(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				0,
				.5,
				7,
				10
			], "1", {
				size: 7.5,
				bold: true,
				color: BLUE
			}),
			L(8, 5, 21, 5, INK, 1.4),
			T([
				3,
				7,
				10,
				10
			], "a", {
				size: 7.5,
				bold: true,
				color: BLUE
			}),
			L(11, 12, 21, 12, INK, 1.4),
			T([
				6,
				13.5,
				13,
				10
			], "i", {
				size: 7.5,
				bold: true,
				color: BLUE
			}),
			L(14, 19, 21, 19, INK, 1.4)
		] }));
	}
	function IndentIcon(_ref6) {
		let { inc } = _ref6, p = _objectWithoutProperties(_ref6, _excluded6);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			L(3, 4, 21, 4, INK, 1.4),
			L(11, 9.5, 21, 9.5, INK, 1.4),
			L(11, 14.5, 21, 14.5, INK, 1.4),
			L(3, 20, 21, 20, INK, 1.4),
			inc ? /* @__PURE__ */ jsxs(Fragment, { children: [L(2.5, 12, 8.5, 12, BLUE, 1.5), P([
				[6, 9.5],
				[8.8, 12],
				[6, 14.5]
			], {
				closed: false,
				lw: 1.5,
				color: BLUE
			})] }) : /* @__PURE__ */ jsxs(Fragment, { children: [L(3, 12, 9, 12, BLUE, 1.5), P([
				[5.5, 9.5],
				[2.7, 12],
				[5.5, 14.5]
			], {
				closed: false,
				lw: 1.5,
				color: BLUE
			})] })
		] }));
	}
	const IndentDec = (p) => /* @__PURE__ */ jsx(IndentIcon, _objectSpread2(_objectSpread2({}, p), {}, { inc: false }));
	const IndentInc = (p) => /* @__PURE__ */ jsx(IndentIcon, _objectSpread2(_objectSpread2({}, p), {}, { inc: true }));
	function LineSpacing(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			L(10, 5, 21, 5, INK, 1.4),
			L(10, 10, 21, 10, INK, 1.4),
			L(10, 15, 21, 15, INK, 1.4),
			L(10, 20, 21, 20, INK, 1.4),
			L(5, 4, 5, 21, BLUE, 1.3),
			P([
				[2.5, 6.5],
				[5, 3.5],
				[7.5, 6.5]
			], {
				closed: false,
				lw: 1.3,
				color: BLUE
			}),
			P([
				[2.5, 18.5],
				[5, 21.5],
				[7.5, 18.5]
			], {
				closed: false,
				lw: 1.3,
				color: BLUE
			})
		] }));
	}
	function ParaBorders(_ref7) {
		let { arg } = _ref7, p = _objectWithoutProperties(_ref7, _excluded7);
		const a = arg || "bottom";
		const dot = (x1, y1, x2, y2) => L(x1, y1, x2, y2, "#9aa0a6", .9, "1 1.6");
		const solid = (x1, y1, x2, y2) => L(x1, y1, x2, y2, INK, 1.6);
		const top = a === "top" || a === "topbottom" || a === "box";
		const bot = a === "bottom" || a === "topbottom" || a === "box";
		const side = a === "box";
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			dot(12, 4, 12, 20),
			dot(4, 12, 20, 12),
			top ? solid(4, 4, 20, 4) : dot(4, 4, 20, 4),
			bot ? solid(4, 20, 20, 20) : dot(4, 20, 20, 20),
			side ? solid(4, 4, 4, 20) : dot(4, 4, 4, 20),
			side ? solid(20, 4, 20, 20) : dot(20, 4, 20, 20)
		] }));
	}
	function Align(_ref8) {
		let { widths } = _ref8;
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, _objectWithoutProperties(_ref8, _excluded8)), {}, { children: widths.map(([x1, x2], k) => /* @__PURE__ */ jsx("g", { children: L(x1, 5 + k * 4.6, x2, 5 + k * 4.6, INK, 1.4) }, k)) }));
	}
	function AlignLeft(p) {
		return /* @__PURE__ */ jsx(Align, _objectSpread2(_objectSpread2({}, p), {}, { widths: [
			[3, 21],
			[3, 14],
			[3, 21],
			[3, 12]
		] }));
	}
	function AlignCenter(p) {
		return /* @__PURE__ */ jsx(Align, _objectSpread2(_objectSpread2({}, p), {}, { widths: [
			[3, 21],
			[7, 17],
			[3, 21],
			[8, 16]
		] }));
	}
	function AlignRight(p) {
		return /* @__PURE__ */ jsx(Align, _objectSpread2(_objectSpread2({}, p), {}, { widths: [
			[3, 21],
			[10, 21],
			[3, 21],
			[12, 21]
		] }));
	}
	function AlignJustify(p) {
		return /* @__PURE__ */ jsx(Align, _objectSpread2(_objectSpread2({}, p), {}, { widths: [
			[3, 21],
			[3, 21],
			[3, 21],
			[3, 21]
		] }));
	}
	function FormattingMarks(p) {
		return /* @__PURE__ */ jsx(Letter, _objectSpread2(_objectSpread2({}, p), {}, { s: "¶" }));
	}
	function GalleryMore(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: P([
			[5, 9],
			[12, 16],
			[19, 9]
		], {
			closed: false,
			lw: 2
		}) }));
	}
	function SpellCheck(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			0,
			24,
			15
		], "ABC", {
			size: 8.5,
			bold: true
		}), P([
			[5, 16.5],
			[9.5, 20.5],
			[19, 11.5]
		], {
			color: BLUE,
			closed: false,
			lw: 2
		})] }));
	}
	function AbbreviationIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				0,
				3,
				24,
				11
			], "XPS", {
				size: 9,
				bold: true,
				color: BLUE
			}),
			L(3, 17, 21, 17, INK, 1),
			L(3, 20.5, 15, 20.5, INK, 1)
		] }));
	}
	function AbbreviationListIcon(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			5,
			11,
			17
		].map((y) => /* @__PURE__ */ jsxs("g", { children: [L(3, y, 8, y, BLUE, 2), L(10, y, 21, y, INK, 1)] }, y)) }));
	}
	function DocLanguageIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			1,
			3,
			12,
			13
		], "A", {
			size: 11,
			bold: true
		}), T([
			11,
			8,
			12,
			14
		], "文", {
			size: 10,
			color: BLUE
		})] }));
	}
	function ThesaurusIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[12, 6],
				[7, 4],
				[2.5, 4.5],
				[2.5, 19],
				[7, 18.5],
				[12, 20.5],
				[17, 18.5],
				[21.5, 19],
				[21.5, 4.5],
				[17, 4],
				[12, 6]
			], { fill: PAPER }),
			L(12, 6, 12, 20.5, INK, 1.1),
			[
				8.5,
				11.5,
				14.5
			].map((y) => /* @__PURE__ */ jsxs("g", { children: [L(4.5, y, 10, y + .6, BLUE, 1), L(14, y + .6, 19.5, y, BLUE, 1)] }, y))
		] }));
	}
	function GrammarCheck(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				0,
				2,
				24,
				13
			], "Abc", {
				size: 9,
				bold: true
			}),
			L(4, 17, 20, 17, BLUE, 1.3),
			L(4, 20, 20, 20, BLUE, 1.3)
		] }));
	}
	function SpellingList(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				0,
				0,
				24,
				12
			], "abc", {
				size: 8,
				bold: true
			}),
			P([
				[4, 13.5],
				[6, 12],
				[8, 13.5],
				[10, 12],
				[12, 13.5],
				[14, 12],
				[16, 13.5],
				[18, 12],
				[20, 13.5]
			], {
				color: "#d8000c",
				closed: false,
				lw: 1.2
			}),
			L(4, 17, 20, 17, BLUE, 1.4),
			L(4, 20.5, 15, 20.5, BLUE, 1.4)
		] }));
	}
	function Comment(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[3, 4],
				[21, 4],
				[21, 16],
				[11, 16],
				[6.5, 20.5],
				[6.5, 16],
				[3, 16]
			], { fill: PAPER }),
			L(6.5, 8.5, 17.5, 8.5, BLUE, 1.2),
			L(6.5, 11.8, 14, 11.8, BLUE, 1.2)
		] }));
	}
	function AcceptChange(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: P([
			[4.5, 12.5],
			[9.5, 17.5],
			[19.5, 6.5]
		], {
			closed: false,
			color: GREEN,
			lw: 2.4
		}) }));
	}
	function RejectChange(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [L(6, 6, 18, 18, RED, 2.4), L(18, 6, 6, 18, RED, 2.4)] }));
	}
	function PrevComment(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [P([
			[5, 4],
			[19, 4],
			[19, 13],
			[5, 13]
		], {
			fill: PAPER,
			lw: 1.2
		}), P([
			[7, 21],
			[12, 16],
			[17, 21]
		], {
			color: BLUE,
			closed: false,
			lw: 1.8
		})] }));
	}
	function NextComment(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [P([
			[5, 11],
			[19, 11],
			[19, 20],
			[5, 20]
		], {
			fill: PAPER,
			lw: 1.2
		}), P([
			[7, 3],
			[12, 8],
			[17, 3]
		], {
			color: BLUE,
			closed: false,
			lw: 1.8
		})] }));
	}
	function History(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			C(12.5, 12.5, 8.5, INK, 1.5, PAPER),
			L(12.5, 7.5, 12.5, 12.5, BLUE, 1.7),
			L(12.5, 12.5, 16, 14.5, BLUE, 1.7)
		] }));
	}
	function Cloud(_ref9) {
		let { up, arrow } = _ref9, p = _objectWithoutProperties(_ref9, _excluded9);
		const [tip, back] = up ? [11.5, 14.5] : [20.5, 17.5];
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M6.5,18.5 C1.5,18.5 1.5,11 6.5,11 C7.5,5 16.5,5 17.5,10\n      C22.5,10 22.5,18.5 17.5,18.5 Z",
				stroke: INK,
				strokeWidth: 1.5,
				fill: PAPER
			}),
			L(12, 20.5, 12, 11.5, arrow, 1.8),
			P([
				[9, back],
				[12, tip],
				[15, back]
			], {
				color: arrow,
				closed: false,
				lw: 1.8
			})
		] }));
	}
	function Commit(p) {
		return /* @__PURE__ */ jsx(Cloud, _objectSpread2(_objectSpread2({}, p), {}, {
			up: true,
			arrow: BLUE
		}));
	}
	function OverleafSend(p) {
		return /* @__PURE__ */ jsx(Cloud, _objectSpread2(_objectSpread2({}, p), {}, {
			up: true,
			arrow: OVERLEAF_GREEN
		}));
	}
	function OverleafGet(p) {
		return /* @__PURE__ */ jsx(Cloud, _objectSpread2(_objectSpread2({}, p), {}, {
			up: false,
			arrow: OVERLEAF_GREEN
		}));
	}
	function OverleafZip(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(4, 2.5, 14, 19),
			[
				5,
				8,
				11,
				14
			].map((y) => /* @__PURE__ */ jsx("g", { children: L(11, y, 13, y, INK, 1.4) }, y)),
			L(19, 9, 19, 20, OVERLEAF_GREEN, 1.8),
			P([
				[16, 17],
				[19, 20],
				[22, 17]
			], {
				color: OVERLEAF_GREEN,
				closed: false,
				lw: 1.8
			})
		] }));
	}
	function Branch(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			L(7, 5, 7, 19),
			/* @__PURE__ */ jsx("path", {
				d: "M17,8 C17,14 7,12 7,17",
				stroke: INK,
				strokeWidth: 1.5,
				fill: "none"
			}),
			[
				[7, 5],
				[7, 19],
				[17, 7]
			].map(([x, y]) => /* @__PURE__ */ jsx("g", { children: C(x, y, 2.2, BLUE, 1.5, PAPER) }, `${x}-${y}`))
		] }));
	}
	function ReferenceStyle(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 3, 18, 18, {
				fill: PAPER,
				color: BLUE,
				r: 1.5,
				lw: 1.2
			}),
			T([
				4,
				4,
				9,
				7
			], "[1]", {
				size: 6.5,
				bold: true,
				color: BLUE
			}),
			L(13, 7.5, 19, 7.5, INK, 1.1),
			T([
				4,
				11,
				9,
				7
			], "Aa", {
				size: 6.5,
				bold: true,
				color: INK
			}),
			L(13, 14.5, 19, 14.5, INK, 1.1),
			L(6, 18.5, 19, 18.5, INK, 1.1)
		] }));
	}
	function Captions(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 3, 7, 5, {
				fill: TINT,
				color: BLUE,
				r: .8,
				lw: 1.1
			}),
			L(12, 4.5, 21, 4.5, INK, 1.1),
			L(12, 7, 18, 7, BLUE, 1),
			R(3, 10, 7, 5, {
				fill: TINT,
				color: BLUE,
				r: .8,
				lw: 1.1
			}),
			L(12, 11.5, 21, 11.5, INK, 1.1),
			L(12, 14, 18, 14, BLUE, 1),
			R(3, 17, 7, 5, {
				fill: TINT,
				color: BLUE,
				r: .8,
				lw: 1.1
			}),
			L(12, 18.5, 21, 18.5, INK, 1.1),
			L(12, 21, 18, 21, BLUE, 1)
		] }));
	}
	function CoAuthors(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			C(15.5, 7.5, 3, GREEN, 1.5, PAPER),
			/* @__PURE__ */ jsx("path", {
				d: "M9.5,20 C9.5,15.5 12,13 15.5,13 C19,13 21.5,15.5 21.5,20 Z",
				stroke: GREEN,
				strokeWidth: 1.5,
				fill: PAPER
			}),
			C(8.5, 8.5, 3.2, BLUE, 1.5, PAPER),
			/* @__PURE__ */ jsx("path", {
				d: "M2,21 C2,16.2 4.8,13.8 8.5,13.8 C12.2,13.8 15,16.2 15,21 Z",
				stroke: BLUE,
				strokeWidth: 1.5,
				fill: PAPER
			})
		] }));
	}
	function Sync(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M4.5,11 A7.5,7.5 0 0 1 17.8,6.2",
				stroke: BLUE,
				strokeWidth: 1.8,
				fill: "none"
			}),
			P([
				[18.6, 2.6],
				[18.4, 6.8],
				[14.3, 6.2]
			], {
				color: BLUE,
				closed: false,
				lw: 1.8
			}),
			/* @__PURE__ */ jsx("path", {
				d: "M19.5,13 A7.5,7.5 0 0 1 6.2,17.8",
				stroke: GREEN,
				strokeWidth: 1.8,
				fill: "none"
			}),
			P([
				[5.4, 21.4],
				[5.6, 17.2],
				[9.7, 17.8]
			], {
				color: GREEN,
				closed: false,
				lw: 1.8
			})
		] }));
	}
	function TbSync(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M4.5,11 A7.5,7.5 0 0 1 17.8,6.2",
				stroke: "#fff",
				strokeWidth: 1.8,
				fill: "none"
			}),
			P([
				[18.6, 2.6],
				[18.4, 6.8],
				[14.3, 6.2]
			], {
				color: "#fff",
				closed: false,
				lw: 1.8
			}),
			/* @__PURE__ */ jsx("path", {
				d: "M19.5,13 A7.5,7.5 0 0 1 6.2,17.8",
				stroke: "#fff",
				strokeWidth: 1.8,
				fill: "none"
			}),
			P([
				[5.4, 21.4],
				[5.6, 17.2],
				[9.7, 17.8]
			], {
				color: "#fff",
				closed: false,
				lw: 1.8
			})
		] }));
	}
	function GitHub(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M6.5,18.5 C3.5,18.5 2,16.6 2,14.6 C2,12.4 3.8,10.8 5.9,10.9 C6.4,7.9 8.9,5.5 12,5.5 C15.3,5.5 17.8,8 18,11 C20.3,11.1 22,12.8 22,14.8 C22,16.9 20.4,18.5 18.2,18.5 Z",
				stroke: BLUE,
				strokeWidth: 1.4,
				fill: TINT
			}),
			L(10, 10, 10, 16, INK, 1.2),
			/* @__PURE__ */ jsx("path", {
				d: "M14.5,11 C14.5,13.5 10,12.8 10,15",
				stroke: INK,
				strokeWidth: 1.2,
				fill: "none"
			}),
			C(10, 10, 1.3, INK, 1, PAPER),
			C(10, 16, 1.3, INK, 1, PAPER),
			C(14.5, 10.6, 1.3, INK, 1, PAPER)
		] }));
	}
	function CompilePdf(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [Page(3, 2.5, 13, 18), P([
			[13, 11],
			[21.5, 16],
			[13, 21]
		], {
			color: GREEN,
			fill: GREEN,
			lw: 1
		})] }));
	}
	function AutoCompileOn(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Arc(12, 12, 8, 60, 290, GREEN, 1.8),
			P([
				[16, 2.5],
				[19.5, 6],
				[15, 8]
			], {
				color: GREEN,
				fill: GREEN,
				lw: 1
			}),
			D(12, 12, 2, GREEN)
		] }));
	}
	function FastLatex(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: P([
			[13.5, 2],
			[5.5, 13.5],
			[11, 13.5],
			[9.5, 22],
			[18.5, 9.5],
			[12.8, 9.5],
			[13.5, 2]
		], {
			color: "#C77700",
			fill: "#F5B400",
			lw: 1
		}) }));
	}
	function AutoCompileOff(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [Arc(12, 12, 8, 60, 290, INK, 1.8), L(4, 20, 20, 4, RED, 1.8)] }));
	}
	function pictureParts() {
		return /* @__PURE__ */ jsxs("g", { children: [
			R(3, 4.5, 18, 15, { fill: PAPER }),
			P([
				[4.5, 18],
				[10, 11],
				[14, 15.5],
				[16.5, 13],
				[19.5, 18]
			], {
				color: BLUE,
				fill: TINT,
				lw: 1.2
			}),
			D(16, 8.5, 1.8, "#f2b01e")
		] });
	}
	function CompileNoImages(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [pictureParts(), L(3, 21, 21, 3, RED, 1.8)] }));
	}
	function ReviewLog(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(4, 2.5, 16, 19),
			P([
				[6.5, 8],
				[8, 9.5],
				[10.5, 6.5]
			], {
				color: GREEN,
				lw: 1.5
			}),
			L(12, 8, 17.5, 8, "#9aa8bd", 1.2),
			L(6.8, 12.3, 9.8, 15.3, RED, 1.5),
			L(9.8, 12.3, 6.8, 15.3, RED, 1.5),
			L(12, 14, 17.5, 14, "#9aa8bd", 1.2),
			P([
				[6.5, 18],
				[8, 19.5],
				[10.5, 16.5]
			], {
				color: GREEN,
				lw: 1.5
			})
		] }));
	}
	function Chapters(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(8, 2, 12, 15),
			Page(5.5, 4.5, 12, 15),
			Page(3, 7, 12, 15),
			L(5, 11, 12, 11, "#9aa8bd", 1.2),
			L(5, 14, 12, 14, "#9aa8bd", 1.2),
			P([
				[5, 18],
				[7, 20],
				[11, 16.5]
			], {
				color: GREEN,
				lw: 1.8
			})
		] }));
	}
	function NoCompile(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2.5, 13, 18),
			L(5.5, 7, 13.5, 7, "#b5b5b5", 1.4),
			L(5.5, 10, 13.5, 10, "#b5b5b5", 1.4),
			L(5.5, 13, 11, 13, "#b5b5b5", 1.4),
			/* @__PURE__ */ jsx("circle", {
				cx: 16.5,
				cy: 16.5,
				r: 5,
				stroke: RED,
				strokeWidth: 1.8,
				fill: PAPER
			}),
			L(13, 20, 20, 13, RED, 1.8)
		] }));
	}
	function CompileRange(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(5, 2.5, 14, 19),
			F(6, 8, 12, 7, TINT),
			L(3, 8, 21, 8, BLUE, 1.4),
			L(3, 15, 21, 15, BLUE, 1.4)
		] }));
	}
	function Figure(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: pictureParts() }));
	}
	function Table(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 4, 18, 16, {
				fill: PAPER,
				r: 1
			}),
			F(3.8, 4.8, 16.4, 4, TINT),
			L(3, 9, 21, 9, INK, 1),
			L(3, 14.5, 21, 14.5, INK, 1),
			L(9, 4, 9, 20, INK, 1),
			L(15, 4, 15, 20, INK, 1)
		] }));
	}
	function Drawing(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("ellipse", {
				cx: 7.5,
				cy: 7.5,
				rx: 4.5,
				ry: 4.5,
				stroke: BLUE,
				strokeWidth: 1.5,
				fill: TINT
			}),
			R(11, 11, 10, 9, {
				color: INK,
				fill: PAPER,
				r: .8
			}),
			P([
				[5, 21],
				[9, 14],
				[13, 21]
			], {
				color: INK,
				fill: PAPER
			})
		] }));
	}
	function FlowchartBuilder(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(7, 2.5, 10, 5, {
				fill: TINT,
				color: BLUE,
				r: 1
			}),
			L(12, 7.5, 12, 10.5, INK, 1.2),
			P([
				[12, 10.5],
				[16.5, 13.5],
				[12, 16.5],
				[7.5, 13.5]
			], { fill: PAPER }),
			L(12, 16.5, 12, 18.5, INK, 1.2),
			R(7, 18.5, 10, 3.5, {
				fill: TINT,
				color: BLUE,
				r: 1
			})
		] }));
	}
	function Link(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(2.5, 8.5, 11, 7, {
			color: BLUE,
			r: 3.5,
			lw: 1.8
		}), R(10.5, 8.5, 11, 7, {
			color: INK,
			r: 3.5,
			lw: 1.8
		})] }));
	}
	function Footnote(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				0,
				0,
				17,
				15
			], "ab", { size: 11 }),
			T([
				14,
				0,
				9,
				9
			], "1", {
				size: 7.5,
				bold: true,
				color: BLUE
			}),
			L(3, 17, 11, 17, INK, 1),
			L(3, 20.5, 20, 20.5, BLUE, 1.2)
		] }));
	}
	function YourName(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			C(9, 7, 3.5, INK, 1.4, TINT),
			/* @__PURE__ */ jsx("path", {
				d: "M2.5,20 C2.5,14.5 15.5,14.5 15.5,20 Z",
				stroke: INK,
				strokeWidth: 1.4,
				fill: TINT
			}),
			R(13, 11, 9, 6, {
				fill: PAPER,
				color: BLUE,
				r: 1,
				lw: 1.3
			}),
			L(15, 14, 20, 14, BLUE, 1.2)
		] }));
	}
	function Coffee(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M6,9 L18,9 L16.5,21 L7.5,21 Z",
				stroke: INK,
				strokeWidth: 1.4,
				fill: "#ffdd00"
			}),
			R(5, 6.5, 14, 2.5, {
				fill: PAPER,
				color: INK,
				r: 1,
				lw: 1.3
			}),
			/* @__PURE__ */ jsx("path", {
				d: "M9.5,5 C8.5,3.8 10.5,3 9.5,1.5 M13.5,5 C12.5,3.8 14.5,3 13.5,1.5",
				stroke: INK,
				strokeWidth: 1,
				fill: "none"
			}),
			L(7.8, 13, 16.2, 13, INK, 1),
			L(7.5, 16.5, 16.5, 16.5, INK, 1)
		] }));
	}
	function Citation(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			L(2.5, 6, 13, 6, INK, 1.3),
			L(2.5, 10, 9, 10, INK, 1.3),
			L(2.5, 18.5, 21, 18.5, INK, 1.3),
			L(10.5, 7.5, 10.5, 13, BLUE, 1.4),
			R(11.5, 8.5, 10, 7, {
				fill: TINT,
				color: BLUE,
				r: 1.5,
				lw: 1.3
			}),
			T([
				11.5,
				8.5,
				10,
				7
			], "[1]", {
				size: 5.8,
				bold: true,
				color: BLUE
			}),
			L(18.5, 1.5, 18.5, 6.5, GREEN, 1.8),
			L(16, 4, 21, 4, GREEN, 1.8)
		] }));
	}
	function ManageReferences(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 5, 4, 15, {
				fill: BLUE,
				color: BLUE,
				r: .6,
				lw: 1
			}),
			L(3.8, 8, 6.2, 8, PAPER, 1),
			L(3.8, 16.5, 6.2, 16.5, PAPER, 1),
			R(8, 3, 4.5, 17, {
				fill: TINT,
				color: BLUE,
				r: .6,
				lw: 1.2
			}),
			L(9, 6.5, 11.5, 6.5, BLUE, 1),
			R(13.5, 7, 3.5, 13, {
				fill: "#c97b1a",
				color: "#9a5c12",
				r: .6,
				lw: 1
			}),
			/* @__PURE__ */ jsx("g", {
				transform: "rotate(-16 19.5 20)",
				children: R(17.6, 6.5, 3.8, 13.5, {
					fill: GREEN,
					color: "#0b5a0b",
					r: .6,
					lw: 1
				})
			}),
			L(1.5, 21, 22.5, 21, INK, 1.6)
		] }));
	}
	function RefsZotero(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(3, 3, 18, 18, {
			fill: "#cc2936",
			color: "#a01f2a",
			r: 3,
			lw: 1
		}), P([
			[7.5, 7.5],
			[16.5, 7.5],
			[7.5, 16.5],
			[16.5, 16.5]
		], {
			color: "#ffffff",
			closed: false,
			lw: 2.2
		})] }));
	}
	function RefsMendeley(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(3, 3, 18, 18, {
			fill: "#9d1620",
			color: "#7a1018",
			r: 9,
			lw: 1
		}), P([
			[7, 16.5],
			[7, 8],
			[12, 13],
			[17, 8],
			[17, 16.5]
		], {
			color: "#ffffff",
			closed: false,
			lw: 2
		})] }));
	}
	function RefsEndNote(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(5, 2.5, 14, 19, {
				fill: PAPER,
				color: INK,
				r: 1,
				lw: 1.3
			}),
			R(5, 2.5, 14, 7.5, {
				fill: "#1f3864",
				color: "#1f3864",
				r: 1,
				lw: 1
			}),
			T([
				5,
				2.5,
				14,
				7.5
			], "EN", {
				size: 6,
				bold: true,
				color: "#ffffff"
			}),
			L(8, 13.5, 16, 13.5, INK, 1),
			L(8, 16.5, 16, 16.5, INK, 1),
			L(8, 19, 13, 19, INK, 1)
		] }));
	}
	function RefsKherveRef(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(4, 3, 15, 18, {
				fill: "#2b5797",
				color: "#1d3d6b",
				lw: 1.2,
				r: 1.5
			}),
			F(6, 3.6, 1.2, 16.8, "#9ec5f8"),
			T([
				7,
				5,
				12,
				13
			], "k", {
				size: 13,
				bold: true,
				color: "#fff",
				family: "Georgia, serif"
			})
		] }));
	}
	function RefsImport(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2.5, 13, 19),
			L(6, 10, 12, 10, INK, 1),
			L(6, 13, 12, 13, INK, 1),
			L(6, 16, 10, 16, INK, 1),
			L(21.5, 8, 21.5, 17, GREEN, 1.8),
			P([
				[18.5, 14],
				[21.5, 17],
				[24, 14]
			], {
				color: GREEN,
				closed: false,
				lw: 1.8
			})
		] }));
	}
	function RefsBib(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2.5, 13, 19),
			T([
				3.5,
				9,
				12,
				7
			], "bib", {
				size: 6,
				bold: true,
				color: BLUE
			}),
			L(6, 17, 12, 17, INK, 1),
			L(21.5, 8, 21.5, 17, GREEN, 1.8),
			P([
				[18.5, 14],
				[21.5, 17],
				[24, 14]
			], {
				color: GREEN,
				closed: false,
				lw: 1.8
			})
		] }));
	}
	function Bibliography(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(4, 2.5, 16, 19, {
				fill: PAPER,
				r: 1
			}),
			T([
				5,
				4,
				5,
				5
			], "[1]", {
				size: 4.5,
				bold: true,
				color: BLUE
			}),
			L(10.5, 6.5, 18, 6.5, INK, 1),
			L(10.5, 8.8, 16, 8.8, INK, 1),
			T([
				5,
				11,
				5,
				5
			], "[2]", {
				size: 4.5,
				bold: true,
				color: BLUE
			}),
			L(10.5, 13.5, 18, 13.5, INK, 1),
			L(10.5, 15.8, 15, 15.8, INK, 1)
		] }));
	}
	function CrossRef(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [P([
			[6, 3],
			[18, 3],
			[18, 21],
			[12, 16.5],
			[6, 21]
		], {
			fill: TINT,
			color: BLUE
		}), L(9, 8, 15, 8, INK, 1)] }));
	}
	function MathInline(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
			0,
			0,
			24,
			22
		], "π", {
			size: 17,
			color: BLUE,
			family: SERIF
		}) }));
	}
	function MathBlock(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(2.5, 4.5, 19, 15, { fill: PAPER }), T([
			2.5,
			4.5,
			19,
			14
		], "π", {
			size: 13,
			color: BLUE,
			family: SERIF
		})] }));
	}
	function Symbol$1(p) {
		return /* @__PURE__ */ jsx(Letter, _objectSpread2(_objectSpread2({}, p), {}, {
			s: "Ω",
			fs: 17,
			family: SERIF
		}));
	}
	function EquationBuilder(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				1,
				0,
				22,
				13
			], "x", {
				size: 10,
				italic: true,
				family: SERIF,
				color: BLUE
			}),
			L(5, 12, 19, 12, INK, 1.3),
			T([
				1,
				12,
				22,
				12
			], "y", {
				size: 10,
				italic: true,
				family: SERIF,
				color: BLUE
			}),
			R(2, 2, 20, 20, {
				color: INK,
				r: 2,
				lw: 1
			})
		] }));
	}
	function Chemistry(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([[9, 3], [15, 3]], { closed: false }),
			P([
				[10, 3],
				[10, 9],
				[4.5, 19.5],
				[5.5, 21],
				[18.5, 21],
				[19.5, 19.5],
				[14, 9],
				[14, 3]
			], { closed: false }),
			P([
				[7, 15],
				[17, 15],
				[19, 19.5],
				[5, 19.5]
			], {
				color: BLUE,
				fill: TINT,
				lw: .8
			})
		] }));
	}
	function hexagon(r) {
		return [
			0,
			1,
			2,
			3,
			4,
			5
		].map((k) => {
			const a = (90 + 60 * k) * Math.PI / 180;
			return [12 + r * Math.cos(a), 12 + r * Math.sin(a)];
		});
	}
	function ChemfigStructure(p) {
		const inner = hexagon(5);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [P(hexagon(8), { fill: PAPER }), [
			0,
			2,
			4
		].map((k) => /* @__PURE__ */ jsx("g", { children: L(inner[k][0], inner[k][1], inner[k + 1][0], inner[k + 1][1], BLUE, 1.3) }, k))] }));
	}
	function Columns(_ref10) {
		let { n } = _ref10, p = _objectWithoutProperties(_ref10, _excluded10);
		const gap = 1.8;
		const w = (14 - gap * (n - 1)) / n;
		const cols = Array.from({ length: n }, (_, k) => 5 + k * (w + gap));
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(3, 3, 18, 18, {
			fill: PAPER,
			r: 1,
			lw: 1.2
		}), cols.map((x) => [
			6.5,
			9.5,
			12.5,
			15.5,
			18.5
		].map((y) => /* @__PURE__ */ jsx("g", { children: L(x, y, x + w, y, BLUE, 1) }, `${x}-${y}`)))] }));
	}
	function OneColumn(p) {
		return /* @__PURE__ */ jsx(Columns, _objectSpread2(_objectSpread2({}, p), {}, { n: 1 }));
	}
	function TwoColumns(p) {
		return /* @__PURE__ */ jsx(Columns, _objectSpread2(_objectSpread2({}, p), {}, { n: 2 }));
	}
	function ThreeColumns(p) {
		return /* @__PURE__ */ jsx(Columns, _objectSpread2(_objectSpread2({}, p), {}, { n: 3 }));
	}
	function PageBreak(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[5, 2.5],
				[19, 2.5],
				[19, 9],
				[5, 9]
			], { closed: false }),
			P([
				[5, 21.5],
				[5, 15],
				[19, 15],
				[19, 21.5]
			], { closed: false }),
			L(2, 12, 22, 12, BLUE, 1.3, "5.2 2.6")
		] }));
	}
	function Breaks(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[4, 2],
				[4, 9.5],
				[20, 9.5],
				[20, 2]
			], {
				closed: false,
				fill: PAPER
			}),
			L(7, 5, 17, 5, BLUE, 1.1),
			P([
				[4, 22],
				[4, 14.5],
				[20, 14.5],
				[20, 22]
			], {
				closed: false,
				fill: PAPER
			}),
			L(7, 18, 17, 18, BLUE, 1.1),
			L(1.5, 12, 22.5, 12, INK, 1, "2 1.6")
		] }));
	}
	function ColumnBreak(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 3, 18, 18, {
				fill: PAPER,
				r: 1,
				lw: 1.2
			}),
			[6.5, 9.5].map((y) => /* @__PURE__ */ jsx("g", { children: L(5.5, y, 11, y, BLUE, 1) }, y)),
			[
				6.5,
				9.5,
				12.5,
				15.5,
				18.5
			].map((y) => /* @__PURE__ */ jsx("g", { children: L(13, y, 18.5, y, BLUE, 1) }, y)),
			L(5.5, 13, 9.5, 13, INK, 1, "1.5 1"),
			P([
				[9, 11.5],
				[11, 13],
				[9, 14.5]
			], {
				closed: false,
				lw: 1,
				color: INK
			})
		] }));
	}
	function SectionPage(_ref11) {
		let { label } = _ref11, p = _objectWithoutProperties(_ref11, _excluded11);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(5, 2.5, 14, 19),
			[
				7,
				10,
				13
			].map((y) => /* @__PURE__ */ jsx("g", { children: L(7.5, y, 16.5, y, BLUE, 1) }, y)),
			T([
				5,
				15,
				14,
				6
			], label, {
				size: 6.5,
				bold: true,
				color: INK
			})
		] }));
	}
	const SectionNext = (p) => /* @__PURE__ */ jsx(SectionPage, _objectSpread2(_objectSpread2({}, p), {}, { label: "→" }));
	const SectionOdd = (p) => /* @__PURE__ */ jsx(SectionPage, _objectSpread2(_objectSpread2({}, p), {}, { label: "1 3" }));
	function LineNumbers(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				1,
				2.5,
				6,
				8
			], "1", {
				size: 7,
				color: BLUE
			}),
			T([
				1,
				9.5,
				6,
				8
			], "2", {
				size: 7,
				color: BLUE
			}),
			T([
				1,
				16,
				6,
				8
			], "3", {
				size: 7,
				color: BLUE
			}),
			[
				6.5,
				13.5,
				20
			].map((y) => /* @__PURE__ */ jsx("g", { children: L(9, y, 22, y, INK, 1.3) }, y))
		] }));
	}
	function Hyphenation(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				7,
				1,
				14,
				11
			], "a-", {
				size: 9,
				color: INK,
				align: "left"
			}),
			T([
				2,
				12,
				14,
				11
			], "bc", {
				size: 9,
				color: INK,
				align: "left"
			}),
			L(13.5, 6.5, 16.5, 6.5, BLUE, 1.6)
		] }));
	}
	function BandPage(_ref12) {
		let { foot } = _ref12, p = _objectWithoutProperties(_ref12, _excluded12);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(4, 2, 16, 20, 3),
			foot ? F(5, 16.5, 14, 4.5, "#f4b183") : F(5, 3, 11.5, 4.5, "#f4b183"),
			foot ? L(4.5, 16, 19.5, 16, "#c55a11", 1) : L(4.5, 8, 19.5, 8, "#c55a11", 1),
			[10.5, 13].map((y) => /* @__PURE__ */ jsx("g", { children: L(7, foot ? y - 1 : y, 17, foot ? y - 1 : y, INK, 1) }, y))
		] }));
	}
	const HfHeader = (p) => /* @__PURE__ */ jsx(BandPage, _objectSpread2(_objectSpread2({}, p), {}, { foot: false }));
	const HfFooter = (p) => /* @__PURE__ */ jsx(BandPage, _objectSpread2(_objectSpread2({}, p), {}, { foot: true }));
	function HfPageNum(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [Page(4, 2, 16, 20, 3), T([
			4,
			6,
			16,
			12
		], "#", {
			size: 11,
			bold: true,
			color: BLUE
		})] }));
	}
	function HfDateTime(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 4, 15, 14, { fill: PAPER }),
			L(3, 8, 18, 8, INK, 1.2),
			L(7, 2.5, 7, 6, INK, 1.4),
			L(14, 2.5, 14, 6, INK, 1.4),
			/* @__PURE__ */ jsx("circle", {
				cx: 17,
				cy: 17,
				r: 5,
				fill: PAPER,
				stroke: BLUE,
				strokeWidth: 1.3
			}),
			L(17, 17, 17, 14, BLUE, 1.2),
			L(17, 17, 19, 18, BLUE, 1.2)
		] }));
	}
	function HfField(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(2.5, 7, 19, 10, {
			fill: PAPER,
			r: 1
		}), F(5, 10, 14, 4, "#c8c8c8")] }));
	}
	function HfPicture(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 4, 15, 12, { fill: PAPER }),
			P([
				[4, 14],
				[8, 9],
				[11, 12],
				[13, 10],
				[16, 14]
			], {
				color: GREEN,
				closed: false,
				lw: 1.2
			}),
			R(10, 11, 12, 9, {
				fill: "#cfe3f7",
				color: BLUE
			}),
			L(13, 22, 19, 22, INK, 1.2)
		] }));
	}
	const HfGotoHeader = (p) => /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
		Page(5, 2, 14, 20, 3),
		F(6, 3, 9, 4, "#f4b183"),
		L(12, 18, 12, 9.5, BLUE, 1.4),
		P([
			[9.5, 12],
			[12, 9.5],
			[14.5, 12]
		], {
			closed: false,
			color: BLUE,
			lw: 1.4
		})
	] }));
	const HfGotoFooter = (p) => /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
		Page(5, 2, 14, 20, 3),
		F(6, 16.5, 12, 4.5, "#f4b183"),
		L(12, 5, 12, 13.5, BLUE, 1.4),
		P([
			[9.5, 11],
			[12, 13.5],
			[14.5, 11]
		], {
			closed: false,
			color: BLUE,
			lw: 1.4
		})
	] }));
	const HfStep = (_ref13) => {
		let { up } = _ref13, p = _objectWithoutProperties(_ref13, _excluded13);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(4, 3, 16, 18, { fill: PAPER }),
			F(5, up ? 4 : 15, 14, 5, "#f4b183"),
			up ? P([
				[9, 14],
				[12, 11],
				[15, 14]
			], {
				closed: false,
				color: BLUE,
				lw: 1.6
			}) : P([
				[9, 9],
				[12, 12],
				[15, 9]
			], {
				closed: false,
				color: BLUE,
				lw: 1.6
			})
		] }));
	};
	const HfPrev = (p) => /* @__PURE__ */ jsx(HfStep, _objectSpread2(_objectSpread2({}, p), {}, { up: true }));
	const HfNext = (p) => /* @__PURE__ */ jsx(HfStep, _objectSpread2(_objectSpread2({}, p), {}, { up: false }));
	function HfLink(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 3, 12, 8, { fill: PAPER }),
			R(9, 13, 12, 8, { fill: PAPER }),
			L(7, 11, 7, 17, INK, 1.2),
			L(7, 17, 9, 17, INK, 1.2)
		] }));
	}
	function HfClose(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 3, 18, 18, {
				fill: "#c42b1c",
				color: "#c42b1c",
				r: 2
			}),
			L(8, 8, 16, 16, "#fff", 2),
			L(16, 8, 8, 16, "#fff", 2)
		] }));
	}
	const HfPos = (_ref14) => {
		let { foot } = _ref14, p = _objectWithoutProperties(_ref14, _excluded14);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			F(3, foot ? 14 : 4, 18, 6, "#9dc3e6"),
			L(3, foot ? 21 : 3, 21, foot ? 21 : 3, INK, 1.2),
			L(12, foot ? 13 : 11, 12, foot ? 20 : 4, INK, 1),
			P(foot ? [
				[10, 18],
				[12, 20],
				[14, 18]
			] : [
				[10, 6],
				[12, 4],
				[14, 6]
			], {
				closed: false,
				lw: 1
			})
		] }));
	};
	const HfTop = (p) => /* @__PURE__ */ jsx(HfPos, _objectSpread2(_objectSpread2({}, p), {}, { foot: false }));
	const HfBottom = (p) => /* @__PURE__ */ jsx(HfPos, _objectSpread2(_objectSpread2({}, p), {}, { foot: true }));
	function HorizontalRule(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			L(4, 6, 20, 6, INK, 1),
			L(4, 18, 20, 18, INK, 1),
			L(2.5, 12, 21.5, 12, BLUE, 2)
		] }));
	}
	function TitleDate(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(4, 5, 16, 15, { fill: PAPER }),
			L(4, 9.5, 20, 9.5, BLUE, 2),
			L(8, 3, 8, 7, INK, 1.6),
			L(16, 3, 16, 7, INK, 1.6),
			L(7.5, 13.5, 16.5, 13.5, INK, 1),
			L(7.5, 16.5, 13, 16.5, INK, 1)
		] }));
	}
	function ZoomIn(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			C(10, 10, 6.5, INK, 1.6, PAPER),
			L(15, 15, 21, 21, INK, 2),
			L(7, 10, 13, 10, BLUE, 1.6),
			L(10, 7, 10, 13, BLUE, 1.6)
		] }));
	}
	function ZoomOut(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			C(10, 10, 6.5, INK, 1.6, PAPER),
			L(15, 15, 21, 21, INK, 2),
			L(7, 10, 13, 10, BLUE, 1.6)
		] }));
	}
	function FitWidth(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(6, 3, 12, 18, {
				fill: PAPER,
				r: 1,
				lw: 1.2
			}),
			L(2, 12, 22, 12, BLUE, 1.5),
			P([
				[5, 9.5],
				[2, 12],
				[5, 14.5]
			], {
				color: BLUE,
				closed: false
			}),
			P([
				[19, 9.5],
				[22, 12],
				[19, 14.5]
			], {
				color: BLUE,
				closed: false
			})
		] }));
	}
	function SplitDocuments(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[2, 3],
				[8.5, 3],
				[11, 5.5],
				[11, 21],
				[2, 21]
			], {
				fill: PAPER,
				lw: 1.2
			}),
			L(4, 8, 9, 8, BLUE, 1),
			L(4, 10.5, 9, 10.5, BLUE, 1),
			L(4, 13, 9, 13, BLUE, 1),
			L(4, 15.5, 9, 15.5, BLUE, 1),
			L(12, 12, 15, 12, BLUE, 1.4),
			P([
				[14, 10],
				[16.5, 12],
				[14, 14]
			], {
				color: BLUE,
				fill: BLUE
			}),
			[
				2.5,
				9.5,
				16.5
			].map((y) => /* @__PURE__ */ jsx("g", { children: P([
				[17, y],
				[21, y],
				[22.5, y + 1.5],
				[22.5, y + 5.5],
				[17, y + 5.5]
			], {
				fill: PAPER,
				lw: 1.1
			}) }, y))
		] }));
	}
	function DocumentsPanel(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 4, 19, 16, {
				fill: PAPER,
				r: 1.5,
				lw: 1.2
			}),
			L(9, 4, 9, 20, INK, 1.2),
			L(4, 8, 7.5, 8, BLUE, 1.4),
			L(4, 11, 7.5, 11, BLUE, 1.4),
			L(4, 14, 7.5, 14, BLUE, 1.4),
			L(11, 8, 19.5, 8, INK, 1),
			L(11, 10.5, 19.5, 10.5, INK, 1),
			L(11, 13, 17, 13, INK, 1)
		] }));
	}
	function PdfFollow(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2, 4, 8.5, 12, {
				fill: PAPER,
				r: 1,
				lw: 1.2
			}),
			L(4, 7.5, 8.5, 7.5, INK, 1),
			L(4, 10, 8.5, 10, INK, 1),
			L(4, 12.5, 7, 12.5, INK, 1),
			R(13.5, 8, 8.5, 12, {
				fill: PAPER,
				r: 1,
				lw: 1.2
			}),
			R(13.5, 8, 8.5, 3.5, {
				fill: "#d32f2f",
				r: 1,
				lw: 0
			}),
			L(9, 18.5, 13, 18.5, BLUE, 1.5),
			L(6, 16, 6, 18.5, BLUE, 1.5),
			L(6, 18.5, 9, 18.5, BLUE, 1.5),
			P([
				[11, 16.8],
				[13.3, 18.5],
				[11, 20.2]
			], {
				color: BLUE,
				closed: false
			})
		] }));
	}
	function Heading(_ref15) {
		var _level;
		let { arg = "1" } = _ref15, p = _objectWithoutProperties(_ref15, _excluded15);
		const level = Number(arg);
		const size = (_level = {
			1: 14,
			2: 13,
			3: 12
		}[level]) !== null && _level !== void 0 ? _level : 11;
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
			0,
			0,
			24,
			23
		], `H${level}`, {
			size,
			bold: true,
			color: BLUE
		}) }));
	}
	function Paste(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(4, 4.5, 14, 17, {
				fill: "var(--icon-clipboard)",
				r: 1.5
			}),
			R(8, 2.5, 6, 4, {
				fill: PAPER,
				r: 1
			}),
			Page(10, 9, 11, 13, 3),
			L(12, 15, 18, 15, BLUE, 1),
			L(12, 17.5, 16.5, 17.5, BLUE, 1)
		] }));
	}
	function Cut(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			L(8, 3, 15.5, 15, INK, 1.6),
			L(16, 3, 8.5, 15, INK, 1.6),
			C(7, 18, 3, BLUE, 1.6, PAPER),
			C(17, 18, 3, BLUE, 1.6, PAPER)
		] }));
	}
	function Copy(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [Page(8, 2.5, 12, 15, 3), Page(4, 6.5, 12, 15, 3)] }));
	}
	function grid(x = 3, y = 7, w = 14, h = 14) {
		return /* @__PURE__ */ jsxs("g", { children: [
			R(x, y, w, h, {
				fill: PAPER,
				r: .8,
				lw: 1.2
			}),
			L(x, y + h / 2, x + w, y + h / 2, INK, .9),
			L(x + w / 2, y, x + w / 2, y + h, INK, .9)
		] });
	}
	function plus(x, y) {
		return /* @__PURE__ */ jsxs("g", { children: [L(x - 3, y, x + 3, y, BLUE, 1.8), L(x, y - 3, x, y + 3, BLUE, 1.8)] });
	}
	function cross(x, y) {
		return /* @__PURE__ */ jsxs("g", { children: [L(x - 2.8, y - 2.8, x + 2.8, y + 2.8, RED, 1.8), L(x + 2.8, y - 2.8, x - 2.8, y + 2.8, RED, 1.8)] });
	}
	function TableRowAbove(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			grid(3, 9, 18, 12),
			F(3.8, 9.8, 16.4, 5, TINT),
			plus(12, 4.5)
		] }));
	}
	function TableRowBelow(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			grid(3, 3, 18, 12),
			F(3.8, 9.5, 16.4, 4.8, TINT),
			plus(12, 19.5)
		] }));
	}
	function TableColLeft(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			grid(9, 3, 12, 18),
			F(9.8, 3.8, 5, 16.4, TINT),
			plus(4.5, 12)
		] }));
	}
	function TableColRight(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			grid(3, 3, 12, 18),
			F(9.5, 3.8, 4.8, 16.4, TINT),
			plus(19.5, 12)
		] }));
	}
	function TableDeleteRow(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			grid(3, 3, 14, 14),
			F(3.8, 3.8, 12.4, 6.4, "#f6d5d1"),
			cross(19, 19)
		] }));
	}
	function TableDeleteCol(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			grid(3, 3, 14, 14),
			F(3.8, 3.8, 6.4, 12.4, "#f6d5d1"),
			cross(19, 19)
		] }));
	}
	function TableDelete(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [grid(3, 3, 14, 14), cross(19, 19)] }));
	}
	function TableStylePlain(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 4, 18, 16, {
				fill: PAPER,
				r: .5,
				lw: 1.2
			}),
			L(3, 9, 21, 9, INK, 1),
			L(3, 14.5, 21, 14.5, INK, 1),
			L(9, 4, 9, 20, INK, 1),
			L(15, 4, 15, 20, INK, 1)
		] }));
	}
	function TableStyleBooktabs(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			L(3, 4.5, 21, 4.5, INK, 2),
			L(3, 9, 21, 9, INK, 1),
			L(3, 19.5, 21, 19.5, INK, 2),
			[12, 15.5].map((y) => /* @__PURE__ */ jsxs("g", { children: [L(5, y, 10, y, BLUE, 1), L(14, y, 19, y, BLUE, 1)] }, y))
		] }));
	}
	function PictureDelete(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 3.5, 15, 12.5, { fill: PAPER }),
			P([
				[4, 14.5],
				[8.5, 9],
				[12, 12.5],
				[16, 14.5]
			], {
				color: BLUE,
				fill: TINT,
				lw: 1
			}),
			cross(19, 19)
		] }));
	}
	function PictureEdit(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(2.5, 3.5, 15, 12.5, { fill: PAPER }), P([
			[19.5, 9.5],
			[22, 12],
			[13, 21],
			[10, 21.5],
			[10.5, 18.5]
		], {
			color: BLUE,
			fill: TINT,
			lw: 1.3
		})] }));
	}
	function PictureWidth(_ref16) {
		let { arg = "0.5" } = _ref16, p = _objectWithoutProperties(_ref16, _excluded16);
		const w = 18 * Number(arg);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(2, 5, 20, 14, {
			color: "#999",
			r: .5,
			lw: .8
		}), R(12 - w / 2, 8, w, 8, {
			color: BLUE,
			fill: TINT,
			r: .5,
			lw: 1
		})] }));
	}
	function EquationNumbered(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			0,
			15,
			24
		], "π", {
			size: 13,
			color: BLUE,
			family: SERIF
		}), T([
			12,
			0,
			12,
			24
		], "(1)", { size: 7.5 })] }));
	}
	function EquationDelete(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
			0,
			0,
			17,
			22
		], "π", {
			size: 15,
			color: BLUE,
			family: SERIF
		}), cross(19, 19)] }));
	}
	function PageSize(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(6, 2.5, 12, 18, 3.5),
			L(3.5, 3, 3.5, 20.5, BLUE, 1),
			L(8, 22.5, 16, 22.5, BLUE, 1)
		] }));
	}
	function PageMargins(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3.5, 2, 17, 20, {
				fill: PAPER,
				r: .5,
				lw: 1.1
			}),
			L(7, 2, 7, 22, INK, .7),
			L(17, 2, 17, 22, INK, .7),
			L(3.5, 5.5, 20.5, 5.5, INK, .7),
			L(3.5, 18.5, 20.5, 18.5, INK, .7),
			/* @__PURE__ */ jsx("rect", {
				x: 7,
				y: 5.5,
				width: 10,
				height: 13,
				stroke: BLUE,
				strokeWidth: 1.3,
				fill: "none"
			})
		] }));
	}
	function MarginThumb(_ref17) {
		let { arg = "2.54,2.54,2.54,2.54" } = _ref17, p = _objectWithoutProperties(_ref17, _excluded17);
		const mirror = arg.startsWith("m");
		const [t, b, l, r] = arg.replace(/^m/, "").split(",").map(Number);
		const LINE = "#9db8d9";
		const page = (x, y, w, h, left, right, key) => {
			const s = w / 21;
			const xl = x + left * s, xr = x + w - right * s, yt = y + t * s, yb = y + h - b * s;
			return /* @__PURE__ */ jsxs("g", { children: [
				R(x, y, w, h, {
					fill: PAPER,
					r: .3,
					lw: .8
				}),
				L(xl, y, xl, y + h, LINE, .6),
				L(xr, y, xr, y + h, LINE, .6),
				L(x, yt, x + w, yt, LINE, .6),
				L(x, yb, x + w, yb, LINE, .6),
				/* @__PURE__ */ jsx("rect", {
					x: xl,
					y: yt,
					width: xr - xl,
					height: yb - yt,
					fill: "none",
					stroke: BLUE,
					strokeWidth: .9
				})
			] }, key);
		};
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: mirror ? [page(.8, 4.5, 10.8, 15.2, r, l, "l"), page(12.4, 4.5, 10.8, 15.2, l, r, "r")] : page(4.5, 2, 15, 21, l, r, "p") }));
	}
	function PaperThumb(_ref18) {
		let { arg = "8.27x11.69" } = _ref18, p = _objectWithoutProperties(_ref18, _excluded18);
		const [wi, hi] = arg.split("x").map(Number);
		const s = 19 / Math.max(wi, hi);
		const w = wi * s;
		const h = hi * s;
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: Page(12 - w / 2, 12 - h / 2, w, h, 3) }));
	}
	function Orientation(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2, 12, 16, 2.5),
			F(8, 11, 14, 10, "#fff"),
			Page(8, 11, 14, 10, 2.5)
		] }));
	}
	function SpaceIcon(_ref19) {
		let { after } = _ref19, p = _objectWithoutProperties(_ref19, _excluded19);
		const lines = after ? [
			4,
			8.5,
			13
		] : [
			11,
			15.5,
			20
		];
		const [a, b] = after ? [15, 21] : [3, 9];
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			lines.map((v) => /* @__PURE__ */ jsx("g", { children: L(10, v, 21, v, INK, 1.3) }, v)),
			L(5, a, 5, b, BLUE, 1.3),
			P([
				[3, a + 2],
				[5, a],
				[7, a + 2]
			], {
				closed: false,
				lw: 1.3,
				color: BLUE
			}),
			P([
				[3, b - 2],
				[5, b],
				[7, b - 2]
			], {
				closed: false,
				lw: 1.3,
				color: BLUE
			})
		] }));
	}
	const SpaceBefore = (p) => /* @__PURE__ */ jsx(SpaceIcon, _objectSpread2(_objectSpread2({}, p), {}, { after: false }));
	const SpaceAfter = (p) => /* @__PURE__ */ jsx(SpaceIcon, _objectSpread2(_objectSpread2({}, p), {}, { after: true }));
	function PageView(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(5, 2.5, 14, 19),
			T([
				5,
				5,
				14,
				9
			], "Aa", {
				size: 7.5,
				bold: true,
				color: BLUE
			}),
			[15, 17.5].map((y) => /* @__PURE__ */ jsx("g", { children: L(7.5, y, 16.5, y, INK, 1) }, y))
		] }));
	}
	function ContinuousView(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(5, .5, 14, 23, {
				fill: PAPER,
				color: PAPER
			}),
			L(5, .5, 5, 23.5, INK, 1.2),
			L(19, .5, 19, 23.5, INK, 1.2),
			[
				3.5,
				7,
				10.5,
				14,
				17.5,
				21
			].map((y, i) => /* @__PURE__ */ jsx("g", { children: L(7.5, y, i === 2 ? 13 : 16.5, y, i < 3 ? BLUE : INK, 1.1) }, y))
		] }));
	}
	function ConsoleView(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 4, 19, 16, {
				fill: "#1e1e1e",
				r: 1.5
			}),
			P([
				[6, 9],
				[9, 12],
				[6, 15]
			], {
				color: "#7ec27e",
				closed: false
			}),
			L(11, 15, 17, 15, "#d4d4d4", 1.4)
		] }));
	}
	function PdfDetach(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 6, 13, 15, {
				fill: PAPER,
				r: 1
			}),
			R(9, 3, 12.5, 10, {
				color: BLUE,
				fill: TINT,
				r: 1
			}),
			L(13, 11, 19, 5, BLUE, 1.5),
			P([
				[15.5, 5],
				[19, 5],
				[19, 8.5]
			], {
				color: BLUE,
				closed: false
			})
		] }));
	}
	function Theorem(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 3.5, 18, 17, {
				fill: PAPER,
				r: 1.2
			}),
			T([
				5,
				4.5,
				15,
				8
			], "Thm", {
				size: 6.5,
				bold: true,
				color: BLUE,
				align: "left"
			}),
			[14, 17].map((y) => /* @__PURE__ */ jsx("g", { children: L(5.5, y, 18.5, y, INK, 1) }, y))
		] }));
	}
	function MoveBlock(p) {
		const d = !!p.down;
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(9, d ? 3 : 12, 12, 9, {
				fill: TINT,
				color: BLUE,
				r: 1
			}),
			L(5, d ? 4 : 20, 5, d ? 19 : 5, INK, 1.6),
			P(d ? [
				[2, 15.5],
				[5, 19.5],
				[8, 15.5]
			] : [
				[2, 8.5],
				[5, 4.5],
				[8, 8.5]
			], {
				color: INK,
				lw: 1.6
			})
		] }));
	}
	const MoveUp = (p) => /* @__PURE__ */ jsx(MoveBlock, _objectSpread2({}, p));
	const MoveDown = (p) => /* @__PURE__ */ jsx(MoveBlock, _objectSpread2(_objectSpread2({}, p), {}, { down: true }));
	function Callout(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(3, 4, 18, 16, {
				fill: TINT,
				color: BLUE,
				r: 1.5
			}),
			R(3, 4, 18, 4.5, {
				fill: BLUE,
				color: BLUE,
				r: 1.5
			}),
			[13, 16.5].map((y) => /* @__PURE__ */ jsx("g", { children: L(5.5, y, 18.5, y, INK, 1) }, y))
		] }));
	}
	function Caption(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(4, 3, 16, 11, {
				fill: PAPER,
				r: .8
			}),
			P([
				[5.5, 12.5],
				[10, 7.5],
				[13, 10.5],
				[18.5, 12.5]
			], {
				color: BLUE,
				fill: TINT,
				lw: 1
			}),
			L(4, 17.5, 20, 17.5, BLUE, 1.6),
			L(6.5, 20.5, 17.5, 20.5, INK, 1.1)
		] }));
	}
	function miniTable({ rows = 4, cols = 3, x = 2.5, y = 3.5, w = 19, h = 17, lines = "h", header = true, stripes = false }) {
		const rh = h / rows;
		const cw = w / cols;
		const out = [];
		if (header) out.push(F(x, y, w, rh, TINT));
		if (stripes) for (let r = 2; r < rows; r += 2) out.push(F(x, y + r * rh, w, rh, "#e9eef7"));
		if (lines === "h" || lines === "grid" || lines === "book") for (let r = 0; r <= rows; r++) {
			const heavy = lines === "book" && (r === 0 || r === rows);
			if (lines === "book" && r > 1 && r < rows) continue;
			out.push(L(x, y + r * rh, x + w, y + r * rh, INK, heavy ? 1.6 : .9));
		}
		if (lines === "grid") for (let k = 0; k <= cols; k++) out.push(L(x + k * cw, y, x + k * cw, y + h, INK, .9));
		for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) out.push(L(x + k * cw + 1.5, y + r * rh + rh / 2, x + (k + 1) * cw - 1.5, y + r * rh + rh / 2, header && r === 0 ? BLUE : "#9a9a9a", .8));
		return /* @__PURE__ */ jsx("g", { children: out.map((e, i) => /* @__PURE__ */ jsx("g", { children: e }, i)) });
	}
	const TABLE_LINES = {
		"": "h",
		grid: "grid",
		plain: "none",
		booktabs: "book",
		striped: "book"
	};
	function FancyTableIcon(_ref20) {
		let { arg = "banded" } = _ref20, p = _objectWithoutProperties(_ref20, _excluded20);
		const C = "#1F6FB5", x = 2.5, y = 3.5, w = 19, rows = 4, rh = 17 / 4, cols = 3, cw = w / cols;
		const out = [];
		if (arg !== "accent") out.push(F(x, y, w, rh, C));
		if (arg === "banded") for (let r = 2; r < rows; r += 2) out.push(F(x, y + r * rh, w, rh, "#d6e4f3"));
		if (arg === "header") for (let r = 2; r < rows; r++) out.push(L(x, y + r * rh, 21.5, y + r * rh, "#bbbbbb", .7));
		if (arg === "accent") {
			out.push(L(x, y, 21.5, y, C, 1.8));
			out.push(L(x, 7.75, 21.5, 7.75, C, .9));
		}
		out.push(L(x, 20.5, 21.5, 20.5, C, 1.6));
		for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) out.push(L(x + k * cw + 1.5, y + r * rh + rh / 2, x + (k + 1) * cw - 1.5, y + r * rh + rh / 2, r === 0 ? arg === "accent" ? C : "#ffffff" : "#9a9a9a", .9));
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: /* @__PURE__ */ jsx("g", { children: out.map((e, i) => /* @__PURE__ */ jsx("g", { children: e }, i)) }) }));
	}
	function TableStyleIcon(_ref21) {
		var _TABLE_LINES$arg;
		let { arg = "" } = _ref21;
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, _objectWithoutProperties(_ref21, _excluded21)), {}, { children: miniTable({
			lines: (_TABLE_LINES$arg = TABLE_LINES[arg]) !== null && _TABLE_LINES$arg !== void 0 ? _TABLE_LINES$arg : "h",
			stripes: arg === "striped"
		}) }));
	}
	function TableMerge(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 5, 19, 14, {
				fill: PAPER,
				r: .6,
				lw: 1.2
			}),
			P([
				[5, 12],
				[8, 9.5],
				[8, 14.5]
			], {
				color: BLUE,
				fill: BLUE,
				lw: 1
			}),
			P([
				[19, 12],
				[16, 9.5],
				[16, 14.5]
			], {
				color: BLUE,
				fill: BLUE,
				lw: 1
			}),
			L(8, 12, 16, 12, BLUE, 1.4)
		] }));
	}
	function TableSplit(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 5, 19, 14, {
				fill: PAPER,
				r: .6,
				lw: 1.2
			}),
			L(12, 5, 12, 19, INK, 1.2),
			P([
				[4.5, 12],
				[8, 9.5],
				[8, 14.5]
			], {
				color: BLUE,
				fill: BLUE,
				lw: 1
			}),
			P([
				[19.5, 12],
				[16, 9.5],
				[16, 14.5]
			], {
				color: BLUE,
				fill: BLUE,
				lw: 1
			})
		] }));
	}
	function SortIcon(_ref22) {
		let { arg = "" } = _ref22, p = _objectWithoutProperties(_ref22, _excluded22);
		const [top, bottom] = arg === "desc" ? ["Z", "A"] : ["A", "Z"];
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				2,
				1,
				10,
				11
			], top, {
				size: 9,
				bold: true,
				color: BLUE
			}),
			T([
				2,
				12,
				10,
				11
			], bottom, {
				size: 9,
				bold: true
			}),
			L(16, 4, 16, 20),
			P([
				[12.5, 16.5],
				[16, 20.5],
				[19.5, 16.5]
			], { closed: false })
		] }));
	}
	function ShadingIcon(_ref23) {
		let { arg = "#ffeb3b" } = _ref23, p = _objectWithoutProperties(_ref23, _excluded23);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[9, 3],
				[19, 13],
				[12, 20],
				[2, 10]
			], {
				fill: PAPER,
				lw: 1.3
			}),
			/* @__PURE__ */ jsx("ellipse", {
				cx: 20,
				cy: 17,
				rx: 2,
				ry: 2.5,
				fill: "#3aa0ff"
			}),
			F(2, 21, 20, 2.5, arg)
		] }));
	}
	function HeaderRow(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: miniTable({
			rows: 4,
			cols: 3
		}) }));
	}
	function RepeatHeader(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [miniTable({
			rows: 2,
			cols: 3,
			x: 2.5,
			y: 2,
			w: 19,
			h: 8
		}), miniTable({
			rows: 2,
			cols: 3,
			x: 2.5,
			y: 13.5,
			w: 19,
			h: 8
		})] }));
	}
	function HelpIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [C(12, 12, 9, BLUE, 1.6, PAPER), T([
			3,
			3,
			18,
			18
		], "?", {
			size: 13,
			bold: true,
			color: BLUE
		})] }));
	}
	function SettingsIcon(p) {
		const teeth = [];
		for (let i = 0; i < 8; i++) {
			const a = i * Math.PI / 4;
			const [c, s] = [Math.cos(a), Math.sin(a)];
			teeth.push(`M${12 + 6.2 * c - 1.4 * s} ${12 + 6.2 * s + 1.4 * c}L${12 + 9 * c - 1.2 * s} ${12 + 9 * s + 1.2 * c}L${12 + 9 * c + 1.2 * s} ${12 + 9 * s - 1.2 * c}L${12 + 6.2 * c + 1.4 * s} ${12 + 6.2 * s - 1.4 * c}Z`);
		}
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: teeth.join(""),
				fill: BLUE
			}),
			C(12, 12, 6.6, BLUE, 1.6, PAPER),
			C(12, 12, 2.4, BLUE, 1.4, PAPER)
		] }));
	}
	function KeyboardIcon(p) {
		const keys = [];
		for (const y of [9.5, 12.5]) for (let x = 5; x < 20; x += 3) keys.push([x, y]);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2, 6, 20, 12, {
				fill: PAPER,
				r: 2
			}),
			keys.map(([x, y]) => /* @__PURE__ */ jsx("g", { children: F(x - .9, y - .9, 1.8, 1.8, INK) }, `${x}-${y}`)),
			L(8, 15.5, 16, 15.5, BLUE, 1.6)
		] }));
	}
	function WelcomeIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[3, 11.5],
				[12, 3.5],
				[21, 11.5]
			], {
				closed: false,
				lw: 1.6
			}),
			P([
				[5.5, 10],
				[5.5, 20.5],
				[18.5, 20.5],
				[18.5, 10]
			], { closed: false }),
			R(10, 14, 4, 6.5, {
				color: BLUE,
				fill: TINT,
				r: .5,
				lw: 1.2
			})
		] }));
	}
	function UpdateIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Arc(12, 12, 8, 100, 300, BLUE, 1.8),
			L(12, 7.5, 12, 15.5, INK, 1.6),
			P([
				[9, 12.5],
				[12, 15.5],
				[15, 12.5]
			], {
				closed: false,
				lw: 1.6
			})
		] }));
	}
	function AboutIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			C(12, 12, 9, INK, 1.5, PAPER),
			D(12, 7.5, 1.3, BLUE),
			L(12, 11, 12, 17, BLUE, 2)
		] }));
	}
	let measureCtx = null;
	function textWidth(font, s) {
		if (!measureCtx) measureCtx = document.createElement("canvas").getContext("2d");
		if (!measureCtx) return s.length * 7;
		measureCtx.font = font;
		return measureCtx.measureText(s).width;
	}
	const STYLE_LOOK = {
		0: [
			SERIF,
			11,
			false,
			false,
			"fg"
		],
		[-1]: [
			SERIF,
			14,
			false,
			false,
			"fg"
		],
		[-2]: [
			SERIF,
			10,
			false,
			true,
			"fg"
		],
		[-7]: [
			SERIF,
			9,
			false,
			true,
			"muted"
		],
		[-8]: [
			SERIF,
			9,
			false,
			false,
			"muted"
		],
		[-3]: [
			SERIF,
			10,
			true,
			false,
			"fg"
		],
		[-4]: [
			SERIF,
			9,
			false,
			true,
			"fg"
		],
		[-6]: [
			"Helvetica, Arial, sans-serif",
			12,
			true,
			false,
			"accent"
		],
		[-5]: [
			SERIF,
			16,
			true,
			false,
			"accent"
		],
		1: [
			SERIF,
			15,
			true,
			false,
			"accent"
		],
		2: [
			SERIF,
			13,
			true,
			false,
			"accent"
		],
		3: [
			SERIF,
			12,
			true,
			false,
			"accent"
		],
		4: [
			SERIF,
			11,
			true,
			true,
			"accent"
		],
		5: [
			SERIF,
			10,
			false,
			true,
			"accent"
		]
	};
	const UI_FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif";
	function elide(s, font, max) {
		if (textWidth(font, s) <= max) return s;
		let t = s;
		while (t.length > 1 && textWidth(font, t + "…") > max) t = t.slice(0, -1);
		return t + "…";
	}
	function StyleTile({ arg = "0|Normal", size, width = size !== null && size !== void 0 ? size : 70, height = size ? Math.round(size * 4 / 7) : 40 }) {
		var _STYLE_LOOK$level;
		const [lv, name] = arg.split("|");
		const level = Number(lv);
		const [family, pt, bold, italic, tone] = (_STYLE_LOOK$level = STYLE_LOOK[level]) !== null && _STYLE_LOOK$level !== void 0 ? _STYLE_LOOK$level : STYLE_LOOK[0];
		const color = {
			fg: FG,
			accent: BLUE,
			muted: "var(--icon-muted)"
		}[tone];
		const w = width;
		const h = height;
		let px = pt + 2;
		const font = (n) => `${italic ? "italic " : ""}${bold ? "bold " : ""}${n}px ${family}`;
		while (textWidth(font(px), "AaBbCc") > w - 6 && px > 8) px -= 1;
		const label = elide(name, `10px ${UI_FONT}`, w - 2);
		return /* @__PURE__ */ jsxs("svg", {
			className: "kicon",
			width: w,
			height: h,
			viewBox: `0 0 ${w} ${h}`,
			"aria-hidden": "true",
			children: [
				/* @__PURE__ */ jsx("text", {
					x: w / 2,
					y: (h - 15) / 2,
					textAnchor: "middle",
					dominantBaseline: "central",
					fontFamily: family,
					fontSize: px,
					fontWeight: bold ? 700 : 400,
					fontStyle: italic ? "italic" : "normal",
					fill: color,
					children: "AaBbCc"
				}),
				(level === 1 || level === -5) && /* @__PURE__ */ jsx("line", {
					x1: 8,
					y1: h - 17.5,
					x2: w - 8,
					y2: h - 17.5,
					stroke: color,
					strokeWidth: 1
				}),
				/* @__PURE__ */ jsx("text", {
					x: w / 2,
					y: h - 7,
					textAnchor: "middle",
					dominantBaseline: "central",
					fontFamily: UI_FONT,
					fontSize: 10,
					fill: FG,
					children: label
				})
			]
		});
	}
	function NumberedHeadingTile({ width = 70, height = 40 }) {
		const w = width;
		const h = height;
		return /* @__PURE__ */ jsxs("svg", {
			className: "kicon",
			width: w,
			height: h,
			viewBox: `0 0 ${w} ${h}`,
			"aria-hidden": "true",
			children: [/* @__PURE__ */ jsx("text", {
				x: w / 2,
				y: (h - 15) / 2,
				textAnchor: "middle",
				dominantBaseline: "central",
				fontFamily: SERIF,
				fontSize: 13,
				fontWeight: 700,
				fill: ACCENT,
				children: "1.2 Aa"
			}), /* @__PURE__ */ jsx("text", {
				x: w / 2,
				y: h - 7,
				textAnchor: "middle",
				dominantBaseline: "central",
				fontFamily: UI_FONT,
				fontSize: 10,
				fill: FG,
				children: "Numbered"
			})]
		});
	}
	const TWO_COL = /* @__PURE__ */ new Set([
		"ieeetran",
		"ieeeconf",
		"revtex4-2",
		"acmart",
		"mnras",
		"sn-jnl",
		"elsarticle",
		"achemso"
	]);
	const BOOKISH = /* @__PURE__ */ new Set([
		"book",
		"report",
		"memoir",
		"scrbook",
		"scrreprt",
		"amsbook",
		"elegantbook",
		"mimosis",
		"hepthesis",
		"suftesi",
		"toptesi",
		"disser",
		"extreport",
		"octavo"
	]);
	function GalleryIcon({ arg = "articles", size, width = size ? Math.round(size * 52 / 66) : 52, height = size !== null && size !== void 0 ? size : 66 }) {
		const ink = "var(--thumb-ink)";
		const t = (x1, y1, x2, y2, c = ink, w = 1.2) => /* @__PURE__ */ jsx("line", {
			x1,
			y1,
			x2,
			y2,
			stroke: c,
			strokeWidth: w,
			strokeLinecap: "round"
		});
		const page = (x = 6, y = 3, w = 40, h = 60) => /* @__PURE__ */ jsx("rect", {
			x,
			y,
			width: w,
			height: h,
			rx: 1.5,
			fill: PAPER,
			stroke: INK,
			strokeWidth: 1.6
		});
		const text = (x, y, w, n, step = 4) => Array.from({ length: n }, (_, k) => t(x, y + k * step, x + (k === n - 1 ? w * .6 : w), y + k * step));
		let body;
		switch (arg) {
			case "boxes_elements":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					page(),
					/* @__PURE__ */ jsx("rect", {
						x: 11,
						y: 9,
						width: 30,
						height: 14,
						rx: 1.5,
						fill: TINT,
						stroke: BLUE,
						strokeWidth: 1.4
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 11,
						y: 9,
						width: 30,
						height: 4,
						fill: BLUE
					}),
					text(14, 17, 24, 2),
					/* @__PURE__ */ jsx("rect", {
						x: 11,
						y: 28,
						width: 30,
						height: 12,
						rx: 1.5,
						fill: "#fdecea",
						stroke: RED,
						strokeWidth: 1.4
					}),
					text(14, 32, 24, 2),
					/* @__PURE__ */ jsx("rect", {
						x: 11,
						y: 45,
						width: 30,
						height: 4,
						rx: 2,
						fill: "none",
						stroke: GREEN,
						strokeWidth: 1.2
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 11,
						y: 45,
						width: 19,
						height: 4,
						rx: 2,
						fill: GREEN
					}),
					text(11, 55, 30, 2)
				] });
				break;
			case "articles":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					page(),
					t(16, 10, 36, 10, INK, 2.2),
					t(20, 14, 32, 14),
					text(11, 21, 13, 9),
					text(28, 21, 13, 9)
				] });
				break;
			case "journals":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					page(),
					/* @__PURE__ */ jsx("rect", {
						x: 6,
						y: 3,
						width: 40,
						height: 9,
						fill: BLUE
					}),
					/* @__PURE__ */ jsx("text", {
						x: 26,
						y: 10,
						textAnchor: "middle",
						fontFamily: SERIF,
						fontStyle: "italic",
						fontWeight: 700,
						fontSize: 7,
						fill: "#fff",
						children: "Journal"
					}),
					t(13, 17, 39, 17, INK, 1.8),
					/* @__PURE__ */ jsx("rect", {
						x: 11,
						y: 21,
						width: 30,
						height: 8,
						fill: TINT,
						stroke: "none"
					}),
					text(13, 23.5, 26, 2, 3),
					text(11, 34, 13, 7),
					text(28, 34, 13, 7)
				] });
				break;
			case "theses_books":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					/* @__PURE__ */ jsx("path", {
						d: "M10 8 h30 a2 2 0 0 1 2 2 v46 a2 2 0 0 1 -2 2 h-30 z",
						fill: BLUE,
						stroke: INK,
						strokeWidth: 1.6
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 7,
						y: 8,
						width: 6,
						height: 50,
						rx: 1.5,
						fill: INK
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 13,
						y: 58,
						width: 29,
						height: 4,
						fill: PAPER,
						stroke: INK,
						strokeWidth: 1.2
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 17,
						y: 18,
						width: 21,
						height: 13,
						fill: PAPER,
						stroke: "none"
					}),
					t(20, 22, 35, 22, INK, 1.6),
					t(22, 27, 33, 27),
					t(18, 44, 37, 44, "#fff", 1.2),
					t(21, 48, 34, 48, "#fff", 1.2)
				] });
				break;
			case "lecturers":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					page(),
					/* @__PURE__ */ jsx("path", {
						d: "M10 22 L25 14 L40 22 L25 30 Z",
						fill: INK
					}),
					/* @__PURE__ */ jsx("path", {
						d: "M16 25 L16 33 C21 37 29 37 34 33 L34 25 L25 30 Z",
						fill: INK
					}),
					t(38, 22, 38, 33, BLUE, 1.6),
					/* @__PURE__ */ jsx("circle", {
						cx: 38,
						cy: 34,
						r: 1.6,
						fill: BLUE
					}),
					t(12, 44, 38, 44),
					t(12, 49, 32, 49)
				] });
				break;
			case "teachers":
			case "teaching":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					page(),
					t(14, 10, 38, 10, INK, 2),
					[
						0,
						1,
						2
					].map((k) => /* @__PURE__ */ jsxs("g", { children: [
						/* @__PURE__ */ jsxs("text", {
							x: 10,
							y: 23 + k * 14,
							fontFamily: SANS,
							fontWeight: 700,
							fontSize: 6,
							fill: INK,
							children: [k + 1, "."]
						}),
						t(16, 21 + k * 14, 40, 21 + k * 14),
						t(16, 25 + k * 14, 32, 25 + k * 14)
					] }, k)),
					/* @__PURE__ */ jsx("path", {
						d: "M30 50 l4 5 l9 -12",
						fill: "none",
						stroke: RED,
						strokeWidth: 2.6,
						strokeLinecap: "round",
						strokeLinejoin: "round"
					})
				] });
				break;
			case "science":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					/* @__PURE__ */ jsx("path", {
						d: "M20 6 h12 M22 6 v18 l-12 26 a4 4 0 0 0 3.6 6 h24.8 a4 4 0 0 0 3.6 -6 l-12 -26 v-18",
						fill: PAPER,
						stroke: INK,
						strokeWidth: 1.8,
						strokeLinejoin: "round"
					}),
					/* @__PURE__ */ jsx("path", {
						d: "M14.5 40 h23 l5.6 12 a2.4 2.4 0 0 1 -2.2 3.4 h-29.8 a2.4 2.4 0 0 1 -2.2 -3.4 z",
						fill: GREEN,
						opacity: .85
					}),
					/* @__PURE__ */ jsx("circle", {
						cx: 22,
						cy: 47,
						r: 1.8,
						fill: "#fff"
					}),
					/* @__PURE__ */ jsx("circle", {
						cx: 29,
						cy: 51,
						r: 1.3,
						fill: "#fff"
					}),
					/* @__PURE__ */ jsx("circle", {
						cx: 33,
						cy: 45,
						r: 1.1,
						fill: "#fff"
					}),
					t(24, 15, 28, 15),
					t(24, 20, 28, 20)
				] });
				break;
			case "letters_cv":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					/* @__PURE__ */ jsx("rect", {
						x: 4,
						y: 18,
						width: 44,
						height: 30,
						rx: 2,
						fill: PAPER,
						stroke: INK,
						strokeWidth: 1.8
					}),
					/* @__PURE__ */ jsx("path", {
						d: "M5 19.5 L26 36 L47 19.5",
						fill: "none",
						stroke: INK,
						strokeWidth: 1.6,
						strokeLinejoin: "round"
					}),
					/* @__PURE__ */ jsx("path", {
						d: "M5 46.5 L20 32 M47 46.5 L32 32",
						stroke: INK,
						strokeWidth: 1.2
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 37,
						y: 22,
						width: 7,
						height: 8,
						fill: RED
					})
				] });
				break;
			case "slides_posters":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					t(26, 10, 26, 14, INK, 1.6),
					/* @__PURE__ */ jsx("rect", {
						x: 3,
						y: 14,
						width: 46,
						height: 30,
						rx: 1.5,
						fill: PAPER,
						stroke: INK,
						strokeWidth: 1.8
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 3,
						y: 14,
						width: 46,
						height: 6,
						fill: BLUE
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 9,
						y: 26,
						width: 14,
						height: 12,
						fill: TINT,
						stroke: BLUE,
						strokeWidth: 1
					}),
					text(27, 27, 17, 3, 4),
					t(26, 44, 18, 60, INK, 1.8),
					t(26, 44, 34, 60, INK, 1.8)
				] });
				break;
			case "planning":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					/* @__PURE__ */ jsx("rect", {
						x: 4,
						y: 10,
						width: 44,
						height: 46,
						rx: 2,
						fill: PAPER,
						stroke: INK,
						strokeWidth: 1.8
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 4,
						y: 10,
						width: 44,
						height: 10,
						fill: RED
					}),
					t(14, 6, 14, 14, INK, 2.4),
					t(38, 6, 38, 14, INK, 2.4),
					[
						0,
						1,
						2,
						3
					].map((r) => [
						0,
						1,
						2,
						3,
						4
					].map((c) => /* @__PURE__ */ jsx("rect", {
						x: 8 + c * 8,
						y: 24 + r * 7.5,
						width: 5,
						height: 4.5,
						fill: r === 1 && c === 2 ? BLUE : TINT
					}, `${r}${c}`)))
				] });
				break;
			case "mine":
				body = /* @__PURE__ */ jsxs(Fragment, { children: [
					page(),
					text(11, 12, 30, 4),
					/* @__PURE__ */ jsx("path", {
						d: "M26 31 l3.5 7.2 7.9 1.1 -5.7 5.6 1.4 7.9 -7.1 -3.8 -7.1 3.8 1.4 -7.9 -5.7 -5.6 7.9 -1.1 z",
						fill: "#f2b01e",
						stroke: INK,
						strokeWidth: 1.2,
						strokeLinejoin: "round"
					})
				] });
				break;
			default: body = /* @__PURE__ */ jsxs(Fragment, { children: [page(), text(11, 10, 30, 12)] });
		}
		return /* @__PURE__ */ jsx("svg", {
			className: "kicon",
			width,
			height,
			viewBox: "0 0 52 66",
			"aria-hidden": "true",
			children: body
		});
	}
	function SaveTemplateIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M5 2.5 h10 l4 4 v15 h-14 z",
				fill: PAPER,
				stroke: INK,
				strokeWidth: 1.5,
				strokeLinejoin: "round"
			}),
			L(8, 7, 13, 7, INK, 1),
			L(8, 9.5, 15, 9.5, INK, 1),
			/* @__PURE__ */ jsx("path", {
				d: "M12 11.5 l1.6 3.3 3.6 .5 -2.6 2.5 .6 3.6 -3.2 -1.7 -3.2 1.7 .6 -3.6 -2.6 -2.5 3.6 -.5 z",
				fill: "#f2b01e",
				stroke: INK,
				strokeWidth: .9,
				strokeLinejoin: "round"
			})
		] }));
	}
	function TourIcon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("circle", {
				cx: 12,
				cy: 12,
				r: 9.5,
				fill: PAPER,
				stroke: INK,
				strokeWidth: 1.5
			}),
			/* @__PURE__ */ jsx("polygon", {
				points: "12,4.5 14.6,12 12,19.5 9.4,12",
				fill: "none",
				stroke: "none"
			}),
			/* @__PURE__ */ jsx("polygon", {
				points: "15.8,8.2 13.2,13.2 8.2,15.8 10.8,10.8",
				fill: TINT,
				stroke: INK,
				strokeWidth: 1,
				strokeLinejoin: "round"
			}),
			/* @__PURE__ */ jsx("polygon", {
				points: "15.8,8.2 13.2,13.2 10.8,10.8",
				fill: RED
			}),
			/* @__PURE__ */ jsx("circle", {
				cx: 12,
				cy: 12,
				r: 1.1,
				fill: INK
			}),
			L(12, 2.5, 12, 4.2, INK, 1.2),
			L(12, 19.8, 12, 21.5, INK, 1.2),
			L(2.5, 12, 4.2, 12, INK, 1.2),
			L(19.8, 12, 21.5, 12, INK, 1.2)
		] }));
	}
	function ClassThumbnail({ arg = "article", size, width = size ? Math.round(size * 52 / 66) : 52, height = size !== null && size !== void 0 ? size : 66 }) {
		const c = arg.toLowerCase();
		const w = 52;
		const h = 66;
		const ink = "var(--thumb-ink)";
		const acc = ACCENT;
		let page = {
			x: 4,
			y: 2,
			w: 44,
			h: 62
		};
		if (c === "beamer") page = {
			x: 2,
			y: h / 2 - 18,
			w: 48,
			h: 36
		};
		else if (c === "standalone") page = {
			x: 10,
			y: h / 2 - 12,
			w: 32,
			h: 24
		};
		const x0 = page.x + 4;
		const y0 = page.y + 4;
		const pw = page.w - 8;
		const out = [];
		const lines = (x, y, width, n, step = 3.2, last = .6) => {
			for (let k = 0; k < n; k++) {
				const ww = width * (k === n - 1 ? last : 1);
				out.push(/* @__PURE__ */ jsx("line", {
					x1: x,
					y1: y + k * step,
					x2: x + ww,
					y2: y + k * step,
					stroke: ink,
					strokeWidth: 1
				}));
			}
		};
		const bar = (x, y, width, height, color) => out.push(/* @__PURE__ */ jsx("rect", {
			x,
			y,
			width,
			height,
			fill: color
		}));
		if (c === "beamer") {
			bar(page.x, page.y, page.w, 7, acc);
			for (let k = 0; k < 3; k++) {
				const yy = page.y + 12 + k * 5;
				out.push(/* @__PURE__ */ jsx("circle", {
					cx: x0 + 1,
					cy: yy,
					r: .8,
					stroke: ink,
					fill: "none"
				}));
				out.push(/* @__PURE__ */ jsx("line", {
					x1: x0 + 4,
					y1: yy,
					x2: x0 + pw * .8,
					y2: yy,
					stroke: ink,
					strokeWidth: 1
				}));
			}
		} else if (c === "letter" || c === "scrlttr2" || c === "akletter") {
			lines(x0 + pw * .55, y0, pw * .45, 3, 3.2, 1);
			lines(x0, y0 + 13, pw * .4, 3, 3.2, 1);
			lines(x0, y0 + 26, pw, 8);
		} else if (c === "moderncv" || c === "europasscv" || c === "curve") {
			bar(x0, y0, pw * .6, 4, acc);
			for (let k = 0; k < 4; k++) {
				const yy = y0 + 10 + k * 12;
				bar(x0, yy, pw * .25, 2, acc);
				lines(x0 + pw * .32, yy + 1, pw * .68, 3, 3.2, .8);
			}
		} else if (c === "tikzposter" || c === "a0poster") {
			bar(page.x, page.y, page.w, 9, acc);
			const half = (pw - 2) / 2;
			for (let col = 0; col < 2; col++) for (let row = 0; row < 2; row++) out.push(/* @__PURE__ */ jsx("rect", {
				x: x0 + col * (half + 2),
				y: y0 + 9 + row * 24,
				width: half,
				height: 21,
				stroke: acc,
				strokeWidth: .8,
				fill: "none"
			}));
		} else if (c === "standalone") {
			const cx = page.x + page.w / 2;
			const cy = page.y + page.h / 2;
			out.push(/* @__PURE__ */ jsx("circle", {
				cx: cx - 4,
				cy,
				r: 5,
				stroke: acc,
				strokeWidth: 1.2,
				fill: "none"
			}));
			out.push(/* @__PURE__ */ jsx("rect", {
				x: cx + 1,
				y: cy - 4,
				width: 8,
				height: 8,
				stroke: acc,
				strokeWidth: 1.2,
				fill: "none"
			}));
		} else if (c.startsWith("tufte")) {
			bar(x0, y0, pw * .6, 3, ink);
			lines(x0, y0 + 9, pw * .65, 12);
			for (const k of [
				0,
				1,
				3
			]) {
				const yy = y0 + 10 + k * 8;
				out.push(/* @__PURE__ */ jsx("line", {
					x1: x0 + pw * .75,
					y1: yy,
					x2: x0 + pw,
					y2: yy,
					stroke: ink,
					strokeWidth: .6
				}));
				out.push(/* @__PURE__ */ jsx("line", {
					x1: x0 + pw * .75,
					y1: yy + 2,
					x2: x0 + pw * .92,
					y2: yy + 2,
					stroke: ink,
					strokeWidth: .6
				}));
			}
		} else if (BOOKISH.has(c)) {
			out.push(/* @__PURE__ */ jsx("text", {
				x: x0,
				y: y0 + 10,
				fontFamily: SERIF,
				fontSize: 7,
				fontWeight: 700,
				fill: acc,
				children: "Chapter 1"
			}));
			bar(x0, y0 + 14, pw, .8, acc);
			lines(x0, y0 + 21, pw, 10);
		} else if (c === "exam") for (let k = 0; k < 4; k++) {
			const yy = y0 + 4 + k * 13;
			out.push(/* @__PURE__ */ jsx("text", {
				x: x0,
				y: yy + 2,
				fontFamily: UI_FONT,
				fontSize: 5,
				fontWeight: 700,
				fill: acc,
				children: `${k + 1}.`
			}));
			lines(x0 + 6, yy, pw - 6, 3, 3.2, .5);
		}
		else {
			bar(x0 + pw * .15, y0, pw * .7, 3, ink);
			lines(x0 + pw * .3, y0 + 6, pw * .4, 1, 3.2, 1);
			if (TWO_COL.has(c)) {
				const col = (pw - 3) / 2;
				lines(x0, y0 + 13, col, 12);
				lines(x0 + col + 3, y0 + 13, col, 12);
			} else {
				lines(x0 + pw * .1, y0 + 12, pw * .8, 2, 3.2, 1);
				bar(x0, y0 + 21, pw * .4, 1.8, acc);
				lines(x0, y0 + 26, pw, 9);
			}
		}
		return /* @__PURE__ */ jsxs("svg", {
			className: "kicon",
			width,
			height,
			viewBox: `0 0 ${w} ${h}`,
			"aria-hidden": "true",
			children: [/* @__PURE__ */ jsx("rect", {
				x: page.x,
				y: page.y,
				width: page.w,
				height: page.h,
				stroke: "#999",
				strokeWidth: .8,
				fill: "var(--thumb-paper)"
			}), out.map((e, i) => /* @__PURE__ */ jsx("g", { children: e }, i))]
		});
	}
	function ColorSwatch({ arg = "#ffeb3b", size = 16 }) {
		const none = arg === "none";
		const s = size;
		return /* @__PURE__ */ jsxs("svg", {
			className: "kicon",
			width: s,
			height: s,
			viewBox: `0 0 ${s} ${s}`,
			"aria-hidden": "true",
			children: [/* @__PURE__ */ jsx("rect", {
				x: 1,
				y: 1,
				width: s - 2,
				height: s - 2,
				rx: 3,
				ry: 3,
				stroke: "#777",
				strokeWidth: 1,
				fill: none ? "#ffffff" : arg
			}), none && /* @__PURE__ */ jsx("line", {
				x1: 3,
				y1: s - 3,
				x2: s - 3,
				y2: 3,
				stroke: "#d8000c",
				strokeWidth: 1.6
			})]
		});
	}
	function AppIcon({ size = 24 }) {
		const sz = 100;
		const m = sz * .06;
		const radius = sz * .22;
		const w = 88;
		const h = w;
		const px = 26.24;
		const py = 45.6;
		return /* @__PURE__ */ jsxs("svg", {
			className: "kicon",
			width: size,
			height: size,
			viewBox: "0 0 100 100",
			"aria-hidden": "true",
			children: [
				/* @__PURE__ */ jsx("rect", {
					x: m,
					y: m,
					width: w,
					height: h,
					rx: radius,
					fill: "#1a6dd8",
					stroke: "#155bb5",
					strokeWidth: 2
				}),
				/* @__PURE__ */ jsx("text", {
					x: 50,
					y: 24.92,
					textAnchor: "middle",
					dominantBaseline: "central",
					fontFamily: SANS,
					fontWeight: 700,
					fontSize: 27,
					fill: "#ffffff",
					children: "kTeX"
				}),
				/* @__PURE__ */ jsx("path", {
					d: `M${px},${py} L63.305600000000005,${py} L73.76,56.0544
        L73.76,87.84 L${px},87.84 Z`,
					fill: "#ffffff",
					stroke: "#cfd6e0",
					strokeWidth: 1.2
				}),
				/* @__PURE__ */ jsx("path", {
					d: `M63.305600000000005,${py} L63.305600000000005,56.0544
        L73.76,56.0544`,
					fill: "none",
					stroke: "#cfd6e0",
					strokeWidth: 1.2
				}),
				/* @__PURE__ */ jsxs("text", {
					x: 50,
					y: 71.7888,
					textAnchor: "middle",
					dominantBaseline: "central",
					fontFamily: "'Times New Roman', serif",
					fontSize: 11,
					fill: "#1a1a1a",
					children: [
						"L",
						/* @__PURE__ */ jsx("tspan", {
							dx: -3,
							dy: -3,
							fontSize: 8,
							children: "A"
						}),
						/* @__PURE__ */ jsx("tspan", {
							dx: -1,
							dy: 3,
							children: "T"
						}),
						/* @__PURE__ */ jsx("tspan", {
							dx: -1.5,
							dy: 2.5,
							children: "E"
						}),
						/* @__PURE__ */ jsx("tspan", {
							dx: -.5,
							dy: -2.5,
							children: "X"
						})
					]
				})
			]
		});
	}
	function Eq(_ref24) {
		let { children } = _ref24;
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, _objectWithoutProperties(_ref24, _excluded24)), {}, { children }));
	}
	const pt = (n) => n * 4 / 3;
	const MATH = "'Cambria Math', 'STIX Two Math', 'Latin Modern Math', serif";
	function EqFractions(p) {
		return /* @__PURE__ */ jsxs(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				4,
				2,
				16,
				10
			], "a+b", {
				size: pt(7),
				italic: true,
				family: MATH,
				color: FG
			}),
			L(5, 12, 19, 12, FG, 1.4),
			T([
				4,
				12,
				16,
				10
			], "c", {
				size: pt(7),
				italic: true,
				family: MATH,
				color: FG
			})
		] }));
	}
	function EqSums(p) {
		return /* @__PURE__ */ jsx(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
			0,
			0,
			24,
			24
		], "Σ", {
			size: pt(16),
			family: MATH,
			color: ACCENT
		}) }));
	}
	function EqIntegrals(p) {
		return /* @__PURE__ */ jsx(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
			0,
			-1,
			24,
			24
		], "∫", {
			size: pt(18),
			family: MATH,
			color: ACCENT
		}) }));
	}
	function EqScripts(p) {
		return /* @__PURE__ */ jsxs(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				2,
				4,
				14,
				16
			], "x", {
				size: pt(12),
				italic: true,
				family: MATH,
				color: FG
			}),
			T([
				13,
				2,
				10,
				10
			], "2", {
				size: pt(7),
				italic: true,
				family: MATH,
				color: ACCENT,
				align: "left"
			}),
			T([
				13,
				12,
				10,
				10
			], "i", {
				size: pt(7),
				italic: true,
				family: MATH,
				color: ACCENT,
				align: "left"
			})
		] }));
	}
	function EqDerivatives(p) {
		return /* @__PURE__ */ jsxs(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				2,
				2,
				20,
				10
			], "dy", {
				size: pt(8),
				italic: true,
				family: MATH,
				color: FG
			}),
			L(5, 12, 19, 12, FG, 1.2),
			T([
				2,
				12,
				20,
				10
			], "dx", {
				size: pt(8),
				italic: true,
				family: MATH,
				color: FG
			})
		] }));
	}
	function EqGreek(p) {
		return /* @__PURE__ */ jsx(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
			-2,
			0,
			24,
			24
		], "αβ", {
			size: pt(11),
			italic: true,
			family: MATH,
			color: ACCENT
		}) }));
	}
	function EqVectors(p) {
		return /* @__PURE__ */ jsxs(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			L(6, 7, 18, 7, ACCENT, 1.4),
			L(15, 4, 18, 7, ACCENT, 1.4),
			L(15, 10, 18, 7, ACCENT, 1.4),
			T([
				0,
				6,
				24,
				16
			], "x", {
				size: pt(11),
				italic: true,
				family: MATH,
				color: FG
			})
		] }));
	}
	function EqBrackets(p) {
		return /* @__PURE__ */ jsxs(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
			d: arcPath(8, 12, 4, 9, 110, 140),
			stroke: ACCENT,
			strokeWidth: 1.6,
			fill: "none"
		}), /* @__PURE__ */ jsx("path", {
			d: arcPath(16, 12, 4, 9, -70, 140),
			stroke: ACCENT,
			strokeWidth: 1.6,
			fill: "none"
		})] }));
	}
	function EqRelations(p) {
		return /* @__PURE__ */ jsx(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
			0,
			0,
			24,
			24
		], "≤≥", {
			size: pt(12),
			family: MATH,
			color: FG
		}) }));
	}
	function EqFunctions(p) {
		return /* @__PURE__ */ jsx(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
			0,
			0,
			24,
			24
		], "sin", {
			size: pt(10),
			family: MATH,
			color: ACCENT
		}) }));
	}
	function EqEnvironments(p) {
		return /* @__PURE__ */ jsxs(Eq, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[8, 4],
				[6, 4],
				[6, 10],
				[4, 12],
				[6, 14],
				[6, 20],
				[8, 20]
			], {
				color: ACCENT,
				closed: false,
				lw: 1.6
			}),
			L(10, 8, 20, 8, FG, 1.2),
			L(10, 12, 18, 12, FG, 1.2),
			L(10, 16, 20, 16, FG, 1.2)
		] }));
	}
	const SOFT = "var(--icon-soft)";
	function pen(color, w = 1.6) {
		return {
			stroke: color,
			strokeWidth: w,
			strokeLinecap: "round",
			strokeLinejoin: "round"
		};
	}
	function poly(pts, color, w, fill = "none") {
		return /* @__PURE__ */ jsx("polygon", _objectSpread2(_objectSpread2({ points: pts.map((q) => q.join(",")).join(" ") }, pen(color, w)), {}, { fill }));
	}
	const PAINT = {
		pointer: () => poly([
			[6, 3],
			[6, 19],
			[10, 15],
			[13, 21],
			[15.5, 20],
			[12.5, 14],
			[18, 14]
		], FG, 1.4, FG),
		pencil: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			poly([
				[16, 3],
				[21, 8],
				[9, 20],
				[4, 15]
			], FG, 1.3, ACCENT2),
			poly([
				[4, 15],
				[9, 20],
				[3, 21]
			], FG, 1.3, FG),
			L(14, 5, 19, 10, FG, 1.1)
		] }),
		eraser: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			poly([
				[13, 3],
				[21, 11],
				[14, 18],
				[6, 10]
			], FG, 1.3, "#f28b9b"),
			poly([
				[6, 10],
				[14, 18],
				[11, 21],
				[7, 21],
				[3, 17],
				[3, 13]
			], FG, 1.3, PAPER),
			L(11, 21, 21, 21, FG, 1.3)
		] }),
		bucket: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			poly([
				[10, 3],
				[18, 11],
				[11, 18],
				[3, 10]
			], FG, 1.4, SOFT),
			L(10, 3, 8, 1.5, FG, 1.4),
			/* @__PURE__ */ jsx("path", {
				d: "M19.5,13 C22,17 22.5,20 19.5,20.5 C16.5,20 17,17 19.5,13",
				fill: ACCENT
			})
		] }),
		picker: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			/* @__PURE__ */ jsx("circle", _objectSpread2(_objectSpread2({
				cx: 18,
				cy: 6,
				r: 3.2
			}, pen(FG, 1.4)), {}, { fill: FG })),
			L(15, 7, 17, 9, FG, 1.4),
			L(15.5, 8.5, 6, 18, FG, 2.2),
			L(6, 18, 4, 20, ACCENT, 2.2)
		] }),
		line: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			L(4, 20, 20, 4, FG, 2),
			D(4, 20, 2, ACCENT),
			D(20, 4, 2, ACCENT)
		] }),
		arrow: () => /* @__PURE__ */ jsxs(Fragment, { children: [L(4, 20, 17, 7, FG, 2), poly([
			[21, 3],
			[19.5, 12],
			[12, 4.5]
		], FG, 2, FG)] }),
		dimension: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			L(3, 7, 3, 19, FG, 1.3),
			L(21, 7, 21, 19, FG, 1.3),
			L(4, 13, 20, 13, FG, 1.3),
			poly([
				[4, 13],
				[8, 11],
				[8, 15]
			], FG, 1.3, FG),
			poly([
				[20, 13],
				[16, 11],
				[16, 15]
			], FG, 1.3, FG),
			T([
				4,
				3,
				16,
				9
			], "mm", {
				size: 7,
				bold: true,
				color: ACCENT
			})
		] }),
		protractor: () => /* @__PURE__ */ jsxs(Fragment, { children: [/* @__PURE__ */ jsx("path", _objectSpread2(_objectSpread2({ d: "M3,19 A9,14 0 0 1 21,19 Z" }, pen(FG, 1.5)), {}, { fill: SOFT })), L(12, 19, 17, 9, ACCENT, 1.5)] }),
		rect: () => /* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
			x: 3.5,
			y: 5.5,
			width: 17,
			height: 13
		}, pen(FG, 1.7)), {}, { fill: SOFT })),
		roundrect: () => /* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
			x: 3.5,
			y: 5.5,
			width: 17,
			height: 13,
			rx: 4
		}, pen(FG, 1.7)), {}, { fill: SOFT })),
		circle: () => /* @__PURE__ */ jsx("circle", _objectSpread2(_objectSpread2({
			cx: 12,
			cy: 12,
			r: 8
		}, pen(FG, 1.7)), {}, { fill: SOFT })),
		ellipse: () => /* @__PURE__ */ jsx("ellipse", _objectSpread2(_objectSpread2({
			cx: 12,
			cy: 12,
			rx: 9.5,
			ry: 5.5
		}, pen(FG, 1.7)), {}, { fill: SOFT })),
		text: () => /* @__PURE__ */ jsxs(Fragment, { children: [T([
			0,
			0,
			24,
			24
		], "T", {
			size: 19,
			bold: true,
			color: FG,
			family: SERIF
		}), L(19, 5, 19, 19, ACCENT, 1.2)] }),
		image: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			/* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
				x: 3,
				y: 4,
				width: 18,
				height: 16,
				rx: 2
			}, pen(FG, 1.4)), {}, { fill: "none" })),
			/* @__PURE__ */ jsx("polygon", {
				points: "4.5,18.5 10,11 14,15.5 16,13.5 19.5,18.5",
				fill: ACCENT
			}),
			D(16, 8.5, 2, ACCENT2)
		] }),
		group: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			/* @__PURE__ */ jsx("rect", {
				x: 2.5,
				y: 2.5,
				width: 19,
				height: 19,
				stroke: ACCENT,
				strokeWidth: 1.2,
				strokeDasharray: "4.8 2.4",
				fill: "none"
			}),
			/* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
				x: 5,
				y: 5,
				width: 8,
				height: 8
			}, pen(FG, 1.5)), {}, { fill: SOFT })),
			/* @__PURE__ */ jsx("circle", _objectSpread2(_objectSpread2({
				cx: 15,
				cy: 15,
				r: 4
			}, pen(FG, 1.5)), {}, { fill: SOFT }))
		] }),
		ungroup: () => /* @__PURE__ */ jsxs(Fragment, { children: [/* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
			x: 3.5,
			y: 3.5,
			width: 8,
			height: 8
		}, pen(FG, 1.5)), {}, { fill: SOFT })), /* @__PURE__ */ jsx("circle", _objectSpread2(_objectSpread2({
			cx: 16.5,
			cy: 16.5,
			r: 4
		}, pen(FG, 1.5)), {}, { fill: SOFT }))] }),
		copy: () => /* @__PURE__ */ jsxs(Fragment, { children: [/* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
			x: 4,
			y: 3,
			width: 11,
			height: 13,
			rx: 1.5
		}, pen(FG, 1.4)), {}, { fill: "none" })), /* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
			x: 9,
			y: 8,
			width: 11,
			height: 13,
			rx: 1.5
		}, pen(FG, 1.4)), {}, { fill: PAPER }))] }),
		paste: () => /* @__PURE__ */ jsxs(Fragment, { children: [/* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
			x: 4,
			y: 4,
			width: 16,
			height: 18,
			rx: 2
		}, pen(FG, 1.4)), {}, { fill: SOFT })), /* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
			x: 8.5,
			y: 2,
			width: 7,
			height: 4,
			rx: 1
		}, pen(FG, 1.4)), {}, { fill: FG }))] }),
		delete: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			L(4, 6, 20, 6, FG, 1.4),
			/* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
				x: 9.5,
				y: 3,
				width: 5,
				height: 3
			}, pen(FG, 1.4)), {}, { fill: "none" })),
			poly([
				[6, 6],
				[18, 6],
				[17, 21],
				[7, 21]
			], FG, 1.4),
			L(10, 9.5, 10, 18, FG, 1.4),
			L(14, 9.5, 14, 18, FG, 1.4)
		] }),
		grid: () => /* @__PURE__ */ jsx(Fragment, { children: [
			4,
			10,
			16,
			22
		].map((v) => /* @__PURE__ */ jsxs("g", { children: [L(v - 1, 3, v - 1, 21, FG, 1), L(3, v - 1, 21, v - 1, FG, 1)] }, v)) }),
		rotate: () => /* @__PURE__ */ jsxs(Fragment, { children: [/* @__PURE__ */ jsx("path", _objectSpread2(_objectSpread2({ d: arcPath(12, 12, 7, 7, 0, 270) }, pen(FG, 1.8)), {}, { fill: "none" })), /* @__PURE__ */ jsx("polygon", {
			points: "15.5,2 15.5,10 9.5,5.5",
			fill: FG
		})] }),
		flowchart: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			/* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
				x: 7,
				y: 1.5,
				width: 10,
				height: 5,
				rx: 2.5
			}, pen(FG, 1.3)), {}, { fill: SOFT })),
			poly([
				[12, 9],
				[17, 12.5],
				[12, 16],
				[7, 12.5]
			], FG, 1.3, SOFT),
			/* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
				x: 7,
				y: 18.5,
				width: 10,
				height: 4.5
			}, pen(FG, 1.3)), {}, { fill: SOFT })),
			L(12, 6.5, 12, 9, FG, 1.3),
			L(12, 16, 12, 18.5, FG, 1.3)
		] }),
		electrical: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			L(2, 12, 6, 12, FG, 1.5),
			/* @__PURE__ */ jsx("polyline", _objectSpread2(_objectSpread2({ points: "6,12 7.5,8 10,16 12.5,8 15,16 17.5,8 18.5,12" }, pen(FG, 1.5)), {}, { fill: "none" })),
			L(18.5, 12, 22, 12, FG, 1.5)
		] }),
		maths: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			L(3, 21, 21, 21, FG, 1.3),
			L(3, 21, 3, 3, FG, 1.3),
			/* @__PURE__ */ jsx("path", _objectSpread2(_objectSpread2({ d: "M4,19 C9,19 10,4 13,4 C16,4 17,17 21,17" }, pen(ACCENT, 1.6)), {}, { fill: "none" }))
		] }),
		chemistry: () => /* @__PURE__ */ jsxs(Fragment, { children: [poly(hexagon(8.5), FG, 1.4), /* @__PURE__ */ jsx("circle", _objectSpread2(_objectSpread2({
			cx: 12,
			cy: 12,
			r: 4.8
		}, pen(ACCENT, 1.3)), {}, { fill: "none" }))] }),
		canvas: () => /* @__PURE__ */ jsxs(Fragment, { children: [
			/* @__PURE__ */ jsx("rect", _objectSpread2(_objectSpread2({
				x: 5,
				y: 5,
				width: 14,
				height: 14
			}, pen(FG, 1.4)), {}, { fill: "#ffffff" })),
			L(2, 5, 2, 19, ACCENT, 1.4),
			L(5, 22, 19, 22, ACCENT, 1.4)
		] })
	};
	Object.keys(PAINT);
	function PaintTool(_ref25) {
		let { arg = "pointer" } = _ref25, p = _objectWithoutProperties(_ref25, _excluded25);
		const draw = PAINT[arg];
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: draw ? draw() : null }));
	}
	const ICONS$1 = {
		file_new: FileNew,
		file_open: FileOpen,
		file_save: FileSave,
		export_pdf: ExportPdf,
		export_docx_icon: ExportDocx,
		printer: Printer,
		print_preview: PrintPreview,
		project_open: ProjectOpen,
		undo: Undo,
		redo: Redo,
		tb_save: TbSave,
		tb_print: TbPrint,
		tb_new: TbNew,
		tb_open: TbOpen,
		tb_docx: TbDocx,
		tb_pdf: TbPdf,
		repaginate: Repaginate,
		mode_editing: ModeEditing,
		mode_reviewing: ModeReviewing,
		mode_viewing: ModeViewing,
		share: ShareIcon,
		tb_undo: (p) => /* @__PURE__ */ jsx(TbUndoArrow, _objectSpread2(_objectSpread2({}, p), {}, { mirror: false })),
		tb_redo: (p) => /* @__PURE__ */ jsx(TbUndoArrow, _objectSpread2(_objectSpread2({}, p), {}, { mirror: true })),
		bold: Bold,
		italic: Italic,
		underline: Underline,
		strike: Strike,
		subscript: Subscript,
		superscript: Superscript,
		smallcaps: Smallcaps,
		code: Code,
		highlight: Highlight,
		bullet_list: BulletList,
		shapes: Shapes,
		chart: Chart,
		smartart: SmartArt,
		screenshot: Screenshot,
		toc: Toc,
		table_of_figures: TableOfFigures,
		update_toc: UpdateToc,
		remove_toc: RemoveToc,
		themes: Themes,
		design_colors: DesignColors,
		design_fonts: DesignFonts,
		para_spacing: ParaSpacing,
		set_default: SetDefault,
		watermark: Watermark,
		page_color: PageColor,
		page_borders: PageBorders,
		style_set_tile: StyleSetTile,
		draw_tool: DrawTool,
		eraser_tool: EraserTool,
		add_pen: AddPen,
		ink_pen: InkPen,
		pref_general: PrefGeneral,
		pref_ribbon: PrefRibbon,
		pref_edit: PrefEdit,
		pref_autocorrect: PrefAutoCorrect,
		pref_access: PrefAccess,
		pref_user: PrefUser,
		pref_files: PrefFiles,
		track_changes: TrackChanges,
		markup_view: MarkupView,
		markup_options: MarkupOptions,
		grow_font: GrowFont,
		shrink_font: ShrinkFont,
		change_case: ChangeCase,
		clear_format: ClearFormat,
		font_color: FontColor,
		underline_style: UnderlineStyle,
		multilevel_list: MultilevelList,
		indent_dec: IndentDec,
		indent_inc: IndentInc,
		line_spacing: LineSpacing,
		para_borders: ParaBorders,
		numbered_list: NumberedList,
		align_left: AlignLeft,
		align_center: AlignCenter,
		align_right: AlignRight,
		align_justify: AlignJustify,
		formatting_marks: FormattingMarks,
		gallery_more: GalleryMore,
		spell_check: SpellCheck,
		grammar_check: GrammarCheck,
		thesaurus: ThesaurusIcon,
		doc_language: DocLanguageIcon,
		abbreviation: AbbreviationIcon,
		abbreviation_list: AbbreviationListIcon,
		spelling_list: SpellingList,
		comment: Comment,
		accept_change: AcceptChange,
		reject_change: RejectChange,
		prev_comment: PrevComment,
		next_comment: NextComment,
		history: History,
		commit: Commit,
		overleaf_send: OverleafSend,
		overleaf_get: OverleafGet,
		overleaf_zip: OverleafZip,
		branch: Branch,
		github: GitHub,
		coauthors: CoAuthors,
		sync: Sync,
		tb_sync: TbSync,
		captions: Captions,
		reference_style: ReferenceStyle,
		compile_pdf: CompilePdf,
		auto_compile_on: AutoCompileOn,
		auto_compile_off: AutoCompileOff,
		fast_latex: FastLatex,
		compile_no_images: CompileNoImages,
		compile_range: CompileRange,
		no_compile: NoCompile,
		chapters: Chapters,
		review_log: ReviewLog,
		figure: Figure,
		table: Table,
		drawing: Drawing,
		flowchart_builder: FlowchartBuilder,
		link: Link,
		footnote: Footnote,
		citation: Citation,
		manage_references: ManageReferences,
		refs_zotero: RefsZotero,
		refs_mendeley: RefsMendeley,
		coffee: Coffee,
		your_name: YourName,
		refs_endnote: RefsEndNote,
		refs_import: RefsImport,
		refs_bib: RefsBib,
		refs_kherveref: RefsKherveRef,
		bibliography: Bibliography,
		cross_ref: CrossRef,
		math_inline: MathInline,
		math_block: MathBlock,
		symbol: Symbol$1,
		equation_builder: EquationBuilder,
		chemistry: Chemistry,
		chemfig_structure: ChemfigStructure,
		one_column: OneColumn,
		two_columns: TwoColumns,
		three_columns: ThreeColumns,
		page_break: PageBreak,
		breaks: Breaks,
		column_break: ColumnBreak,
		section_next: SectionNext,
		section_odd: SectionOdd,
		line_numbers: LineNumbers,
		hyphenation: Hyphenation,
		hf_header: HfHeader,
		hf_footer: HfFooter,
		hf_pagenum: HfPageNum,
		hf_datetime: HfDateTime,
		hf_field: HfField,
		hf_picture: HfPicture,
		hf_goto_header: HfGotoHeader,
		hf_goto_footer: HfGotoFooter,
		hf_prev: HfPrev,
		hf_next: HfNext,
		hf_link: HfLink,
		hf_close: HfClose,
		hf_top: HfTop,
		hf_bottom: HfBottom,
		horizontal_rule: HorizontalRule,
		title_date: TitleDate,
		zoom_in: ZoomIn,
		zoom_out: ZoomOut,
		fit_width: FitWidth,
		pdf_follow: PdfFollow,
		documents_panel: DocumentsPanel,
		split_documents: SplitDocuments,
		heading: Heading,
		paste: Paste,
		cut: Cut,
		copy: Copy,
		table_row_above: TableRowAbove,
		table_row_below: TableRowBelow,
		table_col_left: TableColLeft,
		table_col_right: TableColRight,
		table_delete_row: TableDeleteRow,
		table_delete_col: TableDeleteCol,
		table_delete: TableDelete,
		table_style_plain: TableStylePlain,
		table_style_booktabs: TableStyleBooktabs,
		picture_delete: PictureDelete,
		picture_edit: PictureEdit,
		picture_width: PictureWidth,
		equation_numbered: EquationNumbered,
		equation_delete: EquationDelete,
		page_size: PageSize,
		page_margins: PageMargins,
		paper_thumb: PaperThumb,
		margin_thumb: MarginThumb,
		orientation: Orientation,
		space_before: SpaceBefore,
		space_after: SpaceAfter,
		page_view: PageView,
		continuous_view: ContinuousView,
		console_view: ConsoleView,
		pdf_detach: PdfDetach,
		theorem: Theorem,
		callout: Callout,
		move_up: MoveUp,
		move_down: MoveDown,
		caption: Caption,
		table_style_icon: TableStyleIcon,
		fancy_table: FancyTableIcon,
		element: ElementIcon,
		design_preview: DesignPreview,
		office: OfficeIcon,
		table_merge: TableMerge,
		table_split: TableSplit,
		sort_icon: SortIcon,
		shading_icon: ShadingIcon,
		header_row: HeaderRow,
		repeat_header: RepeatHeader,
		help_icon: HelpIcon,
		settings: SettingsIcon,
		keyboard_icon: KeyboardIcon,
		welcome_icon: WelcomeIcon,
		update_icon: UpdateIcon,
		about_icon: AboutIcon,
		style_tile: StyleTile,
		numbered_heading_tile: NumberedHeadingTile,
		class_thumbnail: ClassThumbnail,
		gallery_icon: GalleryIcon,
		tour_icon: TourIcon,
		save_template_icon: SaveTemplateIcon,
		color_swatch: ColorSwatch,
		app_icon: AppIcon,
		paint_tool: PaintTool,
		eq_fractions: EqFractions,
		eq_sums: EqSums,
		eq_integrals: EqIntegrals,
		eq_scripts: EqScripts,
		eq_derivatives: EqDerivatives,
		eq_greek: EqGreek,
		eq_vectors: EqVectors,
		eq_brackets: EqBrackets,
		eq_relations: EqRelations,
		eq_functions: EqFunctions,
		eq_environments: EqEnvironments
	};
	const starPath = (cx, cy, r) => Array.from({ length: 10 }, (_, i) => {
		const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * .42 : r;
		return `${cx + rr * Math.cos(a)},${cy + rr * Math.sin(a)}`;
	}).join(" ");
	function ElementIcon(_ref26) {
		let { arg = "checklist" } = _ref26, p = _objectWithoutProperties(_ref26, _excluded26);
		const box = (x, y, on, round = false) => round ? /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("circle", {
			cx: x + 2.5,
			cy: y + 2.5,
			r: 2.5,
			stroke: BLUE,
			strokeWidth: 1.1,
			fill: on ? "#d6e4f3" : "none"
		}), on && /* @__PURE__ */ jsx("polyline", {
			points: `${x + 1},${y + 2.6} ${x + 2.2},${y + 3.8} ${x + 4.2},${y + 1.4}`,
			stroke: BLUE,
			strokeWidth: 1.2,
			fill: "none"
		})] }) : /* @__PURE__ */ jsxs("g", { children: [R(x, y, 5, 5, {
			color: BLUE,
			lw: 1.1,
			r: .8,
			fill: on ? "#d6e4f3" : "none"
		}), on && /* @__PURE__ */ jsx("polyline", {
			points: `${x + 1},${y + 2.6} ${x + 2.2},${y + 3.8} ${x + 4.2},${y + 1.4}`,
			stroke: BLUE,
			strokeWidth: 1.2,
			fill: "none"
		})] });
		const bar = (y, w, h = 3, r = 1.5) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("rect", {
			x: 3,
			y,
			width: 18,
			height: h,
			rx: r,
			fill: "#d6e4f3"
		}), /* @__PURE__ */ jsx("rect", {
			x: 3,
			y,
			width: w,
			height: h,
			rx: r,
			fill: BLUE
		})] });
		switch (arg) {
			case "poster_add": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2, 4, 15, 13, {
					color: BLUE,
					lw: 1.2,
					r: 1,
					fill: PAPER
				}),
				F(2.6, 4.6, 13.8, 3.4, BLUE),
				L(5, 11, 14, 11, INK, 1),
				L(5, 14, 12, 14, INK, 1),
				C(18.5, 17.5, 4.3, GREEN, 1.2, "#fff"),
				L(18.5, 15.2, 18.5, 19.8, GREEN, 1.5),
				L(16.2, 17.5, 20.8, 17.5, GREEN, 1.5)
			] }));
			case "poster_all": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2, 2, 20, 20, {
					lw: 1.1,
					r: 1,
					fill: PAPER
				}),
				F(4, 5, 7, 2.2, BLUE),
				R(4, 5, 7, 7, {
					color: BLUE,
					lw: .9,
					r: .4
				}),
				F(13, 5, 7, 2.2, "#00838F"),
				R(13, 5, 7, 10, {
					color: "#00838F",
					lw: .9,
					r: .4
				}),
				F(4, 14, 7, 2.2, "#E65100"),
				R(4, 14, 7, 6, {
					color: "#E65100",
					lw: .9,
					r: .4
				})
			] }));
			case "poster_dup": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2, 3, 13, 11, {
					color: BLUE,
					lw: 1.1,
					r: 1,
					fill: PAPER
				}),
				F(2.5, 3.5, 12, 2.8, BLUE),
				R(8, 9, 13, 11, {
					color: BLUE,
					lw: 1.1,
					r: 1,
					fill: PAPER
				}),
				F(8.5, 9.5, 12, 2.8, BLUE),
				L(10.5, 15.5, 18, 15.5, INK, .9),
				L(10.5, 18, 16, 18, INK, .9)
			] }));
			case "poster_free": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(1.5, 1.5, 21, 21, {
					lw: 1.1,
					r: 1,
					fill: PAPER
				}),
				F(3.5, 4, 8, 2, BLUE),
				R(3.5, 4, 8, 6, {
					color: BLUE,
					lw: .9,
					r: .3
				}),
				F(12, 8.5, 8.5, 2, "#C62828"),
				R(12, 8.5, 8.5, 7, {
					color: "#C62828",
					lw: .9,
					r: .3
				}),
				F(5, 14, 9, 2, "#2E7D32"),
				R(5, 14, 9, 6, {
					color: "#2E7D32",
					lw: .9,
					r: .3
				}),
				P([
					[8, 10.5],
					[8, 13],
					[6.8, 12],
					[8, 13],
					[9.2, 12]
				], {
					color: INK,
					lw: .9,
					closed: false
				})
			] }));
			case "poster_front": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2, 2, 12, 11, {
					color: INK,
					lw: 1,
					r: 1,
					fill: "#e8e8e8"
				}),
				R(9, 9, 13, 12, {
					color: BLUE,
					lw: 1.3,
					r: 1,
					fill: "#d6e4f3"
				}),
				F(9.6, 9.6, 11.8, 2.6, BLUE)
			] }));
			case "poster_back": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(9, 9, 13, 12, {
					color: BLUE,
					lw: 1.3,
					r: 1,
					fill: "#d6e4f3"
				}),
				F(9.6, 9.6, 11.8, 2.6, BLUE),
				R(2, 2, 12, 11, {
					color: INK,
					lw: 1,
					r: 1,
					fill: "#e8e8e8"
				})
			] }));
			case "poster_full": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(2, 3, 2, 21, INK, 1.2),
				L(22, 3, 22, 21, INK, 1.2),
				R(4, 7, 16, 10, {
					color: BLUE,
					lw: 1.1,
					r: .8,
					fill: "#d6e4f3"
				}),
				F(4.5, 7.5, 15, 2.6, BLUE)
			] }));
			case "poster_color": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2, 5, 20, 15, {
					color: "#C62828",
					lw: 1.2,
					r: 1,
					fill: PAPER
				}),
				F(2.6, 5.6, 18.8, 4.2, "#C62828"),
				L(5, 13.5, 19, 13.5, INK, 1),
				L(5, 16.5, 15, 16.5, INK, 1)
			] }));
			case "poster_scheme": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2, 2, 20, 20, {
					lw: 1.1,
					r: 1,
					fill: "#eef2fb"
				}),
				F(4, 4, 16, 4, "#1F3F7A"),
				F(4, 10, 7, 2.2, "#8FA8DC"),
				R(4, 10, 7, 9, {
					color: "#8FA8DC",
					lw: .9,
					r: .3,
					fill: "#fff"
				}),
				F(13, 10, 7, 2.2, "#8FA8DC"),
				R(13, 10, 7, 9, {
					color: "#8FA8DC",
					lw: .9,
					r: .3,
					fill: "#fff"
				}),
				D(16.5, 16, 1.6, "#D46A00")
			] }));
			case "poster_bg": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(3, 2, 18, 20, {
					lw: 1.1,
					r: 1,
					fill: "#dbe7f7"
				}),
				R(6, 6, 12, 6, {
					color: "#9aa",
					lw: .8,
					r: .3,
					fill: "#fff"
				}),
				R(6, 14, 12, 5, {
					color: "#9aa",
					lw: .8,
					r: .3,
					fill: "#fff"
				})
			] }));
			case "poster_paper": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(4, 2, 16, 20, {
				lw: 1.2,
				r: 1,
				fill: PAPER
			}), T([
				4,
				7,
				16,
				10
			], "A0", {
				size: 9,
				bold: true,
				color: BLUE
			})] }));
			case "poster_orient": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(2, 3, 11, 15, {
				lw: 1.1,
				r: .8,
				fill: PAPER
			}), R(8, 11, 14, 10, {
				color: BLUE,
				lw: 1.1,
				r: .8,
				fill: "#d6e4f3"
			})] }));
			case "poster_textsize": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
				1,
				4,
				13,
				16
			], "A", {
				size: 17,
				bold: true,
				color: INK,
				family: "Georgia, serif"
			}), T([
				12,
				9,
				10,
				11
			], "a", {
				size: 11,
				color: BLUE,
				family: "Georgia, serif"
			})] }));
			case "poster_institute": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				P([
					[3, 9],
					[12, 4],
					[21, 9]
				], {
					color: INK,
					lw: 1.2,
					fill: "#d6e4f3"
				}),
				L(5, 10, 5, 17, INK, 1.4),
				L(9.7, 10, 9.7, 17, INK, 1.4),
				L(14.3, 10, 14.3, 17, INK, 1.4),
				L(19, 10, 19, 17, INK, 1.4),
				L(3, 19, 21, 19, INK, 1.6)
			] }));
			case "checklist":
			case "ck_box":
			case "ck_circle": {
				const round = arg === "ck_circle";
				return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
					box(3, 3, true, round),
					L(10, 5.5, 21, 5.5, INK, 1.2),
					box(3, 10, true, round),
					L(10, 12.5, 19, 12.5, INK, 1.2),
					box(3, 17, false, round),
					L(10, 19.5, 20, 19.5, INK, 1.2)
				] }));
			}
			case "ck_cols": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				box(2, 4, true),
				L(8, 6.5, 11, 6.5),
				box(2, 13, false),
				L(8, 15.5, 11, 15.5),
				box(13, 4, true),
				L(19, 6.5, 22, 6.5),
				box(13, 13, false),
				L(19, 15.5, 22, 15.5)
			] }));
			case "ck_grey": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				box(3, 6, true),
				L(10, 8.5, 21, 8.5, "#aaaaaa", 1.6),
				box(3, 14, false),
				L(10, 16.5, 19, 16.5, INK, 1.6)
			] }));
			case "ck_tick": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				box(3, 4, true),
				box(3, 11, true),
				box(3, 18, true),
				L(10, 6.5, 20, 6.5),
				L(10, 13.5, 20, 13.5),
				L(10, 20.5, 20, 20.5)
			] }));
			case "ck_untick": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				box(3, 4, false),
				box(3, 11, false),
				box(3, 18, false),
				L(10, 6.5, 20, 6.5),
				L(10, 13.5, 20, 13.5),
				L(10, 20.5, 20, 20.5)
			] }));
			case "progress":
			case "pg_rounded": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				bar(4, 16),
				bar(10.5, 11),
				bar(17, 6)
			] }));
			case "pg_square": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				bar(4, 16, 3, 0),
				bar(10.5, 11, 3, 0),
				bar(17, 6, 3, 0)
			] }));
			case "pg_thin": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				bar(5, 16, 1.4, .7),
				bar(11.5, 11, 1.4, .7),
				bar(18, 6, 1.4, .7)
			] }));
			case "pg_short": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: /* @__PURE__ */ jsx("rect", {
				x: 3,
				y: 10.5,
				width: 8,
				height: 3,
				rx: 1.5,
				fill: BLUE
			}) }));
			case "pg_medium": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: /* @__PURE__ */ jsx("rect", {
				x: 3,
				y: 10.5,
				width: 13,
				height: 3,
				rx: 1.5,
				fill: BLUE
			}) }));
			case "pg_long": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: /* @__PURE__ */ jsx("rect", {
				x: 3,
				y: 10.5,
				width: 18,
				height: 3,
				rx: 1.5,
				fill: BLUE
			}) }));
			case "pg_percent": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
				2,
				4,
				20,
				16
			], "%", {
				size: 15,
				bold: true,
				color: BLUE
			}) }));
			case "timeline":
			case "tl_vertical": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(8, 4, 8, 20, "#9fb6d8", 1.6),
				D(8, 5, 2, BLUE),
				D(8, 12, 2, BLUE),
				D(8, 19, 2, BLUE),
				L(12, 5, 21, 5, INK, 1.2),
				L(12, 12, 19, 12, INK, 1.2),
				L(12, 19, 20, 19, INK, 1.2),
				L(2, 5, 5, 5, BLUE, 1.2),
				L(2, 12, 5, 12, BLUE, 1.2),
				L(2, 19, 5, 19, BLUE, 1.2)
			] }));
			case "tl_horizontal": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(2, 12, 22, 12, "#9fb6d8", 1.6),
				D(5, 12, 2, BLUE),
				D(12, 12, 2, BLUE),
				D(19, 12, 2, BLUE),
				L(3.5, 7, 6.5, 7, BLUE, 1.2),
				L(10.5, 7, 13.5, 7, BLUE, 1.2),
				L(17.5, 7, 20.5, 7, BLUE, 1.2),
				L(3, 17, 7, 17),
				L(10, 17, 14, 17),
				L(17, 17, 21, 17)
			] }));
			case "tl_add": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(8, 4, 8, 20, "#9fb6d8", 1.6),
				D(8, 6, 2, BLUE),
				D(8, 13, 2, BLUE),
				L(12, 6, 20, 6),
				L(12, 13, 18, 13),
				L(16, 19, 22, 19, GREEN, 1.8),
				L(19, 16, 19, 22, GREEN, 1.8)
			] }));
			case "qrcode":
			case "qr_medium":
			case "qr_small":
			case "qr_large": {
				const k = arg === "qr_small" ? .7 : arg === "qr_large" ? 1.15 : 1;
				const o = 12 - 9 * k, u = 18 * k / 9;
				const cells = [
					[0, 0],
					[0, 1],
					[1, 0],
					[0, 2],
					[2, 0],
					[1, 2],
					[2, 1],
					[2, 2],
					[4, 4],
					[5, 3],
					[3, 5],
					[6, 6],
					[4, 6],
					[6, 4],
					[8, 8],
					[7, 5],
					[5, 7]
				];
				const finder = (x, y) => /* @__PURE__ */ jsxs("g", { children: [R(o + x * u, o + y * u, 3 * u, 3 * u, {
					color: INK,
					lw: 1,
					r: 0
				}), F(o + (x + 1) * u, o + (y + 1) * u, u, u, INK)] });
				return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
					finder(0, 0),
					finder(6, 0),
					finder(0, 6),
					cells.filter(([a, b]) => a > 3 || b > 3).map(([a, b], i) => /* @__PURE__ */ jsx("g", { children: F(o + a * u, o + b * u, u, u, INK) }, i))
				] }));
			}
			case "align_left": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(3, 6, 9, 9, {
				color: BLUE,
				lw: 1.2,
				r: 0
			}), L(3, 19, 21, 19, "#aaaaaa", 1)] }));
			case "align_center": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(7.5, 6, 9, 9, {
				color: BLUE,
				lw: 1.2,
				r: 0
			}), L(3, 19, 21, 19, "#aaaaaa", 1)] }));
			case "align_right": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(12, 6, 9, 9, {
				color: BLUE,
				lw: 1.2,
				r: 0
			}), L(3, 19, 21, 19, "#aaaaaa", 1)] }));
			case "caption": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(6, 3, 12, 12, {
				color: BLUE,
				lw: 1.2,
				r: 0
			}), L(5, 19, 19, 19, INK, 1.4)] }));
			case "code":
			case "cd_light":
			case "cd_dark":
			case "cd_plain": {
				const bg = arg === "cd_dark" ? "#263238" : arg === "cd_plain" ? "none" : "#eef2f6";
				const fg = arg === "cd_dark" ? "#82aaff" : BLUE;
				return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
					R(2.5, 4, 19, 16, {
						color: arg === "cd_plain" ? "#aaaaaa" : "#8a9bb0",
						fill: bg,
						lw: 1,
						r: 1.5
					}),
					/* @__PURE__ */ jsx("polyline", {
						points: "9,8.5 5.5,12 9,15.5",
						stroke: fg,
						strokeWidth: 1.6,
						fill: "none"
					}),
					/* @__PURE__ */ jsx("polyline", {
						points: "15,8.5 18.5,12 15,15.5",
						stroke: fg,
						strokeWidth: 1.6,
						fill: "none"
					}),
					L(13, 8, 11, 16, arg === "cd_dark" ? "#eceff1" : INK, 1.3)
				] }));
			}
			case "cd_numbers": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				T([
					1,
					2,
					6,
					6
				], "1", {
					size: 6,
					color: "#888"
				}),
				T([
					1,
					9,
					6,
					6
				], "2", {
					size: 6,
					color: "#888"
				}),
				T([
					1,
					16,
					6,
					6
				], "3", {
					size: 6,
					color: "#888"
				}),
				L(8, 5, 20, 5, BLUE, 1.3),
				L(8, 12, 17, 12, INK, 1.3),
				L(8, 19, 19, 19, INK, 1.3)
			] }));
			case "cd_frame": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(3, 4, 18, 16, {
					color: INK,
					lw: 1.2,
					r: 0
				}),
				L(6, 9, 16, 9, BLUE, 1.3),
				L(6, 14, 18, 14, INK, 1.3)
			] }));
			case "cd_title": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(7, 3.5, 17, 3.5, INK, 1.6),
				R(3, 7, 18, 13, {
					color: "#8a9bb0",
					fill: "#eef2f6",
					lw: 1,
					r: 1
				}),
				L(6, 11, 15, 11, BLUE, 1.2),
				L(6, 15, 17, 15, INK, 1.2)
			] }));
			case "cd_lang": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
				1,
				3,
				22,
				18
			], "Py", {
				size: 11,
				bold: true,
				color: BLUE
			}) }));
			case "dropcap":
			case "dc_dropped":
			case "dc_margin": {
				const x = arg === "dc_margin" ? 0 : 2;
				return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
					T([
						x,
						2,
						10,
						13
					], "A", {
						size: 15,
						bold: true,
						color: BLUE,
						family: "Georgia, serif"
					}),
					L(13, 5, 22, 5),
					L(13, 9.5, 22, 9.5),
					L(arg === "dc_margin" ? 10 : 13, 14, 22, 14),
					L(2, 18.5, 22, 18.5)
				] }));
			}
			case "dc_lines": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				T([
					1,
					1,
					11,
					15
				], "A", {
					size: 17,
					bold: true,
					color: BLUE,
					family: "Georgia, serif"
				}),
				L(13, 4, 22, 4),
				L(13, 8.5, 22, 8.5),
				L(13, 13, 22, 13),
				L(2, 18, 22, 18)
			] }));
			case "dc_smallcaps": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
				1,
				4,
				22,
				16
			], "Aᴀ", {
				size: 12,
				color: INK,
				family: "Georgia, serif"
			}) }));
			case "marginnote":
			case "mn_box":
			case "mn_line":
			case "mn_plain": {
				const note = arg === "mn_line" ? /* @__PURE__ */ jsxs("g", { children: [
					L(15, 5, 15, 13, BLUE, 1.6),
					L(17, 6, 22, 6),
					L(17, 9, 21, 9),
					L(17, 12, 22, 12)
				] }) : arg === "mn_plain" ? /* @__PURE__ */ jsxs("g", { children: [
					L(15, 6, 22, 6, BLUE, 1.2),
					L(15, 9, 21, 9, BLUE, 1.2),
					L(15, 12, 22, 12, BLUE, 1.2)
				] }) : /* @__PURE__ */ jsxs("g", { children: [
					R(14.5, 4, 8, 10, {
						color: BLUE,
						fill: "#d6e4f3",
						lw: 1,
						r: .8
					}),
					L(16, 7, 21, 7, INK, .9),
					L(16, 10, 20, 10, INK, .9)
				] });
				return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
					R(1.5, 2, 21, 20, {
						color: "#aaaaaa",
						lw: .9,
						r: .5
					}),
					L(4, 6, 12, 6),
					L(4, 9.5, 12, 9.5),
					L(4, 13, 12, 13),
					L(4, 16.5, 12, 16.5),
					D(12.6, 9.2, 1, BLUE),
					note
				] }));
			}
			case "mn_room": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2, 3, 20, 18, {
					color: "#aaaaaa",
					lw: .9,
					r: .5
				}),
				L(13, 3, 13, 21, BLUE, 1, "1.5 1.5"),
				L(4, 7, 11, 7),
				L(4, 11, 11, 11),
				L(4, 15, 11, 15),
				/* @__PURE__ */ jsx("polyline", {
					points: "15,12 20,12",
					stroke: GREEN,
					strokeWidth: 1.4,
					fill: "none"
				}),
				/* @__PURE__ */ jsx("polyline", {
					points: "18,10 20,12 18,14",
					stroke: GREEN,
					strokeWidth: 1.4,
					fill: "none"
				})
			] }));
			case "chapter": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				Page(3, 2, 18, 20, 3.5),
				T([
					5,
					4,
					7,
					10
				], "1", {
					size: 11,
					bold: true,
					color: BLUE
				}),
				L(6, 15, 17, 15, INK, 1.8),
				L(6, 18.5, 15, 18.5, "#aaaaaa", 1)
			] }));
			case "edit": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(3, 5, 13, 15, {
					color: "#8a9bb0",
					lw: 1,
					r: 1
				}),
				L(6, 9, 13, 9),
				L(6, 12.5, 12, 12.5),
				/* @__PURE__ */ jsx("polygon", {
					points: "19,4 22,7 14,15 11,16 12,13",
					stroke: BLUE,
					strokeWidth: 1.2,
					fill: "#d6e4f3"
				})
			] }));
			case "close": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(3, 3, 18, 18, {
					color: "#8a9bb0",
					lw: 1,
					r: 2
				}),
				L(8, 8, 16, 16, RED, 1.8),
				L(16, 8, 8, 16, RED, 1.8)
			] }));
			case "delete": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(6, 7, 12, 14, {
					color: INK,
					lw: 1.3,
					r: 1
				}),
				L(4, 6, 20, 6, INK, 1.4),
				L(10, 3.5, 14, 3.5, INK, 1.4),
				L(10, 10, 10, 18, RED, 1.2),
				L(14, 10, 14, 18, RED, 1.2)
			] }));
			case "after": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(3, 3, 18, 8, {
					color: BLUE,
					fill: "#d6e4f3",
					lw: 1,
					r: 1
				}),
				L(4, 16, 20, 16),
				L(4, 20, 14, 20),
				/* @__PURE__ */ jsx("polyline", {
					points: "12,12 12,14",
					stroke: GREEN,
					strokeWidth: 1.4
				})
			] }));
			case "color": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 12,
					r: 8,
					fill: "none",
					stroke: INK,
					strokeWidth: 1
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M12 4 A8 8 0 0 1 19.4 15 L12 12 Z",
					fill: "#1F6FB5"
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M19.4 15 A8 8 0 0 1 4.6 15 L12 12 Z",
					fill: "#2E7D32"
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M4.6 15 A8 8 0 0 1 12 4 L12 12 Z",
					fill: "#E65100"
				})
			] }));
			case "sci_units": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [T([
				0,
				3,
				24,
				9
			], "9.81", {
				size: 9,
				bold: true,
				color: INK
			}), T([
				0,
				12,
				24,
				9
			], "m s⁻²", {
				size: 8.5,
				color: BLUE
			})] }));
			case "sci_sigfig": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				T([
					0,
					3,
					24,
					9
				], "1.2±0.1", {
					size: 7.5,
					bold: true,
					color: INK
				}),
				L(4, 15, 20, 15, BLUE, 1.2),
				T([
					0,
					15,
					24,
					8
				], "≈", {
					size: 9,
					color: BLUE
				})
			] }));
			case "sci_const": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
				0,
				2,
				24,
				20
			], "ℏ", {
				size: 17,
				color: BLUE,
				family: "Georgia, serif"
			}) }));
			case "sci_phys": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
				0,
				2,
				24,
				20
			], "|ψ⟩", {
				size: 13,
				color: BLUE,
				family: "Georgia, serif"
			}) }));
			case "sci_nuclear": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				T([
					1,
					1,
					9,
					8
				], "238", {
					size: 6,
					color: INK
				}),
				T([
					1,
					13,
					9,
					8
				], "92", {
					size: 6,
					color: INK
				}),
				T([
					8,
					4,
					15,
					16
				], "U", {
					size: 15,
					bold: true,
					color: BLUE,
					family: "Georgia, serif"
				})
			] }));
			case "sci_matrix": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("path", {
					d: "M6 3 Q2 12 6 21",
					fill: "none",
					stroke: INK,
					strokeWidth: 1.3
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M18 3 Q22 12 18 21",
					fill: "none",
					stroke: INK,
					strokeWidth: 1.3
				}),
				[
					0,
					1,
					2
				].map((r) => [
					0,
					1,
					2
				].map((c) => /* @__PURE__ */ jsx("circle", {
					cx: 8.5 + c * 3.5,
					cy: 7 + r * 5,
					r: 1,
					fill: BLUE
				}, `${r}${c}`)))
			] }));
			case "sci_plot": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(3, 3, 3, 21, "#888", 1),
				L(3, 21, 21, 21, "#888", 1),
				/* @__PURE__ */ jsx("polyline", {
					points: "4,19 7,18 9,16 10.5,8 12,17 14,18 15.5,12 17,18 20,19",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.4
				})
			] }));
			case "sci_circuit": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 5,
					width: 18,
					height: 14,
					fill: "none",
					stroke: INK,
					strokeWidth: 1.2
				}),
				F(1.5, 10, 3, 4, "#fff"),
				L(1.5, 10, 4.5, 10, INK, 1.6),
				L(2.3, 13.5, 3.7, 13.5, INK, 2),
				F(9, 3.5, 6, 3, "#fff"),
				/* @__PURE__ */ jsx("rect", {
					x: 9,
					y: 3.6,
					width: 6,
					height: 2.8,
					fill: "#fff",
					stroke: BLUE,
					strokeWidth: 1.2
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 19,
					r: 2.6,
					fill: "#fff",
					stroke: INK,
					strokeWidth: 1.1
				}),
				L(10.2, 17.2, 13.8, 20.8, INK, .9),
				L(13.8, 17.2, 10.2, 20.8, INK, .9)
			] }));
			case "circ_parallel": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(3, 4, 21, 4),
				L(3, 20, 21, 20),
				L(3, 4, 3, 20),
				[10, 17].map((x) => /* @__PURE__ */ jsxs("g", { children: [
					L(x, 4, x, 9),
					L(x, 15, x, 20),
					/* @__PURE__ */ jsx("rect", {
						x: x - 1.5,
						y: 9,
						width: 3,
						height: 6,
						fill: "#fff",
						stroke: BLUE,
						strokeWidth: 1.1
					})
				] }, x))
			] }));
			case "sci_feynman": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(2, 3, 8, 12, INK, 1.2),
				L(2, 21, 8, 12, INK, 1.2),
				L(16, 12, 22, 3, INK, 1.2),
				L(16, 12, 22, 21, INK, 1.2),
				/* @__PURE__ */ jsx("path", {
					d: "M8 12 q1 -2.5 2 0 t2 0 t2 0 t2 0",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.3
				})
			] }));
			case "sci_mo": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(2, 14, 6, 14),
				L(18, 14, 22, 14),
				L(10, 19, 14, 19, BLUE, 1.6),
				L(10, 6, 14, 6, BLUE, 1.6),
				L(6, 14, 10, 19, "#999", .7, "1 1"),
				L(6, 14, 10, 6, "#999", .7, "1 1"),
				L(18, 14, 14, 19, "#999", .7, "1 1"),
				L(18, 14, 14, 6, "#999", .7, "1 1"),
				L(11.3, 21, 11.3, 17, INK, .9),
				L(12.7, 17, 12.7, 21, INK, .9)
			] }));
			case "sci_bohr": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 12,
					r: 3,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 12,
					r: 6,
					fill: "none",
					stroke: "#999",
					strokeWidth: .8
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 12,
					r: 9.5,
					fill: "none",
					stroke: "#999",
					strokeWidth: .8
				}),
				D(12, 6, 1.1, BLUE),
				D(12, 18, 1.1, BLUE),
				D(21.5, 12, 1.1, BLUE),
				D(2.5, 12, 1.1, BLUE),
				D(12, 2.5, 1.1, BLUE)
			] }));
			case "sci_element": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 3,
					width: 18,
					height: 18,
					rx: 1.5,
					fill: "#d6e4f3",
					stroke: BLUE,
					strokeWidth: 1.2
				}),
				T([
					4,
					3.5,
					6,
					5
				], "26", {
					size: 5,
					color: INK,
					align: "left"
				}),
				T([
					3,
					6,
					18,
					11
				], "Fe", {
					size: 11,
					bold: true,
					color: BLUE
				}),
				T([
					3,
					16,
					18,
					4
				], "Iron", {
					size: 4.5,
					color: INK
				})
			] }));
			case "sci_hazard": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("polygon", {
				points: "12,1.5 22.5,12 12,22.5 1.5,12",
				fill: "#fff",
				stroke: "#D50000",
				strokeWidth: 2
			}), T([
				2,
				3,
				20,
				18
			], "!", {
				size: 13,
				bold: true,
				color: INK
			})] }));
			case "sci_scheme": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("polygon", {
					points: "4,9 7,7 10,9 10,13 7,15 4,13",
					fill: "none",
					stroke: INK,
					strokeWidth: 1.1
				}),
				L(11.5, 11, 16, 11, BLUE, 1.3),
				/* @__PURE__ */ jsx("polygon", {
					points: "16.5,11 14.5,9.6 14.5,12.4",
					fill: BLUE
				}),
				T([
					16,
					6,
					8,
					10
				], "B", {
					size: 10,
					bold: true,
					color: INK
				})
			] }));
			case "sci_algorithm": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(3, 3, 21, 3, INK, 1.3),
				L(3, 21, 21, 21, INK, 1.3),
				T([
					3,
					5,
					10,
					5
				], "if", {
					size: 6,
					bold: true,
					color: BLUE,
					align: "left"
				}),
				L(10, 7.5, 20, 7.5, INK, 1),
				L(7, 12, 18, 12, INK, 1),
				T([
					3,
					14,
					14,
					5
				], "return", {
					size: 5.5,
					bold: true,
					color: BLUE,
					align: "left"
				})
			] }));
			case "sci_notebook": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 2.5,
					width: 16,
					height: 19,
					rx: 1,
					fill: "#fff",
					stroke: INK,
					strokeWidth: 1.2
				}),
				F(4.6, 3.1, 14.8, 3.5, "#37474F"),
				L(7, 10, 17, 10),
				L(7, 13.5, 17, 13.5),
				L(7, 17, 14, 17),
				[
					6,
					10,
					14,
					18
				].map((y) => /* @__PURE__ */ jsx("circle", {
					cx: 4,
					cy: y,
					r: .9,
					fill: "#fff",
					stroke: INK,
					strokeWidth: .8
				}, y))
			] }));
			case "nb_add": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 2.5,
					width: 16,
					height: 19,
					rx: 1,
					fill: "#fff",
					stroke: INK,
					strokeWidth: 1.2
				}),
				F(4.6, 3.1, 14.8, 3.5, "#37474F"),
				L(7, 10, 15, 10),
				L(7, 13.5, 13, 13.5),
				L(16, 17, 22, 17, GREEN, 1.8),
				L(19, 14, 19, 20, GREEN, 1.8)
			] }));
			case "sci_geometry": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("polygon", {
					points: "3,20 13,20 3,8",
					fill: "#d6e4f3",
					stroke: BLUE,
					strokeWidth: 1.2
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 13,
					y: 4,
					width: 8,
					height: 8,
					fill: "none",
					stroke: "#E65100",
					strokeWidth: 1.2
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 18,
					cy: 17,
					r: 4,
					fill: "none",
					stroke: GREEN,
					strokeWidth: 1.2
				})
			] }));
			case "geo_points": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("polyline", {
					points: "4,19 12,5 20,15",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.2
				}),
				D(4, 19, 1.8, INK),
				D(12, 5, 1.8, INK),
				D(20, 15, 1.8, INK)
			] }));
			case "sci_risk": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				0,
				1,
				2,
				3
			].map((r) => [
				0,
				1,
				2,
				3
			].map((c) => {
				const v = (r + 1) * (c + 1);
				return /* @__PURE__ */ jsx("rect", {
					x: 3 + c * 4.5,
					y: 16.5 - r * 4.5,
					width: 4.3,
					height: 4.3,
					fill: v >= 12 ? "#E53935" : v >= 6 ? "#FB8C00" : v >= 3 ? "#FDD835" : "#43A047"
				}, `${r}${c}`);
			})) }));
			case "sci_signs": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 7,
					cy: 8,
					r: 5,
					fill: "#005EB8"
				}),
				/* @__PURE__ */ jsx("polygon", {
					points: "17,3 22.5,12.5 11.5,12.5",
					fill: "#FFD600",
					stroke: INK,
					strokeWidth: .8
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 14,
					width: 7,
					height: 7,
					fill: "#00843D"
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 17,
					cy: 17.5,
					r: 3.8,
					fill: "#fff",
					stroke: "#D50000",
					strokeWidth: 1.4
				}),
				L(14.5, 20, 19.5, 15, "#D50000", 1.4)
			] }));
			case "sci_forces": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 8,
					y: 8,
					width: 8,
					height: 8,
					fill: "#d6e4f3",
					stroke: INK,
					strokeWidth: 1
				}),
				/* @__PURE__ */ jsx("line", {
					x1: 12,
					y1: 12,
					x2: 12,
					y2: 22,
					stroke: RED,
					strokeWidth: 1.4
				}),
				/* @__PURE__ */ jsx("line", {
					x1: 12,
					y1: 12,
					x2: 12,
					y2: 2,
					stroke: RED,
					strokeWidth: 1.4
				}),
				/* @__PURE__ */ jsx("line", {
					x1: 12,
					y1: 12,
					x2: 22,
					y2: 12,
					stroke: RED,
					strokeWidth: 1.4
				}),
				/* @__PURE__ */ jsx("polygon", {
					points: "12,23 10.5,20 13.5,20",
					fill: RED
				}),
				/* @__PURE__ */ jsx("polygon", {
					points: "12,1 10.5,4 13.5,4",
					fill: RED
				}),
				/* @__PURE__ */ jsx("polygon", {
					points: "23,12 20,10.5 20,13.5",
					fill: RED
				})
			] }));
			case "sci_optics": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(1, 13, 23, 13, "#999", .8),
				/* @__PURE__ */ jsx("ellipse", {
					cx: 12,
					cy: 12,
					rx: 1.8,
					ry: 9,
					fill: "#d6e4f3",
					stroke: BLUE,
					strokeWidth: 1
				}),
				L(3, 7, 12, 7, "#E65100", 1),
				L(12, 7, 22, 19, "#E65100", 1),
				L(3, 7, 22, 17.5, "#E65100", .8)
			] }));
			case "sci_wave": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
				d: "M2 12 Q5 3 8 12 T14 12 T20 12 T26 12",
				fill: "none",
				stroke: BLUE,
				strokeWidth: 1.6
			}), L(2, 12, 22, 12, "#999", .6)] }));
			case "sci_levels": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(4, 21, 20, 21, INK, 1.2),
				L(4, 12, 20, 12, INK, 1.2),
				L(4, 7, 20, 7, INK, 1.2),
				L(4, 4.5, 20, 4.5, INK, 1),
				L(4, 3, 20, 3, INK, .8),
				L(10, 7, 10, 11, BLUE, 1.3),
				/* @__PURE__ */ jsx("polygon", {
					points: "10,12 8.6,9.5 11.4,9.5",
					fill: BLUE
				}),
				L(15, 12, 15, 19.5, RED, 1.3),
				/* @__PURE__ */ jsx("polygon", {
					points: "15,21 13.6,18.5 16.4,18.5",
					fill: RED
				})
			] }));
			case "sci_function": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(2, 12, 22, 12, "#888", .8),
				L(12, 2, 12, 22, "#888", .8),
				/* @__PURE__ */ jsx("path", {
					d: "M3 3 Q12 30 21 3",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.5
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M2 12 Q5.5 5 9 12 T16 12 T23 12",
					fill: "none",
					stroke: "#E65100",
					strokeWidth: 1.2
				})
			] }));
			case "sci_numberline": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(1, 13, 23, 13, INK, 1),
				[
					4,
					8,
					12,
					16,
					20
				].map((x) => /* @__PURE__ */ jsx("line", {
					x1: x,
					y1: 11.5,
					x2: x,
					y2: 14.5,
					stroke: INK,
					strokeWidth: .8
				}, x)),
				L(8, 9, 16, 9, BLUE, 2.5),
				/* @__PURE__ */ jsx("circle", {
					cx: 8,
					cy: 9,
					r: 1.6,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 16,
					cy: 9,
					r: 1.6,
					fill: "#fff",
					stroke: BLUE,
					strokeWidth: 1.2
				})
			] }));
			case "sci_venn": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 9,
					cy: 10,
					r: 6,
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.3
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 15,
					cy: 10,
					r: 6,
					fill: "none",
					stroke: "#E65100",
					strokeWidth: 1.3
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 15,
					r: 6,
					fill: "none",
					stroke: GREEN,
					strokeWidth: 1.3
				})
			] }));
			case "sci_triangle": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("polygon", {
				points: "3,20 21,20 3,4",
				fill: "#d6e4f3",
				stroke: BLUE,
				strokeWidth: 1.4
			}), /* @__PURE__ */ jsx("polyline", {
				points: "3,17 6,17 6,20",
				fill: "none",
				stroke: INK,
				strokeWidth: .8
			})] }));
			case "sci_stats": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(2, 21, 22, 21, "#888", 1),
				[
					[3, 17],
					[6.5, 11],
					[10, 5],
					[13.5, 8],
					[17, 14],
					[20.5, 18]
				].map(([x, y]) => /* @__PURE__ */ jsx("rect", {
					x: x - .2,
					y,
					width: 3.2,
					height: 21 - y,
					fill: BLUE
				}, x)),
				L(11.6, 3, 11.6, 21, "#E65100", 1, "1.5 1")
			] }));
			case "sci_unitcircle": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 12,
					r: 9,
					fill: "none",
					stroke: INK,
					strokeWidth: 1
				}),
				L(1, 12, 23, 12, "#888", .7),
				L(12, 1, 12, 23, "#888", .7),
				L(12, 12, 19.8, 7.5, BLUE, 1.4),
				L(19.8, 7.5, 19.8, 12, BLUE, .8, "1 1"),
				/* @__PURE__ */ jsx("circle", {
					cx: 19.8,
					cy: 7.5,
					r: 1.1,
					fill: BLUE
				})
			] }));
			case "titlepage": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				Page(3, 2, 18, 20, 3.5),
				F(3.7, 2.7, 16.6, 7, BLUE),
				L(6, 6, 15, 6, "#ffffff", 1.8),
				L(6, 13, 12, 13, INK, 1),
				L(6, 18, 10, 18, "#aaaaaa", 1)
			] }));
			case "pageedge": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				Page(3, 2, 18, 20, 3.5),
				F(3.7, 2.7, 16.6, 3, BLUE),
				F(18, 9, 2.3, 4, BLUE),
				L(6, 10, 15, 10),
				L(6, 13.5, 15, 13.5),
				L(6, 17, 13, 17)
			] }));
			case "pullquote":
			case "pq_rules": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(3, 5, 21, 5, BLUE, 1.2),
				T([
					3,
					6,
					18,
					12
				], "“ ”", {
					size: 13,
					bold: true,
					color: BLUE,
					family: "Georgia, serif"
				}),
				L(3, 19, 21, 19, BLUE, 1.2)
			] }));
			case "pq_bar": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(5, 4, 5, 20, BLUE, 2.6),
				L(9, 8, 20, 8, BLUE, 1.4),
				L(9, 12, 18, 12, BLUE, 1.4),
				L(9, 16, 14, 16, INK, 1)
			] }));
			case "pq_marks": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2.5, 5, 19, 14, {
					color: "none",
					fill: "#e4edf7",
					r: 1.5
				}),
				T([
					2,
					2,
					9,
					12
				], "“", {
					size: 16,
					bold: true,
					color: BLUE,
					family: "Georgia, serif"
				}),
				L(10, 11, 19, 11, BLUE, 1.3),
				L(8, 15, 17, 15, BLUE, 1.3)
			] }));
			case "sidebar":
			case "sb_right": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(2, 5, 12, 5),
				L(2, 9, 12, 9),
				L(2, 13, 12, 13),
				L(2, 17, 22, 17),
				L(2, 21, 20, 21),
				R(14, 3, 8, 12, {
					color: "none",
					fill: "#d6e4f3",
					r: 0
				}),
				L(14, 3, 22, 3, BLUE, 1.6)
			] }));
			case "sb_left": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2, 3, 8, 12, {
					color: "none",
					fill: "#d6e4f3",
					r: 0
				}),
				L(2, 3, 10, 3, BLUE, 1.6),
				L(12, 5, 22, 5),
				L(12, 9, 22, 9),
				L(12, 13, 22, 13),
				L(2, 17, 22, 17),
				L(2, 21, 20, 21)
			] }));
			case "sb_full": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				R(2, 5, 20, 14, {
					color: "none",
					fill: "#d6e4f3",
					r: 0
				}),
				L(2, 5, 22, 5, BLUE, 1.6),
				L(5, 10, 19, 10),
				L(5, 14, 17, 14)
			] }));
			case "rating": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				0,
				1,
				2
			].map((i) => /* @__PURE__ */ jsx("polygon", {
				points: starPath(4.5 + i * 7.5, 12, 3.6),
				fill: i < 2 ? "#F9A825" : "none",
				stroke: "#F9A825",
				strokeWidth: 1
			}, i)) }));
			case "rt_dots": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				0,
				1,
				2,
				3
			].map((i) => /* @__PURE__ */ jsx("circle", {
				cx: 4 + i * 5.4,
				cy: 12,
				r: 2.2,
				fill: i < 3 ? GREEN : "none",
				stroke: GREEN,
				strokeWidth: 1
			}, i)) }));
			case "gauge": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("path", {
					d: "M3 17 A9 9 0 0 1 21 17",
					fill: "none",
					stroke: "#d6e4f3",
					strokeWidth: 3.5
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M3 17 A9 9 0 0 1 16.5 9.2",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 3.5
				}),
				T([
					7,
					11,
					10,
					8
				], "%", {
					size: 8,
					bold: true,
					color: BLUE
				})
			] }));
			case "gg_ring": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("circle", {
				cx: 12,
				cy: 12,
				r: 8,
				fill: "none",
				stroke: "#d6e4f3",
				strokeWidth: 3.5
			}), /* @__PURE__ */ jsx("path", {
				d: "M12 4 A8 8 0 1 1 4.4 14.5",
				fill: "none",
				stroke: BLUE,
				strokeWidth: 3.5
			})] }));
			case "steps": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				[
					0,
					1,
					2
				].map((i) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("circle", {
					cx: 4 + i * 8,
					cy: 12,
					r: 3.2,
					fill: BLUE
				}), T([
					1 + i * 8,
					8,
					6,
					8
				], String(i + 1), {
					size: 6,
					bold: true,
					color: "#fff"
				})] }, i)),
				L(7.5, 12, 8.6, 12, BLUE, 1.2),
				L(15.5, 12, 16.6, 12, BLUE, 1.2)
			] }));
			case "st_vertical": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				0,
				1,
				2
			].map((i) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("circle", {
				cx: 5,
				cy: 4.5 + i * 7.5,
				r: 2.8,
				fill: BLUE
			}), L(10, 4.5 + i * 7.5, 21, 4.5 + i * 7.5)] }, i)) }));
			case "gantt": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(2, 3, 2, 21, "#aaaaaa", 1),
				R(4, 4, 8, 3, {
					color: "none",
					fill: BLUE,
					r: 1
				}),
				R(8, 10, 9, 3, {
					color: "none",
					fill: BLUE,
					r: 1
				}),
				R(13, 16, 7, 3, {
					color: "none",
					fill: BLUE,
					r: 1
				}),
				/* @__PURE__ */ jsx("polygon", {
					points: "21,20.5 22.5,22 21,23.5 19.5,22",
					fill: RED
				})
			] }));
			case "chart": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(3, 3, 3, 21, "#888", 1),
				L(3, 21, 21, 21, "#888", 1),
				F(5, 12, 3.2, 9, BLUE),
				F(9.5, 7, 3.2, 14, "#E65100"),
				F(14, 10, 3.2, 11, BLUE),
				F(18.5, 5, 2.5, 16, "#E65100")
			] }));
			case "ch_hbar": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(3, 3, 3, 21, "#888", 1),
				F(3, 5, 14, 3.2, BLUE),
				F(3, 10.4, 18, 3.2, "#E65100"),
				F(3, 15.8, 10, 3.2, BLUE)
			] }));
			case "ch_line": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				L(3, 3, 3, 21, "#888", 1),
				L(3, 21, 21, 21, "#888", 1),
				/* @__PURE__ */ jsx("polyline", {
					points: "5,17 9,11 13,13 17,6 20,8",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.6
				}),
				/* @__PURE__ */ jsx("polyline", {
					points: "5,19 9,16 13,17 17,12 20,13",
					fill: "none",
					stroke: "#E65100",
					strokeWidth: 1.6
				})
			] }));
			case "ch_pie": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 12,
					r: 9,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M12 12 L12 3 A9 9 0 0 1 20.6 14.6 Z",
					fill: "#E65100"
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M12 12 L20.6 14.6 A9 9 0 0 1 9 20.5 Z",
					fill: GREEN
				})
			] }));
			case "icon": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				T([
					1,
					1,
					11,
					11
				], "☎", {
					size: 10,
					color: BLUE
				}),
				T([
					12,
					1,
					11,
					11
				], "✉", {
					size: 10,
					color: "#E65100"
				}),
				T([
					1,
					12,
					11,
					11
				], "★", {
					size: 10,
					color: "#F9A825"
				}),
				T([
					12,
					12,
					11,
					11
				], "⚠", {
					size: 10,
					color: RED
				})
			] }));
			default: return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: R(4, 4, 16, 16, { color: BLUE }) }));
		}
	}
	function DesignPreview({ arg = "title:default", size = 40 }) {
		const [what, style] = arg.split(":");
		const W = 30, H = 38;
		const acc = "#2F5496", ink = "#555", lite = "#c9c9c9";
		const page = /* @__PURE__ */ jsx("rect", {
			x: .75,
			y: .75,
			width: 28.5,
			height: 36.5,
			rx: 1,
			fill: "#fff",
			stroke: "#9a9a9a",
			strokeWidth: .8
		});
		const ln = (x1, y, x2, color = lite, lw = 1) => /* @__PURE__ */ jsx("line", {
			x1,
			y1: y,
			x2,
			y2: y,
			stroke: color,
			strokeWidth: lw,
			strokeLinecap: "round"
		});
		const body = (y0, n = 5, gap = 2.6) => Array.from({ length: n }, (_, i) => /* @__PURE__ */ jsx("g", { children: ln(4, y0 + i * gap, i === n - 1 ? 18 : 26) }, `b${i}`));
		const out = [page];
		const push = (...e) => e.forEach((x, i) => out.push(/* @__PURE__ */ jsx("g", { children: x }, `${out.length}-${i}`)));
		if (what === "title") switch (style) {
			case "band":
				push(/* @__PURE__ */ jsx("rect", {
					x: .75,
					y: .75,
					width: 28.5,
					height: 13,
					fill: acc
				}), ln(4, 6, 22, "#fff", 2.2), ln(4, 10, 15, "#fff", 1.1), ln(4, 33, 11, ink, .8));
				break;
			case "centered":
				push(ln(4, 13, 26, acc, .9), ln(7, 17, 23, ink, 2.2), ln(4, 21, 26, acc, .9), ln(10, 25, 20, ink, .9), ln(12, 28, 18, lite, .9));
				break;
			case "leftbar":
				push(/* @__PURE__ */ jsx("rect", {
					x: .75,
					y: .75,
					width: 5,
					height: 36.5,
					fill: acc
				}), ln(9, 12, 25, acc, 2.2), ln(9, 16, 20, acc, 2.2), ln(9, 21, 17, ink, .9), ln(9, 33, 15, ink, .8));
				break;
			case "minimal":
				push(ln(4, 22, 24, ink, 2.6), /* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 25,
					width: 7,
					height: 1.3,
					fill: acc
				}), ln(4, 29, 14, ink, .9), ln(4, 31.5, 11, lite, .8));
				break;
			case "framed":
				push(/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 3,
					width: 24,
					height: 32,
					fill: "none",
					stroke: acc,
					strokeWidth: 1.4
				}), /* @__PURE__ */ jsx("rect", {
					x: 4.6,
					y: 4.6,
					width: 20.8,
					height: 28.8,
					fill: "none",
					stroke: acc,
					strokeWidth: .5
				}), ln(8, 16, 22, acc, 2.2), ln(10, 21, 20, ink, .9), ln(12, 24, 18, lite, .9));
				break;
			default: push(ln(7, 8, 23, ink, 1.8), ln(10, 11.5, 20, ink, .9), ln(11, 14, 19, lite, .8), ...body(19, 6));
		}
		else if (what === "chapter") switch (style) {
			case "bignumber":
				push(/* @__PURE__ */ jsx("text", {
					x: 26,
					y: 13,
					textAnchor: "end",
					fontFamily: "Georgia, serif",
					fontWeight: 700,
					fontSize: 12,
					fill: acc,
					children: "1"
				}), ln(10, 17, 26, ink, 2), ...body(23, 5));
				break;
			case "band":
				push(/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 4,
					width: 24,
					height: 7,
					fill: acc
				}), /* @__PURE__ */ jsx("text", {
					x: 5,
					y: 9.4,
					fontFamily: "Arial, sans-serif",
					fontWeight: 700,
					fontSize: 4.4,
					fill: "#fff",
					children: "1"
				}), ln(9, 7.5, 22, "#fff", 1.6), ...body(16, 6));
				break;
			case "ruled":
				push(ln(4, 5, 13, acc, .9), ln(4, 9.5, 22, ink, 2), ln(4, 12.5, 26, acc, .9), ...body(17, 6));
				break;
			case "boxed":
				push(/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 4,
					width: 6,
					height: 6,
					fill: acc
				}), /* @__PURE__ */ jsx("text", {
					x: 7,
					y: 8.9,
					textAnchor: "middle",
					fontFamily: "Arial, sans-serif",
					fontWeight: 700,
					fontSize: 4.4,
					fill: "#fff",
					children: "1"
				}), ln(12, 7, 24, ink, 2), ...body(15, 7));
				break;
			case "bar":
				push(/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 3.6,
					width: 1.6,
					height: 7,
					fill: acc
				}), /* @__PURE__ */ jsx("text", {
					x: 7.5,
					y: 9,
					fontFamily: "Arial, sans-serif",
					fontWeight: 700,
					fontSize: 4.6,
					fill: ink,
					children: "1"
				}), ln(12, 7, 24, ink, 2), ...body(15, 7));
				break;
			case "centered":
				push(ln(10, 5, 20, acc, .9), ln(6, 9.5, 24, ink, 2), ln(11, 13, 19, acc, .6), ...body(18, 6));
				break;
			default: push(ln(4, 5, 12, ink, .9), ln(4, 9.5, 22, ink, 2), ...body(15, 7));
		}
		else switch (style) {
			case "band":
				push(/* @__PURE__ */ jsx("rect", {
					x: .75,
					y: .75,
					width: 28.5,
					height: 4.5,
					fill: acc
				}), ln(3, 3, 11, "#fff", .8), /* @__PURE__ */ jsx("circle", {
					cx: 26.5,
					cy: 3,
					r: .8,
					fill: "#fff"
				}), ...body(9, 9));
				break;
			case "rule":
				push(ln(3, 3.4, 11, acc, .7), /* @__PURE__ */ jsx("circle", {
					cx: 26.5,
					cy: 3.2,
					r: .7,
					fill: acc
				}), ln(3, 5, 27, acc, .6), ...body(9, 9));
				break;
			case "thumb":
				push(/* @__PURE__ */ jsx("rect", {
					x: 26,
					y: 9,
					width: 3.3,
					height: 6,
					rx: .8,
					fill: acc
				}), ...Array.from({ length: 9 }, (_, i) => /* @__PURE__ */ jsx("g", { children: ln(4, 6 + i * 3, i === 8 ? 16 : 23) }, `t${i}`)));
				break;
			default: push(...body(6, 10));
		}
		return /* @__PURE__ */ jsx("svg", {
			className: "kicon",
			width: Math.round(size * W / H),
			height: size,
			viewBox: `0 0 ${W} ${H}`,
			"aria-hidden": "true",
			children: out
		});
	}
	function Toc(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2, 17, 20, 3.5),
			L(6, 7, 12, 7, BLUE, 1.6),
			L(12.5, 7, 15.5, 7, INK, .9, "0.8 1.2"),
			L(16.5, 7, 17, 7, INK, 1.4),
			L(8, 11, 13, 11, INK, 1.2),
			L(13.5, 11, 15.5, 11, INK, .9, "0.8 1.2"),
			L(16.5, 11, 17, 11, INK, 1.4),
			L(8, 14, 12, 14, INK, 1.2),
			L(12.5, 14, 15.5, 14, INK, .9, "0.8 1.2"),
			L(16.5, 14, 17, 14, INK, 1.4),
			L(6, 18, 11, 18, BLUE, 1.6),
			L(11.5, 18, 15.5, 18, INK, .9, "0.8 1.2"),
			L(16.5, 18, 17, 18, INK, 1.4)
		] }));
	}
	function TableOfFigures(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2, 17, 20, 3.5),
			R(6, 5.5, 6, 4.5, {
				fill: "#cfe3f8",
				color: BLUE,
				lw: 1,
				r: .5
			}),
			P([
				[6.5, 9.5],
				[8.5, 7.3],
				[10, 8.6],
				[11.5, 9.5]
			], {
				closed: false,
				color: GREEN,
				lw: .9
			}),
			L(6, 13, 13, 13, INK, 1.2),
			L(13.5, 13, 15.5, 13, INK, .9, "0.8 1.2"),
			L(16.5, 13, 17, 13, INK, 1.4),
			L(6, 16.5, 12, 16.5, INK, 1.2),
			L(12.5, 16.5, 15.5, 16.5, INK, .9, "0.8 1.2"),
			L(16.5, 16.5, 17, 16.5, INK, 1.4)
		] }));
	}
	function UpdateToc(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2, 14, 18, 3),
			L(6, 7, 13, 7, INK, 1.1),
			L(6, 10, 12, 10, INK, 1.1),
			L(6, 13, 11, 13, INK, 1.1),
			/* @__PURE__ */ jsx("path", {
				d: "M21 15.5a4.5 4.5 0 1 1-1.3-3.2",
				fill: "none",
				stroke: GREEN,
				strokeWidth: 1.6
			}),
			P([
				[20.2, 10],
				[20.4, 13],
				[17.4, 12.6]
			], {
				fill: GREEN,
				color: GREEN,
				lw: 1
			})
		] }));
	}
	function RemoveToc(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2, 14, 18, 3),
			L(6, 7, 13, 7, INK, 1.1),
			L(6, 10, 12, 10, INK, 1.1),
			L(14, 14, 21, 21, RED, 2),
			L(21, 14, 14, 21, RED, 2)
		] }));
	}
	function Themes(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 2.5, 19, 19, {
				fill: PAPER,
				lw: 1.2,
				r: 1
			}),
			T([
				3,
				2,
				12,
				11
			], "Aa", {
				size: 10,
				color: INK
			}),
			F(4, 15, 4, 4, "#4472C4"),
			F(8.5, 15, 4, 4, "#ED7D31"),
			F(13, 15, 4, 4, "#A5A5A5"),
			F(17.5, 15, 3, 4, "#FFC000")
		] }));
	}
	function DesignColors(p) {
		var _p$arg;
		const [a, b] = ((_p$arg = p.arg) !== null && _p$arg !== void 0 ? _p$arg : "#4472C4|#ED7D31").split("|");
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			F(3, 3, 9, 9, a),
			F(12, 3, 9, 9, b),
			F(3, 12, 9, 9, "#FFC000"),
			F(12, 12, 9, 9, "#A5A5A5"),
			R(3, 3, 18, 18, {
				lw: .6,
				r: 0
			})
		] }));
	}
	function DesignFonts(p) {
		return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: T([
			0,
			1,
			24,
			22
		], "Aa", {
			size: 17,
			family: SERIF
		}) }));
	}
	function ParaSpacing(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			L(9, 5, 21, 5),
			L(9, 9, 21, 9),
			L(9, 15, 21, 15),
			L(9, 19, 17, 19),
			L(5, 4, 5, 20, BLUE, 1.2),
			P([
				[3, 6.5],
				[5, 3.5],
				[7, 6.5]
			], {
				closed: false,
				color: BLUE,
				lw: 1.2
			}),
			P([
				[3, 17.5],
				[5, 20.5],
				[7, 17.5]
			], {
				closed: false,
				color: BLUE,
				lw: 1.2
			})
		] }));
	}
	function SetDefault(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [C(12, 12, 8.5, GREEN, 1.6), P([
			[7.5, 12.5],
			[10.8, 15.6],
			[16.8, 8.8]
		], {
			closed: false,
			color: GREEN,
			lw: 1.8
		})] }));
	}
	function Watermark(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [Page(4, 2, 16, 20, 3.5), /* @__PURE__ */ jsx("text", {
			x: 12,
			y: 13.5,
			textAnchor: "middle",
			dominantBaseline: "central",
			fontFamily: SANS,
			fontSize: 9,
			fontWeight: 700,
			fill: "none",
			stroke: RED,
			strokeWidth: .7,
			transform: "rotate(-45 12 13)",
			children: "A"
		})] }));
	}
	function PageColor(p) {
		var _p$arg2, _p$arg3;
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2, 14, 18, 3),
			P([
				[13, 9],
				[19, 9],
				[20, 16],
				[12, 16]
			], {
				fill: (_p$arg2 = p.arg) !== null && _p$arg2 !== void 0 ? _p$arg2 : "#FFF2CC",
				color: INK,
				lw: 1.1
			}),
			/* @__PURE__ */ jsx("path", {
				d: "M21 17.5c0 1.5 1.6 1.5 1.6 0l-0.8-1.6z",
				fill: BLUE,
				stroke: "none"
			}),
			F(3, 21, 18, 2.5, (_p$arg3 = p.arg) !== null && _p$arg3 !== void 0 ? _p$arg3 : "#FFC000")
		] }));
	}
	function PageBorders(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [R(5, 2, 14, 20, {
			fill: PAPER,
			lw: 1.4,
			r: 0
		}), R(7, 4, 10, 16, {
			color: "#d9822b",
			lw: 1.6,
			r: 0
		})] }));
	}
	function StyleSetTile({ arg = "default|#2F5496|#ED7D31", width = 64, height = 52 }) {
		const [set, accent, second] = arg.split("|");
		const w = width, h = height;
		const col = set === "default" ? "#222" : accent;
		const fam = set === "basic" || set === "shaded" || set === "lines_accent" ? SANS : SERIF;
		const title = set === "elegant" ? "TITLE" : "Title";
		const anchor = set === "centered" ? "middle" : "start";
		const x = set === "centered" ? w / 2 : 5;
		const lines = [
			0,
			1,
			2,
			3
		].map((i) => /* @__PURE__ */ jsx("line", {
			x1: 5,
			x2: w - 5 - (i === 3 ? 14 : 0),
			y1: 33 + i * 4.5,
			y2: 33 + i * 4.5,
			stroke: "#9aa0a6",
			strokeWidth: 1
		}, i));
		return /* @__PURE__ */ jsxs("svg", {
			className: "kicon",
			width: w,
			height: h,
			viewBox: `0 0 ${w} ${h}`,
			"aria-hidden": "true",
			children: [
				/* @__PURE__ */ jsx("rect", {
					x: .5,
					y: .5,
					width: w - 1,
					height: h - 1,
					fill: "#fff",
					stroke: "#d0d0d0"
				}),
				/* @__PURE__ */ jsx("text", {
					x,
					y: 10,
					textAnchor: anchor,
					dominantBaseline: "central",
					fontFamily: fam,
					fontSize: 10,
					fontWeight: set === "elegant" || set === "lines_accent" ? 400 : 700,
					fill: set === "shaded" ? "#222" : col,
					children: title
				}),
				set === "shaded" && /* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 17,
					width: w - 8,
					height: 9,
					fill: accent
				}),
				/* @__PURE__ */ jsx("text", {
					x: set === "centered" ? w / 2 : set === "shaded" ? 7 : 5,
					y: 21.5,
					textAnchor: anchor,
					dominantBaseline: "central",
					fontFamily: fam,
					fontSize: 7,
					fontWeight: set === "elegant" ? 400 : 700,
					fill: set === "shaded" ? "#fff" : col,
					children: set === "elegant" ? "HEADING 1" : set === "casual" ? /* @__PURE__ */ jsxs(Fragment, { children: [/* @__PURE__ */ jsx("tspan", {
						fill: second,
						children: "1 "
					}), "Heading 1"] }) : "Heading 1"
				}),
				(set === "lines" || set === "lines_accent") && /* @__PURE__ */ jsx("line", {
					x1: 5,
					x2: w - 5,
					y1: 27,
					y2: 27,
					stroke: set === "lines" ? "#222" : second,
					strokeWidth: set === "lines" ? .7 : 1.3
				}),
				lines
			]
		});
	}
	function PrefGeneral(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(6, 3, 12, 18, {
				fill: PAPER,
				lw: 1.3,
				r: 2
			}),
			R(9, 6, 6, 12, {
				lw: 1.1,
				r: 1
			}),
			R(9.5, 6.5, 5, 5.5, {
				fill: "#9aa0a6",
				lw: 0,
				r: .8
			})
		] }));
	}
	function PrefRibbon(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 4, 19, 16, {
				fill: PAPER,
				lw: 1.3,
				r: 1.5
			}),
			F(3.2, 4.7, 17.6, 3.3, "#9ec5f8"),
			L(5, 11, 9, 11, INK, 1.1),
			L(11, 11, 14, 11, INK, 1.1),
			L(16, 11, 19, 11, INK, 1.1),
			L(5, 14, 8, 14, INK, 1.1),
			L(11, 14, 15, 14, INK, 1.1)
		] }));
	}
	function PrefEdit(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(3, 2, 14, 19, 3),
			L(6, 8, 13, 8, INK, 1.1),
			L(6, 11, 12, 11, INK, 1.1),
			L(6, 14, 10, 14, INK, 1.1),
			P([
				[20.5, 8],
				[22.5, 10],
				[14, 18.5],
				[11.5, 19],
				[12, 16.5]
			], {
				fill: "#9ec5f8",
				color: BLUE,
				lw: 1
			})
		] }));
	}
	function PrefAutoCorrect(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			T([
				0,
				6,
				16,
				12
			], "ABC", {
				size: 7.5,
				bold: true
			}),
			L(1.5, 17, 14.5, 17, RED, 1.4, "1.5 1"),
			P([
				[19, 3],
				[15.5, 11],
				[18.5, 11],
				[16.5, 20],
				[21.5, 9.5],
				[18.5, 9.5],
				[20.5, 3]
			], {
				fill: "#f39c12",
				color: "#d35400",
				lw: .8
			})
		] }));
	}
	function PrefAccess(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			Page(4, 2, 15, 20, 3.5),
			C(11.5, 8, 1.7, BLUE, 1.2, BLUE),
			L(7.5, 11, 15.5, 11, BLUE, 1.4),
			L(11.5, 11, 11.5, 15, BLUE, 1.4),
			L(11.5, 15, 9, 19, BLUE, 1.4),
			L(11.5, 15, 14, 19, BLUE, 1.4)
		] }));
	}
	function PrefUser(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			R(2.5, 5, 19, 14, {
				fill: PAPER,
				lw: 1.3,
				r: 1.5
			}),
			F(3.2, 5.7, 17.6, 2.6, BLUE),
			C(8, 12.5, 2, INK, 1.1),
			/* @__PURE__ */ jsx("path", {
				d: "M4.8 17.5c0.6-2.2 5.8-2.2 6.4 0",
				fill: "none",
				stroke: INK,
				strokeWidth: 1.1
			}),
			L(13, 12, 19, 12, INK, 1.1),
			L(13, 15, 18, 15, INK, 1.1)
		] }));
	}
	function PrefFiles(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("path", {
				d: "M2.5 7.5V18.5H18V9.5H10L8.5 7.5Z",
				fill: "#c3d6ea",
				stroke: INK,
				strokeWidth: 1.2,
				strokeLinejoin: "round"
			}),
			C(17, 15, 3.2, INK, 1.4, "#fff"),
			L(19.3, 17.3, 22, 20, INK, 1.8)
		] }));
	}
	function DrawTool(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[19, 2.5],
				[21.5, 5],
				[10, 16.5],
				[6.5, 17.5],
				[7.5, 14]
			], {
				fill: PAPER,
				lw: 1.1
			}),
			L(16.5, 5, 19, 7.5, INK, 1),
			/* @__PURE__ */ jsx("path", {
				d: "M3 21c2-3 4 0 6-1.5s1-3 3-2.5 2 2 4 1",
				fill: "none",
				stroke: RED,
				strokeWidth: 1.3
			})
		] }));
	}
	function EraserTool(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			P([
				[13, 3],
				[21, 11],
				[14, 18],
				[6, 10]
			], {
				fill: "#e8b8f0",
				color: "#8e44ad",
				lw: 1.1
			}),
			P([
				[6, 10],
				[14, 18],
				[11, 21],
				[3, 13]
			], {
				fill: "#fff",
				color: "#8e44ad",
				lw: 1.1
			}),
			/* @__PURE__ */ jsx("path", {
				d: "M13 21.5c2-1.5 3 0 5-1s2-1 3 0",
				fill: "none",
				stroke: INK,
				strokeWidth: 1
			})
		] }));
	}
	function AddPen(p) {
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [L(12, 4, 12, 20, GREEN, 1.6), L(4, 12, 20, 12, GREEN, 1.6)] }));
	}
	function InkPen({ arg = "pen|#000000", width = 26, height = 52 }) {
		const [kind, color] = arg.split("|");
		const hl = kind === "highlighter", pencil = kind === "pencil";
		const light = /^#?f{6}$/i.test(color.replace("#", "")) || color.toUpperCase() === "#FFFFFF";
		return /* @__PURE__ */ jsxs("svg", {
			className: "kicon",
			width,
			height,
			viewBox: "0 0 26 52",
			"aria-hidden": "true",
			children: [
				/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 2,
					width: 18,
					height: hl ? 30 : 32,
					rx: hl ? 1 : 2,
					fill: pencil ? "#8a8a8a" : color,
					stroke: "#222",
					strokeWidth: 1.2
				}),
				pencil && /* @__PURE__ */ jsxs("#frag", { children: [/* @__PURE__ */ jsx("line", {
					x1: 10,
					y1: 2,
					x2: 10,
					y2: 34,
					stroke: "#555"
				}), /* @__PURE__ */ jsx("line", {
					x1: 16,
					y1: 2,
					x2: 16,
					y2: 34,
					stroke: "#555"
				})] }),
				hl ? /* @__PURE__ */ jsxs(Fragment, { children: [/* @__PURE__ */ jsx("path", {
					d: "M4 32 L22 32 L20 42 L6 42 Z",
					fill: "#fff",
					stroke: "#222",
					strokeWidth: 1.2
				}), /* @__PURE__ */ jsx("path", {
					d: "M7 42 L19 42 L19 47 L7 49 Z",
					fill: color,
					stroke: "#222",
					strokeWidth: 1
				})] }) : /* @__PURE__ */ jsxs(Fragment, { children: [/* @__PURE__ */ jsx("path", {
					d: `M4 34 L22 34 L14.5 47 L11.5 47 Z`,
					fill: pencil ? "#f5deb3" : "#fff",
					stroke: "#222",
					strokeWidth: 1.2
				}), /* @__PURE__ */ jsx("path", {
					d: "M11.5 47 L14.5 47 L13 50.5 Z",
					fill: pencil ? "#555" : light ? "#ddd" : color,
					stroke: "#222",
					strokeWidth: .8
				})] })
			]
		});
	}
	function bibStyleIcon(s, p) {
		const ay = s.endsWith("nat"), cited = [
			"unsrt",
			"unsrtnat",
			"ieeetr"
		].includes(s), init = [
			"abbrv",
			"abbrvnat",
			"ieeetr"
		].includes(s);
		return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
			/* @__PURE__ */ jsx("rect", {
				x: 1.5,
				y: 2.5,
				width: 21,
				height: 8,
				rx: 1.5,
				fill: "#EEF4FC",
				stroke: BLUE,
				strokeWidth: .6
			}),
			/* @__PURE__ */ jsx("text", {
				x: 12,
				y: 8.9,
				fontSize: 6,
				fontWeight: 700,
				fill: BLUE,
				textAnchor: "middle",
				fontFamily: "Georgia",
				children: ay ? "(A 23)" : "[1]"
			}),
			/* @__PURE__ */ jsx("text", {
				x: 2,
				y: 19.5,
				fontSize: 5.6,
				fontWeight: 700,
				fill: cited ? "#E65100" : "#2E7D32",
				fontFamily: "Helvetica",
				children: cited ? "1 2 3" : "A→Z"
			}),
			init ? /* @__PURE__ */ jsx("text", {
				x: 22,
				y: 19.5,
				fontSize: 5.6,
				fill: INK,
				textAnchor: "end",
				fontFamily: "Georgia",
				children: "J."
			}) : null,
			/* @__PURE__ */ jsx("line", {
				x1: 2,
				y1: 22,
				x2: 22,
				y2: 22,
				stroke: "#bbb",
				strokeWidth: .8
			})
		] }));
	}
	function OfficeIcon(_ref28) {
		let { arg = "fintable" } = _ref28, p = _objectWithoutProperties(_ref28, _excluded28);
		const l = (x1, y1, x2, y2, c = INK, w = 1.2) => /* @__PURE__ */ jsx("line", {
			x1,
			y1,
			x2,
			y2,
			stroke: c,
			strokeWidth: w,
			strokeLinecap: "round"
		});
		const page = /* @__PURE__ */ jsx("rect", {
			x: 4,
			y: 2,
			width: 16,
			height: 20,
			rx: 1,
			fill: "#fff",
			stroke: INK,
			strokeWidth: 1
		});
		const rows = (y0, n, gap = 3) => Array.from({ length: n }, (_, i) => /* @__PURE__ */ jsx("g", { children: l(7, y0 + i * gap, 17, y0 + i * gap, "#999", 1) }, i));
		if (arg.startsWith("bibstyle_")) return bibStyleIcon(arg.slice(9), p);
		switch (arg) {
			case "letterhead": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 2,
					width: 16,
					height: 5,
					fill: BLUE
				}),
				l(6, 4.5, 13, 4.5, "#fff", 1.5),
				rows(11, 4)
			] }));
			case "signature": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
				d: "M3 15 C6 6, 8 18, 11 11 S 15 15, 21 9",
				fill: "none",
				stroke: BLUE,
				strokeWidth: 1.4
			}), l(3, 19, 21, 19)] }));
			case "formfields": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(3, 6, 8, 6, "#999"),
				/* @__PURE__ */ jsx("rect", {
					x: 10,
					y: 3.5,
					width: 11,
					height: 5,
					fill: "#eef4fb",
					stroke: BLUE
				}),
				l(3, 14, 8, 14, "#999"),
				/* @__PURE__ */ jsx("rect", {
					x: 10,
					y: 11.5,
					width: 11,
					height: 5,
					fill: "#eef4fb",
					stroke: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 10,
					y: 18.5,
					width: 3.5,
					height: 3.5,
					fill: "#fff",
					stroke: BLUE
				}),
				l(10.8, 20.2, 11.8, 21.2, GREEN, 1),
				l(11.8, 21.2, 13, 19.2, GREEN, 1)
			] }));
			case "agenda": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [page, [
				7,
				11,
				15,
				19
			].map((y) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("circle", {
				cx: 7.5,
				cy: y,
				r: 1,
				fill: BLUE
			}), l(10, y, 17, y, "#999", 1)] }, y))] }));
			case "actions": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				5,
				12,
				19
			].map((y, i) => /* @__PURE__ */ jsxs("g", { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: y - 2.5,
					width: 5,
					height: 5,
					rx: 1,
					fill: i === 0 ? "#e5f3e5" : "#fff",
					stroke: i === 0 ? GREEN : INK
				}),
				i === 0 && l(4, y, 5.5, y + 1.3, GREEN),
				i === 0 && l(5.5, y + 1.3, 7.2, y - 1.3, GREEN),
				l(10.5, y, 21, y, "#999")
			] }, y)) }));
			case "certificate": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 4,
					width: 20,
					height: 14,
					fill: "#fff",
					stroke: BLUE,
					strokeWidth: 1.6
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 3.5,
					y: 5.5,
					width: 17,
					height: 11,
					fill: "none",
					stroke: BLUE,
					strokeWidth: .5
				}),
				l(7, 9, 17, 9, BLUE, 1.6),
				l(8, 12.5, 16, 12.5, "#999", 1),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 18,
					r: 2.6,
					fill: "#E65100"
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M10.6 20 L10 23 L12 22 L14 23 L13.4 20",
					fill: "#E65100"
				})
			] }));
			case "stamp": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: /* @__PURE__ */ jsxs("g", {
				transform: "rotate(-14 12 12)",
				children: [/* @__PURE__ */ jsx("rect", {
					x: 2.5,
					y: 7,
					width: 19,
					height: 10,
					rx: 1.5,
					fill: "none",
					stroke: RED,
					strokeWidth: 1.8
				}), /* @__PURE__ */ jsx("text", {
					x: 12,
					y: 14.3,
					textAnchor: "middle",
					fontSize: 6,
					fontWeight: 800,
					fill: RED,
					fontFamily: "Arial",
					children: "OK"
				})]
			}) }));
			case "calendar": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 4,
					width: 18,
					height: 17,
					rx: 1.5,
					fill: "#fff",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 4,
					width: 18,
					height: 4.5,
					fill: BLUE
				}),
				l(7.5, 2.5, 7.5, 6, INK, 1.4),
				l(16.5, 2.5, 16.5, 6, INK, 1.4),
				[
					0,
					1,
					2
				].map((r) => [
					0,
					1,
					2,
					3
				].map((c) => /* @__PURE__ */ jsx("rect", {
					x: 5 + c * 3.8,
					y: 10.5 + r * 3.4,
					width: 2.6,
					height: 2.2,
					fill: r === 1 && c === 2 ? "#E65100" : "#c9d6e6"
				}, `${r}${c}`)))
			] }));
			case "fintable": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 18, 6, INK, 1.4),
				[9, 12].map((y) => /* @__PURE__ */ jsxs("g", { children: [l(7, y, 11, y, "#999", 1), l(14, y, 18, y, BLUE, 1)] }, y)),
				l(13, 14.5, 18, 14.5, INK, .8),
				l(7, 17, 11, 17, INK, 1.4),
				l(14, 17, 18, 17, INK, 1.4),
				l(13, 19, 18, 19, INK, .7),
				l(13, 20, 18, 20, INK, .7)
			] }));
			case "invoice": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				/* @__PURE__ */ jsx("text", {
					x: 7,
					y: 8,
					fontSize: 5,
					fontWeight: 800,
					fill: BLUE,
					fontFamily: "Arial",
					children: "£"
				}),
				l(12, 6, 17, 6, "#999", 1),
				rows(11, 3),
				l(12, 19.5, 17, 19.5, INK, 1.6)
			] }));
			case "budget": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [[
				[
					4,
					12,
					9
				],
				[
					10,
					8,
					12
				],
				[
					16,
					14,
					11
				]
			].map(([x, b, a]) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("rect", {
				x,
				y: 21 - b,
				width: 2.6,
				height: b,
				fill: "#c9d6e6"
			}), /* @__PURE__ */ jsx("rect", {
				x: x + 2.6,
				y: 21 - a,
				width: 2.6,
				height: a,
				fill: a > b ? RED : GREEN
			})] }, x)), l(2, 21, 22, 21)] }));
			case "loan": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("path", {
					d: "M3 5 Q 12 7, 21 20",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.6
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M3 20 Q 12 18, 21 5",
					fill: "none",
					stroke: "#E65100",
					strokeWidth: 1.2,
					strokeDasharray: "2 1.5"
				}),
				l(3, 21, 21, 21),
				l(3, 3, 3, 21)
			] }));
			case "kpi": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 5,
					width: 9,
					height: 14,
					rx: 1.5,
					fill: "#fff",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 13,
					y: 5,
					width: 9,
					height: 14,
					rx: 1.5,
					fill: "#fff",
					stroke: INK
				}),
				l(4, 9, 9, 9, "#999", 1),
				l(4, 13, 9, 13, INK, 2.2),
				l(15, 9, 20, 9, "#999", 1),
				l(15, 13, 20, 13, INK, 2.2),
				/* @__PURE__ */ jsx("polygon", {
					points: "4,17.5 6,17.5 5,15.8",
					fill: GREEN
				}),
				/* @__PURE__ */ jsx("polygon", {
					points: "15,15.8 17,15.8 16,17.5",
					fill: RED
				})
			] }));
			case "waterfall": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 8,
					width: 3.5,
					height: 13,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 6.5,
					y: 4,
					width: 3.5,
					height: 4,
					fill: GREEN
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 11,
					y: 4,
					width: 3.5,
					height: 7,
					fill: RED
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 15.5,
					y: 11,
					width: 3.5,
					height: 3,
					fill: RED
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 20,
					y: 14,
					width: 2.5,
					height: 7,
					fill: BLUE
				}),
				l(1.5, 21, 22.5, 21, INK, .8)
			] }));
			case "floorplan": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 3,
					width: 18,
					height: 18,
					fill: "#fff",
					stroke: INK,
					strokeWidth: 2
				}),
				l(12, 3, 12, 13, INK, 2),
				l(3, 13, 8, 13, INK, 2),
				l(11, 13, 21, 13, INK, 2),
				/* @__PURE__ */ jsx("path", {
					d: "M8 13 A3 3 0 0 1 11 16",
					fill: "none",
					stroke: BLUE,
					strokeWidth: .8
				}),
				l(14, 21, 19, 21, "#fff", 2),
				l(14, 21, 19, 21, BLUE, .7)
			] }));
			case "titleblock": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 6,
					width: 20,
					height: 12,
					fill: "#fff",
					stroke: INK,
					strokeWidth: 1.2
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 6,
					width: 6,
					height: 12,
					fill: BLUE
				}),
				l(8, 10, 22, 10, INK, .6),
				l(8, 14, 22, 14, INK, .6),
				l(12.7, 14, 12.7, 18, INK, .6),
				l(17.3, 14, 17.3, 18, INK, .6),
				l(9.5, 8, 15, 8, INK, 1.4)
			] }));
			case "scalebar": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				[
					0,
					1,
					2,
					3
				].map((i) => /* @__PURE__ */ jsx("rect", {
					x: 2 + i * 3.5,
					y: 17,
					width: 3.5,
					height: 2.2,
					fill: i % 2 ? "#fff" : INK,
					stroke: INK,
					strokeWidth: .6
				}, i)),
				/* @__PURE__ */ jsx("polygon", {
					points: "18.5,3 16,12 18.5,10.5",
					fill: INK
				}),
				/* @__PURE__ */ jsx("polygon", {
					points: "18.5,3 21,12 18.5,10.5",
					fill: "#fff",
					stroke: INK,
					strokeWidth: .6
				}),
				/* @__PURE__ */ jsx("text", {
					x: 18.5,
					y: 16,
					textAnchor: "middle",
					fontSize: 4.5,
					fontWeight: 700,
					fill: INK,
					fontFamily: "Arial",
					children: "N"
				})
			] }));
			case "rooms": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 18, 6, INK, 1.2),
				[
					9,
					12,
					15
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [l(7, y, 12, y, "#999", 1), l(14.5, y, 17, y, BLUE, 1)] }, y)),
				/* @__PURE__ */ jsx("text", {
					x: 15.5,
					y: 20.5,
					textAnchor: "middle",
					fontSize: 4,
					fontWeight: 700,
					fill: BLUE,
					fontFamily: "Arial",
					children: "m²"
				})
			] }));
			case "revisions": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [page, [
				7,
				11,
				15,
				19
			].map((y, i) => /* @__PURE__ */ jsxs("g", { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 8,
					cy: y,
					r: 1.6,
					fill: "#fff",
					stroke: i === 3 ? "#E65100" : BLUE
				}),
				/* @__PURE__ */ jsx("text", {
					x: 8,
					y: y + 1,
					textAnchor: "middle",
					fontSize: 2.6,
					fontWeight: 700,
					fill: INK,
					fontFamily: "Arial",
					children: "ABCD"[i]
				}),
				l(11, y, 17, y, "#999", 1)
			] }, y))] }));
			case "pfd": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 1.5,
					y: 6,
					width: 5,
					height: 10,
					rx: 2,
					fill: "#fff",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 15,
					r: 3,
					fill: "#fff",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("polygon", {
					points: "10.8,13.3 14,15 10.8,16.7",
					fill: INK
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 17.5,
					y: 4,
					width: 5,
					height: 14,
					rx: 2,
					fill: "#fff",
					stroke: INK
				}),
				l(6.5, 15, 9, 15, BLUE, 1.4),
				l(15, 15, 17.5, 15, BLUE, 1.4)
			] }));
			case "streamtable": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 18, 6, INK, 1.2),
				[
					9,
					12,
					15,
					18
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [
					l(7, y, 10, y, "#999", 1),
					l(12, y, 14, y, BLUE, 1),
					l(15.5, y, 17.5, y, BLUE, 1)
				] }, y))
			] }));
			case "massbalance": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 8,
					y: 7,
					width: 8,
					height: 10,
					rx: 1,
					fill: "#fff",
					stroke: INK
				}),
				l(2, 9, 8, 9, BLUE, 1.6),
				l(2, 15, 8, 15, BLUE, 1.6),
				l(16, 12, 22, 12, GREEN, 1.6),
				/* @__PURE__ */ jsx("text", {
					x: 12,
					y: 13.8,
					textAnchor: "middle",
					fontSize: 5,
					fontWeight: 800,
					fill: INK,
					fontFamily: "Arial",
					children: "Σ"
				})
			] }));
			case "quantum": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(2, 8, 22, 8),
				l(2, 16, 22, 16),
				/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 5,
					width: 6,
					height: 6,
					fill: "#fff",
					stroke: BLUE,
					strokeWidth: 1.2
				}),
				/* @__PURE__ */ jsx("text", {
					x: 7,
					y: 10,
					fontSize: 5.5,
					textAnchor: "middle",
					fill: INK,
					fontWeight: 700,
					children: "H"
				}),
				l(14, 8, 14, 18.5),
				/* @__PURE__ */ jsx("circle", {
					cx: 14,
					cy: 8,
					r: 1.4,
					fill: INK
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 14,
					cy: 16,
					r: 2.6,
					fill: "#fff",
					stroke: INK,
					strokeWidth: 1
				}),
				l(11.4, 16, 16.6, 16, INK, 1),
				/* @__PURE__ */ jsx("rect", {
					x: 17.5,
					y: 5,
					width: 4.5,
					height: 6,
					fill: "#fff",
					stroke: BLUE,
					strokeWidth: 1.1
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M18.3 9.8 A 2.2 2.2 0 0 1 21.2 9.8",
					fill: "none",
					stroke: INK,
					strokeWidth: .8
				})
			] }));
			case "commdiag": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("text", {
					x: 4,
					y: 8,
					fontSize: 6.5,
					fontStyle: "italic",
					fill: INK,
					fontFamily: "Georgia",
					children: "A"
				}),
				/* @__PURE__ */ jsx("text", {
					x: 17,
					y: 8,
					fontSize: 6.5,
					fontStyle: "italic",
					fill: INK,
					fontFamily: "Georgia",
					children: "B"
				}),
				/* @__PURE__ */ jsx("text", {
					x: 4,
					y: 21,
					fontSize: 6.5,
					fontStyle: "italic",
					fill: INK,
					fontFamily: "Georgia",
					children: "C"
				}),
				/* @__PURE__ */ jsx("text", {
					x: 17,
					y: 21,
					fontSize: 6.5,
					fontStyle: "italic",
					fill: INK,
					fontFamily: "Georgia",
					children: "D"
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M9 6 H15 M13.5 4.6 L15 6 L13.5 7.4 M9 19 H15 M13.5 17.6 L15 19 L13.5 20.4 M6 9.5 V15 M4.6 13.5 L6 15 L7.4 13.5 M19 9.5 V15 M17.6 13.5 L19 15 L20.4 13.5",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.1
				})
			] }));
			case "kmap": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 4,
					width: 17,
					height: 17,
					fill: "#fff",
					stroke: INK,
					strokeWidth: 1
				}),
				l(8.25, 4, 8.25, 21, "#999", .6),
				l(12.5, 4, 12.5, 21, "#999", .6),
				l(16.75, 4, 16.75, 21, "#999", .6),
				l(4, 8.25, 21, 8.25, "#999", .6),
				l(4, 12.5, 21, 12.5, "#999", .6),
				l(4, 16.75, 21, 16.75, "#999", .6),
				/* @__PURE__ */ jsx("rect", {
					x: 8.6,
					y: 8.6,
					width: 7.8,
					height: 3.6,
					rx: 1.8,
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.3
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 4.4,
					y: 12.9,
					width: 3.6,
					height: 7.8,
					rx: 1.8,
					fill: "none",
					stroke: "#C62828",
					strokeWidth: 1.3
				})
			] }));
			case "timing": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
				d: "M2 9 H5 V4 H8 V9 H11 V4 H14 V9 H17 V4 H20 V9 H22",
				fill: "none",
				stroke: INK,
				strokeWidth: 1.2
			}), /* @__PURE__ */ jsx("path", {
				d: "M2 19 L4 15 H11 L13 19 L11 23 H4 Z M13 19 L15 15 H20 L22 19 L20 23 H15 Z",
				fill: "#fff",
				stroke: BLUE,
				strokeWidth: 1.1,
				transform: "translate(0 -2)"
			})] }));
			case "mccabe": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(3, 21, 21, 21),
				l(3, 21, 3, 3),
				l(3, 21, 21, 3, "#999", .7),
				/* @__PURE__ */ jsx("path", {
					d: "M3 21 Q 5 6, 21 3",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.4
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M19 19 H 12 V 13 H 7.5 V 9 H 5 V 6.5",
					fill: "none",
					stroke: RED,
					strokeWidth: 1
				})
			] }));
			case "ternary": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("polygon", {
					points: "12,3 22,20 2,20",
					fill: "#fff",
					stroke: INK,
					strokeWidth: 1.2
				}),
				l(7, 11.5, 17, 11.5, "#ccc", .6),
				l(9.5, 20, 14.5, 11.5, "#ccc", .6),
				/* @__PURE__ */ jsx("circle", {
					cx: 11,
					cy: 14,
					r: 1.3,
					fill: RED
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 15,
					cy: 17,
					r: 1.3,
					fill: RED
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 8,
					cy: 17.5,
					r: 1.3,
					fill: RED
				})
			] }));
			case "rose": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 12,
					r: 9.5,
					fill: "#fff",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M12 12 L14.5 3 A9.3 9.3 0 0 1 18.5 5.5 Z",
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M12 12 L19 8 A8 8 0 0 1 20 12 Z",
					fill: BLUE,
					opacity: .7
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M12 12 L6 17 A7 7 0 0 1 5 13 Z",
					fill: BLUE,
					opacity: .6
				}),
				/* @__PURE__ */ jsx("text", {
					x: 12,
					y: 2.6,
					textAnchor: "middle",
					fontSize: 3.5,
					fontWeight: 700,
					fill: INK,
					fontFamily: "Arial",
					children: "N"
				})
			] }));
			case "stratcol": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 6,
					y: 2,
					width: 11,
					height: 5,
					fill: "#F3E2A0",
					stroke: INK,
					strokeWidth: .7
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 6,
					y: 7,
					width: 8,
					height: 4,
					fill: "#B6BCC4",
					stroke: INK,
					strokeWidth: .7
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 6,
					y: 11,
					width: 13,
					height: 6,
					fill: "#AFCDE3",
					stroke: INK,
					strokeWidth: .7
				}),
				l(6, 14, 19, 14, INK, .5),
				l(10, 11, 10, 14, INK, .5),
				l(14, 14, 14, 17, INK, .5),
				/* @__PURE__ */ jsx("rect", {
					x: 6,
					y: 17,
					width: 14,
					height: 5,
					fill: "#E9AFAF",
					stroke: INK,
					strokeWidth: .7
				})
			] }));
			case "quote": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				/* @__PURE__ */ jsx("text", {
					x: 6.5,
					y: 8.5,
					fontSize: 5.5,
					fontWeight: 800,
					fill: BLUE,
					fontFamily: "Arial",
					children: "Q"
				}),
				l(12, 6, 17, 6, "#999", 1),
				rows(12, 2),
				l(7, 19, 12, 19, INK, 1),
				/* @__PURE__ */ jsx("path", {
					d: "M13 19.5 l1.5 -2 1.3 1.5 1.6 -2.4",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1
				})
			] }));
			case "expenses": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("path", {
					d: "M5 2 h14 v20 l-2.3 -1.6 -2.3 1.6 -2.4 -1.6 -2.3 1.6 -2.4 -1.6 -2.3 1.6 z",
					fill: "#fff",
					stroke: INK,
					strokeWidth: 1,
					strokeLinejoin: "round"
				}),
				l(8, 7, 16, 7, "#999", 1),
				l(8, 10, 14, 10, "#999", 1),
				l(8, 13, 15, 13, "#999", 1),
				l(8, 16.5, 16, 16.5, BLUE, 1.6)
			] }));
			case "timesheet": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				rows(7, 3),
				/* @__PURE__ */ jsx("circle", {
					cx: 15.5,
					cy: 16.5,
					r: 4.5,
					fill: "#fff",
					stroke: BLUE,
					strokeWidth: 1.3
				}),
				l(15.5, 16.5, 15.5, 13.8, BLUE, 1.2),
				l(15.5, 16.5, 17.5, 17.5, BLUE, 1.2)
			] }));
			case "orgchart": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 8.5,
					y: 2,
					width: 7,
					height: 5,
					rx: 1,
					fill: BLUE
				}),
				l(12, 7, 12, 10, INK, 1),
				l(5, 10, 19, 10, INK, 1),
				l(5, 10, 5, 13, INK, 1),
				l(12, 10, 12, 13, INK, 1),
				l(19, 10, 19, 13, INK, 1),
				[
					1.5,
					8.5,
					15.5
				].map((x) => /* @__PURE__ */ jsx("rect", {
					x,
					y: 13,
					width: 7,
					height: 5,
					rx: 1,
					fill: "#fff",
					stroke: BLUE,
					strokeWidth: 1.1
				}, x))
			] }));
			case "swot": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2.5,
					y: 2.5,
					width: 9,
					height: 9,
					rx: 1,
					fill: "#2E7D32"
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 12.5,
					y: 2.5,
					width: 9,
					height: 9,
					rx: 1,
					fill: "#E65100"
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 2.5,
					y: 12.5,
					width: 9,
					height: 9,
					rx: 1,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 12.5,
					y: 12.5,
					width: 9,
					height: 9,
					rx: 1,
					fill: "#C62828"
				}),
				[
					[
						"S",
						7,
						9.5
					],
					[
						"W",
						17,
						9.5
					],
					[
						"O",
						7,
						19.5
					],
					[
						"T",
						17,
						19.5
					]
				].map(([t, x, y]) => /* @__PURE__ */ jsx("text", {
					x,
					y,
					textAnchor: "middle",
					fontSize: 6.5,
					fontWeight: 800,
					fill: "#fff",
					fontFamily: "Arial",
					children: t
				}, t))
			] }));
			case "compare": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 18, 6, INK, 1.2),
				[
					10,
					14,
					18
				].map((y, i) => /* @__PURE__ */ jsxs("g", { children: [
					l(7, y, 10, y, "#999", 1),
					/* @__PURE__ */ jsx("path", {
						d: `M12 ${y} l1 1 l2 -2`,
						fill: "none",
						stroke: GREEN,
						strokeWidth: 1.2
					}),
					i === 1 ? /* @__PURE__ */ jsx("path", {
						d: `M16 ${y - 1} l2 2 M18 ${y - 1} l-2 2`,
						stroke: RED,
						strokeWidth: 1.2
					}) : /* @__PURE__ */ jsx("path", {
						d: `M16 ${y} l1 1 l2 -2`,
						fill: "none",
						stroke: GREEN,
						strokeWidth: 1.2
					})
				] }, y))
			] }));
			case "labels": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 2,
					width: 18,
					height: 20,
					rx: 1,
					fill: "#fff",
					stroke: INK
				}),
				[
					0,
					1,
					2,
					3
				].map((r) => [0, 1].map((c) => /* @__PURE__ */ jsx("rect", {
					x: 4.5 + c * 8,
					y: 3.5 + r * 4.6,
					width: 7,
					height: 3.8,
					rx: .8,
					fill: r === 0 && c === 0 ? "#eef4fb" : "#fff",
					stroke: r === 0 && c === 0 ? BLUE : "#bbb",
					strokeWidth: .8
				}, `${r}${c}`))),
				l(5.5, 5, 9.5, 5, BLUE, .8),
				l(5.5, 6.3, 8.5, 6.3, BLUE, .8)
			] }));
			case "envelope": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 5,
					width: 20,
					height: 14,
					rx: 1.2,
					fill: "#fff",
					stroke: INK,
					strokeWidth: 1.2
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M2.5 5.8 L12 12.5 L21.5 5.8",
					fill: "none",
					stroke: INK,
					strokeWidth: 1
				}),
				l(10, 14.5, 18, 14.5, BLUE, 1),
				l(10, 16.5, 16, 16.5, BLUE, 1),
				/* @__PURE__ */ jsx("rect", {
					x: 17,
					y: 7,
					width: 3,
					height: 3.4,
					fill: RED
				})
			] }));
			case "teaching": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 4,
					width: 18,
					height: 11,
					rx: .8,
					fill: "#2E5E3E",
					stroke: "#5a3a1a",
					strokeWidth: 1
				}),
				/* @__PURE__ */ jsx("text", {
					x: 5,
					y: 11,
					fontSize: 5,
					fill: "#fff",
					fontFamily: "Georgia",
					children: "a+b"
				}),
				l(13, 9, 19, 9, "#fff", .8),
				l(13, 12, 17, 12, "#fff", .8),
				l(8, 15, 6, 21, "#5a3a1a", 1.2),
				l(16, 15, 18, 21, "#5a3a1a", 1.2)
			] }));
			case "lecturing": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("path", {
					d: "M2 9 L12 4 L22 9 L12 14 Z",
					fill: INK
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M6 11 L6 16 C9 18.5 15 18.5 18 16 L18 11 L12 14 Z",
					fill: INK,
					opacity: .85
				}),
				l(21, 9, 21, 15, BLUE, 1),
				/* @__PURE__ */ jsx("circle", {
					cx: 21,
					cy: 16,
					r: 1,
					fill: BLUE
				})
			] }));
			case "lessonplan": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 14, 6, BLUE, 1.6),
				[
					10,
					13,
					16,
					19
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsxs("text", {
					x: 5.6,
					y: y + 1.3,
					fontSize: 3.4,
					fill: "#999",
					children: [y - 1, "'"]
				}), l(10, y, 18, y, INK, 1)] }, y))
			] }));
			case "worksheet": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [page, [7, 13].map((y, i) => /* @__PURE__ */ jsxs("g", { children: [
				/* @__PURE__ */ jsxs("text", {
					x: 5.5,
					y: y + 1.4,
					fontSize: 4,
					fontWeight: 700,
					fill: BLUE,
					children: [i + 1, "."]
				}),
				l(9, y, 18, y, INK, 1.1),
				l(6, y + 2.6, 18, y + 2.6, "#bbb", .7),
				l(6, y + 4.6, 18, y + 4.6, "#bbb", .7)
			] }, y))] }));
			case "rubric": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [[
				0,
				1,
				2
			].map((r) => [
				0,
				1,
				2,
				3
			].map((c) => /* @__PURE__ */ jsx("rect", {
				x: 3 + c * 4.6,
				y: 5 + r * 5,
				width: 4.2,
				height: 4.4,
				fill: c === 0 ? "#E8E0F0" : [
					"#C8E6C9",
					"#FFF9C4",
					"#FFE0B2"
				][r],
				stroke: "#999",
				strokeWidth: .4
			}, `${r}${c}`))), l(3, 4, 21, 4, "#6A1B9A", 1.4)] }));
			case "gradebook": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [page, [
				8,
				11,
				14,
				17
			].map((y) => /* @__PURE__ */ jsxs("g", { children: [l(6, y, 10, y, INK, 1), /* @__PURE__ */ jsx("text", {
				x: 11.5,
				y: y + 1.3,
				fontSize: 3.4,
				fill: y === 14 ? "#C62828" : "#2E7D32",
				children: y === 14 ? "48%" : "82%"
			})] }, y))] }));
			case "seating": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("rect", {
				x: 7,
				y: 2.5,
				width: 10,
				height: 2,
				fill: BLUE
			}), [
				0,
				1,
				2
			].map((r) => [0, 1].map((c) => /* @__PURE__ */ jsx("rect", {
				x: 3.5 + c * 9,
				y: 7 + r * 5,
				width: 8,
				height: 3.2,
				rx: .5,
				fill: "#F7F9FC",
				stroke: INK,
				strokeWidth: .7
			}, `${r}${c}`)))] }));
			case "classtimetable": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				0,
				1,
				2,
				3
			].map((r) => [
				0,
				1,
				2,
				3
			].map((c) => /* @__PURE__ */ jsx("rect", {
				x: 3 + c * 4.6,
				y: 4 + r * 4.4,
				width: 4.2,
				height: 3.8,
				fill: c === 0 || r === 0 ? "#E0F2F1" : [
					"#BBDEFB",
					"#FFCDD2",
					"#C8E6C9",
					"#FFF9C4"
				][(r + c) % 4],
				stroke: "#aaa",
				strokeWidth: .4
			}, `${r}${c}`))) }));
			case "reportcomments": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [page, [8, 14].map((y) => /* @__PURE__ */ jsxs("g", { children: [
				l(6, y, 11, y, INK, 1.1),
				/* @__PURE__ */ jsx("text", {
					x: 14,
					y: y + 1.4,
					fontSize: 4,
					fontWeight: 700,
					fill: BLUE,
					children: "A"
				}),
				l(6, y + 2.5, 18, y + 2.5, "#999", .7)
			] }, y))] }));
			case "moduleoutline": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 15, 6, BLUE, 1.6),
				[
					10,
					13,
					16,
					19
				].map((y, i) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("text", {
					x: 5.5,
					y: y + 1.3,
					fontSize: 3.4,
					fill: BLUE,
					fontWeight: 700,
					children: i + 1
				}), l(8.5, y, 18, y, INK, 1)] }, y))
			] }));
			case "assessbrief": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 15, 6, BLUE, 1.6),
				/* @__PURE__ */ jsx("circle", {
					cx: 15,
					cy: 12,
					r: 3.2,
					fill: "none",
					stroke: "#C62828",
					strokeWidth: 1
				}),
				l(15, 12, 15, 10, "#C62828", .9),
				l(15, 12, 16.6, 12.8, "#C62828", .9),
				[17, 19.5].map((y) => l(6, y, 18, y, "#999", .8)),
				l(6, 10, 11, 10, INK, 1),
				l(6, 13, 10, 13, INK, 1)
			] }));
			case "markscheme": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				[
					8,
					11,
					14
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [l(6, y, 13, y, INK, 1), /* @__PURE__ */ jsx("text", {
					x: 14.5,
					y: y + 1.3,
					fontSize: 3.6,
					fill: BLUE,
					children: "10"
				})] }, y)),
				l(6, 17, 18, 17, INK, .6),
				/* @__PURE__ */ jsx("text", {
					x: 13.5,
					y: 20.5,
					fontSize: 3.8,
					fontWeight: 700,
					fill: INK,
					children: "/30"
				})
			] }));
			case "readinglist": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [[
				[3, "#1F6FB5"],
				[6.5, "#C62828"],
				[10, "#2E7D32"],
				[13.5, "#E65100"]
			].map(([x, c]) => /* @__PURE__ */ jsx("rect", {
				x,
				y: 5,
				width: 3,
				height: 15,
				fill: c,
				stroke: "#333",
				strokeWidth: .3
			}, x)), /* @__PURE__ */ jsx("rect", {
				x: 17,
				y: 7,
				width: 3,
				height: 13,
				fill: "#6A1B9A",
				transform: "rotate(12 18.5 13.5)"
			})] }));
			case "exampaper": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(7, 5.5, 17, 5.5, BLUE, 1.6),
				/* @__PURE__ */ jsx("rect", {
					x: 7,
					y: 8,
					width: 10,
					height: 3,
					fill: "none",
					stroke: "#999",
					strokeWidth: .6
				}),
				[14, 17].map((y, i) => /* @__PURE__ */ jsxs("g", { children: [
					/* @__PURE__ */ jsx("text", {
						x: 6,
						y: y + 1.3,
						fontSize: 3.4,
						fontWeight: 700,
						fill: BLUE,
						children: i + 1
					}),
					l(9, y, 15, y, INK, .9),
					/* @__PURE__ */ jsx("text", {
						x: 15.6,
						y: y + 1.2,
						fontSize: 2.8,
						fill: "#999",
						children: "[2]"
					})
				] }, y))
			] }));
			case "quiz": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				5,
				10.5,
				16
			].map((y, i) => /* @__PURE__ */ jsxs("g", { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 5,
					cy: y,
					r: 2,
					fill: i === 1 ? GREEN : "#fff",
					stroke: i === 1 ? GREEN : INK,
					strokeWidth: .8
				}),
				i === 1 && /* @__PURE__ */ jsx("path", {
					d: `M3.9 ${y} l0.8 0.9 l1.4 -1.8`,
					fill: "none",
					stroke: "#fff",
					strokeWidth: .8
				}),
				/* @__PURE__ */ jsx("text", {
					x: 8.5,
					y: y + 1.3,
					fontSize: 3.6,
					fontWeight: 700,
					fill: INK,
					children: "ABC"[i]
				}),
				l(12, y, 21, y, "#999", 1)
			] }, y)) }));
			case "reportcards": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 6,
					y: 4,
					width: 15,
					height: 18,
					rx: 1,
					fill: "#eef2f7",
					stroke: "#999",
					strokeWidth: .6
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 2,
					width: 15,
					height: 18,
					rx: 1,
					fill: "#fff",
					stroke: INK
				}),
				l(5, 5, 16, 5, BLUE, 1.6),
				[
					9,
					12,
					15
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [l(5, y, 11, y, "#999", 1), /* @__PURE__ */ jsx("text", {
					x: 13,
					y: y + 1.2,
					fontSize: 3.2,
					fontWeight: 700,
					fill: GREEN,
					children: "A"
				})] }, y)),
				l(5, 18, 10, 18, INK, .6)
			] }));
			case "autotimetable": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				[
					0,
					1,
					2
				].map((r) => [
					0,
					1,
					2,
					3
				].map((c) => /* @__PURE__ */ jsx("rect", {
					x: 3 + c * 4.6,
					y: 8 + r * 4.3,
					width: 4.2,
					height: 3.9,
					fill: (r * 4 + c) % 3 === 0 ? "#80CBC4" : (r * 4 + c) % 3 === 1 ? "#FFE0B2" : "#fff",
					stroke: "#999",
					strokeWidth: .4
				}, `${r}${c}`))),
				/* @__PURE__ */ jsx("path", {
					d: "M4 4 h10",
					stroke: "#00838F",
					strokeWidth: 1.6
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M16 2.5 l2.5 2 l-2.5 2",
					fill: "none",
					stroke: "#00838F",
					strokeWidth: 1.2
				})
			] }));
			case "infographic": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				[2, 3],
				[12.5, 3],
				[2, 13],
				[12.5, 13]
			].map(([x, y], i) => /* @__PURE__ */ jsxs("g", { children: [
				/* @__PURE__ */ jsx("rect", {
					x,
					y,
					width: 9.5,
					height: 8.5,
					rx: 1.2,
					fill: "#F5F7FA",
					stroke: "#C9D3DE",
					strokeWidth: .5
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: x + 4.75,
					cy: y + 2.6,
					r: 1.6,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: x + 2.2,
					y: y + 5,
					width: 5.1,
					height: 1.5,
					fill: INK
				}),
				/* @__PURE__ */ jsx("rect", {
					x: x + 2.8,
					y: y + 7,
					width: 3.9,
					height: .6,
					fill: "#999"
				})
			] }, i)) }));
			case "attendance": return /* @__PURE__ */ jsx(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				7,
				11.5,
				16
			].map((y) => /* @__PURE__ */ jsxs("g", { children: [l(3, y, 8, y, INK, 1), [
				10,
				14,
				18
			].map((x, i) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("rect", {
				x: x - 1.5,
				y: y - 1.5,
				width: 3,
				height: 3,
				fill: "none",
				stroke: INK,
				strokeWidth: .6
			}), (i + y) % 3 ? /* @__PURE__ */ jsx("path", {
				d: `M${x - 1} ${y} l0.8 0.9 l1.4 -1.8`,
				fill: "none",
				stroke: "#2E7D32",
				strokeWidth: .8
			}) : null] }, x))] }, y)) }));
			case "memo": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 12, 6, BLUE, 1.6),
				[
					9,
					11.5,
					14
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [l(6, y, 9, y, INK, 1), l(10.5, y, 18, y, "#999", 1)] }, y)),
				l(6, 16.5, 18, 16.5, INK, .6),
				l(6, 19, 16, 19, "#bbb", .8)
			] }));
			case "purchase": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 13, 6, BLUE, 1.6),
				[
					10,
					13,
					16
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [l(6, y, 14, y, "#999", 1), l(15.5, y, 18, y, INK, 1)] }, y)),
				l(12, 18.5, 18, 18.5, INK, 1.4)
			] }));
			case "pricelist": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 12, 6, BLUE, 1.6),
				[
					9.5,
					12,
					16,
					18.5
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [
					l(6, y, 13, y, "#999", 1),
					/* @__PURE__ */ jsx("text", {
						x: 14.5,
						y: y + 1.3,
						fontSize: 4,
						fill: INK,
						children: "£"
					}),
					l(16.5, y, 18, y, INK, 1)
				] }, y)),
				l(6, 14, 10, 14, BLUE, 1.2)
			] }));
			case "tickets": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2.5,
					y: 6,
					width: 19,
					height: 12,
					rx: 1,
					fill: "#fff",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 2.5,
					y: 6,
					width: 19,
					height: 1.5,
					fill: BLUE
				}),
				l(8.5, 8, 8.5, 18, "#888", .8),
				/* @__PURE__ */ jsx("text", {
					x: 3.6,
					y: 12.5,
					fontSize: 3.6,
					fill: BLUE,
					fontWeight: 700,
					children: "001"
				}),
				l(10, 11, 19.5, 11, INK, 1.4),
				l(10, 14, 17, 14, "#999", 1)
			] }));
			case "rota": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [[
				0,
				1,
				2,
				3
			].map((r) => [
				0,
				1,
				2,
				3
			].map((c) => /* @__PURE__ */ jsx("rect", {
				x: 7 + c * 3.8,
				y: 5 + r * 3.8,
				width: 3.2,
				height: 3.2,
				rx: .5,
				fill: [
					"#1F6FB5",
					"#E65100",
					"#6A1B9A",
					"#ddd"
				][(r + c * 3) % 4]
			}, `${r}${c}`))), [
				0,
				1,
				2,
				3
			].map((r) => l(2.5, 6.6 + r * 3.8, 5.5, 6.6 + r * 3.8, INK, 1))] }));
			case "dayjournal": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 14, 6, BLUE, 1.6),
				[9.5, 12].map((y) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("rect", {
					x: 6,
					y: y - 1,
					width: 2,
					height: 2,
					fill: "none",
					stroke: INK,
					strokeWidth: .7
				}), l(9.5, y, 18, y, "#999", 1)] }, y)),
				[
					15,
					17,
					19
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [l(6, y, 8, y, BLUE, 1), l(9.5, y, 18, y, "#bbb", .8)] }, y))
			] }));
			case "weekjournal": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				l(6, 6, 14, 6, BLUE, 1.6),
				[
					9,
					11.3,
					13.6,
					15.9,
					18.2
				].map((y) => /* @__PURE__ */ jsxs("g", { children: [
					l(6, y, 13, y, "#999", 1),
					/* @__PURE__ */ jsx("rect", {
						x: 14.5,
						y: y - .8,
						width: 1.6,
						height: 1.6,
						fill: "none",
						stroke: INK,
						strokeWidth: .6
					}),
					/* @__PURE__ */ jsx("rect", {
						x: 16.8,
						y: y - .8,
						width: 1.6,
						height: 1.6,
						fill: "none",
						stroke: INK,
						strokeWidth: .6
					})
				] }, y))
			] }));
			case "cards": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 4,
					width: 16,
					height: 10,
					rx: 1,
					fill: "#fff",
					stroke: "#bbb"
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 5,
					y: 9,
					width: 17,
					height: 11,
					rx: 1,
					fill: "#fff",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 5,
					y: 9,
					width: 17,
					height: 1.6,
					fill: BLUE
				}),
				l(7, 13.5, 15, 13.5, INK, 1.4),
				l(7, 15.8, 13, 15.8, "#999", 1),
				l(7, 18, 18, 18, "#999", .8)
			] }));
			case "mailmerge": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 7,
					y: 2,
					width: 13,
					height: 16,
					rx: 1,
					fill: "#fff",
					stroke: "#bbb"
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 4,
					y: 5,
					width: 13,
					height: 16,
					rx: 1,
					fill: "#fff",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 6,
					y: 8,
					width: 7,
					height: 2.6,
					rx: .6,
					fill: "#eef4fb",
					stroke: BLUE,
					strokeWidth: .8
				}),
				l(6.5, 13.5, 14.5, 13.5, "#999", 1),
				l(6.5, 16, 13, 16, "#999", 1),
				l(6.5, 18.5, 14, 18.5, "#999", 1)
			] }));
			case "contactline": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 4.5,
					cy: 12,
					r: 2.2,
					fill: BLUE
				}),
				l(8, 12, 11, 12, "#999", 1),
				/* @__PURE__ */ jsx("circle", {
					cx: 14,
					cy: 12,
					r: 2.2,
					fill: BLUE
				}),
				l(17.5, 12, 21, 12, "#999", 1)
			] }));
			case "clauses": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("text", {
					x: 2,
					y: 8,
					fontSize: 6,
					fontWeight: 800,
					fill: BLUE,
					fontFamily: "Arial",
					children: "1."
				}),
				l(9, 6, 21, 6, INK, 1.2),
				/* @__PURE__ */ jsx("text", {
					x: 5,
					y: 14,
					fontSize: 5,
					fill: BLUE,
					fontFamily: "Arial",
					children: "1.1"
				}),
				l(12, 12, 21, 12, "#999", 1),
				/* @__PURE__ */ jsx("text", {
					x: 5,
					y: 20,
					fontSize: 5,
					fill: BLUE,
					fontFamily: "Arial",
					children: "1.2"
				}),
				l(12, 18, 21, 18, "#999", 1)
			] }));
			case "cvsection": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(8, 5, 16, 5, INK, 1.6),
				l(3, 10, 6, 10, BLUE, 1),
				/* @__PURE__ */ jsx("circle", {
					cx: 9,
					cy: 10,
					r: .9,
					fill: INK
				}),
				l(11, 10, 21, 10, "#999", 1),
				l(11, 13, 19, 13, "#999", 1),
				l(3, 17, 6, 17, BLUE, 1),
				/* @__PURE__ */ jsx("circle", {
					cx: 9,
					cy: 17,
					r: .9,
					fill: INK
				}),
				l(11, 17, 21, 17, "#999", 1)
			] }));
			case "epigraph": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(9, 6, 21, 6, "#999", 1),
				l(9, 9, 21, 9, "#999", 1),
				l(12, 12, 21, 12, "#999", 1),
				l(9, 15, 21, 15, INK, .7),
				l(14, 18, 21, 18, BLUE, 1.2),
				/* @__PURE__ */ jsx("text", {
					x: 2,
					y: 11,
					fontSize: 9,
					fontFamily: "Georgia",
					fill: BLUE,
					children: "“"
				})
			] }));
			case "poem": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(6, 4, 18, 4, INK, 1.4),
				l(4, 8, 17, 8, "#999", 1),
				l(4, 11, 15, 11, "#999", 1),
				l(4, 16, 18, 16, "#999", 1),
				l(4, 19, 14, 19, "#999", 1)
			] }));
			case "chaptoc": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [l(3, 5, 15, 5, INK, 1.4), [
				9,
				13,
				17
			].map((y) => /* @__PURE__ */ jsxs("g", { children: [
				l(5, y, 13, y, "#999", 1),
				l(14, y, 18, y, "#ccc", .8),
				/* @__PURE__ */ jsx("text", {
					x: 19,
					y: y + 1.5,
					fontSize: 4.5,
					fill: BLUE,
					fontFamily: "Arial",
					children: (y - 5) / 4
				})
			] }, y))] }));
			case "endnotes": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				page,
				/* @__PURE__ */ jsx("text", {
					x: 6,
					y: 9,
					fontSize: 5,
					fontWeight: 700,
					fill: INK,
					fontFamily: "Arial",
					children: "Notes"
				}),
				[
					13,
					16,
					19
				].map((y, i) => /* @__PURE__ */ jsxs("g", { children: [/* @__PURE__ */ jsx("text", {
					x: 6,
					y: y + 1.5,
					fontSize: 4,
					fill: BLUE,
					fontFamily: "Arial",
					children: i + 1
				}), l(9, y, 18, y, "#999", 1)] }, y))
			] }));
			case "chap_none": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("text", {
					x: 3,
					y: 9,
					fontSize: 6,
					fontWeight: 700,
					fill: INK,
					fontFamily: "Georgia",
					children: "Chapter 1"
				}),
				l(3, 15, 20, 15, INK, 2),
				l(3, 20, 14, 20, "#bbb", .8)
			] }));
			case "chap_Sonny": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 9,
					y: 2.5,
					width: 12,
					height: 7,
					fill: "none",
					stroke: INK,
					strokeWidth: .8
				}),
				/* @__PURE__ */ jsx("text", {
					x: 10.2,
					y: 8,
					fontSize: 4.6,
					fill: INK,
					fontFamily: "Georgia",
					children: "Chap. 1"
				}),
				l(3, 13, 21, 13, INK, .6),
				l(9, 16.5, 21, 16.5, INK, 1.8),
				l(3, 19.5, 21, 19.5, INK, .6)
			] }));
			case "chap_Lenny": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("text", {
					x: 2,
					y: 9,
					fontSize: 5.5,
					fill: INK,
					fontFamily: "Helvetica",
					fontWeight: 700,
					children: "CHAPTER"
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 15,
					y: 2,
					width: 7,
					height: 9,
					fill: "none",
					stroke: INK,
					strokeWidth: .8
				}),
				/* @__PURE__ */ jsx("text", {
					x: 16.5,
					y: 9.5,
					fontSize: 8,
					fontWeight: 700,
					fill: BLUE,
					children: "1"
				}),
				l(2, 13, 22, 13, INK, .6),
				l(10, 17, 22, 17, INK, 1.8),
				l(2, 20.5, 22, 20.5, INK, .6)
			] }));
			case "chap_Glenn": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(2, 7, 22, 7, INK, .6),
				/* @__PURE__ */ jsx("rect", {
					x: 9,
					y: 3,
					width: 6,
					height: 8,
					fill: "#fff",
					stroke: INK,
					strokeWidth: .8
				}),
				/* @__PURE__ */ jsx("text", {
					x: 10.4,
					y: 9.6,
					fontSize: 7,
					fontWeight: 700,
					fill: BLUE,
					children: "1"
				}),
				l(2, 15, 22, 15, INK, .6),
				l(5, 18.5, 19, 18.5, INK, 1.8),
				l(2, 21.5, 22, 21.5, INK, .6)
			] }));
			case "chap_Conny": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(2, 3, 22, 3, INK, 1.4),
				/* @__PURE__ */ jsx("text", {
					x: 5,
					y: 9.5,
					fontSize: 5,
					fill: INK,
					fontFamily: "Georgia",
					children: "Chapter 1"
				}),
				l(2, 12, 22, 12, INK, 1.4),
				l(6, 17, 18, 17, INK, 1.8),
				l(8, 20.5, 16, 20.5, "#bbb", .8)
			] }));
			case "chap_Rejne": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(2, 8, 22, 8, INK, .6),
				/* @__PURE__ */ jsx("path", {
					d: "M12 3 L16 8 L12 13 L8 8 Z",
					fill: "#fff",
					stroke: INK,
					strokeWidth: .8
				}),
				/* @__PURE__ */ jsx("text", {
					x: 10.6,
					y: 10,
					fontSize: 5,
					fontWeight: 700,
					fill: BLUE,
					children: "1"
				}),
				l(5, 17, 19, 17, INK, 1.8),
				l(2, 21, 22, 21, INK, .6)
			] }));
			case "chap_Bjarne": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("text", {
					x: 4.5,
					y: 6.5,
					fontSize: 4.2,
					fill: INK,
					fontFamily: "Georgia",
					letterSpacing: .6,
					children: "CHAPTER"
				}),
				/* @__PURE__ */ jsx("text", {
					x: 9,
					y: 14,
					fontSize: 8,
					fill: BLUE,
					fontFamily: "Georgia",
					children: "I"
				}),
				l(2, 16.5, 22, 16.5, INK, .6),
				l(5, 20, 19, 20, INK, 1.8)
			] }));
			case "chap_Bjornstrup": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 4,
					width: 20,
					height: 7,
					fill: "#ccc"
				}),
				/* @__PURE__ */ jsx("text", {
					x: 16,
					y: 10.2,
					fontSize: 7,
					fontWeight: 700,
					fill: BLUE,
					children: "1"
				}),
				/* @__PURE__ */ jsx("text", {
					x: 3,
					y: 9.5,
					fontSize: 4.2,
					fill: INK,
					fontFamily: "Georgia",
					fontStyle: "italic",
					children: "Chapter"
				}),
				l(8, 16, 22, 16, INK, 1.8),
				l(12, 20, 22, 20, "#bbb", .8)
			] }));
			case "chapstyle": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("text", {
					x: 3,
					y: 9,
					fontSize: 6,
					fill: "#999",
					fontFamily: "Georgia",
					fontStyle: "italic",
					children: "Chapter"
				}),
				/* @__PURE__ */ jsx("text", {
					x: 4,
					y: 19,
					fontSize: 10,
					fontWeight: 700,
					fill: BLUE,
					fontFamily: "Georgia",
					children: "1"
				}),
				l(11, 15, 21, 15, INK, 1.4),
				l(11, 19, 19, 19, "#999", 1)
			] }));
			case "finance": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 13,
					width: 3.5,
					height: 8,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 8.5,
					y: 9,
					width: 3.5,
					height: 12,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 14,
					y: 5,
					width: 3.5,
					height: 16,
					fill: BLUE
				}),
				l(2, 21.5, 22, 21.5),
				/* @__PURE__ */ jsx("path", {
					d: "M3 11 L9 6.5 L13 8.5 L21 3",
					fill: "none",
					stroke: GREEN,
					strokeWidth: 1.5
				})
			] }));
			case "pic_change": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2.5,
					y: 4,
					width: 14,
					height: 11,
					rx: 1,
					fill: "#e3eefa",
					stroke: BLUE
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M4 13 L8 9 L11 12 L13 10 L15 13 Z",
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M14 20 A5 5 0 1 0 21 15",
					fill: "none",
					stroke: GREEN,
					strokeWidth: 1.5
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M21 12 L21.5 15.5 L18 15.5",
					fill: "none",
					stroke: GREEN,
					strokeWidth: 1.5
				})
			] }));
			case "pic_reset": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 5,
					y: 5,
					width: 15,
					height: 12,
					rx: 1,
					fill: "#e3eefa",
					stroke: BLUE
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M7 15 L11 10 L14 13 L16 11 L18 15 Z",
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M3 9 A7 7 0 0 1 10 3",
					fill: "none",
					stroke: RED,
					strokeWidth: 1.5
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M2 6 L3 9.5 L6 8",
					fill: "none",
					stroke: RED,
					strokeWidth: 1.5
				})
			] }));
			case "pic_corrections": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 12,
					r: 5,
					fill: "#F9A825"
				}),
				[
					0,
					45,
					90,
					135,
					180,
					225,
					270,
					315
				].map((a) => /* @__PURE__ */ jsx("line", {
					x1: 12 + 7 * Math.cos(a * Math.PI / 180),
					y1: 12 + 7 * Math.sin(a * Math.PI / 180),
					x2: 12 + 9.5 * Math.cos(a * Math.PI / 180),
					y2: 12 + 9.5 * Math.sin(a * Math.PI / 180),
					stroke: "#F9A825",
					strokeWidth: 1.6,
					strokeLinecap: "round"
				}, a)),
				/* @__PURE__ */ jsx("path", {
					d: "M12 7 A5 5 0 0 1 12 17 Z",
					fill: "#8a5a00"
				})
			] }));
			case "pic_color": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 9,
					cy: 9,
					r: 5.5,
					fill: "#e53935",
					opacity: .8
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 15,
					cy: 9,
					r: 5.5,
					fill: "#43a047",
					opacity: .8
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 14.5,
					r: 5.5,
					fill: "#1e88e5",
					opacity: .8
				})
			] }));
			case "pic_border": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("rect", {
				x: 3,
				y: 4,
				width: 18,
				height: 14,
				fill: "none",
				stroke: BLUE,
				strokeWidth: 2.2
			}), /* @__PURE__ */ jsx("path", {
				d: "M6 15 L10 10 L13 13 L15 11 L18 15 Z",
				fill: "#9bbbe0"
			})] }));
			case "pic_rotate": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 7,
					y: 9,
					width: 11,
					height: 9,
					rx: 1,
					fill: "#e3eefa",
					stroke: BLUE
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M5 13 A7 7 0 0 1 14 4",
					fill: "none",
					stroke: INK,
					strokeWidth: 1.5
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M11 2 L14.5 4 L11.5 6.5",
					fill: "none",
					stroke: INK,
					strokeWidth: 1.5
				})
			] }));
			case "pic_crop": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("path", {
					d: "M6 2 V18 H22",
					fill: "none",
					stroke: INK,
					strokeWidth: 2
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M2 6 H18 V22",
					fill: "none",
					stroke: INK,
					strokeWidth: 2
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 8,
					y: 8,
					width: 8,
					height: 8,
					fill: "#9bbbe0"
				})
			] }));
			case "wordart": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("text", {
				x: 12.8,
				y: 18.6,
				textAnchor: "middle",
				fontSize: 17,
				fontWeight: 800,
				fill: "#bbb",
				fontFamily: "Georgia, serif",
				children: "A"
			}), /* @__PURE__ */ jsx("text", {
				x: 12,
				y: 18,
				textAnchor: "middle",
				fontSize: 17,
				fontWeight: 800,
				fill: "#fff",
				stroke: BLUE,
				strokeWidth: 1.3,
				fontFamily: "Georgia, serif",
				children: "A"
			})] }));
			case "ornament": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(2, 12, 8, 12, BLUE, 1),
				l(16, 12, 22, 12, BLUE, 1),
				/* @__PURE__ */ jsx("path", {
					d: "M8 12 C9 8, 11 8, 12 12 C13 16, 15 16, 16 12 C15 8, 13 8, 12 12 C11 16, 9 16, 8 12 Z",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1.2
				})
			] }));
			case "dirtree": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 3,
					y: 3,
					width: 7,
					height: 4.5,
					rx: .8,
					fill: "#F9A825"
				}),
				l(5, 8, 5, 19, INK, 1),
				l(5, 13, 9, 13, INK, 1),
				l(5, 19, 9, 19, INK, 1),
				/* @__PURE__ */ jsx("rect", {
					x: 10,
					y: 11,
					width: 9,
					height: 4,
					rx: .6,
					fill: "#fff",
					stroke: INK,
					strokeWidth: .8
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 10,
					y: 17,
					width: 9,
					height: 4,
					rx: .6,
					fill: "#fff",
					stroke: INK,
					strokeWidth: .8
				})
			] }));
			case "sheet": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2.5,
					y: 3.5,
					width: 19,
					height: 17,
					fill: "#fff",
					stroke: GREEN,
					strokeWidth: 1
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 2.5,
					y: 3.5,
					width: 19,
					height: 4,
					fill: "#d9efd9",
					stroke: GREEN,
					strokeWidth: 1
				}),
				[8, 15].map((x) => /* @__PURE__ */ jsx("g", { children: l(x, 3.5, x, 20.5, GREEN, .8) }, x)),
				[11.5, 16].map((y) => /* @__PURE__ */ jsx("g", { children: l(2.5, y, 21.5, y, GREEN, .8) }, y)),
				/* @__PURE__ */ jsx("text", {
					x: 18,
					y: 19.3,
					textAnchor: "middle",
					fontSize: 5.5,
					fontWeight: 700,
					fill: GREEN,
					fontFamily: "Arial",
					children: "Σ"
				})
			] }));
			case "barcode": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [[
				3,
				4.6,
				6,
				8.4,
				9.4,
				11.6,
				13.2,
				14.2,
				16.5,
				18,
				19.4,
				21
			].map((x, i) => /* @__PURE__ */ jsx("rect", {
				x,
				y: 3,
				width: i % 3 === 0 ? 1.2 : .6,
				height: i === 0 || i === 11 ? 16 : 14,
				fill: INK
			}, x)), /* @__PURE__ */ jsx("text", {
				x: 12,
				y: 22.5,
				textAnchor: "middle",
				fontSize: 4,
				fill: INK,
				fontFamily: "Arial",
				children: "978 316"
			})] }));
			case "mindmap": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [[
				[
					5,
					5,
					"#2E7D32"
				],
				[
					19,
					5,
					"#E65100"
				],
				[
					5,
					19,
					"#6A1B9A"
				],
				[
					19,
					19,
					"#C62828"
				]
			].map(([x, y, c]) => /* @__PURE__ */ jsxs("g", { children: [l(12, 12, x, y, c, 1.8), /* @__PURE__ */ jsx("circle", {
				cx: x,
				cy: y,
				r: 2.8,
				fill: c
			})] }, x * 31 + y)), /* @__PURE__ */ jsx("circle", {
				cx: 12,
				cy: 12,
				r: 4.3,
				fill: BLUE
			})] }));
			case "tree": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(12, 7, 6, 15, INK, 1),
				l(12, 7, 18, 15, INK, 1),
				/* @__PURE__ */ jsx("rect", {
					x: 8,
					y: 2.5,
					width: 8,
					height: 4.5,
					rx: 1,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 15,
					width: 8,
					height: 4.5,
					rx: 1,
					fill: "#fff",
					stroke: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 14,
					y: 15,
					width: 8,
					height: 4.5,
					rx: 1,
					fill: "#fff",
					stroke: BLUE
				})
			] }));
			case "familytree": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(12, 7.5, 12, 11, INK, 1),
				l(6, 11, 18, 11, INK, 1),
				l(6, 11, 6, 14, INK, 1),
				l(18, 11, 18, 14, INK, 1),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 4.5,
					r: 3,
					fill: BLUE
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 6,
					cy: 17,
					r: 3,
					fill: "#fff",
					stroke: BLUE,
					strokeWidth: 1.2
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 18,
					cy: 17,
					r: 3,
					fill: "#fff",
					stroke: BLUE,
					strokeWidth: 1.2
				})
			] }));
			case "annoteq": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 10,
					width: 7,
					height: 7,
					rx: 1.2,
					fill: "#e3eefa",
					stroke: BLUE
				}),
				/* @__PURE__ */ jsx("text", {
					x: 5.5,
					y: 15.6,
					textAnchor: "middle",
					fontSize: 6,
					fontStyle: "italic",
					fill: INK,
					fontFamily: "Georgia, serif",
					children: "E"
				}),
				/* @__PURE__ */ jsx("text", {
					x: 11.5,
					y: 15.6,
					textAnchor: "middle",
					fontSize: 6,
					fill: INK,
					fontFamily: "Georgia, serif",
					children: "="
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 14,
					y: 10,
					width: 8,
					height: 7,
					rx: 1.2,
					fill: "#fbe3e1",
					stroke: RED
				}),
				/* @__PURE__ */ jsx("text", {
					x: 18,
					y: 15.6,
					textAnchor: "middle",
					fontSize: 5.5,
					fontStyle: "italic",
					fill: INK,
					fontFamily: "Georgia, serif",
					children: "mc²"
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M8 3 H5.5 V9",
					fill: "none",
					stroke: BLUE,
					strokeWidth: 1
				}),
				l(18, 18, 18, 22, RED, 1)
			] }));
			case "construct": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(3, 17, 21, 17, INK, 1.2),
				l(12, 3, 12, 21, BLUE, 1.2),
				/* @__PURE__ */ jsx("path", {
					d: "M8 8 A7 7 0 0 1 8 22",
					fill: "none",
					stroke: "#999",
					strokeWidth: .8,
					transform: "translate(-2 -3)"
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M18 5 A7 7 0 0 0 18 19",
					fill: "none",
					stroke: "#999",
					strokeWidth: .8,
					transform: "translate(-2 0)"
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 3,
					cy: 17,
					r: 1.2,
					fill: INK
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 21,
					cy: 17,
					r: 1.2,
					fill: INK
				})
			] }));
			case "molecule3d": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				l(7, 15, 12, 10, "#888", 1.6),
				l(12, 10, 18, 13, "#888", 1.6),
				l(12, 10, 12, 4.5, "#888", 1.6),
				/* @__PURE__ */ jsx("circle", {
					cx: 7,
					cy: 15,
					r: 3,
					fill: "#FF0D0D",
					stroke: "#900",
					strokeWidth: .5
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 6,
					cy: 14,
					r: 1,
					fill: "#fff",
					opacity: .7
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 10,
					r: 3.4,
					fill: "#505050",
					stroke: "#222",
					strokeWidth: .5
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 11,
					cy: 9,
					r: 1.1,
					fill: "#fff",
					opacity: .5
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 18,
					cy: 13,
					r: 2,
					fill: "#fff",
					stroke: "#888",
					strokeWidth: .6
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 4.5,
					r: 2,
					fill: "#fff",
					stroke: "#888",
					strokeWidth: .6
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 7.5,
					cy: 19.5,
					r: 1.8,
					fill: "#fff",
					stroke: "#888",
					strokeWidth: .6
				}),
				l(7, 15, 7.5, 19.5, "#888", 1.2)
			] }));
			case "crystal": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("path", {
					d: "M4 8 L14 8 L14 18 L4 18 Z M4 8 L9 4 L19 4 L14 8 M19 4 L19 14 L14 18",
					fill: "none",
					stroke: "#777",
					strokeWidth: .8
				}),
				[
					[4, 8],
					[14, 8],
					[14, 18],
					[4, 18],
					[9, 4],
					[19, 4],
					[19, 14]
				].map(([x, y], i) => /* @__PURE__ */ jsx("circle", {
					cx: x,
					cy: y,
					r: 2,
					fill: "#AB5CF2",
					stroke: "#5a2a8a",
					strokeWidth: .4
				}, i)),
				/* @__PURE__ */ jsx("circle", {
					cx: 11.5,
					cy: 11,
					r: 2.3,
					fill: "#1FF01F",
					stroke: "#0a7a0a",
					strokeWidth: .4
				})
			] }));
			case "solid3d": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [/* @__PURE__ */ jsx("path", {
				d: "M4 8 L12 4 L20 8 L20 18 L12 22 L4 18 Z",
				fill: "#e3eefa",
				stroke: BLUE,
				strokeWidth: 1
			}), /* @__PURE__ */ jsx("path", {
				d: "M4 8 L12 12 L20 8 M12 12 L12 22",
				fill: "none",
				stroke: BLUE,
				strokeWidth: 1
			})] }));
			case "umlclass": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 6,
					y: 2,
					width: 12,
					height: 9,
					fill: "#fff",
					stroke: BLUE
				}),
				l(6, 5.5, 18, 5.5, BLUE, .8),
				l(12, 11, 12, 15, INK, 1),
				/* @__PURE__ */ jsx("path", {
					d: "M12 11 L10 14 L14 14 Z",
					fill: "#fff",
					stroke: INK,
					strokeWidth: .8
				}),
				l(5, 15, 19, 15, INK, 1),
				l(5, 15, 5, 17, INK, 1),
				l(19, 15, 19, 17, INK, 1),
				/* @__PURE__ */ jsx("rect", {
					x: 1.5,
					y: 17,
					width: 7,
					height: 5,
					fill: "#fff",
					stroke: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 15.5,
					y: 17,
					width: 7,
					height: 5,
					fill: "#fff",
					stroke: BLUE
				})
			] }));
			case "sequence": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 2,
					width: 7,
					height: 4,
					rx: .8,
					fill: "#e3eefa",
					stroke: BLUE
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 15,
					y: 2,
					width: 7,
					height: 4,
					rx: .8,
					fill: "#e3eefa",
					stroke: BLUE
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M5.5 6 V22 M18.5 6 V22",
					stroke: "#999",
					strokeWidth: .9,
					strokeDasharray: "1.5 1.2"
				}),
				l(5.5, 10.5, 17.5, 10.5, INK, 1),
				/* @__PURE__ */ jsx("path", {
					d: "M18.5 10.5 L16 9 L16 12 Z",
					fill: INK
				}),
				/* @__PURE__ */ jsx("path", {
					d: "M18.5 16.5 H5.5",
					stroke: INK,
					strokeWidth: 1,
					strokeDasharray: "1.5 1"
				}),
				l(5.5, 16.5, 7.8, 15.2, INK, 1),
				l(5.5, 16.5, 7.8, 17.8, INK, 1)
			] }));
			case "chess": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [Array.from({ length: 16 }, (_, i) => /* @__PURE__ */ jsx("rect", {
				x: 2 + i % 4 * 5,
				y: 2 + Math.floor(i / 4) * 5,
				width: 5,
				height: 5,
				fill: (i + Math.floor(i / 4)) % 2 ? "#B58863" : "#F0D9B5"
			}, i)), /* @__PURE__ */ jsx("path", {
				d: "M9 19 H15 L14 16 C16 13, 15 8, 12 7 L11 5 L10 8 C8 10, 10 12, 11.5 12 L9.5 16 Z",
				fill: "#fff",
				stroke: "#1a1a1a",
				strokeWidth: .9
			})] }));
			case "animals": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("circle", {
					cx: 7,
					cy: 6,
					r: 2.2,
					fill: "#8B5A2B"
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 17,
					cy: 6,
					r: 2.2,
					fill: "#8B5A2B"
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 12,
					cy: 12,
					r: 7.5,
					fill: "#8B5A2B"
				}),
				/* @__PURE__ */ jsx("ellipse", {
					cx: 12,
					cy: 15,
					rx: 3.6,
					ry: 2.8,
					fill: "#E0B98E"
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 9.3,
					cy: 10.5,
					r: .9,
					fill: "#222"
				}),
				/* @__PURE__ */ jsx("circle", {
					cx: 14.7,
					cy: 10.5,
					r: .9,
					fill: "#222"
				}),
				/* @__PURE__ */ jsx("ellipse", {
					cx: 12,
					cy: 13.6,
					rx: 1.3,
					ry: .9,
					fill: "#222"
				})
			] }));
			case "menukeys": return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [
				/* @__PURE__ */ jsx("rect", {
					x: 2,
					y: 7,
					width: 9,
					height: 9,
					rx: 1.5,
					fill: "#f4f4f4",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("text", {
					x: 6.5,
					y: 13.8,
					textAnchor: "middle",
					fontSize: 5,
					fill: INK,
					fontFamily: "Arial",
					children: "⌘"
				}),
				/* @__PURE__ */ jsx("text", {
					x: 12.5,
					y: 13.8,
					textAnchor: "middle",
					fontSize: 5,
					fill: INK,
					fontFamily: "Arial",
					children: "+"
				}),
				/* @__PURE__ */ jsx("rect", {
					x: 14,
					y: 7,
					width: 8,
					height: 9,
					rx: 1.5,
					fill: "#f4f4f4",
					stroke: INK
				}),
				/* @__PURE__ */ jsx("text", {
					x: 18,
					y: 13.8,
					textAnchor: "middle",
					fontSize: 5.5,
					fill: INK,
					fontFamily: "Arial",
					children: "S"
				})
			] }));
			default: return /* @__PURE__ */ jsxs(Svg, _objectSpread2(_objectSpread2({}, p), {}, { children: [page, rows(7, 5)] }));
		}
	}
	// node_modules/.kslide_vendor/entry.ts
	const ATTR = {
		className: "class",
		viewBox: "viewBox",
		preserveAspectRatio: "preserveAspectRatio",
		xlinkHref: "xlink:href",
		gradientUnits: "gradientUnits",
		gradientTransform: "gradientTransform",
		patternUnits: "patternUnits",
		markerWidth: "markerWidth",
		markerHeight: "markerHeight",
		refX: "refX",
		refY: "refY",
		stdDeviation: "stdDeviation",
		textLength: "textLength",
		lengthAdjust: "lengthAdjust"
	};
	const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
	function attrs(p) {
		let out = "";
		for (const k of Object.keys(p)) {
			const v = p[k];
			if (k === "children" || k === "key" || v === void 0 || v === null || v === false) continue;
			let name = ATTR[k] || k.replace(/[A-Z]/g, (c) => "-" + c.toLowerCase());
			let val = v;
			if (k === "style" && typeof v === "object") val = Object.keys(v).map((s) => s.replace(/[A-Z]/g, (c) => "-" + c.toLowerCase()) + ":" + v[s]).join(";");
			out += " " + name + "=\"" + esc(val) + "\"";
		}
		return out;
	}
	function render(n) {
		if (n === null || n === void 0 || n === false || n === true) return "";
		if (Array.isArray(n)) return n.map(render).join("");
		if (typeof n !== "object") return esc(n);
		const kids = render(n.p.children);
		if (n.t === "#frag") return kids;
		const extra = n.t === "svg" ? " xmlns=\"http://www.w3.org/2000/svg\"" : "";
		return "<" + n.t + extra + attrs(n.p) + (kids ? ">" + kids + "</" + n.t + ">" : "/>");
	}
	function iconSvg(name, arg) {
		const C = ICONS$1[name];
		if (!C) return "";
		try {
			return render(C({
				size: 32,
				arg: arg || void 0
			}));
		} catch (e) {
			return "";
		}
	}
	const ICON_NAMES = Object.keys(ICONS$1);
	exports.CODE_LANGUAGES = CODE_LANGUAGES;
	exports.CODE_THEMES = CODE_THEMES;
	exports.DEFAULTS = DEFAULTS;
	exports.ICONS = ICONS;
	exports.ICON_DEF = ICON_DEF;
	exports.ICON_NAMES = ICON_NAMES;
	exports.MARGIN_NOTE_DEF = MARGIN_NOTE_DEF;
	exports.NATIVE_NOTES = NATIVE_NOTES;
	exports.NATIVE_NOTE_COLOR = NATIVE_NOTE_COLOR;
	exports.PROGRESS_CM = PROGRESS_CM;
	exports.WIDGET_COLORS = WIDGET_COLORS;
	exports.WIDGET_NAMES = WIDGET_NAMES;
	exports.defaultWidgetText = defaultWidgetText;
	exports.dropCapLatex = dropCapLatex;
	exports.iconLatex = iconLatex;
	exports.iconSvg = iconSvg;
	exports.marginNoteLatex = marginNoteLatex;
	exports.parseDropCap = parseDropCap;
	exports.parseIcon = parseIcon;
	exports.parseMarginNote = parseMarginNote;
	exports.parseWidget = parseWidget;
	exports.rawTexts = rawTexts;
	exports.tex = tex;
	exports.untex = untex;
	exports.widgetExport = widgetExport;
	exports.widgetLatex = widgetLatex;
	exports.widgetPreamble = widgetPreamble;
	exports.widgetText = widgetText;
	return exports;
})({});
