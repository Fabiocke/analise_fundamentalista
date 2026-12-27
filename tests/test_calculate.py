"""Testes offline: substituem a leitura da CVM por valores fixos."""
import pytest

from analise_fundamentalista import FundamentalAnalysis, RATIOS
from analise_fundamentalista.fundamental_analysis.account import Account

# Valores fictícios por conta para duas empresas
ACCOUNTS = {
    "1": {"AAAA": 1000.0, "BBBB": 500.0},
    "1.01": {"AAAA": 400.0, "BBBB": 200.0},
    "1.01.01": {"AAAA": 50.0, "BBBB": 20.0},
    "1.01.02": {"AAAA": 30.0, "BBBB": 10.0},
    "2.01.04": {"AAAA": 100.0, "BBBB": 60.0},
    "2.02.01": {"AAAA": 200.0, "BBBB": 40.0},
    "3.01": {"AAAA": 800.0, "BBBB": 300.0},
    "3.05": {"AAAA": 120.0, "BBBB": 45.0},
}
DEPRECIATION = {"AAAA": 30.0, "BBBB": 5.0}


@pytest.fixture
def fa(monkeypatch):
    fa = FundamentalAnalysis(2024, 4, tickers=["AAAA3", "BBBB4"])

    def fake_account(code):
        return {t: Account(v, code, f"conta {code}") for t, v in ACCOUNTS[code].items()}

    def fake_desc(code, *descriptions):
        return {t: Account(v, "6.01.01.02", "depreciação") for t, v in DEPRECIATION.items()}

    monkeypatch.setattr(fa, "account", fake_account)
    monkeypatch.setattr(fa, "desc", fake_desc)
    return fa


def test_every_ratio_uses_known_functions():
    allowed = ("account(", "desc(", "ind(", "abs(")
    for name, formula in RATIOS.items():
        for token in ("conta(", "dsc("):
            assert token not in formula, f"{name} usa a sintaxe antiga {token}"
        for ref in [part.split(")")[0] for part in formula.split("ind(")[1:]]:
            assert ref in RATIOS, f"{name} referencia o indicador inexistente {ref}"
    assert all(any(f in formula for f in allowed) for formula in RATIOS.values())


def test_simple_ratio(fa):
    result = fa.calculate("account(1.01)/account(1)")
    assert result == pytest.approx({"AAAA": 0.4, "BBBB": 0.4})


def test_ratio_with_description_and_indicator(fa):
    assert fa.ind("ebitda") == pytest.approx({"AAAA": 150.0, "BBBB": 50.0})
    assert fa.ind("margem ebitda") == pytest.approx({"AAAA": 150 / 800, "BBBB": 50 / 300})


def test_net_debt_subtracts_cash_and_investments(fa):
    assert fa.ind("divida liquida") == pytest.approx({"AAAA": 220.0, "BBBB": 70.0})


def test_dataframe_output(fa):
    df = fa.calculate("account(3.05)/account(3.01)", df=True)
    assert list(df.columns) == ["TICKER", "DESCRIPTION", "ACCOUNT", "VALUE"]
    assert set(df["TICKER"]) == {"AAAA", "BBBB"}


def test_account_keeps_formula_trail():
    a = Account(10.0, "3.05", "EBIT")
    b = Account(5.0, "3.01", "Receita")
    c = a / b
    assert c == pytest.approx(2.0)
    assert c.code == "3.05 / 3.01"
