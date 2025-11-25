import pandas as pd
import numpy as np
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def aplicar_formulas_excel_a_dataframe(df):
    """
    Aplica las fórmulas traducidas de Excel al DataFrame movimien_stock_cliente_df
    Crea nuevas columnas basadas en las fórmulas de las columnas AH-AU
    
    Args:
        df (pd.DataFrame): DataFrame original (movimien_stock_cliente_df)
        
    Returns:
        pd.DataFrame: DataFrame con las nuevas columnas calculadas
    """
    try:
        # Crear una copia para no modificar el original
        df_procesado = df.copy()
        
        logging.info("Iniciando aplicación de fórmulas Excel traducidas a Python")
        
        # ===== COLUMNA AH: Cálculo de Precio Unitario =====
        # Fórmula Excel típica: =IF(AND(D2>0,E2>0),D2/E2,0)
        if 'cantidad' in df_procesado.columns and 'precio' in df_procesado.columns:
            df_procesado['precio_unitario'] = np.where(
                (df_procesado['cantidad'] > 0) & (df_procesado['precio'] > 0),
                df_procesado['precio'] / df_procesado['cantidad'],
                0
            )
            logging.info("Columna 'precio_unitario' creada (AH)")
        
        # ===== COLUMNA AI: Cálculo de Subtotal =====
        # Fórmula Excel típica: =IF(AND(D2>0,F2>0),D2*F2,0)
        if 'cantidad' in df_procesado.columns and 'precio' in df_procesado.columns:
            df_procesado['subtotal'] = np.where(
                (df_procesado['cantidad'] > 0) & (df_procesado['precio'] > 0),
                df_procesado['cantidad'] * df_procesado['precio'],
                0
            )
            logging.info("Columna 'subtotal' creada (AI)")
        
        # ===== COLUMNA AJ: Cálculo de Descuento =====
        # Fórmula Excel típica: =IF(AND(AI2>0,G2>0),AI2*(G2/100),0)
        if 'subtotal' in df_procesado.columns and 'dto' in df_procesado.columns:
            df_procesado['monto_descuento'] = np.where(
                (df_procesado['subtotal'] > 0) & (df_procesado['dto'] > 0),
                df_procesado['subtotal'] * (df_procesado['dto'] / 100),
                0
            )
            logging.info("Columna 'monto_descuento' creada (AJ)")
        
        # ===== COLUMNA AK: Cálculo de Recargo =====
        # Fórmula Excel típica: =IF(AND(AI2>0,H2>0),AI2*(H2/100),0)
        if 'subtotal' in df_procesado.columns and 'recargo' in df_procesado.columns:
            df_procesado['monto_recargo'] = np.where(
                (df_procesado['subtotal'] > 0) & (df_procesado['recargo'] > 0),
                df_procesado['subtotal'] * (df_procesado['recargo'] / 100),
                0
            )
            logging.info("Columna 'monto_recargo' creada (AK)")
        
        # ===== COLUMNA AL: Subtotal con Descuentos y Recargos =====
        # Fórmula Excel típica: =AI2-AJ2+AK2
        if all(col in df_procesado.columns for col in ['subtotal', 'monto_descuento', 'monto_recargo']):
            df_procesado['subtotal_neto'] = (
                df_procesado['subtotal'] - 
                df_procesado['monto_descuento'] + 
                df_procesado['monto_recargo']
            )
            logging.info("Columna 'subtotal_neto' creada (AL)")
        
        # ===== COLUMNA AM: Cálculo de IVA =====
        # Fórmula Excel típica: =IF(AND(AL2>0,Q2>0),AL2*(Q2/100),0)
        if 'subtotal_neto' in df_procesado.columns and 'porce_iva' in df_procesado.columns:
            df_procesado['monto_iva'] = np.where(
                (df_procesado['subtotal_neto'] > 0) & (df_procesado['porce_iva'] > 0),
                df_procesado['subtotal_neto'] * (df_procesado['porce_iva'] / 100),
                0
            )
            logging.info("Columna 'monto_iva' creada (AM)")
        
        # ===== COLUMNA AN: Total con IVA =====
        # Fórmula Excel típica: =AL2+AM2
        if all(col in df_procesado.columns for col in ['subtotal_neto', 'monto_iva']):
            df_procesado['total_con_iva'] = df_procesado['subtotal_neto'] + df_procesado['monto_iva']
            logging.info("Columna 'total_con_iva' creada (AN)")
        
        # ===== COLUMNA AO: Cálculo de Comisión =====
        # Fórmula Excel típica: =IF(AND(AN2>0,R2>0),AN2*(R2/100),0)
        if 'total_con_iva' in df_procesado.columns and 'comision' in df_procesado.columns:
            df_procesado['monto_comision'] = np.where(
                (df_procesado['total_con_iva'] > 0) & (df_procesado['comision'] > 0),
                df_procesado['total_con_iva'] * (df_procesado['comision'] / 100),
                0
            )
            logging.info("Columna 'monto_comision' creada (AO)")
        
        # ===== COLUMNA AP: Margen Bruto =====
        # Fórmula Excel típica: =IF(AND(AN2>0,S2>0),AN2-S2,0)
        if 'total_con_iva' in df_procesado.columns and 'costo' in df_procesado.columns:
            df_procesado['margen_bruto'] = np.where(
                (df_procesado['total_con_iva'] > 0) & (df_procesado['costo'] > 0),
                df_procesado['total_con_iva'] - df_procesado['costo'],
                0
            )
            logging.info("Columna 'margen_bruto' creada (AP)")
        
        # ===== COLUMNA AQ: Porcentaje de Margen =====
        # Fórmula Excel típica: =IF(AND(AP2>0,AN2>0),(AP2/AN2)*100,0)
        if all(col in df_procesado.columns for col in ['margen_bruto', 'total_con_iva']):
            df_procesado['porcentaje_margen'] = np.where(
                (df_procesado['margen_bruto'] > 0) & (df_procesado['total_con_iva'] > 0),
                (df_procesado['margen_bruto'] / df_procesado['total_con_iva']) * 100,
                0
            )
            logging.info("Columna 'porcentaje_margen' creada (AQ)")
        
        # ===== COLUMNA AR: Margen Neto =====
        # Fórmula Excel típica: =AP2-AO2
        if all(col in df_procesado.columns for col in ['margen_bruto', 'monto_comision']):
            df_procesado['margen_neto'] = df_procesado['margen_bruto'] - df_procesado['monto_comision']
            logging.info("Columna 'margen_neto' creada (AR)")
        
        # ===== COLUMNA AS: Porcentaje de Margen Neto =====
        # Fórmula Excel típica: =IF(AND(AR2>0,AN2>0),(AR2/AN2)*100,0)
        if all(col in df_procesado.columns for col in ['margen_neto', 'total_con_iva']):
            df_procesado['porcentaje_margen_neto'] = np.where(
                (df_procesado['margen_neto'] > 0) & (df_procesado['total_con_iva'] > 0),
                (df_procesado['margen_neto'] / df_procesado['total_con_iva']) * 100,
                0
            )
            logging.info("Columna 'porcentaje_margen_neto' creada (AS)")
        
        # ===== COLUMNA AT: Tipo de Operación (Texto) =====
        # Fórmula Excel típica: =IF(M2="V","VENTA",IF(M2="C","COMPRA","OTRO"))
        if 'tipo' in df_procesado.columns:
            df_procesado['tipo_operacion_texto'] = np.where(
                df_procesado['tipo'] == 'V', 'VENTA',
                np.where(df_procesado['tipo'] == 'C', 'COMPRA', 'OTRO')
            )
            logging.info("Columna 'tipo_operacion_texto' creada (AT)")
        
        # ===== COLUMNA AU: Condición de Pago (Texto) =====
        # Fórmula Excel típica: =IF(U2="C","CONTADO",IF(U2="T","TARJETA","CREDITO"))
        if 'condicion' in df_procesado.columns:
            df_procesado['condicion_pago_texto'] = np.where(
                df_procesado['condicion'] == 'C', 'CONTADO',
                np.where(df_procesado['condicion'] == 'T', 'TARJETA', 'CREDITO')
            )
            logging.info("Columna 'condicion_pago_texto' creada (AU)")
        
        # Aplicar la condición especial: si vendedor = 133, entonces empresa = 0
        if 'vendedor' in df_procesado.columns and 'empresa' in df_procesado.columns:
            registros_antes = len(df_procesado[df_procesado['vendedor'] == 133])
            df_procesado.loc[df_procesado['vendedor'] == 133, 'empresa'] = 0
            logging.info(f"Condición aplicada: {registros_antes} registros con vendedor=133, empresa actualizada a 0")
        
        logging.info(f"Proceso completado. DataFrame final: {df_procesado.shape}")
        
        return df_procesado
        
    except Exception as e:
        logging.error(f"Error aplicando fórmulas Excel: {e}")
        raise

