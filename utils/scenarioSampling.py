"""
Autor: Oscar Vargas Pabon

Aqui tengo lo relacionado con el 'sampling' pseudo-aleatorio de escenarios de irrupcion

Realmente esto se relaciona mas con la codificacion de los escenarios en un entero de la manera que 
	el bit i-esimo corresponda a la arista i-esima (segun un orden arbitrario que debe de mantenerse).

"""


class EdgeCoding():
	"""
	Se encarga en realizar traducciones de representaciones de listas de aristas a entero y viceversa, para
		los escenarios.

	Attributes
	----------
	__ind_allEdges : un arreglo en donde __ind_allEdges[i] guarda la arista que esta asociada con el i-esimo
						bit en la representacion en enteros.
	__allEdges_ind : un mapa en donde __allEdges_ind[u,v] guarda el numero del bit que representa la arista
						(u,v)

	Methods
	-------
	encode : transforma de listas de aristas a entero
	decode : transforma de entero a listas de aristas
	"""
	def __init__( self, mImpedancia:list[list[float]] ):
		"""
		Hace el preprocesamiento para llenar la informacion de los atributos. Lo hace en tiempo
			O(len(mImpedancia)**2)

		Parameters
		----------
		mImpedancia : el grafo en representacion matricial al que se le quiere codificar/decodificar
		"""
		dim = len(mImpedancia);
		self.__ind_allEdges, self.__allEdges_ind = [], {};
		# construyo ind_allEdges y allEdges_ind, que me permitiran codificar y decodificar los escenarios
		for row in range(dim):
			for col in range(dim):
				if ( mImpedancia[row][col] > 0 ):
					self.__allEdges_ind[row,col] = len(self.__ind_allEdges);
					self.__ind_allEdges.append( (row,col) );

	def encode( self, scenario:list[tuple] ) -> int:
		"""
		Transforma de representacion de lista de aristas a entero. Esto lo hace en tiempo lineal con respecto
			al tamaño de 'scenario'
		
		Parameters
		----------
		scenario: un escenario representado en lista de aristas
		"""
		res:int=0;
		for u,v in scenario:
			res = res | (1<<self.__allEdges_ind[u,v]);
		return res;
	def decode( self, scenario:int ) -> list[tuple]:
		"""
		Transforma de representacion en entero a lista de aristas. Esto lo hace en tiempo lineal en la cantidad
			de bits inicialmente en 'scenario'

		Parameters
		----------
		scenario : un escenario representado en enteros
		"""
		res:list[tuple] = [];
		while ( scenario != 0 ):
			# guardo en act 000...00001000...0000 donde el 1 es el Least-Significant-Bit
			act = scenario&(-scenario);
			# remuevo el bit en act de scenario 
			scenario = scenario & (~act);
			# hallo el indice del bit en act
			ind = act.bit_length()-1;
			res.append( (self.__ind_allEdges[ind]) );
		return res;
	def edgeAmount( self ) -> int:
		"""
		Retorna la cantidad de aristas en el grafo
		"""
		return len(self.__ind_allEdges);
