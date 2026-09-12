import pandas as pd
from ..data.b3 import B3Data
from ..data.cvm import CVMReports
from unicodedata import normalize

cvm_reports = CVMReports()
b3_data = B3Data()

class Report:
    def __init__(
        self,
        account_code: str,
        year: int,
        quarter: int,
        report_type: str = 'consolidado',
        accumulated: bool = True,
    ):
        self.account_code = account_code
        self.year = year
        self.quarter = quarter
        self.report_type = report_type
        self.accumulated = accumulated
        self.cvm_reports = cvm_reports
        self.b3_data = b3_data
        self.statement_type = self._define_statement_type()
        self.report = self._load_report()
        

    def _define_statement_type(self) -> str:
        if self.quarter in [1, 2, 3]:
            return 'ITR'
        elif self.quarter == 4:
            return 'DFP'
        else:
            raise ValueError("Quarter must be between 1 and 4.")

    def _load_report(self) -> pd.DataFrame:
        df = self.cvm_reports.get_report(self.year, self.account_code, self.statement_type, self.report_type[:3])
        df = df.drop_duplicates()

        df = df.copy()
        df['CD_CVM'] = df['CD_CVM'].astype(int)
        df['VERSAO'] = df['VERSAO'].astype(int)
        df['VL_CONTA'] = df['VL_CONTA'].astype(float)
        df = df[df['ORDEM_EXERC'] == 'ÚLTIMO']

        for col in df.columns:
            if col.startswith('DT'):
                df[col] = pd.to_datetime(df[col], errors='coerce')

        df = df[df['DT_REFER'].dt.month == self.quarter * 3]
        
        #if 'DT_INI_EXERC' in df.columns:
        #    exercise_filter = df['DT_INI_EXERC'].min() if self.accumulated else df['DT_INI_EXERC'].max()
        #    df = df[df['DT_INI_EXERC'] == exercise_filter]

        df.drop(columns=['MOEDA', 'ESCALA_MOEDA', 'ORDEM_EXERC', 'ST_CONTA_FIXA'], errors='ignore', inplace=True)

        return df

    def _filter_companies(
        self,
        tickers: list[str],
        sectors: list[str],
        subsectors: list[str],
        segments: list[str],
    ) -> pd.DataFrame:
        companies = self.b3_data.list_all_assets()

        if sectors:
            subsectors = [ss for sector in sectors for ss in self.b3_data.list_subsectors(sector)]

        if subsectors:
            segments = [seg for subsector in subsectors for seg in self.b3_data.list_segments(subsector)]

        if segments:
            companies = companies[companies['segment'].isin(segments)]

        if tickers:
            companies = companies[companies['issuingCompany'].isin(tickers)]

        companies = companies[['codeCVM', 'issuingCompany', 'segment']]
        companies.columns = ['CD_CVM', 'TICKER', 'SEGMENT']
        companies['CD_CVM'] = companies['CD_CVM'].astype(int)

        return companies

    def _load_metadata(self) -> pd.DataFrame:
        df = self.cvm_reports.get_companies_info(self.year, self.statement_type)

        df = df.copy()
        df['CD_CVM'] = df['CD_CVM'].astype(int)
        df['VERSAO'] = df['VERSAO'].astype(int)
        df['DT_RECEB'] = pd.to_datetime(df['DT_RECEB'], errors='coerce')
        df['DT_REFER'] = pd.to_datetime(df['DT_REFER'], errors='coerce')

        return df[['CD_CVM', 'DT_RECEB', 'DT_REFER', 'VERSAO']]

    def get(
        self,
        tickers: list[str] = [],
        sectors: list[str] = [],
        subsectors: list[str] = [],
        segments: list[str] = [],
        include_metadata: bool = False,
    ) -> pd.DataFrame:
        df = self.report.copy()

        #if any([tickers, sectors, subsectors, segments]):
        companies_df = self._filter_companies(tickers, sectors, subsectors, segments)
        df = df.merge(companies_df, on='CD_CVM')

        if include_metadata:
            metadata_df = self._load_metadata()
            df = df.merge(metadata_df, on=['CD_CVM', 'VERSAO'])

        return df

    def set_data(
        self,
        tickers: list[str] = [],
        sectors: list[str] = [],
        subsectors: list[str] = [],
        segments: list[str] = [],
        include_metadata: bool = False,
    ):
        self.data = self.get(tickers=tickers, sectors=sectors, subsectors=subsectors, segments=segments)

    def filter_by_description(self, *descriptions: str, **kwargs) -> pd.DataFrame:
        normalize_str = lambda s: normalize('NFKD', s).encode('ASCII', 'ignore').decode().lower()
        descriptions = list(map(normalize_str, descriptions))

        df = self.get(**kwargs)
        if df.empty:
            return df

        mask = df['DS_CONTA'].apply(normalize_str).apply(
            lambda text: any(desc in text for desc in descriptions)
        )
        return df[mask]

