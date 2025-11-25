import pandas as pd
import os
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def leer_archivo_y_guardar_csv(ruta_archivo, ruta_salida_csv, tipo_archivo="auto"):
    """
    Lee un archivo desde una ruta local y lo guarda como CSV.
    
    Args:
        ruta_archivo (str): Ruta del archivo a leer
        ruta_salida_csv (str): Ruta donde guardar el archivo CSV
        tipo_archivo (str): Tipo de archivo ("auto", "excel", "json", "txt", "parquet")
    """
    try:
        # Verificar que el archivo existe
        if not os.path.exists(ruta_archivo):
            raise FileNotFoundError(f"El archivo {ruta_archivo} no existe")
        
        # Determinar el tipo de archivo automáticamente si no se especifica
        if tipo_archivo == "auto":
            extension = os.path.splitext(ruta_archivo)[1].lower()
            if extension in ['.xlsx', '.xls']:
                tipo_archivo = "excel"
            elif extension == '.json':
                tipo_archivo = "json"
            elif extension == '.txt':
                tipo_archivo = "txt"
            elif extension == '.parquet':
                tipo_archivo = "parquet"
            else:
                tipo_archivo = "csv"  # Por defecto
        
        # Leer el archivo según su tipo
        if tipo_archivo == "excel":
            df = pd.read_excel(ruta_archivo)
            logging.info(f"Archivo Excel leído: {ruta_archivo}")
            
        elif tipo_archivo == "json":
            df = pd.read_json(ruta_archivo)
            logging.info(f"Archivo JSON leído: {ruta_archivo}")
            
        elif tipo_archivo == "txt":
            # Para archivos de texto, asumimos que están separados por tabulaciones o espacios
            df = pd.read_csv(ruta_archivo, sep='\t', encoding='utf-8')
            logging.info(f"Archivo de texto leído: {ruta_archivo}")
            
        elif tipo_archivo == "parquet":
            df = pd.read_parquet(ruta_archivo)
            logging.info(f"Archivo Parquet leído: {ruta_archivo}")
            
        elif tipo_archivo == "csv":
            df = pd.read_csv(ruta_archivo, encoding='utf-8')
            logging.info(f"Archivo CSV leído: {ruta_archivo}")
            
        else:
            raise ValueError(f"Tipo de archivo no soportado: {tipo_archivo}")
        
        # Crear directorio de salida si no existe
        directorio_salida = os.path.dirname(ruta_salida_csv)
        if directorio_salida and not os.path.exists(directorio_salida):
            os.makedirs(directorio_salida)
            logging.info(f"Directorio creado: {directorio_salida}")
        
        # Guardar como CSV
        df.to_csv(ruta_salida_csv, index=False, encoding='utf-8')
        logging.info(f"Archivo guardado como CSV: {ruta_salida_csv}")
        
        return df
        
    except Exception as e:
        logging.error(f"Error procesando archivo: {e}")
        raise

def leer_csv_con_delimitador_personalizado(ruta_archivo, ruta_salida_csv, delimitador=";"):
    """
    Lee un archivo CSV con delimitador personalizado y lo guarda como CSV estándar.
    
    Args:
        ruta_archivo (str): Ruta del archivo CSV a leer
        ruta_salida_csv (str): Ruta donde guardar el archivo CSV
        delimitador (str): Delimitador del archivo original (por defecto ";")
    """
    try:
        # Leer CSV con delimitador personalizado
        df = pd.read_csv(ruta_archivo, delimiter=delimitador, encoding='utf-8')
        logging.info(f"CSV leído con delimitador '{delimitador}': {ruta_archivo}")
        
        # Guardar como CSV estándar (con coma como delimitador)
        df.to_csv(ruta_salida_csv, index=False, encoding='utf-8')
        logging.info(f"Archivo guardado como CSV estándar: {ruta_salida_csv}")
        
        return df
        
    except Exception as e:
        logging.error(f"Error procesando CSV: {e}")
        raise

def leer_archivo_grande_por_chunks(ruta_archivo, ruta_salida_csv, chunk_size=10000):
    """
    Lee un archivo grande por chunks para manejar archivos que no caben en memoria.
    
    Args:
        ruta_archivo (str): Ruta del archivo a leer
        ruta_salida_csv (str): Ruta donde guardar el archivo CSV
        chunk_size (int): Tamaño de cada chunk
    """
    try:
        # Crear directorio de salida si no existe
        directorio_salida = os.path.dirname(ruta_salida_csv)
        if directorio_salida and not os.path.exists(directorio_salida):
            os.makedirs(directorio_salida)
        
        # Leer y escribir por chunks
        primer_chunk = True
        for chunk in pd.read_csv(ruta_archivo, chunksize=chunk_size, encoding='utf-8'):
            modo = 'w' if primer_chunk else 'a'
            header = primer_chunk
            
            chunk.to_csv(ruta_salida_csv, mode=modo, header=header, index=False, encoding='utf-8')
            
            if primer_chunk:
                logging.info(f"Iniciando procesamiento por chunks del archivo: {ruta_archivo}")
                primer_chunk = False
        
        logging.info(f"Archivo procesado por chunks y guardado: {ruta_salida_csv}")
        
    except Exception as e:
        logging.error(f"Error procesando archivo por chunks: {e}")
        raise

# Ejemplos de uso
if __name__ == "__main__":
    # Ejemplo 1: Leer archivo Excel y guardar como CSV
    try:
        df1 = leer_archivo_y_guardar_csv(
            ruta_archivo="ruta/al/archivo.xlsx",
            ruta_salida_csv="ruta/salida/archivo.csv",
            tipo_archivo="excel"
        )
        print(f"Archivo Excel convertido. Filas: {len(df1)}")
    except Exception as e:
        print(f"Error en ejemplo 1: {e}")
    
    # Ejemplo 2: Leer CSV con delimitador personalizado
    try:
        df2 = leer_csv_con_delimitador_personalizado(
            ruta_archivo="ruta/al/archivo.csv",
            ruta_salida_csv="ruta/salida/archivo_estandar.csv",
            delimitador=";"
        )
        print(f"CSV con delimitador personalizado convertido. Filas: {len(df2)}")
    except Exception as e:
        print(f"Error en ejemplo 2: {e}")
    
    # Ejemplo 3: Leer archivo grande por chunks
    try:
        leer_archivo_grande_por_chunks(
            ruta_archivo="ruta/al/archivo_grande.csv",
            ruta_salida_csv="ruta/salida/archivo_grande_procesado.csv",
            chunk_size=5000
        )
        print("Archivo grande procesado por chunks")
    except Exception as e:
        print(f"Error en ejemplo 3: {e}") 