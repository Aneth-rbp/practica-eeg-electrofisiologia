# Práctica EEG: montajes bipolares

Procesamiento de un registro EEG de 19 canales (sistema 10-20, 400 Hz, exportado en modo referencial) para la práctica de Señales en Electrofisiología. Para tres eventos —apertura y cierre ocular, bruxismo e hiperventilación— el script genera figuras en montaje bipolar longitudinal y transversal, y mide la amplitud por banda.

## Qué hace

- Filtra 0.5–70 Hz (Butterworth de orden 4, fase cero) y aplica un *notch* de 60 Hz.
- Calcula las derivaciones bipolares (`A-B` = canal A − canal B) de cada montaje.
- Genera dos figuras por evento (longitudinal y transversal) con el mismo segmento, la misma escala (100 µV, 1 s) y las marcas del evento, en PNG (300 dpi) y PDF.
- Escribe `medidas_<evento>.csv` con la amplitud RMS total y por banda (delta, theta, alfa, beta, 30–70 Hz), obtenida de la densidad espectral de Welch, y la frecuencia del pico alfa en cada periodo.
- Genera `mapa_eventos.png`, una vista de todo el registro para comprobar que los tiempos coinciden con la señal.

## Uso

```
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt     # en Linux/macOS: .venv/bin/pip
.venv/Scripts/python eeg_practica.py              # tiempos reales de config.py -> figuras/
.venv/Scripts/python eeg_practica.py --demo       # tiempos de prueba -> figuras_demo/
```

El registro no está en el repositorio. El script lo busca junto a los scripts con el nombre de `ARCHIVO` en `config.py`: un archivo de texto con una línea de encabezado (el segundo campo es la frecuencia de muestreo) y una columna por canal, en µV.

## Configuración

Todo lo propio del registro está en `config.py`: orden de los canales, filtros, separación entre trazos y, para cada evento, el segmento que se grafica (`paneles`), las marcas (`marcas`), los periodos que se miden (`medir`) y las derivaciones de cada montaje. Los tiempos están en segundos desde el inicio del registro.
