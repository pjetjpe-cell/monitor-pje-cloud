"""Taxa operacional após liminar: calcula, confere a decisão e monta o termo.

Aprendido do vídeo "liminar, geração de taxa e email" (07/12/2026). O fluxo do
escritório é: baixar a decisão do PJe, subir no gerador do termo, conferir que
a decisão SUSPENDE as parcelas, escolher a fração da procuração e mandar ao
cliente o termo + a decisão por e-mail.

Esta ferramenta faz o trabalho mecânico e **confere** antes de aprovar:

    python3 -m gav.taxa valor --fracao 2/3
    python3 -m gav.taxa conferir DECISAO.pdf --npu 0000000-00.2026.8.17.2730
    python3 -m gav.taxa termo DECISAO.pdf --cliente "NOME" --fracao 2/3 \\
        --recebedor recebedor.json --saida TERMO.html [--pdf]

Três travas, cada uma ligada a um erro que não pode acontecer:

1. A taxa só sai se a decisão **suspende parcelas/encargos** (parcelamento de
   custas NÃO é suspensão e não torna a taxa exigível).
2. O número do processo da decisão tem de ser o do cliente.
3. Nenhum campo fica em branco: se faltar dado, a ferramenta recusa.

Os dados de quem recebe (nome, CNPJ, chave PIX) NÃO ficam no repositório, que é
público: vêm de um JSON privado (`--recebedor`) guardado no Drive.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from dataclasses import asdict, dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

# Salário mínimo de 2026 (decreto de janeiro de 2026). Muda todo ano: ao virar
# o ano, passe --sm com o valor vigente em vez de confiar neste padrão.
SALARIO_MINIMO_2026 = Decimal("1621.00")

PRAZO_PAGAMENTO = "24 HORAS"

NPU_RE = re.compile(r"\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}")
DATA_RE = re.compile(r"(\d{2})/(\d{2})/(\d{4})")


class TaxaRecusada(Exception):
    """A decisão ou os dados não autorizam gerar o termo."""


# ---------------------------------------------------------------- valor ----

def parse_fracao(texto: str) -> Fraction:
    """'2/3' → 2/3 ; '0,5' → 1/2 ; '1' → 1."""
    t = texto.strip().replace(",", ".")
    try:
        f = Fraction(t)
    except (ValueError, ZeroDivisionError) as e:
        raise TaxaRecusada(f"fração inválida: {texto!r}") from e
    if not (0 < f <= 1):
        raise TaxaRecusada(f"fração fora de (0, 1]: {texto!r}")
    return f


def rotulo_fracao(f: Fraction) -> str:
    if f == Fraction(2, 3):
        return "2/3 do salário mínimo"
    if f == Fraction(1, 2):
        return "0,5 (meio) salário mínimo"
    if f == 1:
        return "1 salário mínimo"
    return f"{f.numerator}/{f.denominator} do salário mínimo"


def valor_taxa(fracao: Fraction, sm: Decimal = SALARIO_MINIMO_2026) -> Decimal:
    """fração × salário mínimo, arredondado ao centavo (meio para cima)."""
    bruto = Decimal(fracao.numerator) * sm / Decimal(fracao.denominator)
    return bruto.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def brl(v: Decimal) -> str:
    s = f"{v:,.2f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


_UNID = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito",
         "nove", "dez", "onze", "doze", "treze", "quatorze", "quinze",
         "dezesseis", "dezessete", "dezoito", "dezenove"]
_DEZ = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta",
        "setenta", "oitenta", "noventa"]
_CEN = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos",
        "seiscentos", "setecentos", "oitocentos", "novecentos"]


def _ate_999(n: int) -> str:
    if n == 100:
        return "cem"
    partes = []
    c, resto = divmod(n, 100)
    if c:
        partes.append(_CEN[c])
    if resto:
        if resto < 20:
            partes.append(_UNID[resto])
        else:
            d, u = divmod(resto, 10)
            partes.append(_DEZ[d] + (f" e {_UNID[u]}" if u else ""))
    return " e ".join(partes)


def _inteiro_extenso(n: int) -> str:
    if n == 0:
        return "zero"
    if n >= 1_000_000:
        raise ValueError("fora do intervalo suportado")
    mil, resto = divmod(n, 1000)
    partes = []
    if mil:
        partes.append("mil" if mil == 1 else f"{_ate_999(mil)} mil")
    if resto:
        partes.append(_ate_999(resto))
    # "mil e oitenta", "dois mil e cem", mas "mil seiscentos e vinte e um":
    # o "e" liga o milhar ao resto só quando o resto é < 100 ou centena exata.
    if len(partes) == 2:
        if resto < 100 or resto % 100 == 0:
            return f"{partes[0]} e {partes[1]}"
        return f"{partes[0]} {partes[1]}"
    return partes[0]


def extenso_reais(v: Decimal) -> str:
    """Decimal('1080.67') → 'mil e oitenta reais e sessenta e sete centavos'."""
    v = v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    reais, cent = divmod(int(v * 100), 100)
    partes = []
    if reais:
        partes.append(f"{_inteiro_extenso(reais)} {'real' if reais == 1 else 'reais'}")
    if cent:
        partes.append(f"{_inteiro_extenso(cent)} {'centavo' if cent == 1 else 'centavos'}")
    return " e ".join(partes) if partes else "zero reais"


# ------------------------------------------------------------- decisão ----

@dataclass
class Conferencia:
    aprovado: bool
    npu_na_decisao: list[str] = field(default_factory=list)
    data_decisao: str = ""
    suspende_parcelas: bool = False
    trecho: str = ""
    o_que_determinou: str = ""
    parcelamento_de_custas: bool = False
    multa: str = "NÃO CONSTA NA DECISÃO"
    valor_da_causa: str = ""
    problemas: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)


def ler_pdf(caminho: str | Path) -> str:
    import pymupdf  # import tardio: só esta função precisa
    with pymupdf.open(str(caminho)) as doc:
        return "\n".join(p.get_text() for p in doc)


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).lower()


_SUSPENDE = re.compile(
    r"(defiro|deferida?|concedo|concedida?)[^.]{0,200}?"
    r"(suspensao|suspender|suspenda)[^.]{0,200}?"
    r"(parcela|encargo|cobranca|exigibilidade)")
_SUSPENDE_INV = re.compile(
    r"(suspensao|suspender|suspenda)[^.]{0,200}?"
    r"(parcela|exigibilidade)[^.]{0,200}?(defiro|deferida?|concedo|concedida?)")
_INDEFERE = re.compile(r"(indefiro|indeferida?|nao concedo)[^.]{0,120}"
                       r"(tutela|liminar|suspensao)")
_CUSTAS = re.compile(r"(parcelamento|parcelar)[^.]{0,80}custas|custas[^.]{0,80}parcel")


def conferir_decisao(texto: str, npu: str) -> Conferencia:
    """Confere se a decisão autoriza cobrar a taxa. Não inventa: só lê."""
    c = Conferencia(aprovado=False)
    n = _norm(texto)

    c.npu_na_decisao = sorted(set(NPU_RE.findall(texto)))
    if npu not in c.npu_na_decisao:
        c.problemas.append(
            f"o número {npu} não aparece na decisão (aparecem: "
            f"{', '.join(c.npu_na_decisao) or 'nenhum'}) — decisão de outro processo?")
    outros = [x for x in c.npu_na_decisao if x != npu]
    if outros and npu in c.npu_na_decisao:
        c.avisos.append(f"a decisão cita também {', '.join(outros)}; conferir")

    datas = DATA_RE.findall(texto)
    if datas:
        d, m, a = datas[0]
        c.data_decisao = f"{d}/{m}/{a}"

    m = _SUSPENDE.search(n) or _SUSPENDE_INV.search(n)
    if m and not _INDEFERE.search(n[max(0, m.start() - 200):m.end() + 200]):
        c.suspende_parcelas = True
        # trecho legível: localiza a frase no texto original pelo início do match
        orig = re.sub(r"\s+", " ", texto)
        pos = _norm(orig).find(n[m.start():m.start() + 40])
        c.trecho = orig[max(0, pos):pos + 420].strip() if pos >= 0 else ""
        c.o_que_determinou = _resumo_dispositivo(n)
    else:
        c.problemas.append(
            "a decisão não defere a suspensão das parcelas/encargos: a taxa não "
            "é exigível")

    if _CUSTAS.search(n):
        c.parcelamento_de_custas = True
        c.avisos.append(
            "há parcelamento de custas na decisão — isso NÃO é suspensão de "
            "parcelas e não gera a taxa")

    mm = re.search(r"multa[^.]{0,200}", n)
    if mm and re.search(r"r\$\s*[\d.]+,\d{2}|por dia|diaria", mm.group(0)):
        c.multa = "CONSTA NA DECISÃO — conferir valor e termo no texto"
    else:
        c.avisos.append("sem multa na decisão: não escrever multa no e-mail")

    v = re.search(r"valor da causa:\s*(r\$\s*[\d.]+,\d{2})", n)
    if v:
        c.valor_da_causa = v.group(1).upper().replace("R$ ", "R$ ")

    c.aprovado = c.suspende_parcelas and not c.problemas
    return c


def _resumo_dispositivo(n: str) -> str:
    """Frase curta e fiel ao que a decisão suspendeu (vai no termo)."""
    itens = []
    if re.search(r"parcelas? vencidas? e vincendas?", n):
        itens.append("a exigibilidade das parcelas vencidas e vincendas")
    elif "parcela" in n:
        itens.append("a exigibilidade das parcelas")
    if "taxas condominiais" in n or "taxa condominial" in n:
        itens.append("taxas condominiais")
    if re.search(r"\biptu\b", n):
        itens.append("IPTU")
    base = "suspendeu " + (", ".join(itens[:-1]) + " e " + itens[-1] if len(itens) > 1
                           else (itens[0] if itens else "as parcelas"))
    if re.search(r"inscricao|negativac|cadastros? de inadimplentes|vedar", n):
        base += ", além de vedar a negativação"
    return base


# --------------------------------------------------------------- termo ----

CAMPOS_RECEBEDOR = ("nome", "qualificacao", "cnpj", "pix")


def carregar_recebedor(caminho: str | Path) -> dict:
    d = json.loads(Path(caminho).read_text(encoding="utf-8"))
    falta = [k for k in CAMPOS_RECEBEDOR if not str(d.get(k, "")).strip()]
    if falta:
        raise TaxaRecusada(f"recebedor sem: {', '.join(falta)}")
    return d


@dataclass
class Termo:
    cliente: str
    npu: str
    vara: str
    data_decisao: str
    o_que_determinou: str
    fracao: Fraction
    sm: Decimal
    recebedor: dict
    data_termo: str
    exito_pct: str = ""

    @property
    def valor(self) -> Decimal:
        return valor_taxa(self.fracao, self.sm)


_CSS = """
body{font-family:Georgia,'Times New Roman',serif;color:#14213d;margin:0;padding:28px;max-width:760px}
.topo{background:#0b1f44;color:#fff;padding:22px 26px;display:flex;justify-content:space-between}
.topo .marca{font-size:30px;letter-spacing:6px}.topo small{display:block;font-size:11px;letter-spacing:0}
.topo .tit{text-align:right;font-size:12px;line-height:1.5}
.prazo{background:#0b1f44;color:#fff;padding:12px 22px;margin:14px 0;font-size:13px}
.rot{color:#b08d2f;font-size:12px;letter-spacing:2px;border-bottom:1px solid #b08d2f;margin:22px 0 8px;padding-bottom:4px}
.valor{display:flex;border:1px solid #b08d2f;background:#f6f0e2;margin:22px 0}
.valor>div{padding:18px 24px}.valor .v{font-size:34px;flex:1.4;border-right:1px solid #b08d2f}
.valor small{display:block;font-size:12px}
p{margin:4px 0;font-size:14px}.nota{font-size:12px;margin-top:26px}
"""


def render_termo(t: Termo) -> str:
    e = html.escape
    r = t.recebedor
    exito = (f"Honorários de êxito: {e(t.exito_pct)}% sobre a restituição final."
             if t.exito_pct else "Eventuais honorários de êxito conforme a procuração.")
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Termo de Recebimento — {e(t.cliente)}</title><style>{_CSS}</style></head><body>
<div class="topo"><div class="marca">PALLACIO<small>Amigos, Família, Advogados e Associados</small></div>
<div class="tit">TERMO DE RECEBIMENTO<br>TAXA OPERACIONAL · SUSPENSÃO DE PARCELAS<br>Processo nº {e(t.npu)}</div></div>
<div class="prazo">PRAZO PARA PAGAMENTO: {PRAZO_PAGAMENTO}<br>A decisão de {e(t.data_decisao)} {e(t.o_que_determinou)}, tornando exigível a taxa operacional informada para o caso.</div>
<div class="rot">PAGANTE</div>
<p><b>{e(t.cliente)}</b></p><p>Processo: {e(t.npu)}</p><p>{e(t.vara)}</p>
<div class="rot">RECEBEDOR</div>
<p><b>{e(r['nome'])}</b></p><p>{e(r['qualificacao'])} · CNPJ: {e(r['cnpj'])}</p><p>Chave PIX: {e(r['pix'])}</p>
<div class="valor"><div class="v">{brl(t.valor)}<small>{e(extenso_reais(t.valor))}</small></div>
<div><small style="color:#b08d2f">TAXA OPERACIONAL</small><small>{e(rotulo_fracao(t.fracao))}</small><small>Pagamento único na suspensão</small></div></div>
<div class="rot">DADOS PARA PAGAMENTO PIX</div>
<p><b>Chave PIX: {e(r['pix'])}</b></p>
<p class="nota">{exito}</p><p class="nota">Data do termo: {e(t.data_termo)}</p>
</body></html>"""


def montar_termo(texto_decisao: str, *, cliente: str, npu: str, vara: str,
                 fracao: Fraction, recebedor: dict, sm: Decimal = SALARIO_MINIMO_2026,
                 data_termo: str | None = None, exito_pct: str = "") -> tuple[Termo, Conferencia]:
    """Confere a decisão e devolve o Termo. Recusa se a decisão não autoriza."""
    conf = conferir_decisao(texto_decisao, npu)
    if not conf.aprovado:
        raise TaxaRecusada("; ".join(conf.problemas) or "decisão não autoriza a taxa")
    for nome, v in (("cliente", cliente), ("vara", vara), ("data da decisão", conf.data_decisao)):
        if not str(v).strip():
            raise TaxaRecusada(f"falta {nome}")
    hoje = data_termo or date.today().strftime("%d/%m/%Y")
    return Termo(cliente=cliente.strip(), npu=npu, vara=vara.strip(),
                 data_decisao=conf.data_decisao, o_que_determinou=conf.o_que_determinou,
                 fracao=fracao, sm=sm, recebedor=recebedor, data_termo=hoje,
                 exito_pct=exito_pct), conf


def html_para_pdf(arquivo_html: Path, arquivo_pdf: Path) -> bool:
    """PDF por Chromium headless. False se não houver navegador."""
    exe = (shutil.which("chromium") or shutil.which("google-chrome")
           or shutil.which("chrome"))
    if not exe:
        for p in sorted(Path("/opt/pw-browsers").glob("chromium-*/chrome-linux*/chrome")):
            exe = str(p)
    if not exe:
        return False
    r = subprocess.run([exe, "--headless", "--no-sandbox", "--disable-gpu",
                        f"--print-to-pdf={arquivo_pdf}", "--no-pdf-header-footer",
                        arquivo_html.resolve().as_uri()],
                       capture_output=True, timeout=120)
    return r.returncode == 0 and arquivo_pdf.exists() and arquivo_pdf.stat().st_size > 0


# ------------------------------------------------------------------ CLI ----

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="gav.taxa", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("valor", help="calcula a taxa e o valor por extenso")
    v.add_argument("--fracao", required=True, help="2/3, 0,5 ou 1")
    v.add_argument("--sm", default=str(SALARIO_MINIMO_2026))

    c = sub.add_parser("conferir", help="a decisão autoriza a taxa?")
    c.add_argument("decisao")
    c.add_argument("--npu", required=True)

    t = sub.add_parser("termo", help="confere e gera o termo (HTML e, se pedido, PDF)")
    t.add_argument("decisao")
    t.add_argument("--cliente", required=True)
    t.add_argument("--npu", required=True)
    t.add_argument("--vara", required=True, help='ex.: "1ª Vara Cível da Comarca de Ipojuca/PE"')
    t.add_argument("--fracao", required=True)
    t.add_argument("--sm", default=str(SALARIO_MINIMO_2026))
    t.add_argument("--exito", default="", help="% de êxito da procuração (opcional)")
    t.add_argument("--recebedor", required=True, help="JSON privado: nome, qualificacao, cnpj, pix")
    t.add_argument("--saida", required=True)
    t.add_argument("--pdf", action="store_true")

    a = ap.parse_args(argv)
    try:
        if a.cmd == "valor":
            f = parse_fracao(a.fracao)
            val = valor_taxa(f, Decimal(a.sm.replace(",", ".")))
            print(json.dumps({"fracao": rotulo_fracao(f), "valor": str(val),
                              "brl": brl(val), "extenso": extenso_reais(val)},
                             ensure_ascii=False))
            return 0
        if a.cmd == "conferir":
            conf = conferir_decisao(ler_pdf(a.decisao), a.npu)
            print(json.dumps(asdict(conf), ensure_ascii=False, indent=1))
            print("APROVADO" if conf.aprovado else "REPROVADO", file=sys.stderr)
            return 0 if conf.aprovado else 1
        termo, conf = montar_termo(
            ler_pdf(a.decisao), cliente=a.cliente, npu=a.npu, vara=a.vara,
            fracao=parse_fracao(a.fracao), recebedor=carregar_recebedor(a.recebedor),
            sm=Decimal(a.sm.replace(",", ".")), exito_pct=a.exito)
        saida = Path(a.saida)
        saida.write_text(render_termo(termo), encoding="utf-8")
        print(f"termo: {saida}  valor {brl(termo.valor)}  decisão de {termo.data_decisao}")
        for aviso in conf.avisos:
            print(f"  AVISO: {aviso}")
        if a.pdf:
            pdf = saida.with_suffix(".pdf")
            print(f"pdf: {pdf}" if html_para_pdf(saida, pdf)
                  else "pdf: NÃO GERADO (sem Chromium) — use Imprimir → Salvar como PDF")
        return 0
    except TaxaRecusada as e:
        print(f"RECUSADO: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