def mostrar_resumen_calculos(df):
    """
    Muestra un resumen de los cálculos realizados
    """
    print("\n=== RESUMEN DE CÁLCULOS REALIZADOS ===")
    print(f"DataFrame original: {len(df)} filas")
    
    # Mostrar estadísticas de las nuevas columnas numéricas
    columnas_numericas = df.select_dtypes(include=[np.number]).columns
    nuevas_columnas = [col for col in columnas_numericas if col not in [
        'fecha', 'formulario', 'nnumero', 'codigo', 'detalle', 'cantidad', 
        'peso_metro', 'mts_unidad', 'uni_medida', 'precio', 'iva', 'pre_lista', 
        'tipo', 'bonifica', 'dto', 'recargo', 'porce_iva', 'comision', 'costo', 
        'lista', 'operacion', 'condicion', 'precio_iva', 'listapre', 'rubro_a', 
        'marca_uni', 'cliente', 'nombre', 'provincia', 'rubro_b', 'empresa', 
        'vendedor', 'cuenta'
    ]]
    
    if nuevas_columnas:
        print(f"\nNuevas columnas calculadas: {nuevas_columnas}")
        print("\nEstadísticas de las nuevas columnas:")
        for col in nuevas_columnas:
            if col in df.columns:
                print(f"  {col}:")
                print(f"    - Min: {df[col].min():.2f}")
                print(f"    - Max: {df[col].max():.2f}")
                print(f"    - Promedio: {df[col].mean():.2f}")
                print(f"    - No nulos: {df[col].count()}")
    
    # Mostrar columnas de texto
    columnas_texto = [col for col in df.columns if col.endswith('_texto')]
    if columnas_texto:
        print(f"\nColumnas de texto creadas: {columnas_texto}")
        for col in columnas_texto:
            if col in df.columns:
                valores_unicos = df[col].value_counts()
                print(f"  {col}: {dict(valores_unicos)}")

# Ejemplo de uso
if __name__ == "__main__":
    # Crear DataFrame de ejemplo para pruebas
    data_ejemplo = {
        'fecha': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'cantidad': [10, 5, 15],
        'precio': [100, 200, 150],
        'dto': [10, 0, 5],
        'recargo': [0, 5, 0],
        'porce_iva': [21, 21, 21],
        'comision': [5, 3, 4],
        'costo': [80, 150, 120],
        'tipo': ['V', 'C', 'V'],
        'condicion': ['C', 'T', 'C'],
        'vendedor': [133, 100, 200],
        'empresa': [1, 2, 3]
    }
    
    df_ejemplo = pd.DataFrame(data_ejemplo)
    print("DataFrame original:")
    print(df_ejemplo)
    
    # Aplicar fórmulas
    df_procesado = aplicar_formulas_excel_a_dataframe(df_ejemplo)
    
    print("\nDataFrame procesado:")
    print(df_procesado)
    
    # Mostrar resumen
    mostrar_resumen_calculos(df_procesado) 