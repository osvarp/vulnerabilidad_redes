"""
Autor: Oscar Vargas Pabon

Me estaba enloqueciendo al manejarlos como argumentos separados
"""

def copy_mat(mat):
	return [row.copy() for row in mat];

class Graph:
	def __init__( self, dim:int ):
		self.t0 = [ [0 for _ in range(dim)] for _ in range(dim)];# Tiempo a flujo libre
		self.rt = [ [0 for _ in range(dim)] for _ in range(dim)];# Tiempo de reparar la arista
		self.dist=[ [0 for _ in range(dim)] for _ in range(dim)];# Distancia de la arista (km)
		self.cap=[ [1800 for _ in range(dim)] for _ in range(dim)];#capacidad de la via (vehiculos por hora)
	def copy( self ):
		cp = Graph(len(self.t0))
		cp.t0 = copy_mat(self.t0)
		cp.rt  = copy_mat(self.rt)
		cp.dist = copy_mat(self.dist)
		cp.cap = copy_mat(self.cap)
		return cp
class Objective:
	def __init__( self, dim:int ) :
		self.dem = [[0 for _ in range(dim)] for _ in range(dim) ] # OD del flujo
		self.predem = [[0 for _ in range(dim)] for _ in range(dim) ] # OD del preflujo
		self.delay = [[0 for _ in range(dim)] for _ in range(dim) ] # Delay para iniciar la distribucion
	def copy( self ):
		cp = Objective(len(self.dem))
		cp.dem  = copy_mat(self.dem)
		cp.predem = copy_mat(self.predem)
		cp.delay = copy_mat(self.delay)
		return cp;