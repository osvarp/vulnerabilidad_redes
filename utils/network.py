"""
Autor: Oscar Vargas Pabon

Me estaba enloqueciendo al manejarlos como argumentos separados
"""

class Graph:
	def __init__( self, dim:int ):
		self.t0 = [ [0 for _ in range(dim)] for _ in range(dim)];# Tiempo a flujo libre
		self.rt = [ [0 for _ in range(dim)] for _ in range(dim)];# Tiempo de reparar la arista
		self.dist=[ [0 for _ in range(dim)] for _ in range(dim)];# Distancia de la arista (km)
		self.cap=[ [1800 for _ in range(dim)] for _ in range(dim)];#capacidad de la via (vehiculos por hora)