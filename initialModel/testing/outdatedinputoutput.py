"""
Autor: Oscar Vargas Pabon

Este archivo busca realizar el I/O de 'vulnerability_allCombination.py' para hacer las pruebas

	Entradas y Salidas que soporta:

Input:
	* archivo normal:
				<casos>
				##### para cada caso i
				<dim> <cantArcos>
				<Matriz de impedanciaT0>
				<Matriz de distancia >
				<Matriz OD>


	* basado en .tntp: lee un archivo compuesto por 
				<filename>.tntp
				p
				O1 D1 Demanda1
				...
				Op Dp Demandap
						del .tntp saca las matrices de impedanciaT0 y la distanceCost

Output:
	* stdout: Imprime por cada caso las aristas irrumpidas seguido del valor/indice asociado

	* pyvis: Muestra el grafo visualizado en pyvis. Cada arco esta escalado (en grosor) segun
				el peso relativo del indice/valor y permite visualizar esta cantidad al poner el mouse.

	* matplotlib: Similar a la visualización por pyvis pero menos interactiva (me gusto menos).
	
	* excel (.xlsx): usando xlsxwriter imprimo las aristas irrumpidas en una columna y el valor/indice
						en otra.
			

Notas: 
	* la visualización por grafo solo está bien definida para casos en donde los escenarios solo constan
		de una arista.
	* Un repositorio con varios archivos .tntp disponibles esta en:
		https://github.com/bstabler/TransportationNetworks

"""

import __init__

from sys import stdin, stderr

from vulnerability_allCombination import *
from vulnerability_randomCombination import *

from visualization import *

#########################################################################################################
######################################## Testing utilities ##############################################
#########################################################################################################

def main( maxIter:int=float('inf'), epsilon:float=1e-6, prnt:int=1, option:str="all",n:int=1000 ):
	"""
	Lee de stdin los casos a ejecutar e imprime a stdout
	las respuestas (con el mismo formato que el matlab)
	"""
	iterations = int(stdin.readline());
	for it in range(iterations):
		print( "progreso [%d/%d]" % ( it+1, iterations ), file=stderr );

		dim, cantArcos = map(int,myGetLine());
		mImpedancia = readMatrix( dim );
		mImpedanciaAerea = readMatrix( dim );
		matrizOD = readMatrix( dim );

		if ( option=="all" ):
			dat = vulnerabilityAllCombination( mImpedancia, mImpedanciaAerea, matrizOD, cantArcos );
			
			if(prnt&1 == 1 ): stdoutDatOutput( dat );
			if(prnt&2 == 2 ): displayFromDat(dat,matrizOD,dim,ind=it);
			if(prnt&4 == 4 ): excelDatOutput(dat,ind=it);
		elif ( option == "random" ):
			dat,code= vulnerabilityRandomCombination( mImpedancia, mImpedanciaAerea, matrizOD, n )
			refinedDat=list(map( lambda pair: (code.decode(pair[0]),pair[1]) ,dat.items()))
			if (prnt&1 == 1 ): stdoutDatOutput( refinedDat );
			if (prnt&4 == 4 ): excelDatOutput(refinedDat,ind=it );

def testInFile( maxIter:int=float('inf'), epsilon:float=1e-6, prnt:int=1 ):
	"""
	Lee archivos de la forma
	
	filename.tntp
	pairs
	
	O(1) D(1) Demanda(1)
	O(2) D(2) Demanda(2)
	...
	O(pairs) D(pairs) Demanda(pairs)

	donde filename.tntp es el nombre de un archivo 'tntp'
	"""
	name = myGetLine()[0]
	mImpedancia,_,_=readFile( name );

	dim = len(mImpedancia)

	matrizOD=[[0 for _ in range(dim)] for _ in range(dim)]
	pairs = int(myGetLine()[0])
	for _ in range(pairs):
		O,D,demanda = list(map(int,myGetLine()))
		O -= 1; D -= 1;
		matrizOD[O][D]=demanda

	mImpedanciaAerea=[[0 for _ in range(dim)] for _ in range(dim)]
	
	dat = vulnerabilityAllCombination( mImpedancia, mImpedanciaAerea, matrizOD, 1 );
			
	if(prnt&1==1): stdoutDatOutput( dat );
	if(prnt&2==2): displayFromDat(dat, matrizOD, dim);
	if(prnt&4==4): excelDatOutput(dat)


if __name__ == "__main__":
	theTest = 3;

	thePrnt=0  ######### thePrnt codigos
	thePrnt|=1 # el 2^0 = 1 para imprimir en stdout
	thePrnt|=2 # el 2^1 = 2 para visualizar en pyvis
	thePrnt|=4 # el 2^2 = 4 para imprimir en excel

	if(theTest==1):main(prnt=thePrnt,option="all");
	elif(theTest==2):main(prnt=thePrnt,option="random",n=10)
	elif(theTest==3):testInFile( prnt=thePrnt )

	#print(personaPorCamion,costoPorToneladaPorKm,toneladaPorCamion)
