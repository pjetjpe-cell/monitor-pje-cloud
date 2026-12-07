"""Testes da taxa operacional (gav.taxa), com decisões fictícias.

Roda com: python3 ferramentas/testes/test_taxa.py
"""

import json
import sys
import tempfile
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import pymupdf  # noqa: E402

from gav import taxa  # noqa: E402

NPU = "0000001-23.2026.8.17.2730"
RECEBEDOR = {"nome": "RECEBEDOR FICTÍCIO LTDA", "qualificacao": "Subcoordenador",
             "cnpj": "00.000.000/0001-00", "pix": "pix@exemplo.test"}

DECISAO_SUSPENDE = f"""
PROCESSO Nº {NPU}
AUTOR(A): CLIENTE FICTÍCIA DA SILVA
DECISÃO
1. Defiro o parcelamento do valor das custas processuais em 6 (seis) vezes.
2. Quanto ao pedido de tutela de urgência requerido, defiro especificamente em relação à
suspensão da exigibilidade das parcelas vencidas e vincendas, taxas condominiais e IPTU,
bem como a proibição de inscrição do nome da parte autora em cadastros de inadimplentes.
3. Deixo de marcar audiência de conciliação.
Ipojuca, 07/12/2026.
"""

DECISAO_SO_CUSTAS = f"""
PROCESSO Nº {NPU}
DECISÃO
Defiro o parcelamento das custas processuais em 6 vezes.
Indefiro o pedido de tutela de urgência, por ora.
Ipojuca, 07/12/2026.
"""

DECISAO_OUTRO_NPU = DECISAO_SUSPENDE.replace(NPU, "0000002-38.2026.8.17.2730")


def _verde(msg):
    print(f"  ok   {msg}")


def _pdf(texto: str, destino: Path):
    doc = pymupdf.open()
    pg = doc.new_page()
    pg.insert_textbox(pymupdf.Rect(40, 40, 555, 800), texto, fontsize=9)
    doc.save(str(destino))


def test_valor_e_extenso():
    assert taxa.valor_taxa(Fraction(2, 3)) == Decimal("1080.67")
    assert taxa.valor_taxa(Fraction(1, 2)) == Decimal("810.50")
    assert taxa.valor_taxa(parse := taxa.parse_fracao("0,5")) == Decimal("810.50")
    assert taxa.valor_taxa(Fraction(1)) == Decimal("1621.00")
    assert taxa.brl(Decimal("1080.67")) == "R$ 1.080,67"
    casos = {
        "1080.67": "mil e oitenta reais e sessenta e sete centavos",
        "810.50": "oitocentos e dez reais e cinquenta centavos",
        "1621.00": "mil seiscentos e vinte e um reais",
        "2000.00": "dois mil reais",
        "1100.00": "mil e cem reais",
        "101.00": "cento e um reais",
        "100.00": "cem reais",
        "1.01": "um real e um centavo",
    }
    for entrada, esperado in casos.items():
        assert taxa.extenso_reais(Decimal(entrada)) == esperado, (entrada, taxa.extenso_reais(Decimal(entrada)))
    _verde("2/3 e 0,5 do mínimo; valor por extenso")


def test_fracao_invalida():
    for ruim in ("0", "1,5", "abc", "-1/3"):
        try:
            taxa.parse_fracao(ruim)
        except taxa.TaxaRecusada:
            continue
        raise AssertionError(f"aceitou {ruim!r}")
    _verde("fração inválida recusada")


def test_decisao_que_suspende():
    c = taxa.conferir_decisao(DECISAO_SUSPENDE, NPU)
    assert c.aprovado and c.suspende_parcelas, c
    assert c.data_decisao == "07/12/2026"
    assert "parcelas vencidas e vincendas" in c.o_que_determinou
    assert "IPTU" in c.o_que_determinou and "negativação" in c.o_que_determinou
    assert c.parcelamento_de_custas  # tem também parcelamento de custas: só avisa
    assert any("NÃO é suspensão" in a for a in c.avisos)
    assert any("sem multa" in a for a in c.avisos)
    _verde("decisão que suspende parcelas aprova; custas só geram aviso; sem multa avisada")


def test_parcelamento_de_custas_nao_basta():
    c = taxa.conferir_decisao(DECISAO_SO_CUSTAS, NPU)
    assert not c.aprovado and not c.suspende_parcelas
    _verde("só parcelamento de custas (tutela indeferida) reprova")


def test_npu_de_outro_processo():
    c = taxa.conferir_decisao(DECISAO_OUTRO_NPU, NPU)
    assert not c.aprovado
    assert any("não aparece na decisão" in p for p in c.problemas)
    _verde("decisão de outro processo reprova")


def test_montar_termo_recusa_sem_suspensao():
    try:
        taxa.montar_termo(DECISAO_SO_CUSTAS, cliente="X", npu=NPU, vara="1ª Vara",
                          fracao=Fraction(2, 3), recebedor=RECEBEDOR)
    except taxa.TaxaRecusada:
        _verde("termo não sai sem suspensão")
        return
    raise AssertionError("gerou termo sem suspensão")


def test_termo_html_sem_cpf_e_com_dados():
    termo, _ = taxa.montar_termo(
        DECISAO_SUSPENDE, cliente="CLIENTE FICTÍCIA DA SILVA", npu=NPU,
        vara="1ª Vara Cível da Comarca de Ipojuca/PE", fracao=Fraction(2, 3),
        recebedor=RECEBEDOR, data_termo="07/12/2026")
    h = taxa.render_termo(termo)
    for esperado in ("R$ 1.080,67", "mil e oitenta reais e sessenta e sete centavos",
                     "PRAZO PARA PAGAMENTO: 24 HORAS", "A decisão de 07/12/2026 suspendeu",
                     "CLIENTE FICTÍCIA DA SILVA", NPU, "pix@exemplo.test",
                     "2/3 do salário mínimo", "Eventuais honorários de êxito"):
        assert esperado in h, esperado
    assert "CPF" not in h  # ordem do usuário: o termo não leva CPF
    assert "[" not in h and "A PREENCHER" not in h
    _verde("termo: valor, extenso, prazo, decisão, sem CPF, sem campo em branco")


def test_recebedor_incompleto_recusa():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "r.json"
        p.write_text(json.dumps({"nome": "X", "cnpj": "1"}), encoding="utf-8")
        try:
            taxa.carregar_recebedor(p)
        except taxa.TaxaRecusada:
            _verde("recebedor sem PIX recusado")
            return
    raise AssertionError("aceitou recebedor incompleto")


def test_cli_ponta_a_ponta():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        _pdf(DECISAO_SUSPENDE, d / "decisao.pdf")
        (d / "r.json").write_text(json.dumps(RECEBEDOR), encoding="utf-8")
        rc = taxa.main(["termo", str(d / "decisao.pdf"), "--cliente", "CLIENTE FICTÍCIA DA SILVA",
                        "--npu", NPU, "--vara", "1ª Vara Cível da Comarca de Ipojuca/PE",
                        "--fracao", "2/3", "--recebedor", str(d / "r.json"),
                        "--saida", str(d / "termo.html")])
        assert rc == 0 and (d / "termo.html").exists()
        rc2 = taxa.main(["conferir", str(d / "decisao.pdf"), "--npu", "0000009-99.2026.8.17.2730"])
        assert rc2 == 1  # número errado reprova
    _verde("CLI: PDF da decisão → termo; número errado reprova")


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_"):
            fn()
    print("tudo certo")
