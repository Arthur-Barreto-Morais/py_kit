# py_kit

Conjunto de ferramentas em Python para automatizar o fluxo de trabalho de cálculos de primeiros princípios com o código **[SIESTA](https://siesta-project.org/siesta/)**, com foco em sistemas **2D** (monocamadas com vácuo), mas com suporte também a sistemas 3D.

O kit cobre desde a criação do arquivo `.fdf` a partir de uma estrutura `.XSF` até o pós-processamento de fônons e o cálculo de barreiras de energia com NEB.

## Fluxograma
<img width="4371" height="2693" alt="Fluxogram_Code" src="https://github.com/user-attachments/assets/f9a5a1c9-8a19-42f3-8c2e-a419c0058987" />


## Funcionalidades

| Módulo | O que faz |
|---|---|
| **Criação de `.fdf`** | Gera o arquivo de entrada do SIESTA (otimização, bandas/DOS, fônons ou dinâmica molecular) a partir de um `.XSF`, preenchendo vetores de rede, posições, espécies químicas e pseudopotenciais `.psml`. |
| **Teste de k-points** | Cria uma pasta por valor de k-points (`kp/kp_N`) já com o `.fdf` ajustado, pronta para rodar. |
| **Path finder** | Obtém o caminho de alta simetria (via ASE) e escreve o bloco `BandLines`. Detecta automaticamente se a célula é 2D ou 3D. |
| **Phonons** | Prepara os cálculos de supercélulas deslocadas com o Phonopy, roda no SIESTA e gera a estrutura de bandas de fônons. |
| **NEB / CI-NEB** | Calcula caminhos de energia mínima (NEB → DyNEB → CI-NEB opcional) usando ASE com um calculador SIESTA próprio. |
| **Simetria** | Determina grupo espacial e grupo pontual a partir de um `.XV` (ASE + spglib), para estruturas 2D e 3D. |
| **Run** | Executa os cálculos com `mpirun` para cada tipo de cálculo. |

## Estrutura do repositório

```
py_kit/
├── main.py                  # Menu interativo (criação de .fdf, k-points, path finder)
├── run.py                   # Executa os cálculos no SIESTA (opt, bnd, pho, kp)
├── neb.py                   # Ponto de entrada dos cálculos NEB
└── siesta/
    ├── file_creator/        # create.py, options.py, writer.py
    ├── k_points/            # k_point.py
    ├── path_finder/         # path_finder.py
    ├── phonon/              # create_pho.py, phonopy.py
    ├── neb/                 # neb.py, my_calc.py (calculador ASE para o SIESTA)
    ├── sym_finder/          # sym.py
    ├── tools/               # chemical.py, obtain_info.py
    └── Siesta_Standart_psml/
        └── Scalar_Relativistic/   # pseudopotenciais .psml
```

## Requisitos

- Python 3.9+
- [SIESTA 5.x](https://siesta-project.org/siesta/) compilado com MPI
- `mpirun` disponível no sistema
- Bibliotecas Python:
  - [`ase`](https://wiki.fysik.dtu.dk/ase/) (3.23 ou superior, por causa do `ase.mep`)
  - `numpy`
  - `spglib`
  - `periodictable`
  - [`phonopy`](https://phonopy.github.io/phonopy/) com interface para o SIESTA (`phonopy-init --siesta`), necessário apenas para fônons

```bash
git clone https://github.com/Arthur-Barreto-Morais/py_kit.git
cd py_kit
pip install ase numpy spglib periodictable phonopy
```
## Instalação com Miniconda

Baixe e instale o [Miniconda](https://docs.anaconda.com/miniconda/) (Linux):

```bash
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
```

Aceite a licença, mantenha o diretório padrão e responda `yes` ao `conda init`. Feche e reabra o terminal.

Clone o repositório e crie o ambiente:

```bash
git clone https://github.com/Arthur-Barreto-Morais/py_kit.git
cd py_kit
conda create -n py_kit python=3.11
conda activate py_kit
conda install -c conda-forge ase numpy spglib periodictable
pip install phonopy   # apenas para fônons
```

Sempre ative o ambiente antes de usar o kit:

```bash
conda activate py_kit
python main.py
```

> O SIESTA e o MPI (`mpirun`) são instalados à parte.

## Configuração

O caminho do executável do SIESTA está definido diretamente nos scripts. Antes de usar, edite a variável `Siesta_path` em:

- `run.py`
- `neb.py`

```python
Siesta_path = "/home/usr/bin/siesta-5.0.0/MPICH2/bin/siesta"
```

Os pseudopotenciais são buscados automaticamente em `siesta/Siesta_Standart_psml/Scalar_Relativistic` e copiados para a pasta de trabalho.

## Uso

### 1. Criar o arquivo `.fdf`

Coloque a estrutura `label.XSF` na pasta de trabalho e execute:

```bash
python main.py
```

Escolha `1 - SIESTA` e depois `1 - Create fdf file`. O programa mostra o `--help` e pede os argumentos.

| Argumento | Descrição | Padrão |
|---|---|---|
| `-l` | Label do sistema (obrigatório) | — |
| `-t` | Tipo: `opt`, `bnd`, `pho` ou `dm` (obrigatório) | — |
| `-k` | Pontos k na grade Monkhorst-Pack | `1` |
| `-n` | Número de átomos | lido do `.XSF` |
| `-el` | Elementos, em ordem | lido do `.XSF` |
| `-run` | Tipo de execução: `CG`, `Broyden`, `FIRE`, `Nose`, `FC` | `CG` |
| `-bs` | Tamanho da base | `DZP` |
| `-mesh` | `MeshCutoff` (Ry) | `400.0` |
| `-scf` | Critério de convergência do SCF | `1e-6` |
| `-md` | Critério de força na otimização (eV/Å) | `0.01` |
| `-steps` | Número de passos de MD/otimização | `500` |
| `-s` | Spin polarizado | desligado |
| `-d3` | Correção de dispersão Grimme D3(BJ) | desligado |
| `-dc` | Correção de dipolo para slab | desligado |
| `-cf` | Libera a célula (`MD.VariableCell`) | célula livre em `opt` |
| `-sv` | Não reaproveita a matriz densidade salva (`DM.UseSaveDM`) | reaproveita |
| `-xv` | Reaproveita o arquivo `.XV` (`MD.UseSaveXV`) | desligado |
| `-Fin` / `-Fout` | Formato das coordenadas de entrada/saída: `A` (Å) ou `F` (fracionárias) | `A` |
| `-Tin` / `-Tgt` | Temperatura inicial/alvo da dinâmica (K) | `300` |

Exemplos:

```text
# Otimização com spin polarizado e 10 k-points
-l label -t opt -s -k 10

# Bandas com Grimme D3(BJ), MeshCutoff de 900 Ry e correção de dipolo
-l label -t bnd -d3 -dc -mesh 900
```

Os argumentos usados ficam salvos em `Arguments.txt`.

### 2. Rodar o cálculo

```bash
python run.py -l label -n 16 -t opt
```

| Argumento | Descrição | Padrão |
|---|---|---|
| `-l` | Label do sistema | — |
| `-n` | Número de processadores | `16` |
| `-t` | Tipo: `opt`, `bnd`, `pho`, `dm`, `kp` | — |

A saída do SIESTA é gravada em `log.out`.

### 3. Teste de k-points

Depois de uma otimização (precisa de `label.fdf`, `label.XV` e `label.DM`):

```bash
python main.py       # opção 1 (SIESTA) → 2 (K_point)
```

```text
-l label -k 4 6 8 10 12 -d 2
```

Isso cria `kp/kp_4`, `kp/kp_6`, ... com o `.fdf` ajustado (célula fixa, `MD.Steps 0` e novo `kgrid_Monkhorst_Pack`). Em seguida:

```bash
python run.py -l label -t kp
```

### 4. Caminho de alta simetria

```bash
python main.py       # opção 1 (SIESTA) → 3 (path_finder)
```

```text
-l label -p
```

Lê `label.XV` (ou `label.XSF`, convertendo para `.XV`), identifica se a estrutura é 2D (vácuo mínimo de 7 Å ao longo de `c`) e imprime o bloco `BandLines` pronto para o `.fdf`. Com `-p`, imprime também os parâmetros da célula e o caminho do ASE. Em cálculos `-t bnd`, esse bloco é inserido automaticamente no `.fdf`.

### 5. Fônons

1. Gere o `.fdf` com `-t pho` pelo `main.py`. O programa pede os argumentos do Phonopy:

   | Argumento | Descrição |
   |---|---|
   | `-d` | Dimensão: `2` (2D) ou `3` (3D) |
   | `-r` | Replicação da célula unitária (1 a 20) |

2. O programa cria `header.fdf`, executa `phonopy-init` e organiza as supercélulas deslocadas em pastas `sc_*/`, cada uma com seu `input.fdf`.
3. Rode tudo e faça o pós-processamento:

   ```bash
   python run.py -l label -n 16 -t pho
   ```

   O `run.py` executa o SIESTA em cada `sc_*`, monta o `band.conf` (usando o caminho de alta simetria de `label_sym`, ou seja, `label_sym.XV` ou `label_sym.XSF`), calcula as constantes de força e gera `band.yaml` e `label_band.pdf`.

### 6. NEB / CI-NEB

Na pasta de trabalho, tenha:

- `initial.XSF` e `final.XSF` (estados inicial e final)
- `label.fdf` (arquivo de entrada base do SIESTA)

```bash
python neb.py -l label -n 7 -np 16 -ci
```

| Argumento | Descrição |
|---|---|
| `-l` | Label do arquivo `.fdf` |
| `-n` | Número de imagens (incluindo inicial e final) |
| `-np` | Número de processadores |
| `-ci` | Executa também a etapa CI-NEB (opcional) |

Etapas executadas (BFGS, `k = 0.10`, tangente `improvedtangent`, PBC `[True, True, False]`):

1. Interpolação das imagens entre `initial.XSF` e `final.XSF`.
2. **NEB**, com `fmax = 1.0` eV/Å (relaxação grosseira).
3. **DyNEB**, com `fmax = 0.1` eV/Å.
4. **CI-NEB** (se `-ci`), com `fmax = 0.05` eV/Å.

Cada imagem roda em `neb/image_i/`. Saídas: `neb_final.traj`, `Dy_neb_final.traj`, `CI_neb_final.traj`, além dos logs (`neb.log`, `Dy_neb.log`, `CI_neb.log`) e trajetórias de relaxação.

O calculador `siesta.neb.my_calc.Siesta` reescreve o bloco `AtomicCoordinatesAndAtomicSpecies` do `.fdf` de cada imagem, executa o SIESTA, lê a energia total do `log.out` e as forças do arquivo `.FA`.

### 7. Simetria (grupo espacial e pontual)

```bash
python sym.py -xv label.XV
python sym.py -xv label.XV --symprec 1e-4 1e-3 1e-2
python sym.py -xv label.XV --dim 2 --vacuum 8
```

| Argumento | Descrição | Padrão |
|---|---|---|
| `-xv` | Arquivo `.XV` do SIESTA | — |
| `--symprec` | Tolerância(s) de simetria em Å | `1e-5 … 1e-1` |
| `--dim` | Força 2D ou 3D | detecção automática |
| `--vacuum` | Vácuo mínimo (Å) para considerar 2D | `6.0` |

Para estruturas 2D, o grupo espacial reportado é o do cristal 3D formado pela célula com vácuo (o spglib não classifica *layer groups*); o grupo pontual é o mesmo da monocamada.

## Fluxo de trabalho típico

```
estrutura.XSF
     │
     ▼
 main.py (opt) ──► run.py -t opt ──► teste de k-points ──► run.py -t kp
     │
     ├──► main.py (bnd) ──► run.py -t bnd      (bandas e PDOS)
     ├──► main.py (pho) ──► run.py -t pho      (fônons)
     └──► neb.py                               (barreiras de energia)
```

## Status

- SIESTA: suportado.
- Quantum ESPRESSO (QE): ainda não implementado.
