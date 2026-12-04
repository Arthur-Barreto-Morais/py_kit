import shlex
import os

from siesta import neb

#from siesta import sym_finder as sf

path_psml = os.path.join(os.path.dirname(__file__), "siesta", "Siesta_Standart_psml", "Scalar_Relativistic")

print("Choose the program:")
print("1 - SIESTA")
print("2 - Quantum Expresso (QE)")

programa = input("\nOpção: ").strip()

if programa == "1":
    parser = neb.Get_parser()        
    parser.print_help()

    while True:
        linha = input("\nChoose the arguments: ")
        try:
            args = parser.parse_args(shlex.split(linha))
            break
        except SystemExit:
            print("\nERROR.")

    with open("Arguments_neb.txt", 'w') as f:
        for key, value in vars(args).items():
            f.write(f"{key} = {value}\n")   
        
    neb.Neb_code(args, path_psml)    

elif programa == "2":
    print("QE ainda não implementado.")

else:
    print("Opção inválida.")