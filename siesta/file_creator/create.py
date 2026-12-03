from . import writer as wt
from siesta.tools import chemical
from siesta.path_finder import path_finder as pf
 
def Create(args,dir,path_psml):
    """ This function organize others functions that write the information blocks belonging to the FDF file"""

    fdf_file = args.label + ".fdf"

    with open(fdf_file, 'w') as f:

        f.write(wt.Label_of_System(args)+"\n"+"\n")

        f.write(wt.Input_Parameters(args)+"\n"+"\n")

        f.write(wt.Structural_Info(args)+"\n"+"\n")

        if args.type == "bnd":

            args.info = False
            path_block = pf.Run(args)
            f.write(wt.Bands_and_DOS_Info(args, path_block)+"\n"+"\n")

        f.write(wt.Theoretical_Info(args)+"\n"+"\n")

        f.write(wt.SCF_Info(args)+"\n"+"\n")
        
        f.write(wt.MD_Info(args)+"\n"+"\n")

        f.write(wt.Grimme_Info(args)+"\n"+"\n")

        f.write(wt.Re_Run_Info(args)+"\n"+"\n")

        f.write(wt.Write_Output(args)+"\n"+"\n")

        if args.elements is not None:
            
            chemical.Psml_find(fdf_file = args.label + ".fdf", dir = dir, path_psml = path_psml)  

    return


