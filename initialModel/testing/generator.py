"""
Autor: Oscar Vargas Pabon
Este archivo busca generar casos de prueba aleatorios para verificar el codigo.
"""

import random, sys
# El mayor valor que genera en las matrices
maxValue = 30

def getMat( vertex:int, densidadArcos:float ) -> list[list[int]]:
	"""
	Parameters
	----------
	vertex : la cantidad de vertices
	densidadArcos : la probabilidad de que un arco pertenezca a la matriz/grafo

	Returns
	-------
	list[list[int]]
					Una matriz/grafo en donde si i==j entonces mat[i][j]==0
	"""
	mat = [ [ 0 for _ in range(vertex) ] for _ in range(vertex) ];
	for i in range(vertex):
		for j in range(vertex):
			if ( i!=j and random.random()*100 <= densidadArcos ):
				mat[i][j] = random.randint( 1, maxValue );
	return mat;

def printMatrix( mat:list[list[int]] ):
	"""
	Imprime a stdout una matriz.

	Parameters
	----------
	mat : la matriz a imprimir
	"""
	for i in range( len( mat ) ):
		for j in range( len( mat[i] ) ):
			print( "%d " %( mat[i][j] ), end="" );
		print();

def printUndirectedMat( vertex:int, densidadArcos:float ):
	"""
	Genera e imprime a stdout un grafo no-dirigido

	Parameters
	----------
	vertex : la cantidad de vertices
	densidadArcos : la probabilidad de que un arco pertenezca al grafo
	"""
	mat = getMat( vertex, densidadArcos );
	for i in range(vertex):
		for j in range( i ):
			mat[i][j] += mat[j][i];
			mat[j][i] = mat[i][j]
	printMatrix( mat );

def printMat( vertex:int, densidadArcos:float, minArco:int=0 ):
	"""
	Genera e imprime a stdout una matriz/grafo

	Parameters
	----------
	vertex : la cantidad de vertices
	densidadArcos : la probabilidad de que un arco pertenezca al grafo
	minArco : la cantidad minima de arcos que debería tener la matriz/grafo
	"""
	mat = getMat( vertex, densidadArcos );
	for _ in range(minArco):
		x, y = random.randint(0,vertex-1), random.randint(0,vertex-1);
		if ( x == y ) :
			x = (x+1)%vertex;
		# por si acaso
		if ( x != y ):
			mat[x][y] = random.randint( 1, maxValue );
	printMatrix( mat );


def main( casos:int, maxVertex:int, densidadArcos:float, maxCantArcos:int ):
	"""
	genera casos de prueba segun los parametros dados.

	Parameters
	----------
	casos : La cantidad de casos de prueba a generar
	maxVertex : la cantidad maxima de vertices que puede tener un caso
	densidadArcos : la probabilidad de que un arco pertenezca a un grafo
	maxCantArcos : la cantidad maxima de arcos a evaluar en cada escenario

	Other Parameters
	----------------
	mySeed : puede ser leida de sys.argv, esta se pasa a random.seed()
	"""
	if ( len(sys.argv) > 1 and sys.argv[1].isdigit() ):
		mySeed = int(sys.argv[1]);
		random.seed( mySeed );
		print( "Generado con la semilla -> |%d|" %(mySeed), file=sys.stderr );
	minVertex = max(1,maxVertex//2);
	print(casos)
	print();
	for _ in range( casos ):
		vertex = random.randint( minVertex, maxVertex );
		print( "%d %d" %( vertex, random.randint( 1, maxCantArcos ) ) );
		printUndirectedMat( vertex, densidadArcos )
		printMat( vertex, densidadArcos/2 );
		# reduzco densidadArcos para no explotar los casos
		printMat( vertex, densidadArcos/8, 1 );
		print();

if __name__ == "__main__":
	main( 
		casos = 100,
		maxVertex = 15,
		densidadArcos = 20,
		maxCantArcos = 1
		);
