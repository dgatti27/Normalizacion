import pandas as pd
import numpy as np
import logging
from traductor_excel_python import aplicar_formulas_excel_a_dataframe, mostrar_resumen_calculos

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def procesar_movimien_stock_cliente_completo(movimien_stock_cliente_df):
    """
    Procesa completamente el DataFrame movimien_stock_cliente_df:
    1. Filtra las columnas específicas
    2. Aplica la condición vendedor=133 → empresa=0
    3. Aplica las fórmulas Excel traducidas (columnas AH-AU)
    
    Args:
        movimien_stock_cliente_df (pd.DataFrame): DataFrame original
        
    Returns:
        pd.DataFrame: DataFrame procesado con filtros y nuevas columnas calculadas
    """
    try:
        logging.info("Iniciando procesamiento completo del DataFrame movimien_stock_cliente_df")
        
        # Paso 1: Filtrar columnas específicas
        campos_a_conservar = [
            'fecha', 'formulario', 'nnumero', 'codigo', 'detalle', 'cantidad', 
            'peso_metro', 'mts_unidad', 'uni_medida', 'precio', 'iva', 'pre_lista', 
            'tipo', 'bonifica', 'dto', 'recargo', 'porce_iva', 'comision', 'costo', 
            'lista', 'operacion', 'condicion', 'precio_iva', 'listapre', 'rubro_a', 
            'marca_uni', 'cliente', 'nombre', 'provincia', 'rubro_b', 'empresa', 
            'vendedor', 'cuenta'
        ]
        
        # Filtrar solo campos que existen
        campos_existentes = [campo for campo in campos_a_conservar if campo in movimien_stock_cliente_df.columns]
        df_filtrado = movimien_stock_cliente_df[campos_existentes]
        
        logging.info(f"Columnas filtradas: {len(campos_existentes)} de {len(campos_a_conservar)}")
        logging.info(f"Campos conservados: {campos_existentes}")
        
        # Paso 2: Aplicar condición vendedor=133 → empresa=0
        if 'vendedor' in df_filtrado.columns and 'empresa' in df_filtrado.columns:
            registros_antes = len(df_filtrado[df_filtrado['vendedor'] == 133])
            df_filtrado.loc[df_filtrado['vendedor'] == 133, 'empresa'] = 0
            logging.info(f"Condición aplicada: {registros_antes} registros con vendedor=133, empresa actualizada a 0")
        
        # Paso 3: Aplicar fórmulas Excel traducidas (columnas AH-AU)
        df_procesado = aplicar_formulas_excel_a_dataframe(df_filtrado)
        
        logging.info(f"Procesamiento completo finalizado. DataFrame final: {df_procesado.shape}")
        
        return df_procesado
        
    except Exception as e:
        logging.error(f"Error en el procesamiento completo: {e}")
        raise

def guardar_resultado_procesado(df_procesado, ruta_salida):
    """
    Guarda el DataFrame procesado en diferentes formatos
    
    Args:
        df_procesado (pd.DataFrame): DataFrame procesado
        ruta_salida (str): Ruta base para guardar los archivos
    """
    try:
        # Guardar como CSV
        archivo_csv = f"{ruta_salida}/movimien_stock_cliente_procesado.csv"
        df_procesado.to_csv(archivo_csv, index=False, encoding='utf-8')
        logging.info(f"Archivo CSV guardado: {archivo_csv}")
        
        # Guardar como Excel
        archivo_excel = f"{ruta_salida}/movimien_stock_cliente_procesado.xlsx"
        df_procesado.to_excel(archivo_excel, index=False, engine='openpyxl')
        logging.info(f"Archivo Excel guardado: {archivo_excel}")
        
        # Guardar resumen de columnas
        archivo_resumen = f"{ruta_salida}/resumen_columnas.txt"
        with open(archivo_resumen, 'w', encoding='utf-8') as f:
            f.write("=== RESUMEN DE COLUMNAS PROCESADAS ===\n")
            f.write(f"Total de columnas: {len(df_procesado.columns)}\n")
            f.write(f"Total de filas: {len(df_procesado)}\n\n")
            
            f.write("Columnas originales filtradas:\n")
            columnas_originales = ['fecha', 'formulario', 'nnumero', 'codigo', 'detalle', 'cantidad', 
                                  'peso_metro', 'mts_unidad', 'uni_medida', 'precio', 'iva', 'pre_lista', 
                                  'tipo', 'bonifica', 'dto', 'recargo', 'porce_iva', 'comision', 'costo', 
                                  'lista', 'operacion', 'condicion', 'precio_iva', 'listapre', 'rubro_a', 
                                  'marca_uni', 'cliente', 'nombre', 'provincia', 'rubro_b', 'empresa', 
                                  'vendedor', 'cuenta']
            
            for col in columnas_originales:
                if col in df_procesado.columns:
                    f.write(f"  ✓ {col}\n")
                else:
                    f.write(f"  ✗ {col} (no encontrada)\n")
            
            f.write("\nNuevas columnas calculadas (AH-AU):\n")
            nuevas_columnas = [col for col in df_procesado.columns if col not in columnas_originales]
            for col in nuevas_columnas:
                f.write(f"  ➤ {col}\n")
        
        logging.info(f"Resumen guardado: {archivo_resumen}")
        
    except Exception as e:
        logging.error(f"Error guardando archivos: {e}")
        raise

