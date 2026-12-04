import argparse as arg
import glob
import subprocess
import os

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

if args.type == "pho":

    args.label = "input"
    directory = [d for d in glob.glob("sc*") if os.path.isdir(d)]

    with open ("Arguments_pho.txt", "r") as f:
        line_1 = f.readlines().split()
        line_2 = f.readlines().split()

    for dir in directory:    

        Calculation(dir)

        pass

if args.type == "kp":

    with open ("Arguments_kp.txt", "r") as f:

        pass

    pass