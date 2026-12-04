import os

from siesta import neb

Siesta_path = "/home/usr/bin/siesta-5.0.0/MPICH2/bin/siesta"
path_psml = os.path.join(os.path.dirname(__file__), "siesta", "Siesta_Standart_psml", "Scalar_Relativistic")

parser = neb.Get_parser()
args = parser.parse_args()     
neb.Neb_code(args, path_psml, Siesta_path)    

