import psycopg2
import pandas as pd
import os
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError


#return f'postgresql://{user}:{password}@{host}:{port}/{db_name}'


def conectar_bd():
    try:
        conn = psycopg2.connect(
            db_name = os.environ.get('DB_USER_pg'),
            user=os.environ.get('DB_USER_pg'),
            password = os.environ.get('DB_PASSWORD_pg'),
            host = os.environ.get('DB_HOST_pg'),
            port = os.environ.get('DB_PORT_pg', 5432)
        )
        return conn
    except Exception as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None

def insertar_datos_desde_carpeta(carpeta):
    conn = conectar_bd()
    if not conn:
        return
    
    cursor = conn.cursor()
    
    
    try:
        for archivo in os.listdir(carpeta):
            if archivo.endswith("_df.csv"):
                tabla = archivo.replace("_df.csv", "")
                archivo_csv = os.path.join(carpeta, archivo)
                
                # Verificar si la tabla tiene datos
                cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
                count = cursor.fetchone()[0]
                
                if count > 0:
                    print(f"La tabla {tabla} tiene datos, se procederá a vaciarla.")
                    cursor.execute(f"DELETE FROM {tabla}")
                    conn.commit()
                
                # Cargar datos del CSV
                df = pd.read_csv(archivo_csv)
                
                # Insertar datos fila por fila
                for _, row in df.iterrows():
                    valores = tuple(row)
                    columnas = ', '.join(df.columns)
                    placeholders = ', '.join(['%s'] * len(row))
                    query = f"INSERT INTO {tabla} ({columnas}) VALUES ({placeholders})"
                    cursor.execute(query, valores)
                
                conn.commit()
                print(f"Datos insertados correctamente en la tabla {tabla}.")
    except Exception as e:
        print(f"Error al insertar datos: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

# Ejemplo de uso
insertar_datos_desde_carpeta("C:/Users/Administrator/Documents/comisiones/prueba")