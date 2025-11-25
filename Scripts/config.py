import os

'''
Esta funcion permite conectarse a las bases de datos en pastgresql atraves de variables de entornos
'''
def get_db_url():
    user = os.environ.get('DB_USER_pg')
    password = os.environ.get('DB_PASSWORD_pg')
    host = os.environ.get('DB_HOST_pg')
    port = os.environ.get('DB_PORT_pg', 5432)
    db_name = os.environ.get('DB_NAME_pg', 'master_db')
    
    return f'postgresql://{user}:{password}@{host}:{port}/{db_name}'

def get_db_url_comisiones():
    user = os.environ.get('DB_USER_pg_comisiones')
    password = os.environ.get('DB_PASSWORD_pg')
    host = os.environ.get('DB_HOST_pg')
    port = os.environ.get('DB_PORT_pg', 5432)
    db_name = os.environ.get('DB_NAME_pg_comisiones')
    
    return f'postgresql://{user}:{password}@{host}:{port}/{db_name}'

def get_db_url_logistica():
    user = os.environ.get('DB_USER_pg_logistica')
    password = os.environ.get('DB_PASSWORD_pg')
    host = os.environ.get('DB_HOST_pg')
    port = os.environ.get('DB_PORT_pg', 5432)
    db_name = os.environ.get('DB_NAME_pg_logistica')
    
    return f'postgresql://{user}:{password}@{host}:{port}/{db_name}'
