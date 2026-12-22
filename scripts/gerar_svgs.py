#!/usr/bin/env python3
"""Gera os SVGs do README do perfil.

Uso:  python3 scripts/gerar_svgs.py <pasta com node_modules>
Dependências (só para gerar): fonttools, brotli, e os pacotes npm simple-icons,
@fontsource/ibm-plex-sans e @fontsource/ibm-plex-mono.

O texto vira contorno: o GitHub exibe SVG como imagem, sem carregar fontes.
O estado sem animação é o final, então quem prefere menos movimento vê tudo pronto.
"""
import math
import random
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

MODULOS = Path(sys.argv[1]) / "node_modules"
SAIDA = Path(__file__).resolve().parent.parent / "assets"


class Fonte:
    def __init__(self, familia, peso):
        base = MODULOS / "@fontsource" / familia / "files"
        self.f = TTFont(base / f"{familia}-latin-{peso}-normal.woff2")
        self.glifos, self.cmap = self.f.getGlyphSet(), self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm

    def largura(self, s, t):
        return sum(self.glifos[self.cmap[ord(c)]].width for c in s) * t / self.upm

    def texto(self, s, x, y, t, cor="", anc="i", extra=""):
        if anc != "i":
            x -= self.largura(s, t) / (1 if anc == "f" else 2)
        k, pen = t / self.upm, SVGPathPen(self.glifos, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in s:
            g = self.glifos[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += g.width * k
        cor = f' fill="{cor}"' if cor else ""
        return f'<path{cor}{extra} d="{pen.getCommands()}"/>'


SANS, SEMI, MONO = Fonte("ibm-plex-sans", 400), Fonte("ibm-plex-sans", 600), Fonte("ibm-plex-mono", 400)

PETROLEO, AMBAR = "#123b47", "#f0b23e"


def svg(w, h, titulo, css, corpo, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"{extra}>'
            f"<title>{titulo}</title><style>{css}</style>{corpo}</svg>\n")


# ---------------------------------------------------------------- banner
# Pontos soltos caem e formam uma distribuição; uma linha âmbar acompanha o contorno.
# Os números são decorativos e fictícios: não há nada para conferir.
CSS_BANNER = """
@media (prefers-reduced-motion:no-preference){
 .p{animation:cai .9s cubic-bezier(.2,.7,.2,1) both}
 .linha{stroke-dasharray:1;animation:risca 1.6s 1.9s cubic-bezier(.4,0,.2,1) both}
 .fim{animation:surge .4s 3.3s both}
 .n{animation:surge 1s both,boia 7s ease-in-out 6 alternate}
}
@keyframes cai{from{opacity:0;transform:translate(var(--x),var(--y))}}
@keyframes risca{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes surge{from{opacity:0}}
@keyframes boia{to{transform:translateY(-9px)}}
"""
TIT = "Mateus Leal, Analista de Dados Sênior no mercado financeiro. Pontos soltos se organizam em um gráfico."
# Fundo transparente: cada tema tem as suas cores, da base para o topo do gráfico.
BANNER = {
    "escuro": dict(nome="#f0f6fc", texto="#d5dfe3", apoio="#93aab2", linha=AMBAR, solto="#8fb6c1", tons=["#2b5f70", "#417f91", "#6aa6b6", "#a3ccd6", "#e3f1f4"]),
    "claro": dict(nome="#123b47", texto="#24434d", apoio="#55707a", linha="#d98e12", solto="#5f8794", tons=["#b9d5dc", "#8dbac6", "#5b98a8", "#2f7286", "#123b47"]),
}


def forma(t):
    """Contorno do gráfico, de 0 a 1: duas ondas, a segunda mais alta."""
    return .16 + .42 * math.exp(-((t - .27) / .12) ** 2) + .84 * math.exp(-((t - .9) / .24) ** 2)


def pontos(x0, x1, base, alt, passo, r, tema):
    rnd, cols = random.Random(7), int((x1 - x0) / passo)
    s, topo = [], []
    for c in range(cols + 1):
        n = max(1, round(forma(c / cols) * alt / passo))
        x = x0 + c * passo
        topo.append((x, base - n * passo - r * 1.2))
        for i in range(n):
            tom = tema["tons"][min(4, int(i / (alt / passo) * 5 + rnd.random() * .9))]
            s.append(f'<circle class="p" cx="{x:.1f}" cy="{base - i * passo:.1f}" r="{r}" fill="{tom}" style="--x:{rnd.randint(-60, 60)}px;--y:{rnd.randint(-190, -50)}px;'
                     f'animation-delay:{c * .028 + i * .035 + rnd.random() * .25:.2f}s"/>')
    # curva suave (Catmull-Rom) sobre médias do topo
    m = [(x, sum(topo[j][1] for j in range(max(0, k - 2), min(len(topo), k + 3))) / len(range(max(0, k - 2), min(len(topo), k + 3))) - 9) for k, (x, _) in enumerate(topo)]
    m = m[:-1:3] + m[-1:]
    d = f"M{m[0][0]:.1f} {m[0][1]:.1f}"
    for k in range(len(m) - 1):
        a, b, c_, e = m[max(k - 1, 0)], m[k], m[k + 1], m[min(k + 2, len(m) - 1)]
        d += f"C{b[0] + (c_[0] - a[0]) / 6:.1f} {b[1] + (c_[1] - a[1]) / 6:.1f} {c_[0] - (e[0] - b[0]) / 6:.1f} {c_[1] - (e[1] - b[1]) / 6:.1f} {c_[0]:.1f} {c_[1]:.1f}"
    s.append(f'<path class="linha" pathLength="1" d="{d}" fill="none" stroke="{tema["linha"]}" stroke-width="3" stroke-linecap="round"/>')
    s.append(f'<circle class="fim" cx="{m[-1][0]:.1f}" cy="{m[-1][1]:.1f}" r="6" fill="{tema["linha"]}"/>')
    return "".join(s)


def soltos(lista, tema):
    return "".join(f'<g class="n" style="animation-delay:{.6 + i * .35:.2f}s,{2 + i * .5:.1f}s">' + MONO.texto(t, x, y, tam, tema["solto"], extra=f' opacity="{op}"') + "</g>"
                   for i, (t, x, y, tam, op) in enumerate(lista))


def banner(sufixo, tema):
    n, t, ap = tema["nome"], tema["texto"], tema["apoio"]
    # Sem fundo, o texto encosta na margem e alinha com o resto do README.
    c = [soltos([("0,73", 446, 70, 22, .8), ("1.284", 540, 40, 15, .65), ("42,6%", 640, 88, 30, .85), ("318", 716, 32, 16, .65), ("9.057", 748, 66, 19, .75)], tema),
         pontos(440, 992, 286, 240, 13.8, 4.6, tema),
         SEMI.texto("Mateus Leal", 0, 92, 60, n), SANS.texto("Analista de Dados Sênior", 2, 134, 24, t), SANS.texto("Mercado financeiro", 2, 164, 24, ap),
         SANS.texto("Transformo processos manuais", 2, 262, 20, t), SANS.texto("e críticos em automações confiáveis.", 2, 290, 20, t)]
    (SAIDA / f"banner-{sufixo}.svg").write_text(svg(1000, 300, TIT, CSS_BANNER, "".join(c)), encoding="utf-8")
    c = [SEMI.texto("Mateus Leal", 0, 56, 56, n), SANS.texto("Analista de Dados Sênior", 2, 98, 25, t), SANS.texto("Mercado financeiro", 2, 129, 25, ap),
         SANS.texto("Transformo processos manuais", 2, 182, 22, t), SANS.texto("e críticos em automações confiáveis.", 2, 211, 22, t),
         soltos([("0,73", 6, 316, 20, .8), ("9.057", 74, 270, 18, .75), ("42,6%", 160, 298, 26, .85), ("318", 254, 260, 16, .65)], tema),
         pontos(6, 472, 470, 192, 13.7, 4.6, tema)]
    (SAIDA / f"banner-celular-{sufixo}.svg").write_text(svg(480, 480, TIT, CSS_BANNER, "".join(c)), encoding="utf-8")


# ---------------------------------------------------------------- ferramentas
# Glifos genéricos (24x24, traço) para marcas sem ícone em biblioteca aberta. Não imitam os logos.
GEN = {
    "colunas": "M4 6c0-3 16-3 16 0v12c0 3-16 3-16 0zM4 6c0 3 16 3 16 0M4 12c0 3 16 3 16 0",
    "barras": "M3 21h18M6 21v-6M11 21V9M16 21V4M20 21v-9",
    "grade": "M3 4h18v16H3zM3 9.3h18M3 14.6h18M9 4v16M15 4v16",
    "codigo": "M8 6l-5 6 5 6M16 6l5 6-5 6M13.5 4l-3 16",
    "quadro": "M4 4h4v16H4zM10 4h4v10h-4zM16 4h4v13h-4z",
}
# nome, ícone (slug do simple-icons ou "gen:"), movimento, cor de destaque, uso
P = "Usado em produção"
GRUPOS = [
    ("Dados", [
        ("PostgreSQL", "postgresql", "sobe", "#4a86b8", P), ("Redshift", "gen:colunas", "pulsa", "#7a6fd0", P),
        ("MySQL", "mysql", "inclina", "#2f86a0", "Usado em produção, em banco estruturado do zero"),
        ("Python", "python", "gira", "#3f86bd", P), ("Pandas", "pandas", "estica", "#c04a92", P),
        ("Power BI", "gen:barras", "estica", "#c99a12", "Painéis e indicadores"), ("Metabase", "metabase", "pulsa", "#4a90d9", "Painéis e indicadores")]),
    ("Automação", [
        ("Excel", "gen:grade", "pulsa", "#2c8a56", "Planilhas críticas e conferências"),
        ("VBA", "gen:codigo", "estica", "#8a63b8", "Automação de conferências"),
        ("Selenium", "selenium", "sobe", "#35a03a", "Automação de navegador, em produção"),
        ("Pipefy", "gen:quadro", "sobe", "#3b7fe0", P), ("Git", "git", "gira", "#e0573a", P)]),
    ("Projetos recentes", [
        ("Java", "openjdk", "sobe", "#d9782a", "Aninha OS"), ("Android", "android", "inclina", "#37b36b", "Aninha OS e Tallyn"),
        ("Kotlin", "kotlin", "gira", "#8b5cf0", "Tallyn, app Android em pausa"),
        ("Compose", "jetpackcompose", "pulsa", "#4285f4", "Tallyn, app Android em pausa"),
        ("ElevenLabs", "elevenlabs", "estica", "#5f8f98", "Vozes do Aninha OS"),
        ("Claude", "claude", "gira", "#d97757", "Apoio em código, revisão de SQL e documentação"),
        ("Astro", "astro", "sobe", "#e8590c", "Site pessoal, em construção"),
        ("TypeScript", "typescript", "inclina", "#3178c6", "Site pessoal, em construção"),
        ("Tailwind", "tailwindcss", "estica", "#1aa5bd", "Site pessoal, em construção"),
        ("Workers", "cloudflareworkers", "pulsa", "#f38020", "Cloudflare Workers no site pessoal"),
        ("Actions", "githubactions", "gira", "#2088ff", "Testes e publicação dos projetos pessoais")]),
]

CSS_BASE = """
.m,.g{transform-box:fill-box;transform-origin:center}
.g{fill:%(tinta)s;color:%(tinta)s}
.r{fill:%(suave)s}
"""
# Movimento de cada ícone: {porcentagem do gesto: estado}
GESTOS = {
    "sobe": {40: "transform:translateY(-9px)"},
    "gira": {0: "transform:rotate(0)", 100: "transform:rotate(360deg)"},
    "inclina": {30: "transform:rotate(-14deg)", 65: "transform:rotate(10deg)"},
    "pulsa": {45: "transform:scale(1.22)"},
    "estica": {35: "transform:scaleY(.72)", 65: "transform:scaleY(1.14)"},
    "cor": {40: "fill:var(--c);color:var(--c)"},
}


def gestos(fracao=1.0):
    """Keyframes dos gestos. Com fracao < 1 o gesto ocupa só o começo do ciclo e o resto é pausa."""
    parado = {"cor": "fill:%(tinta)s;color:%(tinta)s"}
    out = []
    for nome, passos in GESTOS.items():
        repouso = parado.get(nome, "transform:none")
        q = {0: repouso, **{round(p * fracao, 2): e for p, e in passos.items()}}
        if nome == "gira":
            q[100] = passos[100]
        else:
            q[round(100 * fracao, 2)] = q[100] = repouso
        out.append(f"@keyframes {nome}{{" + "".join(f"{p}%%{{{e}}}" for p, e in sorted(q.items())) + "}")
    return "\n".join(out)


# No README: onda de ícones que se repete 4 vezes, porque o painel fica abaixo da dobra.
CSS_FERR = CSS_BASE + """
@media (prefers-reduced-motion:no-preference){
 .m{animation:12s cubic-bezier(.2,0,0,1) 4}.g{animation:cor 12s ease-out 4;animation-delay:inherit}
 .sobe{animation-name:sobe}.gira{animation-name:gira}.inclina{animation-name:inclina}.pulsa{animation-name:pulsa}.estica{animation-name:estica}
}
""" + gestos(.075)
# Só na versão aberta direto: dentro do README o mouse não chega ao SVG.
CSS_HOVER = """
svg{background:%(fundo)s;height:auto;max-width:1100px;width:100%%;margin:auto;display:block}
.i{outline:none;cursor:default}
.d,.dica{pointer-events:none}
.d{opacity:0}
@media (prefers-reduced-motion:no-preference){
 .m{animation:.7s cubic-bezier(.2,0,0,1)}.g{transition:fill .15s,color .15s}
}
"""


def css_ativo():
    """Só um ícone ativo por vez: o do mouse. Teclado (ou toque) vale quando o mouse não está em nenhum.

    Clicar deixa o ícone com foco; sem essa prioridade, o texto dele ficava preso sob o dos outros.
    """
    livre = "svg:not(:has(.i:hover)) "
    out = []
    for sel, dica in ((".i:hover", "svg:has(.i:hover)"), (livre + ".i:focus-visible", "svg:has(.i:focus-visible)")):
        out.append(f"{sel} .d{{opacity:1}}{dica} .dica{{opacity:0}}{sel} .g{{fill:var(--c);color:var(--c)}}{sel} .r{{fill:%(tinta)s}}"
                   "@media (prefers-reduced-motion:no-preference){" + "".join(f"{sel} .{g}{{animation-name:{g}}}" for g in GESTOS if g != "cor") + "}")
    toque = out[1].replace(":focus-visible", ":focus")
    return "\n".join(out) + "\n@media (hover:none){" + toque + "}\n"


CSS_HOVER += css_ativo() + gestos()


def icone(slug, x, y, t):
    k = t / 24
    if slug.startswith("gen:"):
        dentro = f'<path d="{GEN[slug[4:]]}" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/>'
    else:
        bruto = (MODULOS / "simple-icons" / "icons" / f"{slug}.svg").read_text()
        dentro = f'<path d="{bruto.split(" d=" + chr(34))[1].split(chr(34))[0]}"/>'
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})">{dentro}</g>'


