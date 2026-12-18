"""Interactive dashboard for the local Qiskit Aer experiments."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from quantum_lab.bb84 import BB84Config, simulate_bb84
from quantum_lab.circuits import EXPERIMENTS, bloch, circuit, simulate

ROOT = Path(__file__).resolve().parent
ARTIFACTS = Path(os.environ.get("QUANTUM_ARTIFACTS", str(ROOT / "artifacts")))
LABELS = {
    "zero": "|0⟩", "x": "Porta X — |1⟩", "superposition": "Hadamard — |+⟩",
    "phase": "Portas H e S — |+i⟩", "bell_z": "Bell — base Z",
    "bell_x": "Bell — base X", "ghz": "GHZ — 3 qubits",
}
TEAL, BLUE, AMBER = "#76D9D3", "#7BA7FF", "#FFCA81"

st.set_page_config(page_title="Quantum Cryptography Lab", page_icon="⚛️", layout="wide")
st.title("Quantum Cryptography Lab")
st.caption("IFSULDEMINAS · laboratório independente de computação e criptografia quântica")
st.sidebar.title("Ambiente")
st.sidebar.success("Qiskit Aer · simulador local")
st.sidebar.markdown("**Modo educacional** — não representa um canal quântico real, uma chave segura ou teste contra terceiros.")
if not (ARTIFACTS / "summary.json").exists():
    st.error("Artefatos não encontrados. Execute o CLI ou recupere a pasta artifacts.")
    st.stop()
summary = json.loads((ARTIFACTS / "summary.json").read_text())
scenarios = pd.read_csv(ARTIFACTS / "bb84_scenarios.csv")
st.sidebar.caption(f"Qiskit {summary['qiskit']} · Aer {summary['qiskit_aer']}")
overview, states, lab, bb84_tab = st.tabs(["Visão geral", "Estados quânticos", "Circuitos", "BB84"])

with overview:
    cards = st.columns(4)
    cards[0].metric("Experimentos", summary["experiments"])
    cards[1].metric("Shots por circuito", f"{summary['shots_per_experiment']:,}".replace(",", "."))
    cards[2].metric("Cenários BB84", summary["bb84_scenarios"])
    cards[3].metric("Rodadas BB84", f"{summary['total_bb84_rounds']:,}".replace(",", "."))
    st.subheader("QBER observado por condição simulada")
    graph = go.Figure()
    for noise, group in scenarios.groupby("readout_error"):
        x, y = 100*group.interception, 100*group.qber
        graph.add_trace(go.Scatter(x=x, y=y, mode="markers+lines", name=f"Observado · ruído {noise:.0%}",
                                   error_y=dict(type="data", array=100*(group.qber_ci_high-group.qber),
                                                arrayminus=100*(group.qber-group.qber_ci_low), symmetric=False)))
        graph.add_trace(go.Scatter(x=x, y=100*group.qber_expected, mode="lines",
                                   name=f"Teórico · ruído {noise:.0%}", line=dict(dash="dash")))
    graph.update_layout(xaxis_title="Interceptação simulada (%)", yaxis_title="QBER (%)",
                        height=430, legend=dict(orientation="h", y=-0.25), margin=dict(t=10))
    st.plotly_chart(graph, width="stretch")
    st.caption("As barras representam intervalos de Wilson de 95% para as amostras simuladas.")

with states:
    st.subheader("Esfera de Bloch")
    left, right = st.columns([1, 2])
    with left:
        theta = st.slider("θ (graus)", 0, 180, 90, 1)
        phi = st.slider("φ (graus)", 0, 360, 0, 1)
        x, y, z = bloch(math.radians(theta), math.radians(phi))
        st.metric("Probabilidade de medir |0⟩ em Z", f"{(1+z)/2:.1%}")
        st.metric("Probabilidade de medir |1⟩ em Z", f"{(1-z)/2:.1%}")
        st.write(f"⟨X⟩ = {x:.3f} · ⟨Y⟩ = {y:.3f} · ⟨Z⟩ = {z:.3f}")
    with right:
        u, v = np.meshgrid(np.linspace(0, 2*np.pi, 60), np.linspace(0, np.pi, 40))
        sphere = go.Figure()
        sphere.add_trace(go.Surface(x=np.cos(u)*np.sin(v), y=np.sin(u)*np.sin(v), z=np.cos(v),
                                    opacity=0.16, showscale=False, colorscale=[[0, BLUE], [1, BLUE]],
                                    hoverinfo="skip"))
        sphere.add_trace(go.Scatter3d(x=[0, x], y=[0, y], z=[0, z], mode="lines+markers",
                                      line=dict(color=TEAL, width=9), marker=dict(size=[2, 7], color=TEAL),
                                      name="Vetor de Bloch"))
        sphere.update_layout(height=430, showlegend=False, margin=dict(l=0, r=0, t=0, b=0),
                             scene=dict(xaxis_title="X", yaxis_title="Y", zaxis_title="Z", aspectmode="cube",
                                        xaxis_range=[-1.1, 1.1], yaxis_range=[-1.1, 1.1],
                                        zaxis_range=[-1.1, 1.1]))
        st.plotly_chart(sphere, width="stretch")
    st.caption("Vetor calculado usando Statevector e observáveis de Pauli; a fase relativa influencia X e Y.")

with lab:
    st.subheader("Simular circuito")
    with st.form("circuit_form"):
        selected = st.selectbox("Experimento", EXPERIMENTS, index=2, format_func=lambda value: LABELS[value])
        shots = st.select_slider("Shots", options=[256, 512, 1024, 2048, 4096], value=2048)
        seed = st.number_input("Semente do circuito", min_value=0, max_value=999999, value=42)
        submit_circuit = st.form_submit_button("Executar circuito")
    if submit_circuit or "circuit_result" not in st.session_state:
        st.session_state.circuit_result = simulate(selected, shots, seed)
    result = st.session_state.circuit_result
    st.code(str(circuit(result["experiment"], True).draw(output="text")), language="text")
    counts = pd.DataFrame([{"Estado": state, "Simulado": count/result["shots"],
                            "Exato": result["exact_probabilities"].get(state, 0)}
                           for state, count in result["counts"].items()])
    bar = px.bar(counts.melt(id_vars="Estado", var_name="Distribuição", value_name="Probabilidade"),
                 x="Estado", y="Probabilidade", color="Distribuição", barmode="group",
                 color_discrete_sequence=[TEAL, BLUE])
    bar.update_yaxes(tickformat=".0%")
    st.plotly_chart(bar, width="stretch")
    st.caption(f"Distância de variação total entre probabilidades teóricas e observadas: "
               f"{result['total_variation_distance']:.4f}")

with bb84_tab:
    st.subheader("Distribuição quântica de chaves — experimento BB84")
    with st.form("bb84_form"):
        rounds = st.select_slider("Rodadas", options=[512, 1024, 2048, 4096, 8192], value=2048)
        interception = st.slider("Interceptação e reenvio (simulação)", 0, 100, 0, 5)
        noise = st.slider("Erro de leitura de Bob (%)", 0, 10, 0)
        seed = st.number_input("Semente BB84", min_value=0, max_value=999999, value=42)
        submit_bb84 = st.form_submit_button("Executar BB84")
    if submit_bb84 or "bb84_result" not in st.session_state:
        st.session_state.bb84_result = simulate_bb84(BB84Config(rounds, interception/100, noise/100, seed))
    r = st.session_state.bb84_result
    cards = st.columns(4)
    cards[0].metric("Bases coincidentes", r["sifted"])
    cards[1].metric("Erros nas bases coincidentes", r["errors"])
    cards[2].metric("QBER observado", "n/a" if r["qber"] is None else f"{r['qber']:.2%}")
    cards[3].metric("QBER esperado", f"{r['qber_expected']:.2%}")
    if r["qber_ci_low"] is not None:
        st.caption(f"IC Wilson 95%: {r['qber_ci_low']:.2%} – {r['qber_ci_high']:.2%}.")
    st.info("As rodadas com bases coincidentes são comparadas integralmente para fins didáticos. "
            "Não é gerada uma chave secreta e não há etapas de reconciliação ou amplificação de privacidade.")
    st.download_button("Exportar métricas agregadas", json.dumps(r, indent=2),
                       "bb84_resultado.json", "application/json")
