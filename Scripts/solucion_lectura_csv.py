import pandas as pd
import os
import chardet
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def detectar_encoding_archivo(ruta_archivo):
    """
    Detecta automáticamente el encoding de un archivo
    """
    try:
        with open(ruta_archivo, 'rb') as f:
            # Leer los primeros 10KB para detectar encoding
            raw_data = f.read(10000)
            resultado = chardet.detect(raw_data)
            encoding_detectado = resultado['encoding']
            confianza = resultado['confidence']
            
            logging.info(f"Encoding detectado: {encoding_detectado} (confianza: {confianza:.2f})")
            return encoding_detectado
    except Exception as e:
        logging.warning(f"Error detectando encoding: {e}")
        return 'utf-8'  # Encoding por defecto

def leer_csv_con_manejo_errores(ruta_archivo, encoding_por_defecto='iso-8859-1'):
    """
    Lee un archivo CSV con manejo robusto de errores de encoding
    """
    # Lista de encodings comunes a probar
    encodings_a_probar = [
        encoding_por_defecto,  # El que estabas usando
        'utf-8',
        'utf-8-sig',  # UTF-8 con BOM
        'latin1',
        'cp1252',
        'iso-8859-1',
        'iso-8859-15',
        'windows-1252'
    ]
    
    # Primero intentar detectar automáticamente
    try:
        encoding_detectado = detectar_encoding_archivo(ruta_archivo)
        if encoding_detectado:
            encodings_a_probar.insert(0, encoding_detectado)
    except:
        pass
    
    # Probar cada encoding
    for encoding in encodings_a_probar:
        try:
            logging.info(f"Intentando leer con encoding: {encoding}")
            
            # Opción 1: Lectura básica
            df = pd.read_csv(ruta_archivo, encoding=encoding)
            logging.info(f"✅ Archivo leído exitosamente con encoding: {encoding}")
            return df
            
        except UnicodeDecodeError as e:
            logging.warning(f"❌ Error de encoding con {encoding}: {e}")
            continue
        except Exception as e:
            logging.warning(f"❌ Otro error con {encoding}: {e}")
            continue
    
    # Si ningún encoding funciona, intentar con parámetros adicionales
    logging.info("Probando con parámetros adicionales...")
    
    for encoding in encodings_a_probar:
        try:
            # Opción 2: Con parámetros adicionales
            df = pd.read_csv(
                ruta_archivo, 
                encoding=encoding,
                error_bad_lines=False,  # Ignorar líneas problemáticas
                warn_bad_lines=True,
                on_bad_lines='skip'
            )
            logging.info(f"✅ Archivo leído con parámetros adicionales usando encoding: {encoding}")
            return df
            
        except Exception as e:
            logging.warning(f"❌ Error con parámetros adicionales y {encoding}: {e}")
            continue
    
    # Si todo falla, intentar con engine='python'
    logging.info("Probando con engine='python'...")
    
    for encoding in encodings_a_probar:
        try:
            # Opción 3: Con engine='python'
            df = pd.read_csv(
                ruta_archivo, 
                encoding=encoding,
                engine='python',
                error_bad_lines=False,
                warn_bad_lines=True
            )
            logging.info(f"✅ Archivo leído con engine='python' usando encoding: {encoding}")
            return df
            
        except Exception as e:
            logging.warning(f"❌ Error con engine='python' y {encoding}: {e}")
            continue
    
    raise ValueError(f"No se pudo leer el archivo {ruta_archivo} con ningún encoding")

def leer_csv_robusto(ruta_archivo, **kwargs):
    """
    Función robusta para leer CSV con múltiples estrategias
    """
    try:
        # Verificar que el archivo existe
        if not os.path.exists(ruta_archivo):
            raise FileNotFoundError(f"El archivo {ruta_archivo} no existe")
        
        # Verificar que el archivo no esté vacío
        if os.path.getsize(ruta_archivo) == 0:
            raise ValueError(f"El archivo {ruta_archivo} está vacío")
        
        logging.info(f"Iniciando lectura del archivo: {ruta_archivo}")
        logging.info(f"Tamaño del archivo: {os.path.getsize(ruta_archivo)} bytes")
        
        # Intentar lectura con manejo de errores
        df = leer_csv_con_manejo_errores(ruta_archivo)
        
        # Aplicar parámetros adicionales si se proporcionan
        if kwargs:
            logging.info(f"Aplicando parámetros adicionales: {kwargs}")
            # Aquí podrías aplicar filtros o transformaciones adicionales
        
        logging.info(f"✅ Archivo leído exitosamente. Dimensiones: {df.shape}")
        return df
        
    except Exception as e:
        logging.error(f"❌ Error fatal leyendo {ruta_archivo}: {e}")
        raise

# Función específica para tu caso
def leer_clientes_csv(ruta_entrada):
    """
    Función específica para leer el archivo clientes.csv
    """
    ruta_completa = os.path.join(ruta_entrada, 'clientes.csv')
    
    try:
        logging.info(f"Leyendo archivo de clientes: {ruta_completa}")
        
        # Usar la función robusta
        cliente_df = leer_csv_robusto(ruta_completa)
        
        logging.info(f"Archivo de clientes leído exitosamente: {cliente_df.shape}")
        return cliente_df
        
    except Exception as e:
        logging.error(f"Error leyendo clientes.csv: {e}")
        raise

# Ejemplo de uso y diagnóstico
def diagnosticar_archivo_csv(ruta_archivo):
    """
    Diagnostica problemas con un archivo CSV
    """
    print(f"=== DIAGNÓSTICO DEL ARCHIVO: {ruta_archivo} ===")
    
    # Verificar existencia
    if not os.path.exists(ruta_archivo):
        print(f"❌ El archivo no existe: {ruta_archivo}")
        return
    
    # Verificar tamaño
    tamaño = os.path.getsize(ruta_archivo)
    print(f"📁 Tamaño del archivo: {tamaño} bytes")
    
    if tamaño == 0:
        print("❌ El archivo está vacío")
        return
    
    # Detectar encoding
    try:
        encoding = detectar_encoding_archivo(ruta_archivo)
        print(f"🔍 Encoding detectado: {encoding}")
    except Exception as e:
        print(f"⚠️ Error detectando encoding: {e}")
    
    # Intentar leer las primeras líneas
    print("\n📖 Intentando leer las primeras líneas...")
    
    encodings_test = ['iso-8859-1', 'utf-8', 'latin1', 'cp1252']
    
    for encoding in encodings_test:
        try:
            with open(ruta_archivo, 'r', encoding=encoding) as f:
                primeras_lineas = [f.readline() for _ in range(3)]
                print(f"✅ {encoding}: {primeras_lineas}")
                break
        except Exception as e:
            print(f"❌ {encoding}: {e}")

# Ejemplo de uso
if __name__ == "__main__":
    # Ejemplo de uso de la función robusta
    try:
        # Reemplaza con tu ruta real
        ruta_entrada = "Data/"
        cliente_df = leer_clientes_csv(ruta_entrada)
        
        print("✅ Archivo leído exitosamente!")
        print(f"Dimensiones: {cliente_df.shape}")
        print(f"Columnas: {list(cliente_df.columns)}")
        print("\nPrimeras 3 filas:")
        print(cliente_df.head(3))
        
    except Exception as e:
        print(f"❌ Error: {e}")
        
        # Diagnosticar el archivo
        ruta_archivo = os.path.join("Data", "clientes.csv")
        diagnosticar_archivo_csv(ruta_archivo) 