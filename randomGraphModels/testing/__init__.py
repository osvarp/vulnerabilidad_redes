"""
Autor: Oscar Vargas Pabon

Este archivo es para que python reconozca la carpeta como un 'package'.

Tambien aprovecho y añado utils al path
"""

import os
from sys import path
# https://stackoverflow.com/questions/5137497/find-the-current-directory-and-files-directory
dir_path = os.path.dirname(os.path.realpath(__file__))
path.insert(0, "\\".join(dir_path.split("\\")[:-1]) );
# añado \utils al path para poder llamarlo
path.insert(0, "\\".join(dir_path.split("\\")[:-2])+'\\utils' );
# añado \utils al path para poder llamarlo