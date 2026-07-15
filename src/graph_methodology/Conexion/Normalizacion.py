import pandas as pd
import numpy as np
import re
####################
# MAPEO DSCP -> CoS
####################
DSCP_TO_COS = {
    0   : 0,
    8   : 1,
    10  : 2, 12: 2, 14: 2,
    16  : 3, 18: 3, 20: 3,
    24  : 4, 26: 4, 28: 4,
    32  : 5, 34: 5, 36: 5,
    40  : 5,
    46  : 5,
    48  : 6,
    56  : 6
}

####################
# MAPEO TEXTO -> CoS
####################
TEXT_TO_COS = {
    "BE"        : 0,
    "BESTEFFORT": 0,
    "CS0"       : 0,
    "CS1"       : 1,
    "CS2"       : 2,
    "CS3"       : 3,
    "CS4"       : 4,
    "CS5"       : 5,
    "CS6"       : 6,
    "EF"        : 5,
    "AF11"      : 2,
    "AF12"      : 2,
    "AF13"      : 2,
    "AF21"      : 3,
    "AF22"      : 3,
    "AF23"      : 3,
    "AF31"      : 4,
    "AF32"      : 4,
    "AF33"      : 4,
    "AF41"      : 5,
    "AF42"      : 5,
    "AF43"      : 5
}

####################
# NORMALIZACION
####################
def normalize_qos_to_cos(value):

    # NULL / VACIO -> CoS 0
    #if pd.isna(value):
    #    return 0

    val = str(value).strip().upper()

    if val in ["", "NONE", "NAN", "NULL"]:
        return 0

    # Limpieza de texto
    val_clean = re.sub(r'[^A-Z0-9]', '', val)


    if val_clean in TEXT_TO_COS:
        return TEXT_TO_COS[val_clean]

    # HEXADECIMAL
    if val.startswith("0X"):

        try:
            tos = int(val, 16)
            dscp = tos >> 2
            return DSCP_TO_COS.get(dscp, 0)

        except:
            return 0

    # Datos en numeros
    numbers = re.findall(r'\d+', val)

    if numbers:

        num = int(numbers[0])

        # Ya es CoS, no modificar
        if 0 <= num <= 6:
            return num

        # DSCP, mapear a CoS
        if 0 <= num <= 63:
            return DSCP_TO_COS.get(num, 0)

        # ToS, mapear a CoS
        if 0 <= num <= 255:
            dscp = num >> 2
            return DSCP_TO_COS.get(dscp, 0)

    # Por defecto todo sera 0, o BE
    return 0



# Diccionario port - nombre del servicio
MAPEO_SERVICIOS = {
    'http'      : 80,
    'https'     : 443,
    'ssh'       : 22,
    'ftp'       : 21,
    'dns'       : 53,
    'opcua-tcp' : 4840,  # OPC UA, redes industriales/IoT
    'smtp'      : 25,
    'telnet'    : 23,
    'mdns'      : 5353,
    'ntp'       : 123
}

def normalizar_y_categorizar_puerto(port_val):
    
    #Toma un valor de puerto como hex, texto, numero o nulo y lo normaliza regresando su categoría CoS.
    
    # Manejo de Nulos
    if pd.isna(port_val):
        return 'UNKNOWN'
    
    # Todo a minúsculas, quitar espacios para evitar errores
    port_str = str(port_val).strip().lower()
    port_num = -1 # Valor por defecto para evitar errores cuando no vengan datos
    
    # valor a un número entero
    try:
        if port_str in MAPEO_SERVICIOS:
            port_num = MAPEO_SERVICIOS[port_str]
        elif port_str.startswith('0x'):
            port_num = int(port_str, 16)
        else:
            port_num = int(float(port_str)) 
            
    except ValueError:
        # Si falla las condiciones anteriores sera 'UNKNOWN'
        return 'UNKNOWN'

    # Bloque A: Puertos conocidos
    if port_num in [20, 21]         : return 'FTP'
    if port_num == 22               : return 'SSH'
    if port_num == 23               : return 'Telnet'
    if port_num in [25, 110, 143, 465, 587, 993, 995]: return 'MAIL'
    if port_num == 53               : return 'DNS'
    if port_num == 80               : return 'HTTP'
    if port_num == 443              : return 'HTTPS'
    if port_num in [135, 137, 139, 445]: return 'SMB'
    if port_num == 3389             : return 'RDP'
    if port_num in [3306, 1433, 1521, 5432]: return 'DB'
    if port_num == 4840             : return 'OPC_UA'
    if 0 <= port_num <= 1023        : return 'OTHER_WELL_KNOWN'
    
    # Bloque B: Registrados
    if 1024 <= port_num <= 4999     : return 'REG_1K_5K'
    if 5000 <= port_num <= 9999     : return 'REG_5K_10K'
    if 10000 <= port_num <= 19999   : return 'REG_10K_20K'
    if 20000 <= port_num <= 29999   : return 'REG_20K_30K'
    if 30000 <= port_num <= 39999   : return 'REG_30K_40K'
    if 40000 <= port_num <= 49151   : return 'REG_40K_49K'
    
    # Bloque C: Efímeros
    if 49152 <= port_num <= 53000   : return 'EPH_1'
    if 53001 <= port_num <= 57000   : return 'EPH_2'
    if 57001 <= port_num <= 61000   : return 'EPH_3'
    if 61001 <= port_num <= 65535   : return 'EPH_4'
    
    return 'UNKNOWN'