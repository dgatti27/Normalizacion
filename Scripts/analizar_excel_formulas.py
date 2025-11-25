import pandas as pd
import openpyxl
import os

def analizar_formulas_excel():
    """
    Analiza las fórmulas del archivo Excel en las columnas AH a AU
    """
    try:
        # Ruta del archivo
        archivo_excel = "Data/Copia de Movimien con fórmulas - 15-05-2025..xlsx"
        
        # Verificar que el archivo existe
        if not os.path.exists(archivo_excel):
            print(f"Error: No se encontró el archivo {archivo_excel}")
            return
        
        # Cargar el workbook
        wb = openpyxl.load_workbook(archivo_excel, data_only=False)  # data_only=False para obtener fórmulas
        ws = wb['Hoja 1']
        
        print("=== ANÁLISIS DE FÓRMULAS EXCEL ===")
        print(f"Archivo: {archivo_excel}")
        print(f"Hoja: Hoja 1")
        print(f"Dimensiones: {ws.max_row} filas x {ws.max_column} columnas")
        
        # Mapeo de columnas (A=1, B=2, ..., AH=34, AI=35, ..., AU=47)
        columnas_objetivo = {
            'AH': 34, 'AI': 35, 'AJ': 36, 'AK': 37, 'AL': 38, 'AM': 39, 
            'AN': 40, 'AO': 41, 'AP': 42, 'AQ': 43, 'AR': 44, 'AS': 45, 
            'AT': 46, 'AU': 47
        }
        
        print("\n=== FÓRMULAS EN COLUMNAS AH-AU ===")
        
        formulas_encontradas = {}
        
        for col_letra, col_num in columnas_objetivo.items():
            print(f"\n--- Columna {col_letra} (columna {col_num}) ---")
            
            # Obtener el encabezado de la columna
            header_cell = ws.cell(1, col_num)
            header_value = header_cell.value
            header_formula = header_cell.value if header_cell.data_type == 'f' else None
            
            print(f"Encabezado: {header_value}")
            if header_formula:
                print(f"Fórmula del encabezado: {header_formula}")
            
            # Analizar las primeras 10 filas para encontrar fórmulas
            formulas_columna = []
            for row in range(2, min(12, ws.max_row + 1)):  # Empezar desde fila 2 (después del encabezado)
                cell = ws.cell(row, col_num)
                
                if cell.data_type == 'f':  # Si es una fórmula
                    formula = cell.value
                    formulas_columna.append({
                        'fila': row,
                        'formula': formula,
                        'valor': cell.value
                    })
                    print(f"  Fila {row}: {formula}")
            
            if formulas_columna:
                formulas_encontradas[col_letra] = {
                    'encabezado': header_value,
                    'formulas': formulas_columna
                }
            else:
                print("  No se encontraron fórmulas en esta columna")
        
        # También leer como DataFrame para ver la estructura
        print("\n=== ESTRUCTURA DEL DATAFRAME ===")
        try:
            df = pd.read_excel(archivo_excel, sheet_name='Hoja 1')
            print(f"Columnas del DataFrame: {list(df.columns)}")
            print(f"Dimensiones: {df.shape}")
            print("\nPrimeras 3 filas:")
            print(df.head(3))
            
            # Mostrar columnas AH-AU si existen
            columnas_ah_au = []
            for i, col in enumerate(df.columns):
                if 33 <= i <= 46:  # AH=34-1, AU=47-1 (0-indexed)
                    columnas_ah_au.append(col)
            
            if columnas_ah_au:
                print(f"\nColumnas AH-AU encontradas: {columnas_ah_au}")
                print("\nDatos de columnas AH-AU (primeras 3 filas):")
                print(df[columnas_ah_au].head(3))
            
        except Exception as e:
            print(f"Error leyendo como DataFrame: {e}")
        
        return formulas_encontradas
        
    except Exception as e:
        print(f"Error analizando el archivo Excel: {e}")
        return None

if __name__ == "__main__":
    formulas = analizar_formulas_excel() 