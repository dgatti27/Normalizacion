import os
import sys
import logging
import pandas as pd
import chardet
import tempfile
import numpy as np
import dask.dataframe as dd
from io import StringIO
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))) #toma el loader desde el path padre ../
from loader_upsert import DataLoader 
#from loader import DataLoader
from sqlalchemy import String, Numeric, Integer, Text, Float
from dask.delayed import delayed
from dask.base import compute

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Configuración de upsert DE EJEMPLO NO BORRAR
""" UPSERT_CONFIG = {
    "vendedor": {
        "conflict_columns": ["codigo"],
        #"update_columns": ["rol", "nombre"]  # Campos a actualizar en caso de conflicto // Si no paso el parámetro al upsert se actualizan todas las columnas excepto la usada como primaria
    },
    "movimien": {
        "conflict_columns": ["nnumero"],
        "update_columns": ["fecha", "monto"]  # Campos a actualizar en caso de conflicto
    },
    "cta_cte": {
        "conflict_columns": ["nnumero"],
        "update_columns": ["saldo"]  # Campos a actualizar en caso de conflicto
    }
} """
# Configuración de upsert - Pasamos tabla y Campo Primario ya que no tenemos definido un PK en la tabla destino
UPSERT_CONFIG = {
    "vendedor": {
        "conflict_columns": ["codigo"],
        "update_columns": None  # Se actualizarán todas las columnas excepto "codigo"
    }
}

