"""Práctica EEG: figuras por evento en montaje bipolar longitudinal y transversal, y medidas para Resultados.

Uso:
    .venv/Scripts/python eeg_practica.py          # con los tiempos de config.EVENTOS
    .venv/Scripts/python eeg_practica.py --demo   # con config.DEMO, solo para revisar el formato
    .venv/Scripts/python eeg_practica.py --pasa-bajas 95   # otro corte; sale en figuras_95/
"""
import argparse
import copy
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import butter, filtfilt, iirnotch, sosfiltfilt, spectrogram, welch

import config as cfg

RAIZ = Path(__file__).parent
BANDAS = {"delta": (0.5, 4), "theta": (4, 8), "alfa": (8, 13), "beta": (13, 30), "emg": (30, 70)}
MONTAJES = ("longitudinal", "transversal")
ROJO = "#c0392b"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 8,
    "axes.linewidth": 0.6,
    "savefig.dpi": 300,
    "pdf.fonttype": 42,
})


def cargar():
    ruta = RAIZ / cfg.ARCHIVO
    with open(ruta) as f:
        fs = float(f.readline().split()[1])
    datos = np.loadtxt(ruta, skiprows=1)
    if datos.shape[1] != len(cfg.CANALES):
        raise ValueError(f"{datos.shape[1]} columnas en el archivo y {len(cfg.CANALES)} canales en config.py")
    return datos, fs


def filtrar(datos, fs):
    sos = butter(4, [cfg.PASA_ALTAS, cfg.PASA_BAJAS], btype="bandpass", fs=fs, output="sos")
    y = sosfiltfilt(sos, datos, axis=0)
    b, a = iirnotch(cfg.NOTCH, Q=30, fs=fs)
    return filtfilt(b, a, y, axis=0)


def derivacion(datos, nombre):
    a, b = nombre.split("-")
    idx = {c: i for i, c in enumerate(cfg.CANALES)}
    return datos[:, idx[a]] - datos[:, idx[b]]


def figura(datos, fs, clave, ev, montaje, numero, salida):
    derivs = ev[montaje]
    paneles = ev["paneles"]
    sep = cfg.SEPARACION_UV
    pos = [-k * sep for k in range(len(derivs))]

    fig, axs = plt.subplots(1, len(paneles), figsize=(6.3, 1.0 + 0.42 * len(derivs)),
                            sharey=True, squeeze=False)
    axs = axs[0]
    for j, (ax, panel) in enumerate(zip(axs, paneles)):
        t0 = panel["inicio"]
        t1 = t0 + ev["ventana"]
        i0, i1 = int(t0 * fs), int(t1 * fs)
        t = np.arange(i0, i1) / fs
        for k, d in enumerate(derivs):
            ax.plot(t, derivacion(datos, d)[i0:i1] + pos[k], color="black", lw=0.45)

        for m in ev["marcas"]:
            if m["t"] is not None and t0 <= m["t"] <= t1:
                ax.axvline(m["t"], color=ROJO, lw=0.7, ls="--")
                ax.text(m["t"], pos[0] + sep * 0.95, m["texto"], color=ROJO,
                        ha="center", va="bottom", fontsize=7,
                        bbox=dict(facecolor="white", edgecolor="none", pad=1))

        ax.set_xlim(t0, t1)
        ax.set_ylim(pos[-1] - sep * 0.9, pos[0] + sep * (1.35 if ev["marcas"] else 0.9))
        ax.spines[["top", "right"]].set_visible(False)
        ax.xaxis.set_major_locator(plt.MultipleLocator(1 if ev["ventana"] <= 5 else 2))
        ax.set_xlabel("Tiempo (s)")
        ax.set_yticks(pos, [d.replace("-", "–") for d in derivs])
        if j == 0:
            ax.set_ylabel("Derivación")
        if len(paneles) > 1:
            ax.set_title(f"$\\bf{{{chr(ord('A') + j)}}}$  {panel['etiqueta']}", loc="left", fontsize=8)

        # Barra de amplitud en el último panel: la separación entre trazos en µV
        if j == len(axs) - 1:
            xb = t1 + 0.02 * ev["ventana"]
            yb = pos[-1] - sep * 0.5
            ax.plot([xb, xb], [yb, yb + sep], color="black", lw=1.2, clip_on=False)
            ax.text(xb + 0.01 * ev["ventana"], yb + sep / 2, f"{sep:g} µV", ha="left", va="center", fontsize=7)

    fig.suptitle(f"{ev['titulo']}: montaje bipolar {montaje}", fontweight="bold", fontsize=9)
    fig.subplots_adjust(left=0.1, right=0.9, top=0.82 if len(paneles) > 1 else 0.88,
                        bottom=0.16, wspace=0.22)
    nombre = f"figura{numero}_{clave}_{montaje}"
    for ext in ("png", "pdf"):
        fig.savefig(salida / f"{nombre}.{ext}", bbox_inches="tight")
    plt.close(fig)
    print("  ", salida / f"{nombre}.png")


