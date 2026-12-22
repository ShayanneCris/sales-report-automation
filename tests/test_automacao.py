import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from automacao_relatorio import limpar_valor, ler_vendas, resumir

AMOSTRA = Path(__file__).resolve().parent.parent / "data" / "vendas_exemplo.csv"


def test_limpar_valor_formatos():
    assert limpar_valor("R$ 1.299,00") == 1299.00
    assert limpar_valor("24,90") == 24.90
    assert limpar_valor("59.90") == 59.90
    assert limpar_valor("") is None
    assert limpar_valor("abc") is None


def test_leitura_descarta_invalidas_e_duplicadas():
    vendas, descartadas = ler_vendas(AMOSTRA)
    # 11 linhas: 1 sem produto, 1 sem valor, 1 duplicada exata
    assert descartadas == 1
    assert len(vendas) == 12


def test_resumo_ordena_por_receita():
    vendas, _ = ler_vendas(AMOSTRA)
    resumo = resumir(vendas)
    assert resumo[0]["produto"] == "Fone De Ouvido"
    assert resumo[0]["receita"] == 8 * 1299.00
