"""
Para que  considere la carpeta como parte de un 'package'.

Ademas tengo aca el codigo para que pueda acceder a los archivos en utils
"""

# ¿No es necesario?
import os
from sys import path
# https://stackoverflow.com/questions/5137497/find-the-current-directory-and-files-directory
dir_path = os.path.dirname(os.path.realpath(__file__))
path.insert(0, "\\".join(dir_path.split("\\")[:-1]) );
path.insert(0, "\\".join(dir_path.split("\\")[:-2])+'\\deprecated_stuff' );
#path.insert(0, "\\".join(dir_path.split("\\")[:-1])+'\\flowModel' );
#path.insert(0, "\\".join(dir_path.split("\\")[:-1])+'\\utils' );
# añado \\utils al path para poder llamarlo

