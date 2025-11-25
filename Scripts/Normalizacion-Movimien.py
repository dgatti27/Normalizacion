import pandas as pd
#from extractor import DataExtractor, DateTimeTransformer
#from transform import CalculadoraVentas
#from loader import DataLoader
import os
import numpy as np
import numpy as array
from datetime import datetime, timedelta
#from pandasgui import show
import argparse
from tkinter import messagebox, Tk  # Para la ventana emergente
import logging  # Importar el módulo logging

# Configurar el logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def save_dataframe(df, filename, folder):
    """
    Guarda el DataFrame en un archivo CSV en la carpeta especificada.
    """
    try:
        os.makedirs(folder, exist_ok=True)
        output_path = os.path.join(folder, f"{filename}.csv")
        df.to_csv(output_path, index=False)
        logging.info(f"Datos guardados en {output_path}")
    except Exception as e:
        logging.error(f"Error al guardar el DataFrame {filename}: {e}")
        raise

#Esta función desarrolla las fórmulas con cáluclos requeridos adicionales a los datos originales de la tabla movimien
#Son dotos necesarios para el análisis de la información
def aplicar_formulas_excel_a_dataframe(df_original):
    """
    Aplica las fórmulas traducidas de Excel al DataFrame movimien_stock_cliente_df
    Crea nuevas columnas basadas en las fórmulas de las columnas AH-AU
    
    Args:
        df (pd.DataFrame): DataFrame original (movimien_stock_cliente_df)
        
    Returns:
        pd.DataFrame: DataFrame con las nuevas columnas calculadas
    """
    try:
        # Crear una copia para no modificar el original
        df = df_original.copy()
        
        logging.info("Iniciando aplicación de fórmulas Excel traducidas a Python")
        
        # Columnas calculadas
        # KILOS
        
        df['uni_medida'] = pd.to_numeric(df['uni_medida'], errors='coerce')
        df['uni_medida'] = df['uni_medida'].replace('', np.nan).fillna(0)
        df['KILOS'] = np.where(df['uni_medida'] == 1,
                            np.where(df['formulario'].isin(['NOTA DE CREDITO A', 'NOTA DE CREDITO B', 'DEVOLUCION A', 'DEVOLUCION B']),
                                    -df['cantidad'] * df['peso_metro'],
                                    df['cantidad'] * df['peso_metro']),
                            0)
        # LITROS
        df['LITROS'] = np.where(df['formulario'].isin(['NOTA DE CREDITO A', 'NOTA DE CREDITO B', 'DEVOLUCION A', 'DEVOLUCION B']),
                            -df['cantidad'] * df['peso_metro'],
                            df['cantidad'] * df['peso_metro']) - df['KILOS']
        
        
        # UNIDADES
        def calculate_unidades(row):
            if row['uni_medida'] == '01':
                return 0
            elif row['tipo'] == 2:
                if row['LITROS'] == 0:
                    if row['codigo'] in [999999999999999, 8888, 99, 9999, 9997, 98]:
                        return 0
                    else:
                        return -row['cantidad']
                else:
                    return 0
            else:
                if row['LITROS'] == 0:
                    if row['codigo'] in [999999999999999, 8888, 99, 9999, 9997, 98]:
                        return 0
                    else:
                        return row['cantidad']
                else:
                    return 0
        
        df['UNIDADES'] = df.apply(calculate_unidades, axis=1)
        
        # LITROS/UNIDADES/KILOS
        df['LITROS/UNIDADES/KILOS'] = np.where(df['LITROS'] != 0, 'LITROS',
                                            np.where(df['KILOS'] != 0, 'KILOS', 'UNIDADES'))
        
        # FACT BRUTA
        def calculate_fact_bruta(row):
            if row['CANAL'] == 'DIGITAL':
                if row['pre_lista'] == 0:
                    return 0
                else:
                    return row['precio'] * row['cantidad'] if row['tipo'] == 1 else -row['precio'] * row['cantidad']
            elif row['CANAL'] == 'MAYORISTA':
                if row['pre_lista'] == 0:
                    return 0
                else:
                    return row['precio'] * row['cantidad'] if row['tipo'] == 1 else -row['precio'] * row['cantidad']
            else:
                if row['pre_lista'] == 0:
                    return 0
                else:
                    return row['precio'] * row['cantidad'] if row['tipo'] == 1 else -row['precio'] * row['cantidad']
        
        df['FACT BRUTA'] = df.apply(calculate_fact_bruta, axis=1)
        
        # NC/ND
        def calculate_nc_nd(row):
            if row['FACT BRUTA'] == 0:
                if row['formulario'] in ['NOTA DE DEBITO A', 'NOTA DE DEBITO B']:
                    return row['cantidad'] * row['precio']
                elif row['codigo'] in [9997, 98]:
                    return row['cantidad'] * row['precio']
                else:
                    return -row['cantidad'] * row['precio']
            else:
                return 0
        
        df['NC/ND'] = df.apply(calculate_nc_nd, axis=1)

                # DTO $
        df['DTO $'] = -(df['FACT BRUTA'] + df['NC/ND']) * (df['dto'] / 100)

                # FACT CONTABLE
        df['FACT CONTABLE'] = df['FACT BRUTA'] + df['DTO $']
        
        # BON $
        df['BON $'] = np.where(df['FACT BRUTA'] == 0,
                            -df['NC/ND'] * (df['bonifica'] / 100),
                            -df['FACT CONTABLE'] * (df['bonifica'] / 100))
        
        
        # RECARGO $
        df['RECARGO $'] = (df['FACT BRUTA'] + df['BON $'] + df['DTO $']) * (df['recargo'] / 100)
        
        
        # FACT NETA
        df['FACT NETA'] = df['NC/ND'] + df['DTO $'] + df['BON $'] + df['FACT BRUTA'] + df['RECARGO $']
        
        # FACT C IVA
        df['FACT C IVA'] = (df['FACT NETA']) * (1 + (df['porce_iva'] / 100))
        
        # CMV
        df['CMV'] = -np.where(df['formulario'].isin(['NOTA DE CREDITO A', 'NOTA DE CREDITO B', 'DEVOLUCION A', 'DEVOLUCION B']),
                            -df['costo'] * df['cantidad'],
                            df['costo'] * df['cantidad'])
        
        # CMV %
        df['CMV %'] = np.where(df['FACT CONTABLE'] != 0, (df['CMV'] / df['FACT CONTABLE'])*100, 0)
        
        # volumen facturado
        df['volumen facturado'] = df['LITROS'] + df['KILOS'] + df['UNIDADES']
        
        # DTO + BON + REC
        df['DTO + BON + REC'] = df['bonifica'] + df['dto'] + df['recargo']
        
        logging.info(f"Proceso completado. DataFrame final: {df.shape}")
        
        return df
        
    except Exception as e:
        logging.error(f"Error aplicando fórmulas Excel: {e}")
        raise


