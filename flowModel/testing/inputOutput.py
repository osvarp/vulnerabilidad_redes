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
				<cantArcos>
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
	
	* excel (.xlsx): usando xlsxwriter imprimo las aristas irrumpidas en una columna y el valor/indice
						en otra.
			

Notas: 
	* la visualización por grafo solo está bien definida para casos en donde los escenarios solo constan
		de una arista.
	* Un repositorio con varios archivos .tntp disponibles esta en:
		https://github.com/bstabler/TransportationNetworks

"""

from sys import stdin, stderr, argv

import __init__
from network import Graph, Objective
from vulnerability_allCombination import *
from vulnerability_randomCombination import *
from operational_allCombination import *

from visualization import *

#########################################################################################################
######################################## Testing utilities ##############################################
#########################################################################################################

def createDatOp( dat,G:Graph ) :
	# perdon por esta busqueda lineal. Me da pereza hacerlo mejor
	dim = len(G.t0)
	dat2 = []
	for u in range(dim):
		for v in range(dim):
			if ( G.t0[u][v]>0 ):
				dat2.append( ([(u,v)],-1) )
	for edge, val in dat:
		for ind in range(len(dat2)):
			if ( edge[0] == dat2[ind][0][0] ):
				dat2[ind] = (edge,val)
	return dat2;

def main( maxIter:int=float('inf'), epsilon:float=1e-6, prnt:int=1, option:str="all",n:int=1000, capacityConstant:float=1800 ):
	"""
	Lee de stdin los casos a ejecutar e imprime a stdout
	las respuestas (con el mismo formato que el matlab)
	"""
	iterations = int(stdin.readline());

	for it in range(iterations):
		print( "progreso [%d/%d]" % ( it+1, iterations ), file=stderr );

		dim, cantArcos = map(int,myGetLine());
		G = Graph( dim )
		G.t0 = readMatrix( dim );
		G.dist = readMatrix( dim );
		G.cap=[[capacityConstant for _ in range(dim)] for _ in range(dim)]

		obj = Objective( dim )
		obj.dem = readMatrix( dim );
		if ( option=="all" ):
			dat = vulnerabilityAllCombination( G, obj, cantArcos, epsilon=epsilon, maxIter=maxIter );
			
			if(prnt&1 == 1 ): stdoutDatOutput( dat );
			if(prnt&2 == 2 ): displayFromDat(dat,obj.dem,dim,ind=it);
			if(prnt&4 == 4 ): excelDatOutput(dat,ind=it);
		elif ( option == "random" ):
			dat,code= vulnerabilityRandomCombination( n, G, obj,maxIter=maxIter,epsilon=epsilon )
			refinedDat=list(map( lambda pair: (code.decode(pair[0]),pair[1]) ,dat.items()))
			if (prnt&1 == 1 ): stdoutDatOutput( refinedDat );
			if (prnt&4 == 4 ): excelDatOutput(refinedDat,ind=it );
		elif ( option == "operational"):
			scenario=[]
			scenNum = int(myGetLine()[0])
			for _ in range(scenNum):
				u,v,rt=map(int,myGetLine())
				scenario.append( (u-1,v-1) );
				G.rt[u-1][v-1] = rt;

			dat = operationalAllCombination( G, obj, scenario, cantArcos,maxIter=maxIter,epsilon=epsilon )

			if (prnt&1==1): stdoutDatOutput( dat )
			if (prnt&2==2 and cantArcos==1): 
				displayFromDat(createDatOp( dat,G ),obj.dem,dim,ind=it)
			if (prnt&4==4):excelDatOutput(dat,ind=it)

def testInFile( maxIter:int=float('inf'), epsilon:float=1e-6, prnt:int=1,option:str="vulnerability" ):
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
	cantArcos = int(myGetLine()[0])
	name = myGetLine()[0]
	G=readFile( name );

	dim = len(G.t0) # 60 km/h rural flujo-libre
	G.cap = [[2000 for _ in range(dim)] for _ in range(dim) ]

	obj = Objective( dim )
	obj.dem = readDisperseOD( dim );

	if ( option=="vulnerability" ):
		dat = vulnerabilityAllCombination( G, obj, cantArcos, epsilon=epsilon, maxIter=maxIter );
	elif( option=="operational"):
		G.rt = readDisperseOD( dim );
		scenario=[]
		for u in range(dim):
			for v in range(dim):
				if ( G.rt[u][v]>0 ):
					scenario.append( (u,v) );
				#G.rt[u][v] = 0
		dat = operationalAllCombination( G, obj, scenario, cantArcos, epsilon=epsilon,maxIter=maxIter)
		dat.sort()
	if(prnt&1==1): stdoutDatOutput( dat );
	if(prnt&2==2 and cantArcos==1): 
		if ( option == "vulnerability" ):
			dat2 = dat
		elif ( option == "operational" ):
			dat2 = createDatOp( dat,G )
		displayFromDat(dat2,obj.dem,dim);
	if(prnt&4==4): excelDatOutput(dat)


if __name__ == "__main__":
	epsilon=1e-20


	theTest = 1;
	if ( len(argv)>=2 ): theTest=int(argv[1]);

	thePrnt=0  ######### thePrnt codigos
	thePrnt|=1 # el 2^0 = 1 para imprimir en stdout
	#thePrnt|=2 # el 2^1 = 2 para visualizar en pyvis
	#thePrnt|=4 # el 2^2 = 4 para imprimir en excel
	if ( len(argv) >= 3 ): thePrnt=int(argv[2]);

	if(theTest==1):main(prnt=thePrnt,option="all");
	elif(theTest==2):main(prnt=thePrnt,option="random",n=10)
	elif(theTest==3):testInFile( prnt=thePrnt )
	elif(theTest==4):main(prnt=thePrnt,option="operational",n=1)
	elif(theTest==5):testInFile(prnt=thePrnt,option="operational",epsilon=epsilon)
	else: print("El numero no hace nada ");

	#print(personaPorCamion,costoPorToneladaPorKm,toneladaPorCamion)
