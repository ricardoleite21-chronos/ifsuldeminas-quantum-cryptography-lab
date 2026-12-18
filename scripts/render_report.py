"""Generate the scientific preview from persisted Aer results."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parents[1]
summary = json.loads((root/"artifacts/summary.json").read_text())
scenarios = pd.read_csv(root/"artifacts/bb84_scenarios.csv")
counts = pd.read_csv(root/"artifacts/circuit_counts.csv", dtype={"outcome": str})
teal, blue, amber = "#76D9D3", "#7BA7FF", "#FFCA81"
bg, panel, ink = "#0B1222", "#131F35", "#E9F2FF"

fig = plt.figure(figsize=(14, 8), facecolor=bg, layout="constrained")
gs = fig.add_gridspec(3, 4, height_ratios=[.65, .9, 2.6])
ax = fig.add_subplot(gs[0, :])
ax.axis("off")
ax.text(.01,.72,"QUANTUM CRYPTOGRAPHY LAB", color=ink, fontsize=25, fontweight="bold")
ax.text(.01,.15,"IFSULDEMINAS · Qiskit Aer local · experimentos reproduzíveis", color=teal, fontsize=12)

for i, (title, value) in enumerate([
    ("CIRCUITOS", summary["experiments"]),
    ("SHOTS POR CIRCUITO", f"{summary['shots_per_experiment']:,}".replace(",", ".")),
    ("CENÁRIOS BB84", summary["bb84_scenarios"]),
    ("RODADAS BB84", f"{summary['total_bb84_rounds']:,}".replace(",", ".")),
]):
    ax = fig.add_subplot(gs[1, i], facecolor=panel)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.text(.07,.72,title,transform=ax.transAxes,fontsize=10,color=ink,fontweight="bold")
    ax.text(.07,.17,str(value),transform=ax.transAxes,fontsize=25,color=teal,fontweight="bold")

left = fig.add_subplot(gs[2, :2], facecolor=panel)
for noise, group in scenarios.groupby("readout_error"):
    color = teal if noise == 0 else amber
    x, y = 100*group.interception, 100*group.qber
    left.errorbar(x, y, yerr=[100*(group.qber-group.qber_ci_low), 100*(group.qber_ci_high-group.qber)],
                  color=color, capsize=4, marker="o", linewidth=2, label=f"Observado · ruído {noise:.0%}")
    left.plot(x, 100*group.qber_expected, color=color, linestyle="--", alpha=.55,
              label=f"Teórico · ruído {noise:.0%}")
left.set_title("QBER × interceptação simulada", loc="left", color=ink, fontsize=14, fontweight="bold")
left.set_xlabel("Interceptação (%)", color=ink)
left.set_ylabel("QBER (%)", color=ink)
left.set_ylim(0, 32)
left.legend(facecolor=panel, edgecolor="none", labelcolor=ink, fontsize=9, loc="upper left")
right = fig.add_subplot(gs[2, 2:], facecolor=panel)
bell = counts[counts.experiment=="bell_z"]
values = bell.observed_probability*100
bars = right.bar(bell.outcome, values, color=[teal,blue], width=.46)
right.bar_label(bars, labels=[f"{v:.2f}%" for v in values], color=ink, padding=5, fontsize=12)
right.axhline(50, color=amber, linestyle="--", linewidth=1.4, label="Teórico: 50%")
right.set_title("Estado Bell — medição em Z", loc="left", color=ink, fontsize=14, fontweight="bold")
right.set_ylabel("Probabilidade (%)",color=ink)
right.set_ylim(0, 65)
right.legend(facecolor=panel, edgecolor="none",labelcolor=ink,loc="upper right")
for ax in [left,right]:
    ax.tick_params(colors=ink)
    ax.grid(axis="y",alpha=.12,color=ink)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
fig.savefig(root/"docs/assets/quantum-report.png",dpi=150,facecolor=bg)