def run_etl(fecha_inicio, fecha_fin, periodo, ruta_entrada, ruta_salida):
    #loader = DataLoader()
    try:
        '''logging.info("Iniciando el proceso ETL...")
        extractor = DataExtractor()
        
        # Usar las variables dinámicas
        logging.info(f"Fecha inicio: {fecha_inicio}, Fecha fin: {fecha_fin}, Periodo: {periodo}")
        chunk_size = 100000  # Ajustable según memoria disponible
        
        #Hace la exstracciòn de los datos desde la base de datos
        logging.info("Extrayendo datos prefiltrados por fechas vendedores...")
        movimien_original_df = extractor.get_movimien(fecha_inicio, fecha_fin)
        vendedor_df = extractor.get_vendedor()
        dlistapr_df = extractor.get_dlistapr()
        stock_df = extractor.get_stock()
        reemsuc_df = extractor.get_reemsuc()
        objxvend_df = extractor.get_objxvend()
        comi_esp_df= extractor.get_comi_esp(periodo)  '''

        #Se leen las DataFrames que tienen origen en las tablas de la base de datos que a su vez tienen origen en Presea
        #Previo paso por el ETL de estandarización.
        movimien_original_df = pd.read_csv(ruta_entrada + 'movimien.csv')
        stock_df = pd.read_csv(ruta_entrada + 'stock.csv')
        cliente_df = pd.read_csv(ruta_entrada + 'clientes.csv')
        une_df = pd.read_csv(ruta_entrada + 'datos_une.csv')
        canal_df = pd.read_csv(ruta_entrada + 'datos_canal.csv')
        sucursal_df = pd.read_csv(ruta_entrada + 'datos_sucursal.csv')


                
        #       ----        PRE-FILTROS A DFs PRIMARIOS - Son filtros que permiten excluir la informaciòn que no se incluye en el càlculo de comisones  ----
        # Y Merges que consolidan la informaciòn de diferentes tablas origenes en un solo DF
        
        # Asegurarse de que los tipos de datos sean compatibles antes de aplicar los filtros

        # Convertir 'codigocomp' a str antes de aplicar el filtro
        movimien_original_df['empresa'] = movimien_original_df['empresa'].astype(str).str.strip()  # Convertir empresa a str también
        
        #movimien_original_df['empresa'] = movimien_original_df['empresa'].replace(75, 71)

        movimien_df = movimien_original_df[
            #(movimien_original_df['codigocomp'].isin(['3', '10', '11', '48'])) &
            #(movimien_original_df['anulada'] == 'F') &  # Sin cambios
            (~movimien_original_df['empresa'].isin(['701','702','703']))  # Comparar con strings
        ]
        

        # Sin cambios necesarios en stock_df y cliente_df
        #stock_df = stock_df[stock_df['codigo'].notna()]
        #cliente_df = cliente_df[cliente_df['codigo'].notna()]

         
        #      ----        Genera las copias de los DFs primerios y Pre-Filtrados como CSV     ----
                
        logging.info("Guardando DataFrames crudos prefiltrados...")
        save_dataframe(movimien_df, 'movimien_prefiltrado', ruta_salida)
        save_dataframe(cliente_df, 'cliente', ruta_salida)
        save_dataframe(stock_df, 'stock', ruta_salida)
        save_dataframe(une_df, 'une', ruta_salida)
        save_dataframe(canal_df, 'canal', ruta_salida)
        save_dataframe(sucursal_df, 'sucursal', ruta_salida)

        # generamos un id único en cada df que permite optimizar el merge
        #movimien_df['id'] = movimien_df['listapre'].astype(str) + movimien_df['codigo'].astype(str) + movimien_df['ver_lista'].astype(str)
        
        logging.info("Uniendo tablas...")


        #Se hace merge con tablas adicionales para completar la información de la movimien
        #               ---------       MERGE (1)       ---------
        
        # Unión movimien y stock en base a 'codigo' - Lista de precios
        if 'codigo' in movimien_df.columns and 'codigo' in stock_df.columns:
            movimien_df['codigo'] = movimien_df['codigo'].astype(str)
            stock_df['codigo'] = stock_df['codigo'].astype(str)
            movimien_stock_df = pd.merge(movimien_df, stock_df, on='codigo', how='left')
            save_dataframe(movimien_stock_df, 'movimien_stock', ruta_salida)
            logging.info("Unión de movimien y stock  completada.")
        else:
            logging.error("Falta el campo 'stock' en una de las tablas necesarias para la unión.")

        #renombrar columna código para evitar errores de nombres
        movimien_stock_df.rename(columns={'cuenta': 'cuenta_pr'}, inplace=True)

        save_dataframe(movimien_stock_df, 'movimien_stock', ruta_salida)
        
        
        #               ---------       MERGE (2)       ---------

        # Unión con cliente en base a 'cliente' y 'codigo'
        if 'cliente' in movimien_stock_df.columns and 'codigo' in cliente_df.columns:
            movimien_stock_df['cliente'] = movimien_stock_df['cliente'].astype(str)
            cliente_df['codigo'] = cliente_df['codigo'].astype(str)
            movimien_stock_cliente_df = pd.merge(movimien_stock_df, cliente_df, left_on='cliente', right_on='codigo', how='left') #cambio de left a inner porque el merge me estaba trayendo registros de movimien de vendedores que debieran haber sido filtrados
            #save_dataframe(movimien_stock_cliente_df, 'movimien_stock_cliente', ruta_salida)
            logging.info("Unión completada.")
        else:
            logging.warning("Advertencia: No se encontraron columnas necesarias para unir con vendedor.")

        # Eliminar sufijo '_x' de los nombres de las columnas
        movimien_stock_cliente_df.columns = [col[:-2] if col.endswith('_x') else col for col in movimien_stock_cliente_df.columns]

        save_dataframe(movimien_stock_cliente_df, 'movimien_stock_cliente', ruta_salida)

        #Se conservan los campos requeridos
        campos_a_conservar = ['fecha', 'formulario', 'nnumero', 'codigo', 'detalle', 'cantidad', 
              'peso_metro', 'mts_unidad', 'uni_medida', 'precio', 'iva', 'pre_lista', 
              'tipo', 'bonifica', 'dto', 'recargo', 'porce_iva', 'comision', 'costo', 
              'lista', 'operacion', 'condicion', 'precio_iva', 'listapre', 'rubro', 
              'marca_uni', 'cliente', 'nombre', 'provincia', 'empresa', 
              'vendedor', 'cuenta_pr'] #rubro_a, rubro_b
        
        # Aplicar el filtro
        movimien_stock_cliente_df = movimien_stock_cliente_df[campos_a_conservar]


        #reemplaza empresa a 0 cuando vendedor es 133
        if 'vendedor' in movimien_stock_cliente_df.columns and 'empresa' in movimien_stock_cliente_df.columns:
            movimien_stock_cliente_df.loc[movimien_stock_cliente_df['vendedor'] == 133, 'empresa'] = 0

        # Ensure all relevant columns are strings before filtering

        if not isinstance(movimien_stock_cliente_df, pd.DataFrame):
            movimien_stock_cliente_df = pd.DataFrame(movimien_stock_cliente_df)


        #cols = ['detalle', 'rubro', 'formulario']
        #for col in cols:
        #    movimien_stock_cliente_df[col] = movimien_stock_cliente_df[col].astype(str).str.upper().str.strip()

        #movimien_stock_cliente_df['cuenta'] = pd.to_numeric(movimien_stock_cliente_df['cuenta'], errors='coerce')

        # Lista de cuentas válidas como números
        cuentas_validas = [
                            0, 51110101, 51110102, 51110103, 51110104, 51110105,
                            51110106, 51110107, 51110108, 51110109, 51110110,
                            51110111, 51110112, 51110113, 51110114, 51110115
                        ]

        save_dataframe(movimien_stock_cliente_df, 'movimien_stock_cliente_4', ruta_salida)

        #Filtros específicos indicados por Tulio
        movimien_stock_cliente_df.rename(columns={'cuenta_pr': 'cuenta'}, inplace=True)
        movimien_stock_cliente_filtrado_df = movimien_stock_cliente_df[
            ~movimien_stock_cliente_df['detalle'].str.contains('AMOBLAMIENTO A MEDIDA', case=False, na=False) &
            ~movimien_stock_cliente_df['rubro'].str.contains('NO ES PRODUCTO|CLUB UNIVERSO', case=False, na=False) &
            ~movimien_stock_cliente_df['formulario'].str.contains('CH/RECHAZADO|ANL. REMITO|REMITO', case=False, na=False) &
            movimien_stock_cliente_df['cuenta'].isin(cuentas_validas) &
            ~movimien_stock_cliente_df['empresa'].isin(['801','9801']) &
            ~movimien_stock_cliente_df['codigo'].str.contains('1600057')
        ]

        movimien_stock_cliente_filtrado_df['empresa'] = movimien_stock_cliente_filtrado_df['empresa'].astype(int)



        save_dataframe(movimien_stock_cliente_filtrado_df, 'movimien_stock_cliente_filtrado', ruta_salida)

        #Merge con UNE

        '''une_df['sucursal'] = une_df['sucursal'].astype(str).str.strip()'''

        # También normalizar el campo 'empresa' del otro DF para que coincidan
        #movimien_stock_cliente_filtrado_df['empresa'] = movimien_stock_cliente_filtrado_df['empresa'].astype(str).str.strip().zfill(3)

        #movimien_stock_cliente_filtrado_df.columns = [col[:-2] if col.endswith('_x') else col for col in movimien_stock_cliente_filtrado_df.columns]
        '''
        movimien_stock_cliente_une_df = pd.merge(movimien_stock_cliente_filtrado_df, une_df, left_on='empresa', right_on='sucursal', how='left')

        movimien_stock_cliente_une_df.rename(columns={'descripcion': 'empresa_descripcion'}, inplace=True)

        movimien_stock_cliente_une_df.drop(columns=['sucursal'], inplace=True)'''

        #Ahora lo que se hace es agregar información de Sucursales, Canales de ventas y Unidades de negocios. 
        # Crear diccionarios para los mapeos
        sucursal_map = dict(zip(sucursal_df['sucursal'], sucursal_df['nom_suc']))
        une_map = dict(zip(une_df['EMPRESA'], une_df['UNE']))
        canal_map = dict(zip(canal_df['UNE'], canal_df['CANAL']))

        # Función para obtener la sucursal (réplica exacta de la fórmula Excel)
        def get_sucursal(empresa, sucursal_map):
            """Réplica exacta de la fórmula Excel para Sucursal"""
            try:
                if pd.isna(empresa):
                    return "VALOR_NULO"
                empresa = int(empresa)
                if empresa == 0:
                    return "EMPRESA 0"
                elif 0 < empresa < 224:
                    return sucursal_map.get(empresa, "PRUEBA")
                return "PRUEBA"
            except:
                return "PRUEBA"

        # Función para obtener la UNE (réplica exacta de la fórmula Excel)
        def get_une(row, une_map):
            """
            Réplica exacta de la fórmula Excel para UNE
            Ahora considera el vendedor cuando empresa=0 y el rubro_b para franquicias
            """
            try:
                empresa = row['empresa']
                vendedor = row['vendedor']
                rubro_b = row['rubro']
                
                        # Primero intenta el VLOOKUP normal si empresa > 0
                if pd.notna(empresa) and int(empresa) > 0:
                    try:
                        return une_map[int(empresa)]
                    except KeyError:
                        pass  # Continuamos con otras condiciones
                
                # Condiciones basadas en vendedor (cuando empresa=0)
                if empresa == 0:
                    if pd.notna(vendedor):
                        vendedor = int(vendedor)
                        if vendedor == 54:
                            return "MARKETPLACE"
                        elif vendedor == 209:
                            return "ONCITY"
                        elif vendedor == 211:
                            return "MEGATONE"
                        elif vendedor == 212:
                            return "MOSCONI"
                        elif vendedor == 213:
                            return "CARREFOUR"
                        elif vendedor == 214:
                            return "FRAVEGA"
                        elif vendedor == 133:
                            return "ECOMMERCE"
                        elif vendedor == 197:
                            return "VETEL"
                        elif vendedor == 167:
                            return "SPAZEN"
                        # Condiciones basadas en rubro_b para franquicias
                if isinstance(rubro_b, str):
                        rubro_upper = rubro_b.upper()
                        if "FRANQUICIA MEGA" in rubro_upper:
                            return "FRANQUICIAS"
                        elif "FRANQUICIA URBANEJA" in rubro_upper:
                            return "FRANQUICIAS"
                        elif "FRANQUICIA NICUESA" in rubro_upper:
                            return "FRANQUICIAS"
                        elif "FRANQUICIA" in rubro_upper:
                            return "FRANQUICIAS"
                            
                return "VENDEDORES"
            except Exception as e:
                # Solo para debugging - muestra el error y la fila problemática
                print(f"Error procesando fila: {row.to_dict()} - Error: {str(e)}")
                raise  # Re-lanza el error para que se detenga el proceso

        # Aplicar las funciones al DataFrame mov
        if not isinstance(movimien_stock_cliente_filtrado_df, pd.DataFrame):
            movimien_stock_cliente_filtrado_df = pd.DataFrame(movimien_stock_cliente_filtrado_df)

        # Asegúrate de que canal_map es un diccionario
        if isinstance(canal_map, pd.DataFrame):
            canal_map = dict(zip(canal_map['UNE'], canal_map['CANAL']))

        movimien_stock_cliente_filtrado_df['SUCURSAL'] = movimien_stock_cliente_filtrado_df['empresa'].apply(lambda x: get_sucursal(x, sucursal_map))
        movimien_stock_cliente_filtrado_df['UNE'] = movimien_stock_cliente_filtrado_df.apply(lambda row: get_une(row, une_map), axis=1)
        movimien_stock_cliente_filtrado_df['CANAL'] = movimien_stock_cliente_filtrado_df['UNE'].map(canal_map)

        # Manejar casos especiales donde el CANAL no está en el mapeo original
        movimien_stock_cliente_filtrado_df.loc[movimien_stock_cliente_filtrado_df['UNE'] == 'SPAZEN', 'CANAL'] = 'SPAZEN'
            
    #       ----        Hasta Aca la formacion de DFs       ---
    
        
    # --- Aplicar los campos calculados

        movimien_stock_cliente_calculado_df = aplicar_formulas_excel_a_dataframe(movimien_stock_cliente_filtrado_df)

        save_dataframe(movimien_stock_cliente_calculado_df, 'movimien_stock_cliente_calculado', ruta_salida)

        print(movimien_stock_cliente_calculado_df.head())



    except Exception as e:
        logging.error(f"Error durante el proceso ETL: {e}")
        raise

if __name__ == '__main__':
    # Configurar el parser de argumentos
    parser = argparse.ArgumentParser(description='Ejecutar el proceso ETL con parámetros dinámicos.')
    parser.add_argument('fecha_inicio', type=str, help='Fecha de inicio en formato DD-MM-YYYY')
    parser.add_argument('fecha_fin', type=str, help='Fecha de fin en formato DD-MM-YYYY')
    parser.add_argument('periodo', type=str, help='Período en formato MMYYYY')
    parser.add_argument('ruta_entrada', type=str, help='Ruta de entrada')
    parser.add_argument('ruta_salida', type=str, help='Ruta de salida')

    # Obtener los argumentos
    args = parser.parse_args()

    # Ejecutar el ETL con los argumentos
    run_etl(args.fecha_inicio, args.fecha_fin, args.periodo, args.ruta_entrada, args.ruta_salida)