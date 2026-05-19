import pandas as pd
import numpy as np
import os
import re

def regularizar_cuenta(row):
    if pd.isna(row['nroCuenta']):
        return ""
    return str(row['nroCuenta']).strip()

def read_excel_file(file_path):
    xls = pd.ExcelFile(file_path)
    sheet_name = 'asientos' if 'asientos' in [s.lower() for s in xls.sheet_names] else xls.sheet_names[0]
    data = pd.read_excel(xls, sheet_name)
    
    data['debe'] = data['debe'].fillna(0)
    data['haber'] = data['haber'].fillna(0)
    data['nroCuenta'] = data.apply(regularizar_cuenta, axis=1)
    
    q = len(data)
    consolidado = []
    
    if q == 0:
        return []

    # Group by 'id'
    grouped = data.groupby('id')
    
    for name, group in grouped:
        asiento = {
            'id': name,
            'descAsiento': group['descAsiento'].tolist(),
            'fecha': group['fecha'].tolist(),
            'numCuenta': group['nroCuenta'].tolist(),
            'debe': [np.round(x, 2) for x in group['debe'].tolist()],
            'haber': [np.round(x, 2) for x in group['haber'].tolist()]
        }
        consolidado.append(asiento)
        
    return consolidado

def validate_asientos(consolidado, cuentas_validas=None):
    errors = []
    
    for i, asiento in enumerate(consolidado):
        sum_debe = sum(asiento['debe'])
        sum_haber = sum(asiento['haber'])
        diff = np.round(sum_debe - sum_haber, 2)
        
        asiento_errors = []
        if diff != 0:
            asiento_errors.append(f"Diferencia de {diff}")
            
        if cuentas_validas is not None:
            for cuenta in asiento['numCuenta']:
                if cuenta not in cuentas_validas:
                    asiento_errors.append(f"Cuenta '{cuenta}' no encontrada en el catálogo")
        
        if asiento_errors:
            errors.append({
                'id': asiento['id'],
                'desc': asiento['descAsiento'][0],
                'messages': asiento_errors
            })
            
    return errors

def load_cuentas_contables(file_path):
    try:
        data = pd.read_excel(file_path)
        codes = set(data['Cuenta'].dropna())
        
        return codes
    except Exception as e:
        print(f"Error loading cuentas contables: {e}. File path: {file_path}")
        return set()
