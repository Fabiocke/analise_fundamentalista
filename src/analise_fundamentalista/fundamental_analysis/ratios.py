# Fórmulas dos indicadores, escritas com as funções que
# FundamentalAnalysis.calculate entende:
#   account(<código CVM>)          -> valor de uma conta do plano de contas da CVM
#   desc(<relatório>, <termos...>) -> soma das contas cuja descrição contém os termos
#   ind(<nome>)                    -> outro indicador deste dicionário
RATIOS = {
    # Balanço patrimonial
    'margem ativo circulante': 'account(1.01)/account(1)',
    'margem ativo não circulante': 'account(1.02)/account(1)',
    'capital terceiros': '(account(2.01) + account(2.02))/account(2)',
    'capital socios': 'account(2.03)/account(2)',
    'passivo oneroso': '(account(2.01.04)+account(2.02.01))/account(2)',

    # Demonstração de resultado e margens
    'margem bruta': 'account(3.03)/account(3.01)',
    'margem ebit': 'account(3.05)/account(3.01)',
    'margem liquida': 'account(3.09)/account(3.01)',
    'ebitda': 'account(3.05) + desc(6,amortiza,deprecia)',
    'margem ebitda': 'ind(ebitda)/account(3.01)',

    # Demonstração dos fluxos de caixa
    'fco receita': 'account(6.01)/account(3.01)',
    'fci dep': 'abs(account(6.02))/desc(6,amortiza,deprecia)',
    'fcl': 'account(6.01) + account(6.02)',

    # Capital de giro
    'liquidez corrente': 'account(1.01)/account(2.01)',
    'ncg': '(account(1.01)-account(1.01.01)-account(1.01.02))-(account(2.01)-account(2.01.04))',
    'ncg receita': 'ind(ncg)/account(3.01)',
    'pmr': 'account(1.01.03)/account(3.01)*360',
    'pme': 'account(1.01.04)/abs(account(3.02))*360',
    'pmp': 'account(2.01.02)/abs(account(3.02))*360',
    'ciclo financeiro': 'ind(pmr)+ind(pme)-ind(pmp)',

    # Endividamento
    'endividamento geral': 'ind(capital terceiros)',
    'endividamento oneroso': 'ind(passivo oneroso)',
    'icj': 'account(3.05)/abs(account(3.06))',
    'divida liquida': '(account(2.01.04)+account(2.02.01))-(account(1.01.01)+account(1.01.02))',
    'alavancamento ebitda': 'ind(divida liquida)/ind(ebitda)',

    # Análise integrada
    'giro ativo': 'account(3.01)/account(1)',
    'roa': 'ind(margem liquida)*ind(giro ativo)',
    'alavancagem pl': 'account(1)/account(2.03)',
    'roe': 'ind(roa) * ind(alavancagem pl)',
    'roi': 'account(3.05)/account(1)',
    'custo medio divida': 'abs(account(3.06))/(account(2.01)+account(2.02))',
}
