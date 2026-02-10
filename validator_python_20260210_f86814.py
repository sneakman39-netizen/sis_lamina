import pandas as pd
import numpy as np

class TripleValidationSystem:
    def __init__(self):
        self.validation_thresholds = {
            'price': 0.02,  # 2% de discrepancia máxima
            'volume': 0.15,  # 15% para volumen
            'financials': 0.01  # 1% para estados financieros
        }
    
    def validate_stock_price(self, data_sources):
        """
        Valida el precio de una acción comparando múltiples fuentes.
        
        data_sources: diccionario con fuentes y precios
        Ejemplo: {'yfinance': 150.0, 'iex': 150.5, 'alpha': 149.8}
        """
        # Filtrar fuentes que no tienen datos
        prices = {source: price for source, price in data_sources.items() if price is not None}
        
        if len(prices) < 2:
            return {
                'valid': False,
                'reason': 'Insuficientes fuentes disponibles',
                'sources': data_sources
            }
        
        # Calcular estadísticas
        price_values = list(prices.values())
        mean_price = np.mean(price_values)
        discrepancies = [abs(p - mean_price) / mean_price for p in price_values]
        max_discrepancy = max(discrepancies)
        
        validation_result = {
            'valid': max_discrepancy <= self.validation_thresholds['price'],
            'mean_price': mean_price,
            'max_discrepancy_pct': max_discrepancy * 100,
            'threshold': self.validation_thresholds['price'] * 100,
            'sources_used': len(prices),
            'raw_data': data_sources
        }
        
        if not validation_result['valid']:
            validation_result['warning'] = (
                f"Discrepancia del {max_discrepancy*100:.2f}% entre fuentes. "
                f"Revisar manualmente."
            )
        
        return validation_result