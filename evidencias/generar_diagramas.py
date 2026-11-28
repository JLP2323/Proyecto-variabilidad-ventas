"""Genera Figura 7 (Feature Model) y Figura 8 (CI/CD) en .svg, .png y .drawio.
Uso: python generar_diagramas.py   (PNG requiere: pip install cairosvg)"""
import json, os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
cfg = json.load(open(os.path.join(ROOT, "src", "config", "variants.json"), encoding="utf-8"))

COL = {  # relleno, borde
    "root": ("#4f46e5", "#3730a3"), "mand": ("#dbeafe", "#2563eb"), "opt": ("#fef3c7", "#d97706"),
    "step": ("#f1f5f9", "#475569"), "ok": ("#dcfce7", "#16a34a"), "bad": ("#fee2e2", "#dc2626"),
    "cond": ("#ede9fe", "#7c3aed"), "trig": ("#e0f2fe", "#0284c7"),
}

class D:
    def __init__(s, w, h): s.w, s.h, s.nodes, s.edges, s.notes = w, h, {}, [], []
    def node(s, i, label, x, y, w, h, kind="step", shape="rect", fg=None):
        s.nodes[i] = dict(label=label, x=x, y=y, w=w, h=h, kind=kind, shape=shape, fg=fg)
    def edge(s, a, b, label="", dashed=False, color="#334155", pa="r", pb="l", via=None):
        s.edges.append(dict(a=a, b=b, label=label, dashed=dashed, color=color, pa=pa, pb=pb, via=via))
    def note(s, x, y, w, h, text, title="", dashed=True): s.notes.append(dict(x=x, y=y, w=w, h=h, text=text, title=title, dashed=dashed))
    def pt(s, i, p):
        n = s.nodes[i]; cx, cy = n["x"] + n["w"] / 2, n["y"] + n["h"] / 2
        return {"l": (n["x"], cy), "r": (n["x"] + n["w"], cy), "t": (cx, n["y"]), "b": (cx, n["y"] + n["h"])}[p]

    def svg(s, title):
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" font-family="Segoe UI, Arial, sans-serif">',
             '<defs>' + ''.join(f'<marker id="a{k}" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="{c}"/></marker>' for k, c in {"s": "#334155", "r": "#dc2626", "p": "#7c3aed", "o": "#d97706"}.items()) + '</defs>',
             f'<rect width="{s.w}" height="{s.h}" fill="#ffffff"/>',
             f'<text x="{s.w/2}" y="34" text-anchor="middle" font-size="20" font-weight="700" fill="#0f172a">{escape(title)}</text>']
        for n in s.notes:
            o.append(f'<rect x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" rx="12" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.5"' + (' stroke-dasharray="7 5"' if n["dashed"] else '') + '/>')
            if n["title"]: o.append(f'<text x="{n["x"]+14}" y="{n["y"]+22}" font-size="13" font-weight="700" fill="#334155">{escape(n["title"])}</text>')
            for k, ln in enumerate(n["text"].split("\n")):
                if ln: o.append(f'<text x="{n["x"]+14}" y="{n["y"]+(44 if n["title"] else 22)+k*18}" font-size="12.5" fill="#334155">{escape(ln)}</text>')
        for e in s.edges:
            (x1, y1), (x2, y2) = s.pt(e["a"], e["pa"]), s.pt(e["b"], e["pb"])
            mk = {"#dc2626": "r", "#7c3aed": "p", "#d97706": "o"}.get(e["color"], "s")
            da = ' stroke-dasharray="7 5"' if e["dashed"] else ''
            if e["via"]:
                vx, vy = e["via"]; d = f'M{x1},{y1} Q{vx},{vy} {x2},{y2}'
            else: d = f'M{x1},{y1} L{x2},{y2}'
            o.append(f'<path d="{d}" fill="none" stroke="{e["color"]}" stroke-width="2"{da} marker-end="url(#a{mk})"/>')
            if e["label"]:
                lx, ly = ((x1 + 2 * (e["via"][0] if e["via"] else (x1+x2)/2) + x2) / 4, (y1 + 2 * (e["via"][1] if e["via"] else (y1+y2)/2) + y2) / 4)
                tw = 7 * len(e["label"]) + 10
                o.append(f'<rect x="{lx-tw/2}" y="{ly-11}" width="{tw}" height="20" rx="4" fill="#fff" opacity="0.95"/><text x="{lx}" y="{ly+4}" text-anchor="middle" font-size="12" font-style="italic" fill="{e["color"]}">{escape(e["label"])}</text>')
        for n in s.nodes.values():
            f, b = COL[n["kind"]]; fg = n["fg"] or ("#ffffff" if n["kind"] == "root" else "#0f172a")
            if n["shape"] == "diamond":
                cx, cy = n["x"] + n["w"]/2, n["y"] + n["h"]/2
                o.append(f'<polygon points="{cx},{n["y"]} {n["x"]+n["w"]},{cy} {cx},{n["y"]+n["h"]} {n["x"]},{cy}" fill="{f}" stroke="{b}" stroke-width="2"/>')
            else:
                o.append(f'<rect x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" rx="10" fill="{f}" stroke="{b}" stroke-width="2"/>')
            lines = n["label"].split("\n"); y0 = n["y"] + n["h"]/2 - (len(lines)-1)*9 + 5
            for k, ln in enumerate(lines):
                o.append(f'<text x="{n["x"]+n["w"]/2}" y="{y0+k*18}" text-anchor="middle" font-size="{14 if k==0 else 12}" font-weight="{600 if k==0 else 400}" fill="{fg}">{escape(ln)}</text>')
        return "\n".join(o) + "\n</svg>\n"

    def drawio(s, name):
        cells, nid = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>'], {}
        for k, (i, n) in enumerate(s.nodes.items()):
            f, b = COL[n["kind"]]; nid[i] = f"n{k}"
            shp = "rhombus;" if n["shape"] == "diamond" else "rounded=1;arcSize=12;"
            fc = n["fg"] or ("#ffffff" if n["kind"] == "root" else "#0f172a")
            cells.append(f'<mxCell id="n{k}" value="{escape(n["label"].replace(chr(10), "<br>"), {chr(34): "&quot;"})}" style="{shp}whiteSpace=wrap;html=1;fillColor={f};strokeColor={b};fontColor={fc};strokeWidth=2;" vertex="1" parent="1"><mxGeometry x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" as="geometry"/></mxCell>')
        for k, e in enumerate(s.edges):
            dash = "dashed=1;" if e["dashed"] else ""
            cv = "curved=1;" if e["via"] else ""
            cells.append(f'<mxCell id="e{k}" value="{escape(e["label"])}" style="endArrow=block;html=1;strokeWidth=2;strokeColor={e["color"]};fontColor={e["color"]};{dash}{cv}" edge="1" parent="1" source="{nid[e["a"]]}" target="{nid[e["b"]]}"><mxGeometry relative="1" as="geometry"/></mxCell>')
        for k, n in enumerate(s.notes):
            t = escape((("<b>%s</b><br>" % n["title"]) if n["title"] else "") + n["text"].replace("\n", "<br>"), {chr(34): "&quot;"})
            cells.append(f'<mxCell id="z{k}" value="{t}" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#f8fafc;strokeColor=#94a3b8;dashed=1;align=left;verticalAlign=top;spacingLeft=8;fontSize=11;" vertex="1" parent="1"><mxGeometry x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" as="geometry"/></mxCell>')
        return (f'<mxfile host="app.diagrams.net"><diagram name="{escape(name)}" id="d1"><mxGraphModel dx="1200" dy="700" grid="1" gridSize="10" page="1" pageWidth="{s.w}" pageHeight="{s.h}"><root>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')

