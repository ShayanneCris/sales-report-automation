# Sales Report Automation

A Python script that turns a messy sales spreadsheet into a clean report —
the kind of manual, repetitive task small businesses still do by hand every week.

## The problem

Sales exports usually come with inconsistent money formats (`R$ 1.299,00`,
`59.90`, `24,90`), duplicated rows, blank fields and product names typed
with random spacing and capitalization. Cleaning that by hand takes time
and invites mistakes.

## What it does

1. Reads a semicolon-separated CSV of sales (`data;produto;quantidade;valor_unitario`)
2. Normalizes product names and money values in Brazilian and US formats
3. Drops invalid rows (missing product/value) and exact duplicates
4. Aggregates units and revenue per product, sorted by revenue
5. Generates:
   - `output/resumo_por_produto.csv` — summary spreadsheet
   - `output/relatorio.html` — visual report with revenue bars, ready to open in a browser

## How to run

No dependencies — only the Python standard library (Python 3.10+).

```bash
python automacao_relatorio.py                 # uses data/vendas_exemplo.csv
python automacao_relatorio.py my_sales.csv    # or your own file
```

## Tests

```bash
python -m pytest tests/
```

## What I practiced

- Data cleaning and validation with `csv`, `re` and `dataclasses`
- Handling real-world number formats (pt-BR vs en-US)
- Generating a report file (CSV + HTML) from raw data
- Writing unit tests for the cleaning rules

## Next steps

- [ ] Read `.xlsx` files directly
- [ ] Group revenue by month
- [ ] Send the report automatically by e-mail