def tramos(ev):
    """Divide cada panel en tramos separados por las marcas que caen dentro."""
    out = []
    for panel in ev["paneles"]:
        t0, t1 = panel["inicio"], panel["inicio"] + ev["ventana"]
        cortes = sorted(m["t"] for m in ev["marcas"] if m["t"] is not None and t0 < m["t"] < t1)
        bordes = [t0, *cortes, t1]
        for a, b in zip(bordes[:-1], bordes[1:]):
            out.append((panel["etiqueta"], a, b))
    return out


def medir(datos, fs, ev):
    filas = []
    for etiqueta, a, b in ev.get("medir") or tramos(ev):
        if b - a < 1.0:
            continue
        i0, i1 = int(a * fs), int(b * fs)
        for montaje in MONTAJES:
            for d in ev[montaje]:
                x = derivacion(datos, d)[i0:i1]
                f, p = welch(x, fs=fs, nperseg=min(len(x), int(2 * fs)))
                fila = {"panel": etiqueta, "desde_s": round(a, 2), "hasta_s": round(b, 2),
                        "montaje": montaje, "derivacion": d,
                        "rms_total_uV": round(float(np.sqrt(np.mean(x ** 2))), 2)}
                for banda, (lo, hi) in BANDAS.items():
                    sel = (f >= lo) & (f < hi)
                    fila[f"rms_{banda}_uV"] = round(float(np.sqrt(np.trapezoid(p[sel], f[sel]))), 2)
                sel = (f >= 7) & (f <= 14)
                fila["pico_alfa_Hz"] = round(float(f[sel][np.argmax(p[sel])]), 2)
                filas.append(fila)
    return filas


