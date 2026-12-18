# Quantum Cryptography Lab | IFSULDEMINAS

[![IFSULDEMINAS](https://img.shields.io/badge/IFSULDEMINAS-Muzambinho-228B22?style=flat-square)](https://muz.ifsuldeminas.edu.br/)
[![Certificado](https://img.shields.io/badge/Certificado-FIC%20%7C%2020h-198754?style=flat-square)](docs/evidencias/certificado-publico.pdf)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Qiskit](https://img.shields.io/badge/Qiskit-2.2.3-6929C4?style=flat-square&logo=qiskit&logoColor=white)](https://github.com/Qiskit/qiskit)
[![Aer](https://img.shields.io/badge/Qiskit%20Aer-0.17.2%20%7C%20validado-6929C4?style=flat-square)](docs/evidencias/execucao.json)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](app.py)
[![Testes](https://img.shields.io/badge/Testes%20locais-42%20aprovados-198754?style=flat-square)](docs/evidencias/pytest.txt)
[![Cobertura](https://img.shields.io/badge/Cobertura-99%25-198754?style=flat-square)](docs/evidencias/pytest.txt)
[![Docker Compose](https://img.shields.io/badge/Docker%20Compose-config%20validada-2496ED?style=flat-square&logo=docker&logoColor=white)](docs/evidencias/compose-config.txt)
[![Hadolint](https://img.shields.io/badge/Dockerfile-lint%20aprovado-198754?style=flat-square)](docs/evidencias/hadolint.txt)
[![Actionlint](https://img.shields.io/badge/Workflow-lint%20aprovado-198754?style=flat-square&logo=githubactions&logoColor=white)](docs/evidencias/actionlint.txt)
[![Licença](https://img.shields.io/badge/License-MIT-198754?style=flat-square)](LICENSE)

**Autor:** Ricardo Oliveira Junqueira Leite

Laboratório educacional de computação e criptografia quântica, construído com
**Qiskit e Qiskit Aer**, inspirado no curso de Formação Inicial e Continuada do
IFSULDEMINAS — Campus Muzambinho. Explora qubits, estados quânticos, portas,
emaranhamento, medições e simulação do protocolo BB84, com análise de resultados,
notebook, testes e dashboard reproduzível.

[Certificado](#certificado) · [Experimentos](#experimentos) · [Resultados](#resultados-reais-do-simulador) · [Execução](#como-executar) · [Validação](#validação)

![Prévia científica calculada com resultados de Qiskit Aer](docs/assets/quantum-report.png)

*Relatório estático produzido com dados reais da execução em simulador local, não captura de uma QPU física.*

## Certificado

| Informação | Detalhes |
|---|---|
| Curso | Introdução à Computação Quântica com Ênfase em Criptografia Quântica |
| Instituição | IFSULDEMINAS — Campus Muzambinho |
| Modalidade | Formação Inicial e Continuada (FIC) — EaD |
| Eixo tecnológico | Informação e Comunicação |
| Carga horária | 20 horas |
| Período | 18/11/2026 a 28/11/2026 |
| Emissão | 14/12/2026 |
| Registro SUAP | 134574 — FIC |
| Código da turma | 04247 |
| Edital | 116/2026 |

- [Certificado — cópia pública com CPF permanentemente removido](docs/evidencias/certificado-publico.pdf)
- [Edital oficial](https://muz.ifsuldeminas.edu.br/index.php?id=4643&option=com_attachments&task=download)
- [Portal de autenticação do SUAP](https://suap.ifsuldeminas.edu.br/edu/autenticar_certificado_minicurso/)
  (a autenticação exige os dados pessoais do titular; não foram publicados).
- [Matriz de aderência acadêmica e limites da fonte](docs/aderencia-academica.md)

O histórico confirma os fundamentos da computação quântica e construção/execução
de circuitos básicos com Qiskit em simuladores. O campo de currículo está em branco
no documento; BB84, GHZ, dashboard e análise estatística são extensões propostas
para o portfólio, não afirmações sobre módulos oficiais cursados.

## Arquitetura

```mermaid
flowchart LR
    A[Configuração e seeds] --> B[Qiskit: circuitos]
    B --> C[AerSimulator: medidas]
    B --> D[Statevector: probabilidades exatas]
    C --> E[Contagens e estados Bell/GHZ]
    C --> F[BB84: métricas agregadas]
    D --> E
    F --> G[QBER e intervalo de Wilson]
    E --> H[CSV e JSON]
    G --> H
    H --> I[Streamlit e Plotly]
    H --> J[Relatório científico]
    C --> K[Pytest]
```

## Experimentos

| Circuito | Objetivo |
|---|---|
| zero | Medição determinística de \|0⟩ |
| x | Inversão de bit quântico |
| superposition | Distribuição probabilística com Hadamard |
| phase | Fase relativa H + S; distinção de estados na esfera de Bloch |
| bell_z | Correlação de duas medições em Z |
| bell_x | Correlação em X |
| ghz | Correlação de três qubits |

A etapa BB84 explora a diferença entre bases de preparação/medição, sifting,
interceptação e reenvio **inteiramente simulados**, erro de leitura e QBER.
Os resultados de medida são produzidos pelo Aer; NumPy gera os bits/bases
pseudorrandômicos para reprodutibilidade, não para segurança criptográfica.
O laboratório não produz chaves secretas.

Veja [fundamentos](docs/fundamentos.md), [modelo BB84](docs/bb84.md) e
[notebook com resultados registrados](notebooks/quantum_cryptography_lab.ipynb).

## Resultados reais do simulador

Execução local Qiskit 2.2.3 / Qiskit Aer 0.17.2, Python 3.12.16, seed inicial 42.

| Indicador | Resultado |
|---|---:|
| Circuitos | 7 |
| Shots por circuito | 2.048 |
| Medidas dos 7 circuitos | 14.336 |
| Cenários BB84 | 10 |
| Rodadas por cenário | 4.096 |
| Total de rodadas BB84 | 40.960 |
| Bell Z: resultado 00 | 1.001 (48,88%) |
| Bell Z: resultado 11 | 1.047 (51,12%) |

### BB84 sem ruído de leitura

| Interceptação simulada | QBER observado | QBER teórico |
|---:|---:|---:|
| 0% | 0,00% | 0,00% |
| 25% | 6,11% | 6,25% |
| 50% | 12,71% | 12,50% |
| 75% | 18,97% | 18,75% |
| 100% | 24,83% | 25,00% |

Na condição de interceptação total, o QBER observado de 24,83% é próximo do
valor teórico de 25%, com intervalo de Wilson de aproximadamente 23,01% a 26,75%.
Sem interceptação e com 3% de erro de leitura, o QBER observado foi de 3,32%.
Com interceptação total e 3% de erro de leitura, foi de 26,49% (teórico 26,50%).
As diferenças esperadas decorrem de amostragem finita.

- [Resumo de execução](artifacts/summary.json)
- [Cenários e estimativas BB84](artifacts/bb84_scenarios.csv)
- [Resultados dos circuitos](artifacts/circuit_counts.csv)

## Dashboard interativo

Quatro abas: visão geral dos resultados, estados quânticos (esfera de Bloch),
simulação de circuitos e simulação BB84. É possível alterar parâmetros, executar
Qiskit Aer nativamente, analisar probabilidades e exportar métricas agregadas.

## Como executar

Requer Python 3.11–3.13 (validado em Python 3.12) e acesso aos pacotes Python na
instalação. Nenhuma conta IBM Quantum, token ou dispositivo físico é necessário.

```bash
git clone https://github.com/ricardoleite21-chronos/ifsuldeminas-quantum-cryptography-lab.git
cd ifsuldeminas-quantum-cryptography-lab
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export PYTHONPATH=src
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "src"
```

### Pipeline e reprodutibilidade

```bash
python -m quantum_lab.cli --out output
python scripts/verify_artifacts.py
```

Para alterar a carga: `python -m quantum_lab.cli --rounds 8192 --shots 4096 --seed 123`.
A verificação byte a byte refere-se às configurações e versões padrão; plataformas
diferentes podem produzir pequenas diferenças de ponto flutuante ou amostragem.
Não é necessário alterar os artefatos versionados para experimentar outros parâmetros.

### Dashboard

```bash
python -m streamlit run app.py
```

Acesse http://localhost:8501. Por padrão o painel usa os artefatos preparados
no repositório e realiza novas simulações em memória. Para usar outra execução,
defina a variável QUANTUM_ARTIFACTS apontando para o diretório correspondente.

### Notebook e relatório visual

```bash
python scripts/build_notebook.py --mode python
python scripts/render_report.py
```

O modo python verifica e executa as células exatas sequencialmente, em namespace
compartilhado, registrando outputs. O modo `--mode jupyter` valida por kernel
Jupyter real quando os sockets locais estiverem disponíveis. O notebook versionado
registra explicitamente seu modo de execução. A prévia estática usa artifacts/.

### Testes e CI local

```bash
python -m pytest --cov=quantum_lab --cov=app --cov-report=term-missing
python -m ruff check .
bash scripts/ci_local.sh
```

### Docker

```bash
docker compose up --build
```

O painel estará em http://localhost:8501 quando o Docker Engine estiver em
execução. A imagem é configurada para usuário não-root; o Compose publica a
porta somente no loopback. Para testar build, início, endpoint HTTP e limpeza:
`bash scripts/smoke_compose.sh`. O GitHub Actions executa a rotina funcional,
notebook pelo kernel Jupyter e smoke test Docker Compose após publicação do workflow.

## Validação

| Componente | Situação | Evidência |
|---|---|---|
| Qiskit / Qiskit Aer nativos | Executados | [Execução](docs/evidencias/execucao.json) |
| Circuitos e BB84 | 7 circuitos e 10 cenários simulados | [Resultados](artifacts/summary.json) |
| Testes automatizados | 42 aprovados, cobertura reportada de 99% | [Pytest](docs/evidencias/pytest.txt) |
| Notebook | 7 células executadas diretamente em Python; kernel bloqueado no ambiente | [Log](docs/evidencias/notebook.txt) |
| Dashboard | AppTest e HTTP local verificados | [Health check](docs/evidencias/streamlit.txt) |
| Reprodutibilidade | Relatórios gerados novamente e comparados | [Comparação](docs/evidencias/reproducibilidade.txt) |
| CI funcional local | Executada com sucesso | [Log completo](docs/evidencias/ci-local.txt) |
| Ruff | Aprovado | [Lint](docs/evidencias/ruff.txt) |
| Docker Compose | CLI nativa aprovou configuração | [Compose](docs/evidencias/compose-config.txt) |
| Dockerfile | Hadolint aprovado (exceção documentada para versão Debian de libgomp1) | [Hadolint](docs/evidencias/hadolint.txt) |
| Docker Engine | Build/execução bloqueados por restrição de acesso ao daemon | [Tentativa](docs/evidencias/docker-runtime.txt) |
| GitHub Actions | Actionlint aprovado; runner remoto após publicação | [Actionlint](docs/evidencias/actionlint.txt) |

Os badges refletem evidências locais, não uma execução remota do GitHub Actions.
O projeto não foi submetido a uma QPU física, não contempla QKD operacional,
autenticação clássica, correção de erros e amplificação de privacidade.
Não é uma ferramenta para uso produtivo de criptografia.

## Estrutura

```text
.
├── .github/workflows/       # Pipeline e smoke test
├── .streamlit/              # Tema e configuração
├── app.py                   # Dashboard interativo
├── artifacts/               # Resultados reproduzíveis
├── docs/                    # Fundamentos, BB84, certificado, evidências
├── notebooks/               # Experimentos e resultados
├── scripts/                 # CI, relatório, notebook e verificação
├── src/quantum_lab/         # Circuitos, BB84, relatório e CLI
├── tests/                   # Testes de circuitos, protocolo, dashboard
├── Dockerfile
├── compose.yaml
└── requirements*.txt
```

## Referências e licença

[Fontes acadêmicas e oficiais](docs/referencias.md). Código e documentação autoral
sob [MIT](LICENSE); material institucional e certificado não estão licenciados
sob MIT. Veja [NOTICE](NOTICE.md).
