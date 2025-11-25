import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from config import get_db_url
from config import get_db_url_comisiones
from config import get_db_url_logistica
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))) #toma el loader desde el path padre ../
import logging
from datetime import datetime
from sqlalchemy.sql import text  # Importar text

logging.basicConfig(level=logging.INFO)

class DataLoader:
    def __init__(self):
        self.db_url = get_db_url()
        self.db_url_comisiones = get_db_url_comisiones()
        self.db_url_logistica = get_db_url_logistica()
        self.engine = create_engine(self.db_url)
        self.engine_comisiones = create_engine(self.db_url_comisiones)
        self.engine_logistica = create_engine(self.db_url_logistica)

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

    def save_to_db_comisiones(self, df, table_name, if_exists='replace', dtype=None):
        """
        Guarda el DataFrame en la base de datos.

        :param df: DataFrame a guardar
        :param table_name: Nombre de la tabla en la base de datos
        :param if_exists: Comportamiento cuando la tabla ya existe ('fail', 'replace', 'append')
        :param dtype: Diccionario opcional para mapear columnas a tipos SQLAlchemy
        """
        try:
            with self.engine_comisiones.connect() as connection:
                df.to_sql(table_name, connection, if_exists=if_exists, index=False, dtype=dtype)
                logging.info(f"Datos guardados en la tabla {table_name} con if_exists={if_exists}")
        except SQLAlchemyError as e:
            logging.error(f"Error de SQLAlchemy: {e}")
            raise
        except Exception as e:
            logging.error(f"Otro error ocurrió: {e}")
            raise
        
    def save_to_db_logistica(self, df, table_name, if_exists='replace', dtype=None):
        """
        Guarda el DataFrame en la base de datos.

        :param df: DataFrame a guardar
        :param table_name: Nombre de la tabla en la base de datos
        :param if_exists: Comportamiento cuando la tabla ya existe ('fail', 'replace', 'append')
        :param dtype: Diccionario opcional para mapear columnas a tipos SQLAlchemy
        """
        try:
            with self.engine_logistica.connect() as connection:
                df.to_sql(table_name, connection, if_exists=if_exists, index=False, dtype=dtype)
                logging.info(f"Datos guardados en la tabla {table_name} con if_exists={if_exists}")
        except SQLAlchemyError as e:
            logging.error(f"Error de SQLAlchemy: {e}")
            raise
        except Exception as e:
            logging.error(f"Otro error ocurrió: {e}")
            raise

    def upsert_to_db(self, df, table_name, conflict_columns, update_columns=None, chunk_size=10000):
        """
        Realiza un upsert (inserta o actualiza) de un DataFrame en la base de datos.

        :param df: DataFrame a guardar
        :param table_name: Nombre de la tabla en la base de datos
        :param conflict_columns: Lista de columnas para detectar conflictos
        :param update_columns: Lista de columnas a actualizar en caso de conflicto (si es None, se actualizan todas)
        :param chunk_size: Tamaño del lote para procesar en chunks
        """
        try:
            # Si no se especifican update_columns, se actualizan todas las columnas excepto las de conflicto
            if update_columns is None:
                update_columns = [col for col in df.columns if col not in conflict_columns]

            # Dividir el DataFrame en chunks
            for i in range(0, len(df), chunk_size):
                chunk = df[i:i + chunk_size]
                records = chunk.to_dict(orient='records')
                
                # Generar las columnas dinámicamente
                columns = chunk.columns

                # Construir la cláusula DO UPDATE SET
                update_stmt = ', '.join([f"{col}=EXCLUDED.{col}" for col in update_columns])

                # Construir la consulta SQL para el upsert
                conflict_columns_str = ', '.join(conflict_columns)
                query = text(f"""
                    INSERT INTO {table_name} ({', '.join(columns)}) 
                    VALUES ({', '.join([f':{col}' for col in columns])})
                    ON CONFLICT ({conflict_columns_str}) 
                    DO UPDATE SET {update_stmt};
                """)
                
                # Ejecutar la consulta para cada chunk
                with self.engine.connect() as connection:
                    for record in records:
                        connection.execute(query, record)
                    connection.commit()  # Aplicar los cambios permanentemente
                
                logging.info(f"Chunk {i // chunk_size + 1} upsertado en la tabla {table_name}")
        except SQLAlchemyError as e:
            logging.error(f"Error de SQLAlchemy durante el upsert: {e}")
            raise
        except Exception as e:
            logging.error(f"Otro error ocurrió durante el upsert: {e}")
            raise
        
    def upsert_to_db_comisiones(self, df, table_name, conflict_columns, update_columns=None, chunk_size=10000):
        """
        Realiza un upsert (inserta o actualiza) de un DataFrame en la base de datos.

        :param df: DataFrame a guardar
        :param table_name: Nombre de la tabla en la base de datos
        :param conflict_columns: Lista de columnas para detectar conflictos
        :param update_columns: Lista de columnas a actualizar en caso de conflicto (si es None, se actualizan todas)
        :param chunk_size: Tamaño del lote para procesar en chunks
        """
        try:
            # Si no se especifican update_columns, se actualizan todas las columnas excepto las de conflicto
            if update_columns is None:
                update_columns = [col for col in df.columns if col not in conflict_columns]

            # Dividir el DataFrame en chunks
            for i in range(0, len(df), chunk_size):
                chunk = df[i:i + chunk_size]
                records = chunk.to_dict(orient='records')
                
                # Generar las columnas dinámicamente
                columns = chunk.columns

                # Construir la cláusula DO UPDATE SET
                update_stmt = ', '.join([f"{col}=EXCLUDED.{col}" for col in update_columns])

                # Construir la consulta SQL para el upsert
                conflict_columns_str = ', '.join(conflict_columns)
                query = text(f"""
                    INSERT INTO {table_name} ({', '.join(columns)}) 
                    VALUES ({', '.join([f':{col}' for col in columns])})
                    ON CONFLICT ({conflict_columns_str}) 
                    DO UPDATE SET {update_stmt};
                """)
                
                # Ejecutar la consulta para cada chunk
                with self.engine_comisiones.connect() as connection:
                    for record in records:
                        connection.execute(query, record)
                    connection.commit()  # Aplicar los cambios permanentemente
                
                logging.info(f"Chunk {i // chunk_size + 1} upsertado en la tabla {table_name}")
        except SQLAlchemyError as e:
            logging.error(f"Error de SQLAlchemy durante el upsert: {e}")
            raise
        except Exception as e:
            logging.error(f"Otro error ocurrió durante el upsert: {e}")
            raise
        
    def upsert_to_db_logistica(self, df, table_name, conflict_columns, update_columns=None, chunk_size=10000):
        """
        Realiza un upsert (inserta o actualiza) de un DataFrame en la base de datos.

        :param df: DataFrame a guardar
        :param table_name: Nombre de la tabla en la base de datos
        :param conflict_columns: Lista de columnas para detectar conflictos
        :param update_columns: Lista de columnas a actualizar en caso de conflicto (si es None, se actualizan todas)
        :param chunk_size: Tamaño del lote para procesar en chunks
        """
        try:
            # Si no se especifican update_columns, se actualizan todas las columnas excepto las de conflicto
            if update_columns is None:
                update_columns = [col for col in df.columns if col not in conflict_columns]

            # Dividir el DataFrame en chunks
            for i in range(0, len(df), chunk_size):
                chunk = df[i:i + chunk_size]
                records = chunk.to_dict(orient='records')
                
                # Generar las columnas dinámicamente
                columns = chunk.columns

                # Construir la cláusula DO UPDATE SET
                update_stmt = ', '.join([f"{col}=EXCLUDED.{col}" for col in update_columns])

                # Construir la consulta SQL para el upsert
                conflict_columns_str = ', '.join(conflict_columns)
                query = text(f"""
                    INSERT INTO {table_name} ({', '.join(columns)}) 
                    VALUES ({', '.join([f':{col}' for col in columns])})
                    ON CONFLICT ({conflict_columns_str}) 
                    DO UPDATE SET {update_stmt};
                """)
                
                # Ejecutar la consulta para cada chunk
                with self.engine_logistica.connect() as connection:
                    for record in records:
                        connection.execute(query, record)
                    connection.commit()  # Aplicar los cambios permanentemente
                
                logging.info(f"Chunk {i // chunk_size + 1} upsertado en la tabla {table_name}")
        except SQLAlchemyError as e:
            logging.error(f"Error de SQLAlchemy durante el upsert: {e}")
            raise
        except Exception as e:
            logging.error(f"Otro error ocurrió durante el upsert: {e}")
            raise