def mapa_eventos(datos, fs, eventos, salida):
    """Vista de todo el registro para comprobar que los tiempos coinciden con la señal."""
    idx = {c: i for i, c in enumerate(cfg.CANALES)}
    occ = datos[:, [idx["O1"], idx["O2"]]].mean(axis=1)

    def potencia(x, lo, hi):
        sos = butter(4, [lo, hi], btype="bandpass", fs=fs, output="sos")
        y = sosfiltfilt(sos, x, axis=0) ** 2
        n = int(fs)
        m = len(y) // n
        return np.arange(m) + 0.5, np.sqrt(y[: m * n].reshape(m, n, -1).mean(axis=(1, 2)))

    t, alfa = potencia(occ[:, None], 8, 13)
    _, emg = potencia(datos[:, [idx[c] for c in ("F7", "F8", "T3", "T4")]], 20, 70)
    _, delta = potencia(datos[:, [idx[c] for c in ("Fp1", "Fp2", "F3", "F4")]], 0.5, 4)
    f, ts, S = spectrogram(occ, fs=fs, nperseg=int(2 * fs), noverlap=int(1.5 * fs))
    banda = f <= 40

    fig, axs = plt.subplots(4, 1, figsize=(7.0, 6.5), sharex=True,
                            gridspec_kw={"height_ratios": [1.6, 1, 1, 1]})
    axs[0].pcolormesh(ts, f[banda], 10 * np.log10(S[banda] + 1e-12), shading="auto", cmap="magma")
    axs[0].set_ylabel("Hz (O1/O2)")
    axs[0].set_title("Mapa del registro", loc="left", fontweight="bold")
    for ax, y, lab, col in [(axs[1], alfa, "Alfa 8–13 Hz\nO1/O2 (µV)", "#1f77b4"),
                            (axs[2], emg, "20–70 Hz\nF7 F8 T3 T4 (µV)", "#d62728"),
                            (axs[3], delta, "Delta 0.5–4 Hz\nFp1 Fp2 F3 F4 (µV)", "#2ca02c")]:
        ax.plot(t, y, color=col, lw=0.8)
        ax.set_ylabel(lab)
        ax.spines[["top", "right"]].set_visible(False)

    for ev in eventos.values():
        for ax in axs:
            for p in ev["paneles"]:
                if p["inicio"] is not None:
                    ax.axvspan(p["inicio"], p["inicio"] + ev["ventana"], color="0.5", alpha=0.2, lw=0)
            for m in ev["marcas"]:
                if m["t"] is not None:
                    ax.axvline(m["t"], color="black", lw=0.6, ls="--")
    axs[-1].set_xlabel("Tiempo (s)")
    axs[-1].xaxis.set_major_locator(plt.MultipleLocator(20))
    fig.tight_layout()
    fig.savefig(salida / "mapa_eventos.png", bbox_inches="tight")
    plt.close(fig)
    print("  ", salida / "mapa_eventos.png")


def eventos_demo():
    eventos = copy.deepcopy(cfg.EVENTOS)
    for clave, tiempos in cfg.DEMO.items():
        for p, t in zip(eventos[clave]["paneles"], tiempos["paneles"]):
            p["inicio"] = t
        for m, t in zip(eventos[clave]["marcas"], tiempos["marcas"]):
            m["t"] = t
    return eventos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true", help="usar los tiempos inventados de config.DEMO")
    ap.add_argument("--pasa-bajas", type=float, default=cfg.PASA_BAJAS,
                    help="corte del pasa-bajas en Hz; la banda EMG llega hasta este valor")
    args = ap.parse_args()

    eventos = eventos_demo() if args.demo else cfg.EVENTOS
    salida = RAIZ / ("figuras_demo" if args.demo else "figuras")
    if args.pasa_bajas != cfg.PASA_BAJAS:
        salida = salida.with_name(f"{salida.name}_{args.pasa_bajas:g}")
        cfg.PASA_BAJAS = args.pasa_bajas
    BANDAS["emg"] = (30, cfg.PASA_BAJAS)
    salida.mkdir(exist_ok=True)

    crudos, fs = cargar()
    print(f"{crudos.shape[0]} muestras x {crudos.shape[1]} canales, {crudos.shape[0] / fs:.1f} s a {fs:g} Hz")
    datos = filtrar(crudos, fs)
    mapa_eventos(datos, fs, eventos, salida)

    numero = 1
    for clave, ev in eventos.items():
        if any(p["inicio"] is None for p in ev["paneles"]):
            print(f"  {ev['titulo']}: faltan tiempos en config.py, se omite")
            numero += 2
            continue
        for montaje in MONTAJES:
            figura(datos, fs, clave, ev, montaje, numero, salida)
            numero += 1
        filas = medir(datos, fs, ev)
        with open(salida / f"medidas_{clave}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(filas[0]))
            w.writeheader()
            w.writerows(filas)
        print("  ", salida / f"medidas_{clave}.csv")


if __name__ == "__main__":
    main()
