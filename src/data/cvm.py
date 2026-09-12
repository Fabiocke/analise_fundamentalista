from functools import lru_cache
import pandas as pd
from .utils import read_csv_from_zip

# Mapping of numeric report codes to their financial statement names
REPORT_TYPES = {
    1: ['BPA'],     # Balance Sheet - Assets
    2: ['BPP'],     # Balance Sheet - Liabilities and Equity
    3: ['DRE'],     # Income Statement
    4: ['DRA'],     # Statement of Retained Earnings
    5: ['DMPL'],    # Statement of Changes in Equity
    6: ['DFC_MI'],  # Cash Flow Statement - Indirect Method
    7: ['DVA']      # Value Added Statement
}

class CVMReports:
    BASE_URL = "http://dados.cvm.gov.br/dados/CIA_ABERTA/DOC"

    def __init__(self):
        pass

    @lru_cache
    def get_report(
        self,
        year: int,
        report_id: int,
        period_type: str,
        statement_type: str  # "con" or "ind"
        
    ) -> pd.DataFrame:

        report_id = report_id if type(report_id) == int else dict([i for j in [[[i, k] for i in v] for k, v in  REPORT_TYPES.items()] for i in j])[report_id]
        
        if report_id not in REPORT_TYPES:
            raise ValueError(f"Invalid report ID: {report_id}. Valid options: {list(REPORT_TYPES.keys())}")

        if statement_type not in {"con", "ind"}:
            raise ValueError(f"Invalid statement_type: '{statement_type}'. Use 'con' or 'ind'.")

        report_type = REPORT_TYPES[report_id][0]
        period_type = period_type.upper()

        url = f"{CVMReports.BASE_URL}/{period_type}/DADOS/{period_type.lower()}_cia_aberta_{year}.zip"
        file_name = f"{period_type.lower()}_cia_aberta_{report_type}_{statement_type}_{year}.csv"

        df = read_csv_from_zip(url, file_name)
        return df[df["ORDEM_EXERC"] == "ÚLTIMO"]

    @lru_cache
    def get_companies_info(self, year: int, period_type: str) -> pd.DataFrame:
        period_type = period_type.upper()

        url = f"{CVMReports.BASE_URL}/{period_type}/DADOS/{period_type.lower()}_cia_aberta_{year}.zip"
        file_name = f"{period_type.lower()}_cia_aberta_{year}.csv"

        return read_csv_from_zip(url, file_name)