class ETLProcessor:
    def __init__(self, ruta_carpeta, ruta_salida, delimitador=";"):
        self.ruta_carpeta = ruta_carpeta
        self.ruta_salida = ruta_salida
        self.delimitador = delimitador
        self.loader = DataLoader()
        self.temp_files = []
        self.chunk_size = 100000  # Ajustable según memoria disponible
        
    #   Los archivos csv pueden presentar saltos de lineas por lo que es necesario recorrerlos e ir suprimiendo dichos saltos
    def corregir_saltos_linea_en_archivo(self, ruta_archivo):
        try:
            with open(ruta_archivo, 'r', encoding='iso-8859-1') as archivo:
                lineas = archivo.readlines()

            lineas_corregidas = []
            buffer = ""
            es_encabezado = True

            for linea in lineas:
                if es_encabezado:
                    lineas_corregidas.append(linea.strip())
                    es_encabezado = False
                    continue

                if linea.startswith(self.delimitador):
                    buffer += linea.strip()
                else:
                    if buffer:
                        lineas_corregidas.append(buffer)
                    buffer = linea.strip()

            if buffer:
                lineas_corregidas.append(buffer)

            return lineas_corregidas
        except Exception as e:
            logging.error(f"Error corrigiendo saltos de línea en {ruta_archivo}: {e}")
            return []
    #Esta funciòn evalua la cantidad de campos o valores que existe en una linea de registro. Si es diferente a la cantidad de columnas del csv, lo ajusta.
    def corregir_campos_desbalanceados(self, lineas):
        if not lineas:
            return []

        num_campos_esperados = len(lineas[0].split(self.delimitador))
        lineas_corregidas = []

        for linea in lineas:
            campos = linea.split(self.delimitador)
            if len(campos) > num_campos_esperados:
                campos = campos[:num_campos_esperados]
            elif len(campos) < num_campos_esperados:
                campos.extend([''] * (num_campos_esperados - len(campos)))

            lineas_corregidas.append(self.delimitador.join(campos))

        return lineas_corregidas

    #Si el encoding no es el que corresponde, lo ajusta. De lo contrario daria error la transformaciòn.
    def detectar_encoding(self, ruta_archivo):
        try:
            with open(ruta_archivo, 'rb') as f:
                resultado = chardet.detect(f.read(10000))
                return resultado['encoding'] or 'iso-8859-1'
        except Exception as e:
            logging.warning(f"Error detectando encoding: {e}")
            return 'iso-8859-1'
        
    #Procesa el archivo consumiendo las dos funciones anteriores
    def procesar_archivo(self, archivo):
        ruta_archivo = os.path.join(self.ruta_carpeta, archivo)
        nombre_df = archivo.replace('.csv', '_df')
        
        try:
            encoding = self.detectar_encoding(ruta_archivo)
            logging.info(f"Procesando {archivo} con encoding {encoding}")

            lineas_corregidas = self.corregir_saltos_linea_en_archivo(ruta_archivo)
            lineas_corregidas = self.corregir_campos_desbalanceados(lineas_corregidas)

            temp_path = os.path.join(tempfile.gettempdir(), f"proc_{archivo}")
            with open(temp_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lineas_corregidas))

            self.temp_files.append(temp_path)
            
            # Usar Dask para lectura eficiente
            df = dd.read_csv(temp_path, 
                           delimiter=self.delimitador,
                           dtype=str,
                           blocksize="25MB")  # 25MB por bloque
            
            return df, nombre_df

        except Exception as e:
            logging.error(f"Error procesando {archivo}: {e}")
            return None, None
        
    #Hace la llamada a sql para hacer el insert de los datos procesados a la base de datos.
    def map_pandas_to_sqlalchemy(self, df):
        type_mapping = {
            "int64": Integer(),
            "float64": Float(),
            "object": Text(),
            "bool": String(10)
        }
        return {col: type_mapping.get(str(dtype), Text()) 
                for col, dtype in df.dtypes.items()}

    #Guarda un respaldo del datafram procesado
    def guardar_dataframe(self, df, nombre_df):
        """
        Guarda el DataFrame en la base de datos, utilizando upsert si está configurado.
        Ahora se asume que la tabla tiene una clave primaria (PK) y triggers para created_at y updated_at.

        :param df: DataFrame a guardar
        :param nombre_df: Nombre del DataFrame (se usa para generar el nombre de la tabla)
        """
        try:
            archivo_salida = os.path.join(self.ruta_salida, f"{nombre_df}.csv")
            
            # Guardar en CSV por chunks
            for i, chunk in enumerate(df.partitions):
                modo = 'w' if i == 0 else 'a'
                chunk.compute().to_csv(
                    archivo_salida,
                    mode=modo,
                    header=(i == 0),
                    index=False,
                    encoding='utf-8'
                )
            
            logging.info(f"CSV guardado: {archivo_salida}")

            # Determinar si se debe usar upsert
            nombre_tabla = nombre_df[:-3]  # Eliminar "_df" del nombre
            upsert_config = UPSERT_CONFIG.get(nombre_tabla)

            if upsert_config:
                # Usar upsert si la tabla está en la configuración
                conflict_columns = upsert_config["conflict_columns"]
                update_columns = upsert_config["update_columns"]

                for chunk in df.partitions:
                    df_chunk = chunk.compute()
                    self.loader.upsert_to_db(
                        df_chunk,
                        nombre_tabla,
                        conflict_columns=conflict_columns,
                        update_columns=update_columns,
                        chunk_size=self.chunk_size
                    )
                logging.info(f"Datos upsertados en tabla: {nombre_tabla}")
            else:
                # Usar save_to_db si no requiere upsert
                for i, chunk in enumerate(df.partitions):
                    df_chunk = chunk.compute()
                    self.loader.save_to_db(
                        df_chunk,
                        nombre_tabla,
                        if_exists='replace' if i == 0 else 'append',
                        dtype=None  # No es necesario mapear tipos manualmente
                    )
                logging.info(f"Datos guardados en tabla: {nombre_tabla}")

        except Exception as e:
            logging.error(f"Error guardando {nombre_df}: {e}")

    def procesar(self):
        if not os.path.exists(self.ruta_salida):
            os.makedirs(self.ruta_salida)

        for archivo in os.listdir(self.ruta_carpeta):
            if archivo.endswith('.csv'):
                df, nombre_df = self.procesar_archivo(archivo)
                if df is not None:
                    self.guardar_dataframe(df, nombre_df)

    def limpiar(self):
        for temp_file in self.temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                    logging.info(f"Archivo temporal eliminado: {temp_file}")
            except Exception as e:
                logging.error(f"Error eliminando temporal {temp_file}: {e}")

def main():
    if len(sys.argv) < 3:
        logging.error("Uso: python script.py <ruta_carpeta> <ruta_salida> [delimitador]")
        sys.exit(1)

    ruta_carpeta = sys.argv[1]
    ruta_salida = sys.argv[2]
    delimitador = sys.argv[3] if len(sys.argv) > 3 else ";"

    import time
    tiempo_inicio = time.time()
    
    processor = ETLProcessor(ruta_carpeta, ruta_salida, delimitador)
    try:
        processor.procesar()
        tiempo_fin = time.time()
        duracion = tiempo_fin - tiempo_inicio
        
        logging.info(f"Proceso ETL completado exitosamente.")
        logging.info(f"Tiempo total de ejecución: {duracion:.2f} segundos")
        print("PROCESO ETL COMPLETADO EXITOSAMENTE")
        sys.exit(0)
    except Exception as e:
        logging.error(f"Error en el proceso ETL: {e}")
        print("ERROR EN EL PROCESO ETL")
        sys.exit(1)
    finally:
        processor.limpiar()

if __name__ == "__main__":
    main()