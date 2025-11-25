import pandas as pd
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def filtrar_movimien_stock_cliente(movimien_stock_cliente_df):
    """
    Filtra el DataFrame movimien_stock_cliente_df para conservar solo los campos específicos.
    
    Args:
        movimien_stock_cliente_df (pd.DataFrame): DataFrame original a filtrar
        
    Returns:
        pd.DataFrame: DataFrame filtrado con solo los campos especificados
    """
    
    # Lista de campos a conservar
    campos_a_conservar = [
        'fecha',
        'formulario', 
        'nnumero',
        'codigo',
        'detalle',
        'cantidad',
        'peso_metro',
        'mts_unidad',
        'uni_medida',
        'precio',
        'iva',
        'pre_lista',
        'tipo',
        'bonifica',
        'dto',
        'recargo',
        'porce_iva',
        'comision',
        'costo',
        'lista',
        'operacion',
        'condicion',
        'precio_iva',
        'listapre',
        'rubro_a',
        'marca_uni',
        'cliente',
        'nombre',
        'provincia',
        'rubro_b',
        'empresa',
        'vendedor',
        'cuenta'
    ]
    
    try:
        # Verificar que el DataFrame existe
        if movimien_stock_cliente_df is None:
            raise ValueError("El DataFrame movimien_stock_cliente_df es None")
        
        # Verificar que el DataFrame no esté vacío
        if movimien_stock_cliente_df.empty:
            logging.warning("El DataFrame movimien_stock_cliente_df está vacío")
            return pd.DataFrame(columns=pd.Index(campos_a_conservar))
        
        # Obtener las columnas disponibles en el DataFrame
        columnas_disponibles = movimien_stock_cliente_df.columns.tolist()
        
        # Filtrar solo los campos que existen en el DataFrame
        campos_existentes = [campo for campo in campos_a_conservar if campo in columnas_disponibles]
        campos_faltantes = [campo for campo in campos_a_conservar if campo not in columnas_disponibles]
        
        # Mostrar información sobre campos faltantes
        if campos_faltantes:
            logging.warning(f"Los siguientes campos no existen en el DataFrame: {campos_faltantes}")
        
        if not campos_existentes:
            raise ValueError("Ninguno de los campos especificados existe en el DataFrame")
        
        # Aplicar el filtro
        df_filtrado = movimien_stock_cliente_df[campos_existentes]
        
        # Aplicar condición: si vendedor = 133, entonces empresa = 0
        if 'vendedor' in df_filtrado.columns and 'empresa' in df_filtrado.columns:
            registros_antes = len(df_filtrado[df_filtrado['vendedor'] == 133])
            df_filtrado.loc[df_filtrado['vendedor'] == 133, 'empresa'] = 0
            logging.info(f"Condición aplicada: {registros_antes} registros con vendedor=133, empresa actualizada a 0")
        
        # Logging de información
        logging.info(f"DataFrame original: {len(movimien_stock_cliente_df)} filas, {len(columnas_disponibles)} columnas")
        logging.info(f"DataFrame filtrado: {len(df_filtrado)} filas, {len(campos_existentes)} columnas")
        logging.info(f"Campos conservados: {campos_existentes}")
        
        return df_filtrado
        
    except Exception as e:
        logging.error(f"Error filtrando DataFrame: {e}")
        raise

def filtrar_movimien_stock_cliente_con_verificacion(movimien_stock_cliente_df, mostrar_info=True):
    """
    Versión alternativa que incluye verificación detallada de campos.
    
    Args:
        movimien_stock_cliente_df (pd.DataFrame): DataFrame original a filtrar
        mostrar_info (bool): Si mostrar información detallada sobre los campos
        
    Returns:
        pd.DataFrame: DataFrame filtrado con solo los campos especificados
    """
    
    # Lista de campos a conservar
    campos_a_conservar = [
        'fecha',
        'formulario', 
        'nnumero',
        'codigo',
        'detalle',
        'cantidad',
        'peso_metro',
        'mts_unidad',
        'uni_medida',
        'precio',
        'iva',
        'pre_lista',
        'tipo',
        'bonifica',
        'dto',
        'recargo',
        'porce_iva',
        'comision',
        'costo',
        'lista',
        'operacion',
        'condicion',
        'precio_iva',
        'listapre',
        'rubro_a',
        'marca_uni',
        'cliente',
        'nombre',
        'provincia',
        'rubro_b',
        'empresa',
        'vendedor',
        'cuenta'
    ]
    
    try:
        # Verificaciones iniciales
        if movimien_stock_cliente_df is None:
            raise ValueError("El DataFrame movimien_stock_cliente_df es None")
        
        if movimien_stock_cliente_df.empty:
            logging.warning("El DataFrame movimien_stock_cliente_df está vacío")
            return pd.DataFrame(columns=pd.Index(campos_a_conservar))
        
        # Información detallada si se solicita
        if mostrar_info:
            print("=== INFORMACIÓN DEL DATAFRAME ===")
            print(f"Dimensiones: {movimien_stock_cliente_df.shape}")
            print(f"Columnas disponibles: {list(movimien_stock_cliente_df.columns)}")
            print(f"Tipos de datos:")
            print(movimien_stock_cliente_df.dtypes)
            print("\n=== ANÁLISIS DE CAMPOS ===")
        
        # Análisis de campos
        columnas_disponibles = movimien_stock_cliente_df.columns.tolist()
        campos_existentes = [campo for campo in campos_a_conservar if campo in columnas_disponibles]
        campos_faltantes = [campo for campo in campos_a_conservar if campo not in columnas_disponibles]
        
        if mostrar_info:
            print(f"Campos a conservar: {len(campos_a_conservar)}")
            print(f"Campos encontrados: {len(campos_existentes)}")
            print(f"Campos faltantes: {len(campos_faltantes)}")
            
            if campos_existentes:
                print(f"\nCampos que se conservarán: {campos_existentes}")
            
            if campos_faltantes:
                print(f"\nCampos que NO existen en el DataFrame: {campos_faltantes}")
        
        # Aplicar filtro
        if not campos_existentes:
            raise ValueError("Ninguno de los campos especificados existe en el DataFrame")
        
        df_filtrado = movimien_stock_cliente_df[campos_existentes]
        
        # Aplicar condición: si vendedor = 133, entonces empresa = 0
        if 'vendedor' in df_filtrado.columns and 'empresa' in df_filtrado.columns:
            registros_antes = len(df_filtrado[df_filtrado['vendedor'] == 133])
            df_filtrado.loc[df_filtrado['vendedor'] == 133, 'empresa'] = 0
            
            if mostrar_info:
                print(f"\n=== CONDICIÓN APLICADA ===")
                print(f"Registros con vendedor=133: {registros_antes}")
                print("Empresa actualizada a 0 para estos registros")
            
            logging.info(f"Condición aplicada: {registros_antes} registros con vendedor=133, empresa actualizada a 0")
        
        if mostrar_info:
            print(f"\n=== RESULTADO ===")
            print(f"DataFrame filtrado: {df_filtrado.shape}")
            print(f"Columnas finales: {list(df_filtrado.columns)}")
        
        return df_filtrado
        
    except Exception as e:
        logging.error(f"Error en el filtrado: {e}")
        raise

