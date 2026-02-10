import logging
from datetime import datetime
import json
import os

class AuditLogger:
    def __init__(self):
        # Crear carpeta de logs si no existe
        if not os.path.exists('logs'):
            os.makedirs('logs')
        
        self.log_file = f"logs/audit_{datetime.now().strftime('%Y%m')}.log"
        self.setup_logging()
    
    def setup_logging(self):
        logging.basicConfig(
            filename=self.log_file,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
    
    def log_data_request(self, ticker, source, result):
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'ticker': ticker,
            'source': source,
            'result': 'success' if result else 'failure',
            'action': 'data_request'
        }
        logging.info(json.dumps(log_entry))
    
    def log_validation(self, ticker, validation_result):
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'ticker': ticker,
            'validation_passed': validation_result['valid'],
            'sources_used': validation_result['sources_used'],
            'max_discrepancy': validation_result.get('max_discrepancy_pct', 0),
            'action': 'validation'
        }
        logging.info(json.dumps(log_entry))