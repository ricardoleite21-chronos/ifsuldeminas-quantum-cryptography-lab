# Fundamentos e experimentos

## Da computação clássica à quântica

Um bit clássico assume 0 ou 1. Um qubit puro pode ser escrito como
α|0⟩ + β|1⟩, com amplitudes complexas normalizadas: |α|² + |β|² = 1.
A medida em base Z oferece 0 ou 1 com essas probabilidades, não revela as
amplitudes diretamente e modifica o estado.

O vetor de Bloch de um qubit puro parametrizado por θ e φ é
(sen θ cos φ, sen θ sen φ, cos θ). O laboratório calcula essas coordenadas
por expectativas de operadores de Pauli no Statevector de Qiskit.

## Circuitos

| Experimento | Preparação | Estado / medição esperada |
|---|---|---|
| zero | nenhuma porta | 0 determinístico |
| x | X | 1 determinístico |
| superposition | H | 0 e 1 equiprováveis em Z |
| phase | H e S | estado \|+i⟩, 0 e 1 equiprováveis em Z |
| bell_z | H no q0, CX q0→q1 | 00 e 11 equiprováveis em Z |
| bell_x | circuito Bell, seguido por H em ambos | 00 e 11 equiprováveis ao medir em X |
| ghz | H no q0, CX para q1 e q2 | 000 e 111 equiprováveis em Z |

Mesmo distribuição em Z para |+⟩ e |+i⟩ não implica identidade de estados:
a fase relativa muda as expectativas X e Y. Os estados Bell/GHZ são construídos
idealmente no simulador; correlação em duas bases ajuda a explorar o modelo,
mas não é uma violação experimental de desigualdade de Bell.

O Qiskit usa convenção little-endian para a ordenação de bits nos resultados;
as correlações simétricas dos experimentos não são afetadas por essa escolha.
As distribuições empíricas, de 2048 shots, apresentam flutuação amostral.
A distância de variação total é metade da soma das diferenças absolutas das
probabilidades entre distribuição empírica e distribuição exata.

O notebook e o dashboard permitem repetir as medições em Qiskit Aer.
