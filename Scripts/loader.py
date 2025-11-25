import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from config import get_db_url
import logging
from sqlalchemy import text

logging.basicConfig(level=logging.INFO)

class DataLoader:
    def __init__(self):
        self.db_url = get_db_url()
        self.engine = create_engine(self.db_url)

    def table_exists(self, table_name):
        """
        Verifica si una tabla existe en la base de datos.
        """
        query = f"""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = '{table_name}'
        );
        """
        with self.engine.connect() as connection:
            result = connection.execute(query).scalar()
        return result


    def save_to_db(self, df, table_name, if_exists='replace', dtype=None):
        """
        Guarda el DataFrame en la base de datos.

        :param df: DataFrame a guardar
        :param table_name: Nombre de la tabla en la base de datos
        :param if_exists: Comportamiento cuando la tabla ya existe ('fail', 'replace', 'append')
        :param dtype: Diccionario opcional para mapear columnas a tipos SQLAlchemy
        """
        try:
            with self.engine.connect() as connection:
                df.to_sql(table_name, connection, if_exists=if_exists, index=False, dtype=dtype)
                logging.info(f"Datos guardados en la tabla {table_name} con if_exists={if_exists}")
        except SQLAlchemyError as e:
            logging.error(f"Error de SQLAlchemy: {e}")
            raise
        except Exception as e:
            logging.error(f"Otro error ocurrió: {e}")
            raise
    '''
    def upsert_to_db(self, df, table_name, conflict_column):
        """
        Realiza un upsert (inserta o actualiza) de un DataFrame en la base de datos.

        :param df: DataFrame a guardar
        :param table_name: Nombre de la tabla en la base de datos
        :param conflict_column: Columna(s) para detectar conflictos (clave primaria o única)
        """
        try:
            # Convertir el DataFrame a una lista de diccionarios (para insertar múltiples filas)
            records = df.to_dict(orient='records')
            
            # Generar las columnas dinámicamente
            columns = df.columns
            update_stmt = ', '.join([f"{col}=EXCLUDED.{col}" for col in columns])
            
            # Construir la consulta SQL para el upsert
            query = f"""
            INSERT INTO {table_name} ({', '.join(columns)}) 
            VALUES ({', '.join(['%s' for _ in columns])})
            ON CONFLICT ({conflict_column}) 
            DO UPDATE SET {update_stmt};
            """
            
            # Ejecutar la consulta para cada fila del DataFrame
            with self.engine.connect() as connection:
                for record in records:
                    connection.execute(query, tuple(record.values()))
            
            logging.info(f"Datos upsertados en la tabla {table_name}")
        except SQLAlchemyError as e:
            logging.error(f"Error de SQLAlchemy durante el upsert: {e}")
            raise
        except Exception as e:
            logging.error(f"Otro error ocurrió durante el upsert: {e}")
            raise
    '''



    def upsert_to_db(self, df, table_name, conflict_column):
        """
        Realiza un upsert (inserta o actualiza) de un DataFrame en la base de datos.

        :param df: DataFrame a guardar
        :param table_name: Nombre de la tabla en la base de datos
        :param conflict_column: Nombre de la columna para detectar conflictos (clave primaria o única)
        """
        try:
            # Convertir el DataFrame a una lista de diccionarios
            records = df.to_dict(orient='records')

            # Asegurar que conflict_column es una cadena
            conflict_column = str(conflict_column)

            # Generar dinámicamente los nombres de columna y los placeholders
            columns = df.columns
            column_names = ', '.join(columns)
            column_placeholders = ', '.join([f":{col}" for col in columns])
            update_stmt = ', '.join([f"{col} = EXCLUDED.{col}" for col in columns])

            # Construir la consulta SQL correcta
            query = text(f"""
            INSERT INTO {table_name} ({column_names}) 
            VALUES ({column_placeholders})
            ON CONFLICT ({conflict_column}) 
            DO UPDATE SET {update_stmt};
            """)

            # Ejecutar la consulta en una transacción
            with self.engine.connect() as connection:
                with connection.begin():
                    connection.execute(query, records)

            logging.info(f"Datos upsertados en la tabla {table_name}")

        except SQLAlchemyError as e:
            logging.error(f"Error de SQLAlchemy durante el upsert: {e}")
            raise
        except Exception as e:
            logging.error(f"Otro error ocurrió durante el upsert: {e}")
            raise