def mostrar_estadisticas_finales(df_procesado):
    """
    Muestra estadísticas finales del procesamiento
    """
    print("\n" + "="*60)
    print("ESTADÍSTICAS FINALES DEL PROCESAMIENTO")
    print("="*60)
    
    print(f"📊 Dimensiones del DataFrame: {df_procesado.shape}")
    print(f"📋 Columnas totales: {len(df_procesado.columns)}")
    
    # Mostrar columnas originales vs nuevas
    columnas_originales = ['fecha', 'formulario', 'nnumero', 'codigo', 'detalle', 'cantidad', 
                          'peso_metro', 'mts_unidad', 'uni_medida', 'precio', 'iva', 'pre_lista', 
                          'tipo', 'bonifica', 'dto', 'recargo', 'porce_iva', 'comision', 'costo', 
                          'lista', 'operacion', 'condicion', 'precio_iva', 'listapre', 'rubro_a', 
                          'marca_uni', 'cliente', 'nombre', 'provincia', 'rubro_b', 'empresa', 
                          'vendedor', 'cuenta']
    
    columnas_originales_encontradas = [col for col in columnas_originales if col in df_procesado.columns]
    nuevas_columnas = [col for col in df_procesado.columns if col not in columnas_originales]
    
    print(f"📝 Columnas originales: {len(columnas_originales_encontradas)}")
    print(f"🆕 Nuevas columnas calculadas: {len(nuevas_columnas)}")
    
    if nuevas_columnas:
        print(f"\n🆕 Nuevas columnas creadas:")
        for i, col in enumerate(nuevas_columnas, 1):
            print(f"   {i:2d}. {col}")
    
    # Mostrar estadísticas de columnas numéricas nuevas
    columnas_numericas_nuevas = [col for col in nuevas_columnas if df_procesado[col].dtype in ['int64', 'float64']]
    if columnas_numericas_nuevas:
        print(f"\n📈 Estadísticas de columnas numéricas nuevas:")
        for col in columnas_numericas_nuevas:
            print(f"   {col}:")
            print(f"     - Min: {df_procesado[col].min():.2f}")
            print(f"     - Max: {df_procesado[col].max():.2f}")
            print(f"     - Promedio: {df_procesado[col].mean():.2f}")
            print(f"     - No nulos: {df_procesado[col].count()}")

# Función principal para uso directo
def procesar_movimien_stock_cliente_df(movimien_stock_cliente_df, guardar_archivos=True, ruta_salida="Data/Resultados"):
    """
    Función principal para procesar el DataFrame movimien_stock_cliente_df
    
    Args:
        movimien_stock_cliente_df (pd.DataFrame): DataFrame original
        guardar_archivos (bool): Si guardar los archivos de salida
        ruta_salida (str): Ruta donde guardar los archivos
        
    Returns:
        pd.DataFrame: DataFrame procesado
    """
    try:
        print("🚀 Iniciando procesamiento completo de movimien_stock_cliente_df")
        print("="*60)
        
        # Procesar el DataFrame
        df_procesado = procesar_movimien_stock_cliente_completo(movimien_stock_cliente_df)
        
        # Mostrar resumen de cálculos
        mostrar_resumen_calculos(df_procesado)
        
        # Mostrar estadísticas finales
        mostrar_estadisticas_finales(df_procesado)
        
        # Guardar archivos si se solicita
        if guardar_archivos:
            import os
            os.makedirs(ruta_salida, exist_ok=True)
            guardar_resultado_procesado(df_procesado, ruta_salida)
            print(f"\n💾 Archivos guardados en: {ruta_salida}")
        
        print("\n✅ Procesamiento completado exitosamente!")
        return df_procesado
        
    except Exception as e:
        logging.error(f"Error en el procesamiento: {e}")
        print(f"\n❌ Error en el procesamiento: {e}")
        raise

# Ejemplo de uso
if __name__ == "__main__":
    # Crear DataFrame de ejemplo para pruebas
    data_ejemplo = {
        'fecha': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04'],
        'formulario': ['F001', 'F002', 'F003', 'F004'],
        'nnumero': [1, 2, 3, 4],
        'codigo': ['COD001', 'COD002', 'COD003', 'COD004'],
        'detalle': ['Producto 1', 'Producto 2', 'Producto 3', 'Producto 4'],
        'cantidad': [10, 5, 15, 8],
        'precio': [100, 200, 150, 300],
        'dto': [10, 0, 5, 15],
        'recargo': [0, 5, 0, 2],
        'porce_iva': [21, 21, 21, 21],
        'comision': [5, 3, 4, 6],
        'costo': [80, 150, 120, 250],
        'tipo': ['V', 'C', 'V', 'V'],
        'condicion': ['C', 'T', 'C', 'T'],
        'vendedor': [133, 100, 200, 133],
        'empresa': [1, 2, 3, 4],
        'cliente': ['Cliente A', 'Cliente B', 'Cliente C', 'Cliente D'],
        'nombre': ['Nombre A', 'Nombre B', 'Nombre C', 'Nombre D'],
        'provincia': ['Prov A', 'Prov B', 'Prov C', 'Prov D'],
        'rubro_b': ['Rubro 1', 'Rubro 2', 'Rubro 3', 'Rubro 4'],
        'cuenta': ['Cuenta 1', 'Cuenta 2', 'Cuenta 3', 'Cuenta 4']
    }
    
    # Agregar columnas faltantes con valores por defecto
    columnas_faltantes = ['peso_metro', 'mts_unidad', 'uni_medida', 'iva', 'pre_lista', 
                         'bonifica', 'operacion', 'precio_iva', 'listapre', 'rubro_a', 
                         'marca_uni']
    
    for col in columnas_faltantes:
        data_ejemplo[col] = [0] * len(data_ejemplo['fecha'])
    
    df_ejemplo = pd.DataFrame(data_ejemplo)
    
    # Procesar el DataFrame de ejemplo
    df_procesado = procesar_movimien_stock_cliente_df(df_ejemplo, guardar_archivos=False)
    
    print("\n📋 Muestra del DataFrame procesado:")
    print(df_procesado.head()) 