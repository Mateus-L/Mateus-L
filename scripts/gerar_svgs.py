#!/usr/bin/env python3
"""Gera os SVGs do README do perfil.

Uso:  python3 scripts/gerar_svgs.py <pasta com node_modules>
Dependências (só para gerar): fonttools, brotli, e os pacotes npm simple-icons,
@fontsource/ibm-plex-sans e @fontsource/ibm-plex-mono.

O texto vira contorno: o GitHub exibe SVG como imagem, sem carregar fontes.
O estado sem animação é o final, então quem prefere menos movimento vê tudo pronto.
"""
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

PETROLEO, PAPEL, GRAFITE, CINZA, AMBAR, LINHA = "#123b47", "#eaf0f1", "#1c2a30", "#5a6b72", "#f0b23e", "#c5d1d4"


def brl(centavos):
    return f"{centavos // 100:,}".replace(",", ".") + f",{centavos % 100:02d}"


# ---------------------------------------------------------------- banner
LOTES = [("Lote 01", 1248000, 1248000), ("Lote 02", 397550, 397550), ("Lote 03", 125000, 152000),
         ("Lote 04", 831620, 831620), ("Lote 05", 64000, 64000)]
DIF = sum(d - o for _, o, d in LOTES)
assert DIF == 27000 and (DIF // 100) % 9 == 0  # dígitos trocados: a diferença é múltipla de 9

CSS_BANNER = """
.antes{opacity:0}
@media (prefers-reduced-motion:no-preference){
 .l{animation:entra .45s cubic-bezier(.2,0,0,1) both}
 .v{stroke-dasharray:22;animation:traca .3s ease-out both}
 .antes{animation:some .3s 5.2s both}
 .depois{animation:surge .3s 5.4s both}
 .nota{animation:surge .4s 3.4s both}
 .dif{animation:mostra .3s 2.7s both,some .3s 5.2s forwards}
 .faixa{animation:faixa 2.6s 2.9s both}
}
@keyframes entra{from{opacity:0;transform:translateY(8px)}}
@keyframes traca{from{stroke-dashoffset:22}to{stroke-dashoffset:0}}
@keyframes some{from{opacity:1}to{opacity:0}}
@keyframes surge{from{opacity:0}}
@keyframes mostra{from{opacity:0}to{opacity:1}}
@keyframes faixa{0%{opacity:0}15%,85%{opacity:1}100%{opacity:0}}
"""


def visto(x, y, atraso):
    return (f'<path class="v" style="animation-delay:{atraso}s" d="M{x} {y - 5}l5 5 9-11" fill="none" '
            f'stroke="{PETROLEO}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')


def razao(x, y, w, passo, t):
    """Folha de conciliação: entra linha a linha, acusa a divergência, corrige e fecha em zero."""
    co, cd, cv, h = x + w * .56, x + w * .86, x + w - 36, passo * 8 + 24
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPEL}"/>']
    yy = y + passo
    s += [SANS.texto("Conciliação", x + 20, yy, t, CINZA), SANS.texto("Origem", co, yy, t, CINZA, "f"),
          SANS.texto("Destino", cd, yy, t, CINZA, "f"), f'<path d="M{x + 20} {yy + 11}H{x + w - 20}" stroke="{LINHA}"/>']
    for i, (nome, o, d) in enumerate(LOTES):
        yy, a = y + passo * (i + 2) + 4, round(.5 + i * .4, 1)
        if o != d:
            s.append(f'<rect class="faixa" opacity="0" x="{x + 10}" y="{yy - passo * .68}" width="{w - 20}" height="{passo * .96}" rx="4" fill="{AMBAR}"/>')
        s.append(f'<g class="l" style="animation-delay:{a}s">' + SANS.texto(nome, x + 20, yy, t, GRAFITE)
                 + MONO.texto(brl(o), co, yy, t, GRAFITE, "f")
                 + (MONO.texto(brl(d), cd, yy, t, GRAFITE, "f") if o == d else
                    MONO.texto(brl(d), cd, yy, t, GRAFITE, "f", ' class="antes"')
                    + MONO.texto(brl(o), cd, yy, t, GRAFITE, "f", ' class="depois"')) + "</g>")
        s.append(visto(cv, yy, a + .3 if o == d else 5.7))
    yy = y + passo * 7 + 10
    s += [f'<path d="M{x + 20} {yy - passo * .78}H{x + w - 20}" stroke="{GRAFITE}" stroke-width="1.5"/>',
          SEMI.texto("Diferença", x + 20, yy, t, GRAFITE),
          MONO.texto(brl(DIF), cd, yy, t, "#8a5a00", "f", ' class="antes dif"'),
          MONO.texto("0,00", cd, yy, t, PETROLEO, "f", ' class="depois"'), visto(cv, yy, 6),
          SANS.texto("270 é múltiplo de 9: sinal de dígitos trocados", x + 20, yy + passo * .86, t * .86, CINZA, extra=' class="nota"')]
    return "".join(s)


