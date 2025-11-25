import pandas as pd
import os
import numpy as np
import re
from datetime import datetime
import argparse
import logging

# Configurar el logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def reparar_csv(input_path, output_path):
    """
    Corrige un archivo CSV para que todas las líneas tengan el mismo número de campos que el encabezado.
    """
    with open(input_path, 'r', encoding='utf-8') as infile:
        lineas = infile.readlines()
    
    if not lineas:
        raise ValueError("El archivo está vacío")
    
    # Obtener el número de campos del encabezado
    encabezado = lineas[0].strip()
    num_campos_esperado = len(encabezado.split(','))
    
    lineas_corregidas = [encabezado]  # Mantener el encabezado original
    lineas_corregidas_count = 0
    
    for i, linea in enumerate(lineas[1:], 1):  # Empezar desde la segunda línea
        linea = linea.strip()
        if not linea:
            continue
            
        campos = linea.split(',')
        
        # Ajustar el número de campos
        if len(campos) > num_campos_esperado:
            campos = campos[:num_campos_esperado]
            lineas_corregidas_count += 1
        elif len(campos) < num_campos_esperado:
            campos.extend([''] * (num_campos_esperado - len(campos)))
            lineas_corregidas_count += 1
        
        lineas_corregidas.append(','.join(campos))
    
    # Escribir el archivo corregido
    with open(output_path, 'w', encoding='utf-8') as outfile:
        outfile.write('\n'.join(lineas_corregidas))
    
    logging.info(f"Líneas corregidas: {lineas_corregidas_count} de {len(lineas)-1} líneas de datos")

def validar_csv_corregido(file_path):
    """Valida que el archivo reparado tenga el formato correcto"""
    with open(file_path, 'r', encoding='utf-8') as f:
        lineas = f.readlines()
    
    if not lineas:
        raise ValueError("El archivo está vacío")
    
    encabezado = lineas[0].strip()
    num_campos_esperado = len(encabezado.split(','))
    errores = 0
    
    for i, linea in enumerate(lineas[1:], 1):  # Empezar desde la segunda línea
        linea = linea.strip()
        if not linea:
            continue
        
        campos = linea.split(',')
        if len(campos) != num_campos_esperado:
            logging.warning(f"Error en línea {i+1}: Tiene {len(campos)} campos (esperados {num_campos_esperado})")
            errores += 1
    
    if errores == 0:
        logging.info(f"Archivo validado con éxito. Todos los {len(lineas)-1} registros tienen {num_campos_esperado} campos como el encabezado.")
    else:
        logging.warning(f"Advertencia: Se encontraron {errores} líneas con número incorrecto de campos.")

def preprocesar_archivos(ruta_entrada, ruta_salida):
    """Preprocesa los archivos CSV antes del ETL"""
    try:
        # Procesar el archivo mayores.csv
        archivo_origen = os.path.join(ruta_entrada, 'mayores.csv')
        archivo_temp = os.path.join(ruta_salida, 'mayores_reparado.csv')
        
        if os.path.exists(archivo_origen):
            logging.info("Preprocesando archivo mayores.csv...")
            reparar_csv(archivo_origen, archivo_temp)
            validar_csv_corregido(archivo_temp)
            
            # Devolver la ruta del archivo reparado
            return archivo_temp
        
        return archivo_origen
        
    except Exception as e:
        logging.error(f"Error durante el preprocesamiento: {e}")
        raise

def save_dataframe(df, filename, folder):
    """Guarda el DataFrame en un archivo CSV"""
    try:
        os.makedirs(folder, exist_ok=True)
        output_path = os.path.join(folder, f"{filename}.csv")
        df.to_csv(output_path, index=False, encoding='utf-8')
        logging.info(f"Datos guardados en {output_path}")
    except Exception as e:
        logging.error(f"Error al guardar el DataFrame {filename}: {e}")
        raise

def run_etl(fecha_inicio, fecha_fin, periodo, ruta_entrada, ruta_salida):
    try:
        # Paso 1: Preprocesamiento de archivos
        archivo_mayores = preprocesar_archivos(ruta_entrada, ruta_salida)
        
        # Paso 2: Procesamiento ETL normal
        logging.info("Leyendo archivos preprocesados...")
        
        # Leer archivos asegurando el tipo correcto para la columna 'codigo'
        mayores_df = pd.read_csv(archivo_mayores, sep=',', encoding='utf-8', dtype={'codigo': str})
        cuentas_df = pd.read_csv(
            os.path.join(ruta_entrada, 'cuentas.csv'), 
            sep=';', 
            encoding='iso-8859-1',
            dtype={'codigo': str}  # Asegurar el mismo tipo que en mayores_df
        )

        # Limpieza adicional de la columna codigo por si hay espacios
        mayores_df['codigo'] = mayores_df['codigo'].str.strip()
        cuentas_df['codigo'] = cuentas_df['codigo'].str.strip()

        # Verificar tipos de datos antes del merge
        logging.info(f"Tipo de 'codigo' en mayores_df: {mayores_df['codigo'].dtype}")
        logging.info(f"Tipo de 'codigo' en cuentas_df: {cuentas_df['codigo'].dtype}")

        # Transformaciones
        mayores_df['fecha'] = pd.to_datetime(mayores_df['fecha'], format='%d/%m/%Y', errors='coerce').dt.strftime('%d-%m-%Y')
        mayores_df['monto'] = np.where(mayores_df['tipo'] == 1, mayores_df['importe'], -mayores_df['importe'])

        # Consolidación con la tabla cuentas - con verificación adicional
        try:
            mayores_cuentas_df = pd.merge(
                mayores_df, 
                cuentas_df[['codigo', 'nombre', 'subrubro7', 'subrubro8']], 
                on='codigo', 
                how='left',
                validate='many_to_one'  # Verificar relación de merge
            )
            logging.info("Merge realizado exitosamente")
        except Exception as merge_error:
            logging.error(f"Error en el merge: {merge_error}")
            # Mostrar valores problemáticos
            valores_unicos_mayores = mayores_df['codigo'].unique()[:10]
            valores_unicos_cuentas = cuentas_df['codigo'].unique()[:10]
            logging.info(f"Valores únicos en mayores_df: {valores_unicos_mayores}")
            logging.info(f"Valores únicos en cuentas_df: {valores_unicos_cuentas}")
            raise

        # Guardar resultados
        logging.info("Guardando DataFrames procesados...")
        save_dataframe(mayores_cuentas_df, 'mayores_cuentas', ruta_salida)

        logging.info("Proceso ETL completado con éxito")

    except Exception as e:
        logging.error(f"Error durante el proceso ETL: {e}")
        raise

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Ejecutar el proceso ETL con preprocesamiento.')
    parser.add_argument('fecha_inicio', type=str, help='Fecha de inicio en formato DD-MM-YYYY')
    parser.add_argument('fecha_fin', type=str, help='Fecha de fin en formato DD-MM-YYYY')
    parser.add_argument('periodo', type=str, help='Período en formato MMYYYY')
    parser.add_argument('ruta_entrada', type=str, help='Ruta de entrada')
    parser.add_argument('ruta_salida', type=str, help='Ruta de salida')

    args = parser.parse_args()
    run_etl(args.fecha_inicio, args.fecha_fin, args.periodo, args.ruta_entrada, args.ruta_salida)