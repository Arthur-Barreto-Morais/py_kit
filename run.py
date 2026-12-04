import argparse as arg
import glob
import subprocess
import os

from siesta.path_finder import path_finder as pf

def Get_parser():
    """Gets the calculation settings, provided by the user, saving the information within a parser variable"""

    parser = arg.ArgumentParser(prog = "Run", formatter_class = arg.RawDescriptionHelpFormatter, 
    description = "Program used to run calculations for SIESTA code", 
    epilog= """Some Examples: 
    1: 
        """)

    #######################################################################################################################################################################


    parser.add_argument("-l", dest = "label", type = str, metavar = "LABEL", required = True, help = "Label of file")
    parser.add_argument("-n", dest = "n_proc", type = int, required = False, default = 16, metavar = "N_PROC", help = "Number of Processors - (Default: 16)")
    parser.add_argument("-t", dest = "type", type = str, required = True, metavar = "TYPE", choices = ["opt","bnd","pho","dm","neb","kp"], help = "Types of calculation [opt, bnd, pho (phonons), dm (dynamic), neb, kp (k-points)]")
    
    return parser

parser = Get_parser()
args = parser.parse_args()

def Calculation(dir):
    """Calculates the SIESTA code"""

    command_run = ["/usr/bin/mpirun", "-np", str(args.n_proc), "/home/usr/bin/siesta-5.0.0/MPICH2/bin/siesta"]
    os.environ["OMP_NUM_THREADS"] = "1"
    fdf_aux = os.path.join(dir,f"{args.label}.fdf")
    out_aux = os.path.join(dir,"log.out")
            
    with open(out_aux, 'w') as f_out, open(fdf_aux, 'r') as f_in:
    
        subprocess.run(command_run, cwd = dir, stdin = f_in, stdout = f_out, stderr = subprocess.STDOUT, check = True)
    
    return

if args.type == "opt" or args.type == "bnd" or args.type == "md":

    dir = os.getcwd()
    Calculation(dir)

def Pos_Pho():

    print("Iniciando Pos_Pho()", flush=True)
    print("Diretório atual:", os.getcwd(), flush=True)

    with open ("Arguments_pho.txt", "r") as f:

        args.dimension = int(f.readline().split()[-1])
        args.replication = int(f.readline().split()[-1])

    args.info = False
    aux = args.label
    args.label = args.label + "_sym"
    bands_block = pf.Run(args)
    args.label = aux
    lines = bands_block.strip().split("\n")

    bands_v = []
    labels_v = []

    for line in lines:

        line = line.split()
        bands_v.append([float(x) for x in line[1:4]])
        labels_v.append(line[4])

    bands = " ".join(str(x) for row in bands_v for x in row)
    labels = " ".join(labels_v)

    with open("band.conf", 'w') as f:

        if args.dimension == 2: 

            f.write(f"DIM = {args.replication} {args.replication} 1 \n")

        if args.dimension == 3: 

            f.write(f"DIM = {args.replication} {args.replication} {args.replication} \n")

        f.write("PRIMITIVE_AXES = P \n")
        f.write(f"BAND = {bands} \n")
        f.write(f"BAND_POINTS = 200 \n")
        f.write(f"BAND_LABELS = {labels} \n")

    # Verifica os arquivos necessários
    if not os.path.exists("phonopy_disp.yaml"):
        raise FileNotFoundError("phonopy_disp.yaml não encontrado!")

    files = sorted(glob.glob("sc_*/input.FA"))

    if not files:
        raise FileNotFoundError("Nenhum arquivo sc_*/input.FA encontrado!")

    # Reúne as forças e gera FORCE_SETS
    command = ["phonopy-init", "--siesta", "-f", *files]

    result = subprocess.run(command, capture_output=True, text=True)

    print("PHONOPY-INIT:")
    print(result.stdout)
    print(result.stderr)

    if result.returncode != 0:
        raise RuntimeError("Falha na geração de FORCE_SETS!")

    if not os.path.exists("FORCE_SETS"):
        raise FileNotFoundError("FORCE_SETS não foi gerado!")

    # Calcula a dispersão de fônons
    command = ["phonopy", "-p", "-s", "--config", "band.conf"]

    result = subprocess.run(command, capture_output=True, text=True)

    print("PHONOPY:")
    print(result.stdout)
    print(result.stderr)

    if result.returncode != 0:
        raise RuntimeError("Falha no cálculo da dispersão!")

    if not os.path.exists("band.yaml"):
        raise FileNotFoundError("band.yaml não foi gerado!")

    # Gera o PDF
    command = [
        "phonopy-bandplot",
        "band.yaml",
        "-o",
        f"{args.label}_band.pdf"
    ]

    result = subprocess.run(command, capture_output=True, text=True)

    print(result.stdout)
    print(result.stderr)

    if result.returncode != 0:
        raise RuntimeError("Falha na geração do PDF!")

    print("Dispersão de fônons calculada com sucesso!")

    return


if args.type == "pho":

    aux = args.label
    args.label = "input"
    directory = [d for d in glob.glob("sc*") if os.path.isdir(d)]

    for dir in directory:    

        Calculation(dir)
    
    args.label = aux
    
    Pos_Pho()

if args.type == "kp":

    with open ("Arguments_kp.txt", "r") as f:

        pass

    pass