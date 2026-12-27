# Análise fundamentalista (B3 + CVM)

Biblioteca em Python que calcula indicadores fundamentalistas de empresas listadas na B3 a partir dos **dados abertos da CVM** (ITR e DFP), com filtros por ticker, setor, subsetor e segmento da B3.

Cada valor calculado guarda a trilha da fórmula (códigos e descrições das contas usadas), o que facilita conferir o número com o demonstrativo original.

## O que faz

- Baixa os demonstrativos padronizados da CVM (BPA, BPP, DRE, DFC, DMPL, DVA), consolidados ou individuais
- Cruza com o cadastro da B3 para filtrar por ticker, setor, subsetor ou segmento
- Calcula mais de 30 indicadores prontos: margens, ROE, ROA, ROI, liquidez, NCG, ciclo financeiro, dívida líquida, alavancagem e outros (veja [`ratios.py`](src/analise_fundamentalista/fundamental_analysis/ratios.py))
- Aceita fórmulas próprias com uma sintaxe simples
- Faz análise horizontal (mesmo trimestre do ano anterior)

## Instalação

```bash
git clone https://github.com/Fabiocke/analise_fundamentalista.git
cd analise_fundamentalista
pip install -e .
```

## Uso

```python
from analise_fundamentalista import FundamentalAnalysis

fa = FundamentalAnalysis(year=2024, quarter=4, tickers=["PETR4", "VALE3", "WEGE3"])

# Indicadores prontos
fa.ind("roe", df=True)
fa.ind("margem ebitda", df=True)

# Uma conta do plano de contas da CVM (3.01 = receita líquida)
fa.account("3.01", df=True)

# Fórmula própria
fa.calculate("account(3.05)/account(3.01)", df=True)        # margem EBIT
fa.calculate("desc(6,amortiza,deprecia)", df=True)           # soma por descrição na DFC

# Análise horizontal da DRE
fa.horizontal_analysis("DRE")
```

Também dá para filtrar por classificação da B3 em vez de tickers:

```python
fa = FundamentalAnalysis(2024, 4, sectors=["Bens Industriais"])
```

### Sintaxe das fórmulas

| Função | O que retorna |
|---|---|
| `account(código)` | Valor da conta no plano de contas da CVM, por exemplo `account(1.01)` |
| `desc(relatório, termo1, termo2, ...)` | Soma das contas do relatório (1 = BPA, 2 = BPP, 3 = DRE, 6 = DFC) cuja descrição contém algum dos termos |
| `ind(nome)` | Outro indicador de `RATIOS` |

As funções podem ser combinadas com `+ - * /` e `abs()`.

## Estrutura

```
src/analise_fundamentalista/
├── data/
│   ├── b3.py          # cadastro, setores e proventos (API pública da B3)
│   ├── cvm.py         # demonstrativos ITR/DFP (dados.cvm.gov.br)
│   └── utils.py       # leitura de CSV dentro de ZIP
└── fundamental_analysis/
    ├── account.py               # float que carrega código e descrição da conta
    ├── fundamental_analysis.py  # FundamentalAnalysis: contas, fórmulas e indicadores
    ├── ratios.py                # fórmulas dos indicadores
    └── report_cvm.py            # carga e filtro de cada demonstrativo
```

## Testes

Os testes rodam sem internet (os dados da CVM são substituídos por valores fixos):

```bash
pip install -e ".[dev]"
pytest
```

## Fontes de dados

- [Portal de Dados Abertos da CVM](https://dados.cvm.gov.br/) — Companhias Abertas, ITR e DFP
- API pública de empresas listadas da B3

Os dados são baixados na hora; a primeira consulta de cada ano pode demorar alguns segundos.
