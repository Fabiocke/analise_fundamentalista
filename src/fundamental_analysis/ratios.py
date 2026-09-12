RATIOS = {# Balanço Patrimonial
    'margem ativo circulante' : 'conta(1.01)/conta(1)',
    'margem ativo não circulante' : 'conta(1.02)/conta(1)',
    'capital terceiros' : '(conta(2.01) + conta(2.02))/conta(2)',
    'capital socios' : 'conta(2.03)/conta(2)',
    'passivo oneroso' : '(conta(2.01.04)+conta(2.02.01))/conta(2)',

    # Demonstração de resultado e margens
    'margem bruta' : 'conta(3.03)/conta(3.01)',
    'margem ebit' : 'conta(3.05)/conta(3.01)',
    'margem liquida' : 'conta(3.09)/conta(3.01)',
    'ebitda' : 'conta(3.05) + dsc(6,amortiza ,deprecia)',
    'margem ebitda' : 'ind(ebitda)/conta(3.01)',

    # Demonstração dos fluxos de caixa
    'fco receita' : 'conta(6.01)/conta(3.01)',
    'fci dep' : 'abs(conta(6.02))/dsc(6,amortiza ,deprecia)',
    'fcl' : 'conta(6.01) + conta(6.02)',

    # capital de giro
    'liquidez corrente' : 'conta(1.01)/conta(2.01)',
    'ncg' : '(conta(1.01)-conta(1.01.01)-conta(1.01.02))-(conta(2.01)-conta(2.01.04))',
    'ncg receita' : 'ind(ncg)/conta(3.01)',
    'pmr' : 'conta(1.01.03)/conta(3.01)*360',
    'pme' : 'conta(1.01.04)/abs(conta(3.02))*360',
    'ciclo financeiro' : 'ind(pmr)+ind(pme)-ind(pmp)',

    # endividamento
    'endividamento geral' : 'ind(capital terceiros)',
    'endividamento oneroso' : 'ind(passivo oneroso)',
    'icj' : 'conta(3.05)/abs(conta(3.06))',
    'divida liquida' : '(conta(2.01.04)+conta(2.02.01))-(conta(1.01.01)-conta(1.01.02))',
    #'ebitda' = 'conta(3.05) + conta(6.01.01.03)'
    'alavancamento ebitda' : 'ind(divida liquida)/ind(ebitda)',

    # Analise integrada
    #'margem liquida' = ind
    'giro ativo' : 'conta(3.01)/conta(1)',
    'roa' : 'ind(margem liquida)*ind(giro ativo)',
    'alavancagem pl' : 'conta(1)/conta(2.03)',
    'roe' : 'ind(roa) * ind(alavancagem pl)',
    'roi' : 'conta(3.05)/conta(1)',
    'custo medio divida' : 'abs(conta(3.06))/(conta(2.01)+conta(2.02))'
}
