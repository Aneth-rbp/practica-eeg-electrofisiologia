"""Datos de la práctica: orden de canales y tiempos de los eventos."""

ARCHIVO = "ERICK.txt"

# Orden de exportación (modo referencial), según las notas de la práctica
CANALES = ["Fp1", "Fp2", "F7", "F8", "F3", "F4", "T3", "T4", "C3", "C4",
           "T5", "T6", "P3", "P4", "O1", "O2", "Fz", "Cz", "Pz"]

# Filtros (Hz)
PASA_ALTAS = 0.5
PASA_BAJAS = 70.0
NOTCH = 60.0

# Separación entre trazos y barra de escala: la misma en todas las figuras
SEPARACION_UV = 100.0

# Hora de inicio del registro: 12:59:32. Los tiempos están en segundos desde ahí.
# OA 13:02:34.15, OC 13:02:43.44, Bx 13:03:15.37, HV 13:03:54.91 a 13:05:54.91.
# El fin del bruxismo no está en las notas: se tomó de la señal (fin de la ráfaga de 30-70 Hz).
# `medir` son los periodos que se cuantifican en el CSV; si falta, se miden los paneles.
EVENTOS = {
    "ojos": {
        "titulo": "Apertura y cierre ocular",
        "ventana": 16.0,
        "paneles": [{"etiqueta": "", "inicio": 179.0}],
        "marcas": [{"t": 182.15, "texto": "Apertura ocular"},
                   {"t": 191.44, "texto": "Cierre ocular"}],
        "medir": [("Previo", 172.15, 182.15),
                  ("Ojos abiertos", 182.15, 191.44),
                  ("Ojos cerrados", 191.44, 201.44)],
        "longitudinal": ["P3-O1", "P4-O2", "T5-O1", "T6-O2"],
        "transversal": ["T5-P3", "P3-Pz", "Pz-P4", "P4-T6"],
    },
    "bruxismo": {
        "titulo": "Bruxismo",
        "ventana": 10.0,
        "paneles": [{"etiqueta": "", "inicio": 219.0}],
        "marcas": [{"t": 223.37, "texto": "Inicio del bruxismo"},
                   {"t": 225.4, "texto": "Fin"}],
        "medir": [("Reposo", 213.37, 223.37),
                  ("Bruxismo", 223.37, 225.4),
                  ("Posterior", 225.4, 235.4)],
        "longitudinal": ["F7-T3", "T3-T5", "F8-T4", "T4-T6"],
        "transversal": ["T3-C3", "C3-Cz", "Cz-C4", "C4-T4"],
    },
    "hiperventilacion": {
        "titulo": "Hiperventilación",
        "ventana": 5.0,
        "paneles": [{"etiqueta": "Basal", "inicio": 85.0},
                    {"etiqueta": "HV, 1.er minuto", "inicio": 313.0},
                    {"etiqueta": "HV, 2.º minuto", "inicio": 373.0}],
        "marcas": [],
        "medir": [("Basal", 5.0, 120.0),
                  ("HV, 1.er minuto", 262.91, 322.91),
                  ("HV, 2.º minuto", 322.91, 382.91)],
        "longitudinal": ["F3-C3", "F4-C4", "C3-P3", "C4-P4"],
        "transversal": ["F3-Fz", "Fz-F4", "C3-Cz", "Cz-C4"],
    },
}

# Solo para `--demo`: tiempos inventados para ver el formato. NO son los eventos reales.
DEMO = {
    "ojos": {"paneles": [115.0], "marcas": [119.0, 123.0]},
    "bruxismo": {"paneles": [220.0], "marcas": [224.0, 226.0]},
    "hiperventilacion": {"paneles": [100.0, 300.0, 340.0], "marcas": []},
}
