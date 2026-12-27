import logging
import warnings

import pandas as pd
import requests
from functools import lru_cache
from base64 import b64encode

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)


class B3Data:

    BASE_URL = 'https://sistemaswebb3-listados.b3.com.br/listedCompaniesProxy/CompanyCall/'
    
    def __init__(self):
        self.session = requests.Session()
        self.session.verify = False  # Ignore SSL warnings (not recommended in production)
    
    def encode(self, text: str) -> str:
        return b64encode(text.encode('ascii')).decode()

    def _get(self, url):
        logger.debug('GET %s', url)
        response = self.session.get(url)
        response.raise_for_status()
        return response
    
    @lru_cache
    def list_all_assets(self) -> pd.DataFrame:
        page = 0
        dfs = []
        while True:
            payload = f'{{"language":"pt-br","pageNumber":{page},"pageSize":100}}'
            encoded = self.encode(payload)
            url = f'{self.BASE_URL}GetInitialCompanies/{encoded}'

            response =self._get(url)
            df = pd.DataFrame(response.json()['results'])
            if df.empty:
                break
            dfs.append(df)
            page += 1
        return pd.concat(dfs, ignore_index=True)

    
    @lru_cache
    def get_sectors(self) -> list:
        url = f'{self.BASE_URL}GetIndustryClassification/eyJsYW5ndWFnZSI6InB0LWJyIn0='
        return self._get(url).json()
    
    @lru_cache
    def list_sectors(self) -> list:
        return [item['sector'] for item in self.get_sectors()]
    
    def list_subsectors(self, sector: str = None) -> list:
        sectors = self.get_sectors()
        if sector:
            sectors = [item for item in sectors if item['sector'] == sector]
        return [sub['describle'] for item in sectors for sub in item['subSectors']]
    
    def list_segments(self, subsector: str = None) -> list:
        sectors = self.get_sectors()
        if subsector:
            segments = [sub['segment'] for item in sectors for sub in item['subSectors'] if sub['describle'] == subsector]
        else:
            segments = [sub['segment'] for item in sectors for sub in item['subSectors'] if sub['describle']]
        return [segment for sublist in segments for segment in sublist]
    
    def list_assets_by_sector(self, sector: str) -> pd.DataFrame:
        subsectors = self.list_subsectors(sector)
        segments = [self.list_segments(subsector) for subsector in subsectors]
        assets = self.list_all_assets()
        flattened_segments = [seg for sublist in segments for seg in sublist]
        return assets[assets['segment'].isin(flattened_segments)]
    
    def list_assets_by_subsector(self, subsector: str) -> pd.DataFrame:
        segments = self.list_segments(subsector)
        assets = self.list_all_assets()
        return assets[assets['segment'].isin(segments)]
    
    def get_company_details(self, *tickers: str) -> list:
        assets = self.list_all_assets()
        cvm_codes = assets[assets['issuingCompany'].isin(tickers)]['codeCVM'].tolist()
        url = f'{self.BASE_URL}GetDetail/{{}}'
        details = []
        for code in cvm_codes:
            payload = self.encode(f'{{"codeCVM":"{code}","language":"pt-br"}}')
            response = self._get(url.format(payload))
            details.append(response.json())
        return details
    

    def get_dividends(self, ticker: str) -> pd.DataFrame:
        assets = self.list_all_assets()
        asset = assets[assets['issuingCompany'] == ticker].iloc[0]
        
        trading_name = asset['tradingName'].replace(' ', '').replace('/', '')
        cvm_code = str(asset['codeCVM']).replace(' ', '')
        issuing_company = asset['issuingCompany'].replace(' ', '')

        page = 0
        dfs = []
        while True:
            payload = f'{{"language":"pt-br","pageNumber":{page},"pageSize":100,"tradingName":"{trading_name}"}}'
            encoded = self.encode(payload)
            url = f'{self.BASE_URL}GetListedCashDividends/{encoded}'
            
            response = self._get(url)
            results = response.json()['results']
            df = pd.DataFrame(results).assign(codeCVM=cvm_code, issuingCompany=issuing_company)
            if df.empty:
                break
            dfs.append(df)
            page += 1
        return pd.concat(dfs, ignore_index=True)
        



        