def save(d, base, title):
    open(os.path.join(HERE, base + ".svg"), "w", encoding="utf-8").write(d.svg(title))
    open(os.path.join(HERE, base + ".drawio"), "w", encoding="utf-8").write(d.drawio(title))
    try:
        import cairosvg; cairosvg.svg2png(url=os.path.join(HERE, base + ".svg"), write_to=os.path.join(HERE, base + ".png"), scale=2, background_color="white")
    except ImportError: print("PNG omitido (pip install cairosvg)")

# ---------- FIGURA 7: Feature Model ----------
req = cfg["required"]; allf = list(cfg["variants"]["premium"].keys()); opt = sorted([f for f in allf if f not in req], key=lambda f: {"reports":0,"export":1,"discounts":2}.get(f,9))
d7 = D(1120, 560)
d7.node("root", "Sistema de Ventas\n(Línea de producto)", 410, 70, 300, 56, "root")
xs = {f: 40 + i * 150 for i, f in enumerate(req + opt)}
for f in req + opt:
    d7.node(f, f + ("\n«obligatoria»" if f in req else "\n«opcional»"), xs[f], 230, 130, 56, "mand" if f in req else "opt")
    d7.edge("root", f, color="#2563eb" if f in req else "#d97706", dashed=f not in req, pa="b", pb="t")
