"""Build the teaching notebook and execute cells directly or through Jupyter."""
import argparse
import ast
import contextlib
import io
import os
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
nb = nbf.v4.new_notebook(metadata={"kernelspec": {"display_name": "Python 3", "language": "python",
                                                    "name": "python3"}})
nb.cells = [
    nbf.v4.new_markdown_cell("# Quantum Cryptography Lab\n"
                            "Laboratório independente inspirado no FIC IFSULDEMINAS. "
                            "Todos os resultados são simulações locais; nenhum segredo é gerado."),
    nbf.v4.new_code_cell("import sys\nfrom pathlib import Path\n\n"
                         "base = Path.cwd() if (Path.cwd() / 'src').exists() else Path.cwd().parent\n"
                         "sys.path.insert(0, str(base / 'src'))"),
    nbf.v4.new_code_cell("import math\n\nimport pandas as pd\n\n"
                         "from quantum_lab.bb84 import BB84Config, simulate_bb84\n"
                         "from quantum_lab.circuits import bloch, circuit, simulate"),
    nbf.v4.new_markdown_cell("## 1. Qubits, portas e superposição\n"
                            "A porta H produz o estado |+⟩; em base Z, ambas as saídas têm probabilidade 1/2."),
    nbf.v4.new_code_cell("print(circuit('superposition', True).draw(output='text'))\n"
                         "simulate('superposition', 2048, 42)"),
    nbf.v4.new_markdown_cell("## 2. Fase relativa e esfera de Bloch\n"
                            "Mesmo histograma em Z não significa estados idênticos. "
                            "O vetor orientado em X distingue |+⟩ de |+i⟩, orientado em Y."),
    nbf.v4.new_code_cell("pd.DataFrame([bloch(math.pi/2, 0), bloch(math.pi/2, math.pi/2)],"
                         " index=['|+⟩', '|+i⟩'], columns=['X','Y','Z']).round(6)"),
    nbf.v4.new_markdown_cell("## 3. Emaranhamento\n"
                            "Os circuitos Bell e GHZ correlacionam as medidas. "
                            "Os histogramas são consistentes com os estados construídos, mas não constituem "
                            "experimento de Bell em hardware nem certificação experimental de emaranhamento."),
    nbf.v4.new_code_cell("print(circuit('bell_z', True).draw(output='text'))\n"
                         "pd.DataFrame([{'estado': name, **simulate(name, 2048, 42)['counts']} "
                         "for name in ['bell_z','bell_x','ghz']]).fillna(0)"),
    nbf.v4.new_markdown_cell("## 4. Distribuição quântica de chaves (BB84)\n"
                            "A medida em base incompatível é aleatória. No modelo ideal, a interceptação total "
                            "gera QBER esperado de 25% entre bases coincidentes. "
                            "Usamos pseudorandomicidade, simulador e comparação de todas as rodadas, "
                            "sem gerar uma chave secreta ou autenticar um canal."),
    nbf.v4.new_code_cell("results = pd.DataFrame([simulate_bb84(BB84Config(4096, p, 0, 42)) "
                         "for p in [0.0, 0.5, 1.0]])\n"
                         "results[['interception','sifted','errors','qber','qber_expected']]"),
    nbf.v4.new_markdown_cell("## 5. Ruído de leitura\n"
                            "Erro de leitura simétrico de Bob, separado da perturbação por reenvio. "
                            "Não é um modelo calibrado de QPU real."),
    nbf.v4.new_code_cell("simulate_bb84(BB84Config(4096, 0, 0.03, 47))"),
    nbf.v4.new_markdown_cell("## Conclusão\n"
                            "Compare os resultados com `artifacts/` (sementes diferentes podem gerar amostras "
                            "diferentes). Consulte as limitações e referências no README."),
]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--mode", choices=["python", "jupyter"], default="python")
args = parser.parse_args()
if args.mode == "jupyter":
    NotebookClient(nb, timeout=120, kernel_name="python3",
                   resources={"metadata": {"path": str(root)}}).execute()
else:
    # Restricted environments can block kernel sockets. Execute the exact
    # Python cells sequentially in a shared namespace and capture real outputs.
    os.chdir(root)
    namespace = {}
    number = 0
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        number += 1
        tree = ast.parse(cell.source)
        output = io.StringIO()
        final = None
        with contextlib.redirect_stdout(output):
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                final = tree.body.pop().value
            exec(compile(tree, "<notebook-cell>", "exec"), namespace)
            value = eval(compile(ast.Expression(final), "<notebook-cell>", "eval"), namespace) if final else None
        cell.execution_count = number
        cell.outputs = []
        if output.getvalue():
            cell.outputs.append(nbf.v4.new_output("stream", name="stdout", text=output.getvalue()))
        if value is not None:
            cell.outputs.append(nbf.v4.new_output("execute_result", execution_count=number,
                                                   data={"text/plain": repr(value)}, metadata={}))
nb.metadata["quantum_lab_execution_mode"] = args.mode
nbf.validate(nb)
nbf.write(nb, root / "notebooks/quantum_cryptography_lab.ipynb")
print("Notebook validado; modo:", args.mode)
print("Células de código executadas:", len([c for c in nb.cells if c.cell_type == "code"]))
