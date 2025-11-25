"""
Configuration settings for the SIINCO Automation Bot.
This file contains constants for screen coordinates, report columns, and navigation settings.
"""

# Report Columns
KEY_COLUMNS_TO_REPORT = [
    "Codigo", 
    "Propietario", 
    "Estado Servicio",
    "Tipo Usuario", 
    "Referencia", 
    "Tarifa"
]

# Navigation Mapping
# Number of TAB presses required to reach each field from the previous one
TABS_MAP = {
    "Propietario": 3,
    "Estado Servicio": 6,
    "Tipo Usuario": 1,
    "Referencia": 8,
    "Tarifa": 3
}

# Screen Coordinates (X, Y)
# NOTE: These coordinates must be calibrated for your specific screen resolution and window position.
COORD_BOTON_VOLVER = (269, 224)
COORD_CAMPO_CONSULTA = (209, 223)

# Timing Configuration (seconds)
TIME_WAIT_START = 3
TIME_TYPE_INTERVAL = 0.05
TIME_WAIT_SEARCH = 3.5
TIME_WAIT_DETAILS_LOAD = 12
TIME_WAIT_AFTER_CLICK = 0.2