for f, deps in cfg["dependencies"].items():
    for dep in deps:
        d7.edge(f, dep, "requiere", dashed=True, color="#7c3aed", pa="b", pb="b",
                via=((xs[f] + xs[dep]) / 2 + 65, 400 if f == "export" else 350))
d7.note(40, 440, 520, 96, "Obligatoria = presente en toda variante  |  Opcional = depende de la variante\nRestricciones (variants.json → dependencies):\n  export ⇒ reports   |   discounts ⇒ sales", "Leyenda y restricciones")
d7.note(580, 440, 500, 96, "basic    : " + ", ".join(f for f in allf if cfg["variants"]["basic"][f]) + "\npremium: " + ", ".join(f for f in allf if cfg["variants"]["premium"][f]) + "\nSelección con VITE_APP_VARIANT=basic | premium", "Configuraciones válidas")
save(d7, "figura-07-feature-model", "Modelo de Características (Feature Model) – Sistema de Ventas")

# ---------- FIGURA 8: CI/CD ----------
d8 = D(1280, 700)
d8.note(30, 70, 1220, 250, "", "CI · .github/workflows/ci.yml — push/PR a main y develop · matriz variant: [basic, premium] · Node 20", True)
ci = [("pr", "Ramas / PRs\nfeature/* → main", "trig"), ("ci", "npm ci\n(instalar dependencias)", "step"), ("val", "validate-config\n(variants.json)", "step"),
      ("test", "vitest\n(npm test)", "step"), ("build", "npm run build\n(VITE_APP_VARIANT)", "step"), ("art", "upload-artifact\ndist-basic · dist-premium", "ok")]
for k, (i, t, kd) in enumerate(ci): d8.node(i, t, 55 + k * 200, 130, 165, 70, kd)
for a, b in zip([c[0] for c in ci], [c[0] for c in ci][1:]): d8.edge(a, b)
d8.node("fail", "Falla de prueba (rojo)\nse detienen los pasos siguientes", 55 + 3 * 200 - 30, 235, 225, 60, "bad")
d8.edge("test", "fail", "si falla", dashed=True, color="#dc2626", pa="b", pb="t")
d8.note(30, 360, 1220, 310, "", "CD · .github/workflows/cd.yml — solo push a main · concurrency: cd-main", True)
cd = [("push", "push a main\n(merge de PR)", "trig"), ("ci2", "job ci-build-test\nvalidate + test + build", "step"), ("cond", "needs + if\nref==main\n&& push", "cond"),
      ("pull", "vercel pull\n(env production)", "step"), ("vb", "vercel build\n--prod", "step"), ("dep", "vercel deploy\n--prebuilt --prod", "step"), ("prod", "Producción Vercel\nproyecto-variabilidad-\nventas.vercel.app", "ok")]
for k, (i, t, kd) in enumerate(cd):
    d8.node(i, t, 45 + k * 172, 450, (160 if i == "prod" else 150), 80 if i != "cond" else 110, kd, "diamond" if i == "cond" else "rect")
d8.nodes["cond"]["y"] = 435
d8.nodes["push"]["y"] = d8.nodes["ci2"]["y"] = d8.nodes["pull"]["y"] = d8.nodes["vb"]["y"] = d8.nodes["dep"]["y"] = d8.nodes["prod"]["y"] = 450
for a, b in zip([c[0] for c in cd], [c[0] for c in cd][1:]): d8.edge(a, b)
d8.node("skip", "Si CI falla o no es main:\nno hay despliegue", 45 + 2 * 172 - 25, 585, 200, 60, "bad")
d8.edge("cond", "skip", "no", dashed=True, color="#dc2626", pa="b", pb="t")
d8.edge("pr", "push", "merge a main", dashed=True, color="#7c3aed", pa="b", pb="t", via=(60, 330))
save(d8, "figura-08-flujo-cicd", "Arquitectura del flujo CI/CD – GitHub Actions → Vercel")
print("OK")