def svg(w, h, titulo, css, corpo, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"{extra}>'
            f"<title>{titulo}</title><style>{css}</style>{corpo}</svg>\n")


TIT = "Mateus Leal, Analista de Dados Sênior no mercado financeiro. Conciliação fictícia que acusa uma divergência, corrige e fecha em zero."


def banner():
    c = [f'<rect width="1000" height="336" rx="8" fill="{PETROLEO}"/>', SEMI.texto("Mateus Leal", 40, 104, 54, "#fff"),
         SANS.texto("Analista de Dados Sênior", 42, 144, 22, "#fff"), SANS.texto("Mercado financeiro", 42, 172, 22, "#a9c3ca"),
         SANS.texto("Transformo processos manuais", 42, 240, 19, "#fff"), SANS.texto("e críticos em automações confiáveis.", 42, 266, 19, "#fff"),
         razao(452, 30, 516, 31.4, 16)]
    (SAIDA / "banner.svg").write_text(svg(1000, 336, TIT, CSS_BANNER, "".join(c)), encoding="utf-8")
    c = [f'<rect width="480" height="560" rx="8" fill="{PETROLEO}"/>', SEMI.texto("Mateus Leal", 28, 74, 50, "#fff"),
         SANS.texto("Analista de Dados Sênior", 30, 112, 23, "#fff"), SANS.texto("Mercado financeiro", 30, 141, 23, "#a9c3ca"),
         SANS.texto("Transformo processos manuais", 30, 186, 20, "#fff"), SANS.texto("e críticos em automações confiáveis.", 30, 213, 20, "#fff"),
         razao(20, 236, 440, 34.8, 18)]
    (SAIDA / "banner-celular.svg").write_text(svg(480, 560, TIT, CSS_BANNER, "".join(c)), encoding="utf-8")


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
.d{opacity:0}
.i:hover .d,.i:focus .d{opacity:1}
svg:has(.i:hover) .dica,svg:has(.i:focus) .dica{opacity:0}
.i:hover .g,.i:focus .g{fill:var(--c);color:var(--c)}
.i:hover .r,.i:focus .r{fill:%(tinta)s}
@media (prefers-reduced-motion:no-preference){
 .m{animation:.7s cubic-bezier(.2,0,0,1)}.g{transition:fill .15s,color .15s}
 .i:hover .sobe,.i:focus .sobe{animation-name:sobe}.i:hover .gira,.i:focus .gira{animation-name:gira}
 .i:hover .inclina,.i:focus .inclina{animation-name:inclina}.i:hover .pulsa,.i:focus .pulsa{animation-name:pulsa}
 .i:hover .estica,.i:focus .estica{animation-name:estica}
}
""" + gestos()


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
    banner()
    for sufixo, tema in (("claro", CLARO), ("escuro", ESCURO)):
        ferramentas(f"ferramentas-{sufixo}.svg", tema, 7, 1000)
        ferramentas(f"ferramentas-celular-{sufixo}.svg", tema, 4, 480)
        ferramentas(f"ferramentas-interativo-{sufixo}.svg", tema, 7, 1000, hover=True)
