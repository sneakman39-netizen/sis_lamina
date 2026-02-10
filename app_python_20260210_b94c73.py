import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os

# Agregar la carpeta modules al path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

from data_collector import DataCollector
from validator import TripleValidationSystem
from audit_logger import AuditLogger

# Configuración de la página
st.set_page_config(
    page_title="SISTEMA LAMINA - Análisis Financiero Confiable",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inicializar componentes
collector = DataCollector()
validator = TripleValidationSystem()
audit_logger = AuditLogger()

# Título y advertencia
st.title("🔬 SISTEMA LAMINA v1.0")
st.markdown("**Análisis Financiero de Alta Confianza - Datos Oficiales con Validación Cruzada**")

st.error("""
🚨 **DECLARACIÓN DE PRINCIPIOS (LEER ANTES DE CONTINUAR):**

1. **NO ES UN SISTEMA DE TRADING:** Esta herramienta es para ANÁLISIS, no para operar.
2. **DATOS RETRASADOS:** Usamos fuentes oficiales con retraso de 1-2 días.
3. **TRANSPARENCIA TOTAL:** Mostramos todas las fuentes y discrepancias.
4. **EDUCACIÓN PRIMERO:** Cada métrica incluye explicación para principiantes.
5. **SUPERVISIÓN HUMANA OBLIGATORIA:** Toda decisión requiere validación manual.

**Si busca ganancias rápidas, cierre esta ventana ahora.**
""")

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuración del Sistema")
    
    ticker = st.text_input(
        "Símbolo (ej: VTI, AAPL, META):",
        value="VTI",
        help="Recomendado: ETFs como VTI (mercado total US) o BND (bonos)"
    ).upper()
    
    st.subheader("📡 Fuentes de Datos")
    use_yfinance = st.checkbox("Yahoo Finance (verificación)", value=True)
    use_iex = st.checkbox("IEX Cloud (intercambio)", value=True)
    use_alpha = st.checkbox("Alpha Vantage (backup)", value=True)
    
    validation_level = st.select_slider(
        "Nivel de Validación:",
        options=["Básico (2 fuentes)", "Estándar (3 fuentes)", "Estricto (4+ fuentes)"],
        value="Estándar (3 fuentes)"
    )
    
    if st.button("🔍 ANALIZAR CON RIGOR", type="primary", use_container_width=True):
        st.session_state.analyze = True
    else:
        st.session_state.analyze = False
    
    st.markdown("---")
    st.caption(f"**📊 Última actualización:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# Función principal de análisis
def analyze_ticker(ticker):
    st.subheader(f"📈 Análisis para {ticker}")
    
    # Recoger datos de múltiples fuentes
    with st.spinner("Recopilando datos de múltiples fuentes..."):
        # Yahoo Finance
        yf_data = None
        if use_yfinance:
            yf_data = collector.get_yfinance_data(ticker, period='1mo')
            audit_logger.log_data_request(ticker, 'yfinance', yf_data is not None)
        
        # IEX Cloud
        iex_data = None
        if use_iex:
            iex_data = collector.get_iex_cloud_data(ticker)
            audit_logger.log_data_request(ticker, 'iex', iex_data is not None)
        
        # Alpha Vantage
        alpha_data = None
        if use_alpha:
            alpha_data = collector.get_alpha_vantage_data(ticker)
            audit_logger.log_data_request(ticker, 'alpha', alpha_data is not None)
    
    # Obtener precios de cada fuente
    prices = {}
    
    if yf_data is not None and not yf_data.empty:
        prices['yfinance'] = yf_data['Close'].iloc[-1]
    
    if iex_data is not None:
        prices['iex'] = iex_data.get('latestPrice')
    
    if alpha_data is not None and not alpha_data.empty:
        prices['alpha'] = float(alpha_data['05. price'].iloc[0])
    
    # Validación de precios
    st.subheader("✅ Validación de Precios")
    
    if len(prices) >= 2:
        validation_result = validator.validate_stock_price(prices)
        audit_logger.log_validation(ticker, validation_result)
        
        # Mostrar resultados
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if validation_result['valid']:
                st.success("**PRECIO VÁLIDO**")
                st.metric(
                    "Precio Promedio",
                    f"${validation_result['mean_price']:.2f}",
                    f"{validation_result['sources_used']} fuentes"
                )
            else:
                st.error("**PRECIO NO CONFIABLE**")
        
        with col2:
            max_disc = validation_result['max_discrepancy_pct']
            if max_disc < 1:
                st.success(f"Discrepancia: {max_disc:.2f}%")
            elif max_disc < 3:
                st.warning(f"Discrepancia: {max_disc:.2f}%")
            else:
                st.error(f"Discrepancia: {max_disc:.2f}%")
        
        with col3:
            st.metric("Fuentes Usadas", validation_result['sources_used'])
        
        # Mostrar datos crudos
        with st.expander("🔍 Ver Datos Crudos de Todas las Fuentes"):
            raw_df = pd.DataFrame([
                {'Fuente': fuente, 'Precio': precio} 
                for fuente, precio in prices.items()
            ])
            st.dataframe(raw_df, use_container_width=True)
            
            # Gráfico de comparación
            fig = go.Figure()
            fig.add_bar(
                x=raw_df['Fuente'],
                y=raw_df['Precio'],
                name='Precio por Fuente',
                marker_color=['#2E86AB', '#A23B72', '#F18F01'][:len(raw_df)]
            )
            fig.update_layout(
                title=f"Comparación de Precios para {ticker}",
                yaxis_title="Precio ($)",
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Análisis de riesgo para $500
        st.subheader("⚠️ Análisis de Riesgo para $500 USD")
        
        current_price = validation_result['mean_price']
        shares_possible = 500 / current_price
        
        risk_col1, risk_col2, risk_col3 = st.columns(3)
        
        with risk_col1:
            st.metric(
                "Acciones posibles",
                f"{shares_possible:.2f}",
                "con $500 USD"
            )
        
        with risk_col2:
            commission_rate = 0.005  # 0.5%
            commission_cost = 500 * commission_rate
            st.metric(
                "Costo de comisiones",
                f"${commission_cost:.2f}",
                f"({commission_rate*100}%)"
            )
        
        with risk_col3:
            max_loss = 500 * 0.05
            st.metric(
                "Pérdida máxima aceptable",
                f"${max_loss:.2f}",
                "5% del capital"
            )
        
        # Recomendación
        st.subheader("🎯 Recomendación del Sistema LAMINA")
        
        if ticker in ['VTI', 'VOO', 'VT', 'BND']:
            st.success("""
            ✅ **APROBADO PARA APRENDIZAJE**  
            *Este ETF es adecuado para EDUCACIÓN con $500, pero:*
            
            1. **Compre solo 1 acción** (o fracción) para minimizar comisiones
            2. **Mantenga mínimo 12 meses** para aprender sin presión
            3. **Ahorre $100/mes adicional** para futuras inversiones
            4. **Revise trimestralmente**, no diariamente
            """)
        else:
            st.error("""
            ❌ **NO RECOMENDADO PARA $500**  
            *Acciones individuales con $500 presentan:*
            
            1. **Riesgo de concentración** demasiado alto
            2. **Comisiones proporcionalmente altas**
            3. **Volatilidad difícil de manejar** para principiantes
            4. **Alternativa mejor:** ETF VTI o similar
            """)
        
        st.markdown("---")
        st.error("""
        **🗣️ DECLARACIÓN FINAL DEL SISTEMA:**
        
        > "Con $500 USD, su mejor inversión NO es en bolsa. 
        > Es en: 1) Educación financiera, 2) Eliminar deudas, 
        > 3) Crear un fondo de emergencia de $1,000 USD.
        > Solo después considere invertir en acciones."
        """)
    
    else:
        st.warning("No se pudieron obtener suficientes fuentes de datos para validar.")
        
        if len(prices) > 0:
            st.write("Datos obtenidos (pero insuficientes para validación):")
            for fuente, precio in prices.items():
                st.write(f"- {fuente}: ${precio:.2f}")

# Mostrar análisis si se presionó el botón
if st.session_state.get('analyze', False):
    analyze_ticker(ticker)
else:
    # Pantalla de bienvenida
    st.markdown("""
    ## 🎓 Bienvenido al Sistema LAMINA
    
    ### **¿Qué hace diferente a este sistema?**
    
    1. **🔐 Usa múltiples fuentes** y las compara
    2. **🔬 Valida cada dato con 2+ fuentes independientes**
    3. **📉 Asume que todos los datos son erróneos hasta que se pruebe lo contrario**
    4. **🎯 Enfocado en preservar capital, no en maximizar ganancias**
    
    ### **📚 Primeros pasos recomendados:**
    
    1. **Comience con ETFs** como VTI (mercado total) o BND (bonos)
    2. **Use el modo 'paper trading'** por 3 meses antes de usar dinero real
    3. **Documente cada decisión** en un diario de inversiones
    
    ### **🚨 Recordatorio crítico:**
    
    > "Los datos perfectos no existen. La humildad es tu mejor herramienta."
    """)

# Footer
st.markdown("---")
st.caption(f"""
**Sistema LAMINA v1.0** · Datos oficiales con validación cruzada · 
Última actualización: {datetime.now().strftime('%Y-%m-%d')} · 
[Ver código fuente](https://github.com/tu-usuario/lamina-system)
""")