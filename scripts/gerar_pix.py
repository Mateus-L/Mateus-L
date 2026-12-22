#!/usr/bin/env python3
"""Monta a seção de apoio por Pix do README.

Uso:  python3 scripts/gerar_pix.py <pasta com node_modules> < entrada.txt
A entrada é uma chave Pix aleatória ou um "copia e cola" estático pronto.
Dependências (só para gerar): segno, mais as de gerar_svgs.py.

Recusa código corrompido, dinâmico (expira), com valor fixo ou com chave que não seja aleatória:
o código fica público e carrega a chave em texto aberto.
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INICIO, FIM = "<!-- pix:inicio -->", "<!-- pix:fim -->"


def crc16(texto):
    crc = 0xFFFF
    for b in texto.encode("ascii"):
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1) & 0xFFFF
    return f"{crc:04X}"


def campos(texto):
    saida, i = {}, 0
    while i < len(texto):
        cab = texto[i:i + 4]
        if not re.fullmatch(r"[0-9]{4}", cab) or i + 4 + int(cab[2:]) > len(texto):
            raise ValueError("código incompleto ou corrompido")
        saida[cab[:2]] = texto[i + 4:i + 4 + int(cab[2:])]
        i += 4 + int(cab[2:])
    return saida


UUID = r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"


def montar(chave, nome="Mateus Leal", cidade="BRASIL"):
    """BR Code estático e sem valor. O banco mostra o nome do titular da chave, não este."""
    def t(i, v):
        return f"{i}{len(v):02d}{v}"
    corpo = (t("00", "01") + t("26", t("00", "br.gov.bcb.pix") + t("01", chave)) + t("52", "0000") + t("53", "986")
             + t("58", "BR") + t("59", nome) + t("60", cidade) + t("62", t("05", "***")) + "6304")
    return corpo + crc16(corpo)


def conferir(codigo):
    if not re.fullmatch(r"[\x20-\x7e]+", codigo):
        raise ValueError("código vazio ou com caractere inválido")
    c = campos(codigo)
    if c.get("00") != "01" or codigo[-8:-4] != "6304" or crc16(codigo[:-4]) != codigo[-4:].upper():
        raise ValueError("o dígito verificador não confere")
    conta = campos(c.get("26", ""))
    if conta.get("00", "").lower() != "br.gov.bcb.pix":
        raise ValueError("não é um código Pix")
    if "25" in conta:
        raise ValueError("código dinâmico expira: gere um Pix estático")
    if not re.fullmatch(UUID, conta.get("01", "")):
        raise ValueError("use uma chave aleatória, nunca CPF, telefone ou e-mail")
    if "54" in c:
        raise ValueError("gere o código sem valor, para quem apoia escolher")
    return c.get("59", "")


CSS = """
.v{opacity:.75}
@media (prefers-reduced-motion:no-preference){
 .v{animation:sobe 2.8s ease-in-out 8 alternate}.v2{animation-delay:.5s}.v3{animation-delay:1s}
}
@keyframes sobe{from{opacity:.2;transform:translateY(7px)}to{opacity:.9;transform:translateY(-5px)}}
"""


def xicara(x, y, k):
    from gerar_svgs import AMBAR
    vapor = "".join(f'<path class="v v{i + 1}" d="M{26 + i * 20} 30c-7-8 7-13 0-22" fill="none" stroke="#a9d0d9" stroke-width="4" stroke-linecap="round"/>' for i in range(3))
    return (f'<g transform="translate({x} {y}) scale({k})">{vapor}<path d="M8 42h76v26a30 30 0 0 1-30 30H38A30 30 0 0 1 8 68z" fill="{AMBAR}"/>'
            f'<path d="M84 50h8a13 13 0 0 1 0 26h-9" fill="none" stroke="{AMBAR}" stroke-width="7"/><path d="M4 108h84" stroke="#a9d0d9" stroke-width="5" stroke-linecap="round"/></g>')


def cartao(codigo):
    import segno
    from gerar_svgs import PETROLEO, SAIDA, SANS, SEMI, svg
    qr = segno.make(codigo, error="m", micro=False)
    n, lado = len(qr.matrix), 188
    u = lado / (n + 8)  # 4 módulos de margem de cada lado
    mod = "".join(f"M{x} {y}h1v1h-1z" for y, lin in enumerate(qr.matrix) for x, v in enumerate(lin) if v)
    qx, qy = 772, 16
    corpo = [f'<rect width="1000" height="220" rx="8" fill="{PETROLEO}"/>', xicara(44, 48, 1.1),
             SEMI.texto("Me paga um café?", 184, 98, 38, "#fff"),
             SANS.texto("Se algo aqui foi útil para você, retribua com", 186, 138, 20, "#cfe0e4"), SANS.texto("qualquer valor. Leia o QR Code ou copie a chave.", 186, 165, 20, "#cfe0e4"),
             f'<rect x="{qx}" y="{qy}" width="{lado}" height="{lado}" rx="6" fill="#fff"/>',
             f'<path transform="translate({qx + 4 * u:.3f} {qy + 4 * u:.3f}) scale({u:.4f})" shape-rendering="crispEdges" d="{mod}"/>']
    tit = "Me paga um café? Pix de qualquer valor."
    (SAIDA / "pix.svg").write_text(svg(1000, 220, tit, CSS, "".join(corpo)), encoding="utf-8")
    # No celular a pessoa copia o código: não dá para ler o QR da própria tela.
    corpo = [f'<rect width="480" height="170" rx="8" fill="{PETROLEO}"/>', xicara(24, 34, .92), SEMI.texto("Me paga um café?", 136, 74, 34, "#fff"),
             SANS.texto("Copie a chave abaixo e faça", 137, 107, 20, "#cfe0e4"), SANS.texto("um Pix de qualquer valor.", 137, 133, 20, "#cfe0e4")]
    (SAIDA / "pix-celular.svg").write_text(svg(480, 170, tit, CSS, "".join(corpo)), encoding="utf-8")


def secao(chave, nome):
    return f"""{INICIO}
<picture>
  <source media="(max-width: 600px)" srcset="assets/pix-celular.svg">
  <img src="assets/pix.svg" width="100%" alt="Me paga um café? QR Code para um Pix de qualquer valor. A chave está em texto logo abaixo.">
</picture>

```text
{chave}
```

<sub>Chave Pix aleatória. Antes de confirmar, veja se quem recebe é {nome}.</sub>
{FIM}
"""


if __name__ == "__main__":
    codigo = sys.stdin.read().strip()
    if re.fullmatch(UUID, codigo):
        codigo = montar(codigo)
    try:
        nome = conferir(codigo)
    except ValueError as e:
        sys.exit(f"Recusado: {e}.")
    cartao(codigo)
    arq = RAIZ / "README.md"
    texto = arq.read_text(encoding="utf-8")
    nova = secao(campos(campos(codigo)["26"])["01"], nome)
    if INICIO in texto:
        texto = texto[:texto.index(INICIO)] + nova + texto[texto.index(FIM) + len(FIM) + 1:]
    else:
        texto = texto.replace("## Contato\n", nova + "\n## Contato\n")
    arq.write_text(texto, encoding="utf-8")
    print("Seção de apoio pronta para", nome)
