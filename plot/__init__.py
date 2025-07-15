from sys import path
import os

# https://stackoverflow.com/questions/5137497/find-the-current-directory-and-files-directory
dir_path = os.path.dirname(os.path.realpath(__file__))
path.insert(0, "\\".join(dir_path.split("\\")[:-1]) );
# añado el anterior directorio al path para poder importarlo
path.insert(0, "\\".join(dir_path.split("\\")[:-1])+"\\src" );