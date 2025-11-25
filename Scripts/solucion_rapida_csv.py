import pandas as pd
import os

# ===== SOLUCIONES RÁPIDAS PARA TU ERROR =====

def solucion_1_encoding_alternativo(ruta_entrada):
    """
    Solución 1: Probar diferentes encodings
    """
    ruta_archivo = os.path.join(ruta_entrada, 'clientes.csv')
    
    encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-15', 'windows-1252']
    
    for encoding in encodings:
        try:
            print(f"Intentando con encoding: {encoding}")
            cliente_df = pd.read_csv(ruta_archivo, encoding=encoding)
            print(f"✅ ¡Funcionó con {encoding}!")
            return cliente_df
        except Exception as e:
            print(f"❌ {encoding}: {e}")
            continue
    
    raise Exception("Ningún encoding funcionó")

def solucion_2_parametros_adicionales(ruta_entrada):
    """
    Solución 2: Agregar parámetros para manejar errores
    """
    ruta_archivo = os.path.join(ruta_entrada, 'clientes.csv')
    
    try:
        cliente_df = pd.read_csv(
            ruta_archivo, 
            encoding='iso-8859-1',
            error_bad_lines=False,  # Ignorar líneas problemáticas
            warn_bad_lines=True,
            on_bad_lines='skip'
        )
        print("✅ ¡Funcionó con parámetros adicionales!")
        return cliente_df
    except Exception as e:
        print(f"❌ Error: {e}")
        raise

def solucion_3_engine_python(ruta_entrada):
    """
    Solución 3: Usar engine='python'
    """
    ruta_archivo = os.path.join(ruta_entrada, 'clientes.csv')
    
    try:
        cliente_df = pd.read_csv(
            ruta_archivo, 
            encoding='iso-8859-1',
            engine='python'
        )
        print("✅ ¡Funcionó con engine='python'!")
        return cliente_df
    except Exception as e:
        print(f"❌ Error: {e}")
        raise

def solucion_4_encoding_utf8(ruta_entrada):
    """
    Solución 4: Cambiar a UTF-8
    """
    ruta_archivo = os.path.join(ruta_entrada, 'clientes.csv')
    
    try:
        cliente_df = pd.read_csv(ruta_archivo, encoding='utf-8')
        print("✅ ¡Funcionó con UTF-8!")
        return cliente_df
    except Exception as e:
        print(f"❌ Error: {e}")
        raise

def solucion_5_encoding_utf8_sig(ruta_entrada):
    """
    Solución 5: UTF-8 con BOM
    """
    ruta_archivo = os.path.join(ruta_entrada, 'clientes.csv')
    
    try:
        cliente_df = pd.read_csv(ruta_archivo, encoding='utf-8-sig')
        print("✅ ¡Funcionó con UTF-8-SIG!")
        return cliente_df
    except Exception as e:
        print(f"❌ Error: {e}")
        raise

# ===== FUNCIÓN PRINCIPAL QUE PRUEBA TODAS LAS SOLUCIONES =====

def leer_clientes_csv_robusto(ruta_entrada):
    """
    Función que prueba todas las soluciones automáticamente
    """
    print("🔍 Probando diferentes soluciones para leer clientes.csv...")
    print("="*60)
    
    # Verificar que el archivo existe
    ruta_archivo = os.path.join(ruta_entrada, 'clientes.csv')
    if not os.path.exists(ruta_archivo):
        raise FileNotFoundError(f"El archivo {ruta_archivo} no existe")
    
    print(f"📁 Archivo encontrado: {ruta_archivo}")
    print(f"📊 Tamaño: {os.path.getsize(ruta_archivo)} bytes")
    
    # Probar todas las soluciones
    soluciones = [
        ("Solución 1: Encoding alternativo", solucion_1_encoding_alternativo),
        ("Solución 2: Parámetros adicionales", solucion_2_parametros_adicionales),
        ("Solución 3: Engine Python", solucion_3_engine_python),
        ("Solución 4: UTF-8", solucion_4_encoding_utf8),
        ("Solución 5: UTF-8-SIG", solucion_5_encoding_utf8_sig)
    ]
    
    for nombre, funcion in soluciones:
        try:
            print(f"\n🔄 {nombre}")
            cliente_df = funcion(ruta_entrada)
            print(f"✅ {nombre} - EXITOSA")
            print(f"📊 Dimensiones: {cliente_df.shape}")
            print(f"📋 Columnas: {list(cliente_df.columns)}")
            return cliente_df
        except Exception as e:
            print(f"❌ {nombre} - FALLÓ: {e}")
            continue
    
    raise Exception("Ninguna solución funcionó para leer el archivo")

# ===== CÓDIGO PARA REEMPLAZAR TU LÍNEA PROBLEMÁTICA =====

# REEMPLAZA ESTA LÍNEA:
# cliente_df = pd.read_csv(ruta_entrada + 'clientes.csv', encoding='iso-8859-1')

# CON ESTA:
def tu_codigo_corregido(ruta_entrada):
    """
    Tu código corregido
    """
    try:
        # Opción 1: Usar la función robusta (recomendado)
        cliente_df = leer_clientes_csv_robusto(ruta_entrada)
        
        # Opción 2: Solución directa (si sabes que funciona)
        # cliente_df = pd.read_csv(os.path.join(ruta_entrada, 'clientes.csv'), encoding='utf-8')
        
        # Opción 3: Con manejo de errores
        # cliente_df = pd.read_csv(
        #     os.path.join(ruta_entrada, 'clientes.csv'), 
        #     encoding='iso-8859-1',
        #     error_bad_lines=False,
        #     on_bad_lines='skip'
        # )
        
        return cliente_df
        
    except Exception as e:
        print(f"Error leyendo clientes.csv: {e}")
        raise

# ===== EJEMPLO DE USO =====

if __name__ == "__main__":
    # Ejemplo de uso
    ruta_entrada = "Data/"
    
    try:
        cliente_df = tu_codigo_corregido(ruta_entrada)
        print("\n🎉 ¡Archivo leído exitosamente!")
        print(f"📊 Total de filas: {len(cliente_df)}")
        print(f"📋 Total de columnas: {len(cliente_df.columns)}")
        
        print("\n📋 Primeras 3 filas:")
        print(cliente_df.head(3))
        
    except Exception as e:
        print(f"\n❌ Error final: {e}")
        print("\n💡 Sugerencias:")
        print("1. Verifica que el archivo existe en la ruta correcta")
        print("2. Verifica que el archivo no esté corrupto")
        print("3. Intenta abrir el archivo en un editor de texto para ver si tiene caracteres extraños")
        print("4. Considera convertir el archivo a UTF-8 usando un editor como Notepad++") 