SOURCES_CONFIG = {
    'SEC_EDGAR': {
        'url': 'https://www.sec.gov/edgar/searchedgar/companysearch.html',
        'type': 'official',
        'delay_days': 1,
        'confidence': 0.99
    },
    'FRED': {
        'url': 'https://fred.stlouisfed.org',
        'type': 'official',
        'delay_days': 1,
        'confidence': 0.98
    },
    'IEX_CLOUD': {
        'url': 'https://cloud.iexapis.com',
        'type': 'exchange',
        'delay_minutes': 15,
        'confidence': 0.95
    },
    'YFINANCE': {
        'url': 'https://finance.yahoo.com',
        'type': 'aggregator',
        'delay_minutes': 15,
        'confidence': 0.85,
        'warning': 'No es fuente oficial, solo para validación'
    },
    'ALPHA_VANTAGE': {
        'url': 'https://www.alphavantage.co',
        'type': 'aggregator',
        'delay_minutes': 15,
        'confidence': 0.88
    }
}