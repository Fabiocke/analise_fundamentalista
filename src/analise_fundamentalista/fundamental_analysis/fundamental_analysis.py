from .report_cvm import Report
from .account import Account

import pandas as pd
from .ratios import RATIOS


pd.options.display.float_format = '{:,.2f}'.format

REPORTS = {
    1: ['BPA'],
    2: ['BPP'],
    3: ['DRE'],
    4: ['DRA'],
    5: ['DMPL'],
    6: ['DFC_MI'],
    7: ['DVA']
}

class FundamentalAnalysis:
    def __init__(self, year: int, quarter: int, tickers=(), sectors=(), subsectors=(), segments=(), statement='consolidated', accumulated=False):
        self.year = year
        self.quarter = quarter
        self.tickers = [t[:4] for t in tickers]
        self.sectors = list(sectors)
        self.subsectors = list(subsectors)
        self.segments = list(segments)
        self.statement = statement
        self.accumulated = accumulated
        self.reports = {}

    def _to_dataframe(func):
        def wrapper(self, *args, **kwargs):
            as_df = kwargs.pop('df', False)
            result = func(self, *args, **kwargs)
            if not as_df:
                return result
            return pd.DataFrame([[k, v.description, v.code, v] for k, v in result.items()], columns=['TICKER', 'DESCRIPTION', 'ACCOUNT', 'VALUE'])
        return wrapper

    def set_report(self, code):
        report = Report(code, self.year, self.quarter, self.statement, accumulated=self.accumulated)
        report.set_data(tickers=self.tickers, sectors=self.sectors, subsectors=self.subsectors, segments=self.segments)
        self.reports[code] = report

    def get_report(self, code):
        if isinstance(code, int):
            code = REPORTS[code][0]
        if code not in self.reports:
            self.set_report(code)
        return self.reports[code]

    def horizontal_analysis(self, code):
        """Compara cada conta do relatório com o mesmo trimestre do ano anterior."""
        code = code if isinstance(code, str) else REPORTS[code][0]
        df = self.get_report(code).data

        filters = dict(tickers=self.tickers, sectors=self.sectors, subsectors=self.subsectors, segments=self.segments)
        prev_df = Report(code, self.year - 1, self.quarter, self.statement, accumulated=self.accumulated).get(**filters)
        prev_df = prev_df.assign(QUARTER=prev_df['DT_REFER'].dt.month, PREV_VALUE=prev_df['VL_CONTA'])[['CD_CVM', 'QUARTER', 'CD_CONTA', 'PREV_VALUE']]

        df = df.assign(QUARTER=df['DT_REFER'].dt.month).merge(prev_df, on=['CD_CVM', 'QUARTER', 'CD_CONTA'])
        df['HORIZONTAL_ANALYSIS'] = (df['VL_CONTA'] / df['PREV_VALUE'] - 1).fillna(0)
        return df


    @_to_dataframe
    def calculate(self, expression: str):
        calc = expression.replace(', ', ',').replace(' ,', ',')

        inds = [i for i, _ in enumerate(calc) if calc.startswith('ind',i)]
        inds = [calc[i+4: len(calc[:i+4]) + calc[i+4:].find(')')] for i in inds]
        inds = {f'ind({i})':i for i in inds}
        inds = {k:self.ind(v) for k, v in inds.items()}

        accounts = [i for i, _ in enumerate(calc) if calc.startswith('account',i)]
        accounts = [calc[i+8: len(calc[:i+8]) + calc[i+8:].find(')')] for i in accounts]
        accounts = {f'account({i})':i for i in accounts}
        accounts = {k:self.account(v) for k, v in accounts.items()}

        descs = [i for i, _ in enumerate(calc) if calc.startswith('desc',i)]
        descs = [calc[i+5: len(calc[:i+5]) + calc[i+5:].find(')')].split(',') for i in descs]
        descs = {f'desc({",".join(i)})':i for i in descs}
        descs = {k:self.desc(*v) for k, v in descs.items()}

        elements = {**accounts, **descs, **inds}
        l = elements.keys()
        l = [[i, calc.find(i)] for i in l]
        l.sort(key=lambda x: x[1])
        l = [i[0] for i in l]

        asset_accounts = {i:{} for i in set([i for e in elements.values() for i in e.keys()])}
        for k, v in elements.items():
            for i, j in v.items():
                asset_accounts[i].update({k: j})

        asset_accounts = {k:[v.get(i) for i in l if v.get(i)!=None] for k, v in asset_accounts.items()}

        for n, i in enumerate(l):
            calc = calc.replace(i, f'v[{n}]')
       
        for k, v in asset_accounts.items():
            if len(v)==len(l):
                asset_accounts[k]=eval(calc)
            else:
                asset_accounts[k]=0

        return asset_accounts

    @_to_dataframe
    def account(self, code: str):
        df = self.get_report(int(code.split('.')[0])).data
        df = df[df['CD_CONTA'] == code]
        return {row['TICKER']: Account(row['VL_CONTA'], row['CD_CONTA'], row['DS_CONTA']) for row in df.to_dict('records')}

    @_to_dataframe
    def desc(self, code, *descriptions):
        if isinstance(code, str) and code.isnumeric():
            code = int(code)
        df = self.get_report(code).filter_by_description(*descriptions, tickers=self.tickers, sectors=self.sectors, subsectors=self.subsectors, segments=self.segments)
        grouped = df.groupby('TICKER').CD_CONTA.unique().to_dict()

        simplified = {}
        for ticker, contas in grouped.items():
            contas = sorted(contas, key=len)
            filtered = []
            for c in contas:
                if not any(c.startswith(existing) for existing in filtered):
                    filtered.append(c)
            simplified[ticker] = filtered

        return {ticker: sum([self.account(c)[ticker] for c in accounts]) for ticker, accounts in simplified.items()}

    @_to_dataframe
    def ind(self, indicator: str):
        return self.calculate(RATIOS[indicator])

