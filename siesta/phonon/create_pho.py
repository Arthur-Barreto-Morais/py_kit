from siesta.file_creator import writer as wt
from siesta.tools import obtain_info as oi
from . import phonopy as ph
import shlex
import periodictable as pt

def Create_Phonon(args):
    """ This function construct the "header.fdf" file, necessary for phonon calculations"""

    fdf_file = "header.fdf"

    with open(fdf_file, 'w') as f:
   
        f.write(wt.Write_Header(args)+"\n"+"\n")     

    parser = ph.Get_parser()
    parser.print_help()      

    while True:

        linha = input("\nChoose the arguments: ")
        
        try:
            
            ph_args = parser.parse_args(shlex.split(linha))
            break
        
        except SystemExit:
            
            print("\nERROR.")         

    with open("Arguments_pho.txt", 'w') as f:
        for key, value in vars(ph_args).items():
            f.write(f"{key} = {value}\n")

    Pho_elements(args)

    var_num, var_elements = oi.Get_XSF(args)

    if ph_args.dimension == 2:

        var_num = var_num * ph_args.replication * ph_args.replication 

    elif ph_args.dimension == 3:

        var_num = var_num * ph_args.replication * ph_args.replication * ph_args.replication

    oi.Add_nums("header", var_num, var_elements)
    
    ph.Phonopy(args, ph_args)

    return

def Pho_elements(args):
    """Gets the chemical species information (index, atomic number (Z) and symbol) from the "pos.dat" file, related to the .XSF file provided by the user"""

    species = {}

    with open("pos.dat", 'r') as f:
        
        for line in f:
            
            line = line.strip()

            if not line or line.startswith("#"):
                
                continue

            data = line.split()
            symbol = data[5]

            if symbol not in species:

                number = len(species) + 1
                Z = pt.elements.symbol(symbol).number

                species[symbol] = {"Number": number,"Z": Z}
    
    aux_elements = ""
    
    for symbol, info in species.items():

        Z = pt.elements.symbol(symbol).number
        aux_elements += f"{info['Number']} {Z} {symbol}\n"


    with open(f"{args.label}.fdf", 'r') as f:

        lines = f.readlines()

    new_lines = []
    in_block = False

    with open("pos.dat", 'r') as f:

        pos = f.readlines()

    for line in lines:

        if "%block ChemicalSpeciesLabel" in line:

            new_lines.append(line)
            new_lines.extend(aux_elements)
            in_block = True
            continue
        
        if "%endblock ChemicalSpeciesLabel" in line:

            new_lines.append(line)
            in_block = False
            continue
        
        if not in_block:

            new_lines.append(line)
    
    with open(f"{args.label}.fdf", 'w') as f:

        f.writelines(new_lines)

    if args.type == "pho":

        with open("header.fdf", 'r') as f:
            lines = f.readlines()

        new_lines = []
        in_block = False

        for line in lines:

            if "%block ChemicalSpeciesLabel" in line:
                new_lines.append(line)
                new_lines.extend(aux_elements)
                in_block = True
                continue

            if "%endblock ChemicalSpeciesLabel" in line:
                new_lines.append(line)
                in_block = False
                continue

            if not in_block:
                new_lines.append(line)

        with open("header.fdf", 'w') as f:
            f.writelines(new_lines)

    return