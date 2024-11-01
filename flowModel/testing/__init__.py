"""
Autor: Oscar Vargas Pabon

Esto es para que python lo reconozca como un 'package' y pueda ser importado desde archivos mas bajos
	en el arbol de directorios

Añado tambien al path la carpeta anterior y utils
"""

from sys import path
import os

# https://stackoverflow.com/questions/5137497/find-the-current-directory-and-files-directory
dir_path = os.path.dirname(os.path.realpath(__file__))
path.insert(0, "\\".join(dir_path.split("\\")[:-1]) );
# añado el anterior directorio al path para poder importarlo
path.insert(0, "\\".join(dir_path.split("\\")[:-2])+"\\utils" );