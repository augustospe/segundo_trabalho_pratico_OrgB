# Análise de hierarquia de cache com o simulador gem5

Estudo do impacto de parâmetros da cache (tamanho e associatividade da L1, tamanho da L2) no desempenho de dois programas com perfis de memória diferentes, usando o simulador de arquitetura **gem5** com uma CPU x86 *out-of-order*.

Trabalho prático da disciplina **INF01113 – Organização de Computadores B** (UFRGS, Instituto de Informática).

## Principais conclusões

- **A cache só ajuda quando os dados não cabem nela.** O Insertion Sort (~4 KB de dados) cabe inteiro na L1 e não mudou em nenhuma configuração (taxa de miss da L1 de dados de 0,027%).
- **A FFT (~128 KB de dados) se beneficiou das mudanças na L1:** dobrar a L1 cortou os misses da cache de dados pela metade (0,30% → 0,15%), com IPC +2,68% e tempo −2,61%.
- **Aumentar a associatividade foi a melhor relação custo-benefício:** passar a L1 de 2 para 4 vias deu o maior ganho (IPC +2,78%, tempo −2,70%) sem aumentar a capacidade.
- **Dobrar a L2 não teve efeito:** os dados já cabiam na L2 de 1 MB; os resultados foram idênticos até o último ciclo.
- **Mais hardware não significa ganho proporcional:** dobrar a L1 rendeu só +1,01% de IPC médio.

## Metodologia

### Benchmarks

| Programa | Características | Dados | Instruções |
|---|---|---|---|
| [FFT](benchmarks/fft.cpp) | FFT recursiva (Cooley-Tukey, radix-2), N = 4096, números complexos e ponto flutuante; resultado validado pelo teorema de Parseval | ~128 KB | 32,5 milhões |
| [Insertion Sort](benchmarks/insertion.c) | Ordenação de 1000 inteiros, laços aninhados e acesso sequencial | ~4 KB | 3,8 milhões |

Os dois usam entrada fixa e determinística, para que todas as configurações executem exatamente as mesmas instruções.

### Configurações

A **configuração comum** altera 3 parâmetros em relação à configuração base fornecida na disciplina. Cada variação muda **um único parâmetro** a partir dela.

| Parâmetro | Base | Configuração comum |
|---|---|---|
| Associatividade da L1 | 4 vias | 2 vias |
| Tamanho da L2 | 4 MB | 1 MB |
| Entradas do ROB | 40 | 64 |

| Variação | Parâmetro alterado | Efeito esperado |
|---|---|---|
| L1 64 KB | Tamanho da L1: 32 KB → 64 KB | Menos misses na L1 quando os dados não cabem nela |
| L1 4 vias | Associatividade da L1: 2 → 4 vias | Menos conflitos na L1 |
| L2 2 MB | Tamanho da L2: 1 MB → 2 MB | Menos misses na L2 quando os dados não cabem nela |

Demais características: CPU `DerivO3CPU` a 2 GHz, L1 de instruções e de dados separadas (32 KB), L2 unificada (8 vias), memória DDR3-1600. Detalhes em [`configs/base/O3System.py`](configs/base/O3System.py).

## Resultados

Dados completos em [`results/results.csv`](results/results.csv).

| Programa | Configuração | IPC | Tempo (ms) | Miss rate L1d |
|---|---|---|---|---|
| FFT | Comum | 0,8714 | 18,638 | 0,30% |
| FFT | L1 64 KB | 0,8948 | 18,151 | 0,15% |
| FFT | L1 4 vias | 0,8956 | 18,135 | 0,24% |
| FFT | L2 2 MB | 0,8714 | 18,638 | 0,30% |
| Insertion Sort | Comum | 1,4388 | 1,328 | 0,027% |
| Insertion Sort | L1 64 KB | 1,4388 | 1,328 | 0,026% |
| Insertion Sort | L1 4 vias | 1,4388 | 1,328 | 0,026% |
| Insertion Sort | L2 2 MB | 1,4388 | 1,328 | 0,027% |

<p align="center">
  <img src="results/figures/param1_ipc.png" width="48%">
  <img src="results/figures/param1_tempo.png" width="48%">
</p>
<p align="center">
  <img src="results/figures/param2_ipc.png" width="48%">
  <img src="results/figures/param2_tempo.png" width="48%">
</p>
<p align="center">
  <img src="results/figures/param3_ipc.png" width="48%">
  <img src="results/figures/param3_tempo.png" width="48%">
</p>
<p align="center">
  <img src="results/figures/ipc_medio.png" width="48%">
  <img src="results/figures/tempo_medio.png" width="48%">
</p>

## Como reproduzir

O gem5 usado é o commit [`dbeeb96`](https://github.com/gem5/gem5/commit/dbeeb9693c8ab364fca7cf01817c9628252af652) (2017), que exige Python 2 e um compilador antigo. Por isso a compilação é feita num container Docker com Ubuntu 16.04.

```bash
# 1. Container com Ubuntu 16.04 (este repositório montado em /work)
sudo docker run -it --name gem5 -v "$PWD":/work ubuntu:16.04 bash

# 2. Dependências e compilação do gem5 (demora; use -j1 ou -j2 em máquinas com pouca RAM)
apt update && apt install -y build-essential git m4 scons python python-dev \
  zlib1g-dev libprotobuf-dev protobuf-compiler libgoogle-perftools-dev
git clone https://github.com/gem5/gem5.git /gem5 && cd /gem5
git checkout dbeeb9693c8ab364fca7cf01817c9628252af652
scons build/X86/gem5.opt -j2

# 3. Gerar as configurações, rodar as 8 simulações e extrair os resultados
bash /work/scripts/make_configs.sh /work/configs/base
bash /work/scripts/run_all.sh /work/benchmarks /work/sim_out
bash /work/scripts/extract_results.sh /work/sim_out > /work/results/results.csv
```

Fora do container, para refazer os gráficos:

```bash
pip install matplotlib
python3 scripts/plot_results.py results/results.csv results/figures
```

## Estrutura

```
├── benchmarks/          código dos programas simulados
├── configs/base/        configuração base do sistema simulado (CPU, caches, memória)
├── scripts/
│   ├── make_configs.sh      gera a configuração comum e as 3 variações
│   ├── run_all.sh           compila os programas e roda as simulações
│   ├── extract_results.sh   extrai IPC, tempo e taxas de miss dos stats.txt
│   └── plot_results.py      gera os gráficos
├── results/             resultados (CSV) e gráficos
└── docs/                apresentação do trabalho
```

## Autor

**Antônio Augusto Specht** — Ciência da Computação, UFRGS

Os arquivos em `configs/base/` foram fornecidos pela disciplina como configuração base; o restante do código é de autoria própria.