def ferramentas(nome, tema, colunas, larg, hover=False):
    tam, passo_y, t_rot, topo = (38, 88, 14.5, 0) if larg == 1000 else (42, 100, 17, 0)
    esq = 170 if larg == 1000 else 0
    cel, y, n, c = (larg - esq) / colunas, topo, 0, []
    linhas = sum(-(-len(i) // colunas) for _, i in GRUPOS)
    extra_tit = 0 if esq else 40
    h = linhas * passo_y + len(GRUPOS) * (18 + extra_tit) + (56 if hover else 0)
    for gi, (titulo, itens) in enumerate(GRUPOS):
        if gi:
            c.append(f'<path d="M0 {y:.0f}H{larg}" stroke="{tema["linha"]}"/>')
        y += 18
        if esq:
            c.append(SEMI.texto(titulo, 4, y + 26, 17, tema["tinta"]))
        else:
            c.append(SEMI.texto(titulo, 6, y + 22, 21, tema["tinta"]))
            y += extra_tit
        for i, (rot, slug, mov, cor, uso) in enumerate(itens):
            cx, cy = esq + cel * (i % colunas + .5), y + (i // colunas) * passo_y
            d = SANS.texto(f"{rot}: {uso}", larg / 2, h - 18, 18, tema["tinta"], "m", ' class="d"') if hover else ""
            alvo = f'<rect x="{cx - cel / 2:.1f}" y="{cy - 6:.1f}" width="{cel:.1f}" height="{passo_y - 8}" fill="transparent"/>' if hover else ""
            foco = f' tabindex="0" aria-label="{rot}: {uso}"' if hover else ""
            c.append(f'<g class="i" style="--c:{cor}"{foco}>{alvo}<g class="m {mov}" {"" if hover else f'style="animation-delay:{.3 + n * .11:.2f}s"'}><g class="g">'
                     + icone(slug, cx - tam / 2, cy, tam) + "</g></g>" + SANS.texto(rot, cx, cy + tam + 23, t_rot, "", "m", ' class="r"') + d + "</g>")
            n += 1
        y += -(-len(itens) // colunas) * passo_y
    if hover:
        c.append(SANS.texto("Passe o mouse, toque ou use Tab para ver onde usei cada ferramenta", larg / 2, h - 18, 18, tema["suave"], "m", ' class="dica"'))
    css = (CSS_BASE + CSS_HOVER if hover else CSS_FERR) % tema
    tit = "Ferramentas. " + ". ".join(f"{g}: " + ", ".join(i[0] for i in it) for g, it in GRUPOS)
    (SAIDA / nome).write_text(svg(larg, round(h), tit, css, "".join(c)), encoding="utf-8")


CLARO = dict(tinta="#1c2a30", suave="#55656c", linha="#d3dcde", fundo="#ffffff")
ESCURO = dict(tinta="#e4ecee", suave="#9fb0b6", linha="#2b3a40", fundo="#0d1117")

if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    for sufixo, tema in BANNER.items():
        banner(sufixo, tema)
    for sufixo, tema in (("claro", CLARO), ("escuro", ESCURO)):
        ferramentas(f"ferramentas-{sufixo}.svg", tema, 7, 1000)
        ferramentas(f"ferramentas-celular-{sufixo}.svg", tema, 4, 480)
        ferramentas(f"ferramentas-interativo-{sufixo}.svg", tema, 7, 1000, hover=True)