# Ejemplo de uso directo (sentencia simple)
def sentencia_filtro_simple(movimien_stock_cliente_df):
    """
    Sentencia simple para filtrar el DataFrame.
    """
    campos = ['fecha', 'formulario', 'nnumero', 'codigo', 'detalle', 'cantidad', 
              'peso_metro', 'mts_unidad', 'uni_medida', 'precio', 'iva', 'pre_lista', 
              'tipo', 'bonifica', 'dto', 'recargo', 'porce_iva', 'comision', 'costo', 
              'lista', 'operacion', 'condicion', 'precio_iva', 'listapre', 'rubro_a', 
              'marca_uni', 'cliente', 'nombre', 'provincia', 'rubro_b', 'empresa', 
              'vendedor', 'cuenta']
    
    # Filtrar solo campos que existen
    campos_existentes = [campo for campo in campos if campo in movimien_stock_cliente_df.columns]
    df_filtrado = movimien_stock_cliente_df[campos_existentes]
    
    # Aplicar condición: si vendedor = 133, entonces empresa = 0
    if 'vendedor' in df_filtrado.columns and 'empresa' in df_filtrado.columns:
        df_filtrado.loc[df_filtrado['vendedor'] == 133, 'empresa'] = 0
        logging.info("Condición aplicada: vendedor = 133 → empresa = 0")
    
    return df_filtrado

def aplicar_condicion_vendedor_empresa(df):
    """
    Aplica la condición: si vendedor = 133, entonces empresa = 0
    
    Args:
        df (pd.DataFrame): DataFrame a procesar
        
    Returns:
        pd.DataFrame: DataFrame con la condición aplicada
    """
    try:
        # Verificar que las columnas necesarias existen
        if 'vendedor' not in df.columns:
            logging.warning("La columna 'vendedor' no existe en el DataFrame")
            return df
            
        if 'empresa' not in df.columns:
            logging.warning("La columna 'empresa' no existe en el DataFrame")
            return df
        
        # Crear una copia para no modificar el original
        df_procesado = df.copy()
        
        # Contar registros antes del cambio
        registros_antes = len(df_procesado[df_procesado['vendedor'] == 133])
        
        # Aplicar la condición
        df_procesado.loc[df_procesado['vendedor'] == 133, 'empresa'] = 0
        
        # Contar registros después del cambio
        registros_despues = len(df_procesado[df_procesado['vendedor'] == 133])
        
        logging.info(f"Condición aplicada: {registros_antes} registros con vendedor=133, empresa actualizada a 0")
        
        return df_procesado
        
    except Exception as e:
        logging.error(f"Error aplicando condición vendedor-empresa: {e}")
        return df

# Ejemplo de uso
if __name__ == "__main__":
    # Ejemplo con DataFrame de prueba
    import numpy as np
    
    # Crear DataFrame de ejemplo
    data_ejemplo = {
        'fecha': ['2024-01-01', '2024-01-02'],
        'formulario': ['F001', 'F002'],
        'nnumero': [1, 2],
        'codigo': ['COD001', 'COD002'],
        'detalle': ['Producto 1', 'Producto 2'],
        'cantidad': [10, 20],
        'precio': [100.0, 200.0],
        'cliente': ['Cliente A', 'Cliente B'],
        'campo_extra': ['extra1', 'extra2']  # Campo que no debe conservarse
    }
    
    df_ejemplo = pd.DataFrame(data_ejemplo)
    print("DataFrame original:")
    print(df_ejemplo)
    print("\n" + "="*50 + "\n")
    
    # Aplicar filtro
    df_filtrado = filtrar_movimien_stock_cliente_con_verificacion(df_ejemplo)
    print("DataFrame filtrado:")
    print(df_filtrado) 