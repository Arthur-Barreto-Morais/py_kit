import os

from siesta import neb

path_psml = os.path.join(os.path.dirname(__file__), "siesta", "Siesta_Standart_psml", "Scalar_Relativistic")

parser = neb.Get_parser()
args = parser.parse_args()     
parser.print_help()

neb.Neb_code(args, path_psml)    

