"""Automação de relatório de vendas.

Lê um CSV de vendas "bagunçado" (valores em formatos diferentes, linhas
duplicadas, campos vazios), limpa os dados e gera:
  - output/resumo_por_produto.csv
  - output/relatorio.html  (relatório visual, pronto para abrir no navegador)

Só usa a biblioteca padrão do Python — nada para instalar.
Uso:  python automacao_relatorio.py [caminho_do_csv]
"""

from __future__ import annotations

import csv
import html
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

BASE = Path(__file__).resolve().parent
ENTRADA_PADRAO = BASE / "data" / "vendas_exemplo.csv"
PASTA_SAIDA = BASE / "output"


@dataclass
class Venda:
    data: str
    produto: str
    quantidade: int
    valor_unitario: float

    @property
    def total(self) -> float:
        return self.quantidade * self.valor_unitario


def limpar_valor(texto: str) -> float | None:
    """Converte 'R$ 1.234,56', '1234.56', ' 89,90 ' etc. para float."""
    if texto is None:
        return None
    limpo = re.sub(r"[^0-9,.\-]", "", str(texto)).strip()
    if not limpo:
        return None
    if "," in limpo and "." in limpo:
        # Formato brasileiro: 1.234,56 -> ponto é milhar, vírgula é decimal
        limpo = limpo.replace(".", "").replace(",", ".")
    elif "," in limpo:
        limpo = limpo.replace(",", ".")
    try:
        return float(limpo)
    except ValueError:
        return None


def limpar_quantidade(texto: str) -> int | None:
    valor = limpar_valor(texto)
    if valor is None or valor <= 0:
        return None
    return int(valor)


def ler_vendas(caminho: Path) -> tuple[list[Venda], int]:
    """Retorna (vendas válidas sem duplicatas, nº de linhas descartadas)."""
    vendas: list[Venda] = []
    vistas: set[tuple] = set()
    descartadas = 0

    with caminho.open(newline="", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        for linha in leitor:
            produto = (linha.get("produto") or "").strip().title()
            data = (linha.get("data") or "").strip()
            quantidade = limpar_quantidade(linha.get("quantidade", ""))
            valor = limpar_valor(linha.get("valor_unitario", ""))

            if not produto or quantidade is None or valor is None:
                descartadas += 1
                continue

            chave = (data, produto, quantidade, valor)
            if chave in vistas:  # linha duplicada
                descartadas += 1
                continue
            vistas.add(chave)
            vendas.append(Venda(data, produto, quantidade, valor))

    return vendas, descartadas


def resumir(vendas: list[Venda]) -> list[dict]:
    por_produto: dict[str, dict] = defaultdict(
        lambda: {"produto": "", "unidades": 0, "receita": 0.0}
    )
    for venda in vendas:
        item = por_produto[venda.produto]
        item["produto"] = venda.produto
        item["unidades"] += venda.quantidade
        item["receita"] += venda.total
    return sorted(por_produto.values(), key=lambda i: i["receita"], reverse=True)


def formatar_reais(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def salvar_csv(resumo: list[dict], caminho: Path) -> None:
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(["produto", "unidades_vendidas", "receita_total"])
        for item in resumo:
            escritor.writerow(
                [item["produto"], item["unidades"], f"{item['receita']:.2f}"]
            )


def salvar_html(resumo: list[dict], total_geral: float, caminho: Path) -> None:
    maior = max((i["receita"] for i in resumo), default=1) or 1
    linhas = []
    for item in resumo:
        largura = round(item["receita"] / maior * 100)
        linhas.append(
            "<tr>"
            f"<td>{html.escape(item['produto'])}</td>"
            f"<td class='num'>{item['unidades']}</td>"
            f"<td class='num'>{formatar_reais(item['receita'])}</td>"
            f"<td class='barra'><span style='width:{largura}%'></span></td>"
            "</tr>"
        )
    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8"><title>Relatório de vendas</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem; color: #1a1a2e; }}
  h1 {{ font-size: 1.4rem; }}
  .total {{ font-size: 1.1rem; margin-bottom: 1rem; }}
  table {{ border-collapse: collapse; width: 100%; max-width: 760px; }}
  th, td {{ padding: .5rem .75rem; border-bottom: 1px solid #e5e5ef; text-align: left; }}
  .num {{ text-align: right; }}
  .barra {{ width: 35%; }}
  .barra span {{ display: block; height: 12px; border-radius: 6px; background: #BA9FC7; }}
</style></head>
<body>
  <h1>Relatório de vendas</h1>
  <p class="total">Receita total: <strong>{formatar_reais(total_geral)}</strong></p>
  <table>
    <tr><th>Produto</th><th class="num">Unidades</th><th class="num">Receita</th><th></th></tr>
    {''.join(linhas)}
  </table>
  <p><small>Gerado automaticamente a partir da planilha de vendas.</small></p>
</body></html>
"""
    caminho.write_text(pagina, encoding="utf-8")


def main() -> int:
    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else ENTRADA_PADRAO
    if not entrada.exists():
        print(f"Arquivo não encontrado: {entrada}")
        return 1

    vendas, descartadas = ler_vendas(entrada)
    resumo = resumir(vendas)
    total_geral = sum(item["receita"] for item in resumo)

    PASTA_SAIDA.mkdir(exist_ok=True)
    salvar_csv(resumo, PASTA_SAIDA / "resumo_por_produto.csv")
    salvar_html(resumo, total_geral, PASTA_SAIDA / "relatorio.html")

    print(f"Vendas válidas: {len(vendas)} | linhas descartadas: {descartadas}")
    print(f"Receita total: {formatar_reais(total_geral)}")
    print(f"Relatório: {PASTA_SAIDA / 'relatorio.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
