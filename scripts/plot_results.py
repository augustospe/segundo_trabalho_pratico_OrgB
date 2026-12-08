"""Gera os gráficos do trabalho a partir de results/results.csv.

Uso: python3 scripts/plot_results.py results/results.csv results/figures
Requer: matplotlib (a fonte Fira Sans é usada se estiver instalada).
"""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

csv_path, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

if any("Fira Sans" in f.name for f in font_manager.fontManager.ttflist):
    plt.rcParams["font.family"] = "Fira Sans"
plt.rcParams.update({"axes.edgecolor": "#9AA5B1", "axes.labelcolor": "#1F2933",
                     "xtick.color": "#3E4C59", "ytick.color": "#3E4C59"})

CFGS = ["comum", "l1_64kb", "l1_4vias", "l2_2mb"]
NOMES = {"comum": "Configuração Comum", "l1_64kb": "L1 64 KB", "l1_4vias": "L1 4 vias", "l2_2mb": "L2 2 MB"}
BENCH = {"insertion": "Insertion Sort", "fft": "FFT"}
CORES = {"insertion": "#264653", "fft": "#2A9D8F"}

ipc, tempo_ms = {}, {}
with open(csv_path, newline="") as f:
    for r in csv.DictReader(f):
        ipc.setdefault(r["benchmark"], {})[r["config"]] = float(r["ipc"])
        tempo_ms.setdefault(r["benchmark"], {})[r["config"]] = int(r["sim_ticks"]) / 1e9  # 1 tick = 1 ps


def virgula(s):
    return s.replace(".", ",").replace("-", "−")


def estilo(ax, title, ylabel):
    ax.set_title(title, fontsize=11, fontweight="semibold", color="#1F2933", pad=10)
    ax.set_ylabel(ylabel, fontsize=8.5)
    ax.tick_params(axis="y", labelsize=8)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: virgula(f"{v:g}")))
    ax.grid(axis="y", color="#E4E7EB", linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def linha(fname, title, ylabel, dados, cfg, fmt, ylim):
    fig, ax = plt.subplots(figsize=(5.7, 3.3), dpi=300)
    for b in ["insertion", "fft"]:
        y = [dados[b]["comum"], dados[b][cfg]]
        ax.plot([0, 1], y, marker="o", markersize=6, linewidth=2.4, color=CORES[b], label=BENCH[b])
        for xi, yi in zip([0, 1], y):
            ax.annotate(virgula(fmt.format(yi)), (xi, yi), textcoords="offset points", xytext=(0, 7),
                        ha="center", fontsize=7.5, color=CORES[b], fontweight="medium")
    ax.set_xticks([0, 1], ["Configuração Comum", NOMES[cfg]], fontsize=9)
    ax.set_xlim(-0.15, 1.15)
    ax.set_ylim(*ylim)
    estilo(ax, title, ylabel)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(out, fname), facecolor="white")
    plt.close(fig)


def barras(fname, title, ylabel, valores, fmt, ylim):
    ref = valores[0]
    diffs = ["referência"] + [virgula(f"{(v / ref - 1) * 100:+.2f}%") for v in valores[1:]]
    fig, ax = plt.subplots(figsize=(5.9, 3.5), dpi=300)
    bars = ax.bar([NOMES[c] for c in CFGS], valores, color=["#264653"] + ["#2A9D8F"] * 3, width=0.62, zorder=3)
    for b, v, d in zip(bars, valores, diffs):
        ax.annotate(virgula(fmt.format(v)) + "\n(" + d + ")", (b.get_x() + b.get_width() / 2, v),
                    textcoords="offset points", xytext=(0, 4), ha="center", va="bottom",
                    fontsize=8, color="#1F2933", fontweight="medium", linespacing=1.2)
    ax.set_ylim(*ylim)
    ax.tick_params(axis="x", labelsize=9)
    estilo(ax, title, ylabel)
    fig.tight_layout()
    fig.savefig(os.path.join(out, fname), facecolor="white")
    plt.close(fig)


for n, cfg, nome in [(1, "l1_64kb", "Parâmetro 1: tamanho da L1"),
                     (2, "l1_4vias", "Parâmetro 2: associatividade da L1"),
                     (3, "l2_2mb", "Parâmetro 3: tamanho da L2")]:
    linha(f"param{n}_ipc.png", f"{nome} — IPC", "IPC (maior é melhor)", ipc, cfg, "{:.3f}", (0.6, 1.6))
    linha(f"param{n}_tempo.png", f"{nome} — tempo de execução", "Tempo simulado (ms, menor é melhor)",
          tempo_ms, cfg, "{:.3f}", (0, 21))

barras("ipc_medio.png", "IPC médio", "IPC médio",
       [sum(ipc[b][c] for b in ipc) / len(ipc) for c in CFGS], "{:.4f}", (1.13, 1.18))
barras("tempo_medio.png", "Tempo médio", "Tempo médio (ms)",
       [sum(tempo_ms[b][c] for b in tempo_ms) / len(tempo_ms) for c in CFGS], "{:.3f}", (9.5, 10.1))
print("Gráficos salvos em", out)
