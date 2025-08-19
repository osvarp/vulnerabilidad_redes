"""
Autor: Oscar Vargas Pabon

Archivo de tests

Pruebo 2 cosas distintas:
	* que la funcion 'frank_wolfe' genere resultados coherentes
	* comparo 'frank_wolfe' con 'conjFrankWolfe' en un caso dado por un _flow.tntp (para compararlo con el resultado publicado)
"""
from sys import stderr
import time
import os

import __init__

from model.frank_wolfe import *
from model.conjFrankWolfe import *

from utils.visualization import *
from utils.network import *

#from model.networkCost_model import sparseMat
from utils.pathAlgorithm import *

from testing_utilities import *
from sys import maxsize as int_max_size 

#######################################################################################################
############################# probamos la convergencia de frank-wolfe #################################
#######################################################################################################

def checkFrankWolfeRandom( seed:int, iterations:int, dim : int, density:float, densOD:float, epsilon:float=0.0000001, updates:bool=False, maxIter:int=int_max_size ):
	"""
	Compara mi implementacion de Frank-Wolfe con las de ZhengLi95 y mateobettini

	Parameters
	----------
	seed : La semilla pasada a random.seed para generar numeros pseudo-aleatorios.
	iterations : Los distintos casos/matrices de impedancia a evaluar.
	dim : El tamaño de las matrices de impedancia a crear
	density : real entre [0,100] que representa la probabilidad (en porcentaje) de crear una arista (u,v)
	densOD : la densidad (con mismos requerimientos que 'density') aplicada a la creación de la matriz OD
	epsilon : la tolerancia/precision a tomar en cuenta para los algoritmos de Frank-Wolfe
	updates : Toma valor 'True' si se quiere imprimir a stderr el progreso del computo
	maxIter : La cantidad máxima de iteraciones de Frank-Wolfe a realizar.
	"""
	random.seed( seed );
	data = []; tData=[];
	for it in range(iterations):
		G = randomGraph( dim, density );
		obj = Objective()
		matdem = randomMatrix( dim, densOD, topeSuperior=10 );
		for i in range(dim):
			for j in range(dim):
				if ( matdem[i][j] > 0 ):
					obj.add_trip( i, j, demand=matdem[i][j] )
		listOD = obj.dem;
		if ( updates ): print( "Progreso Frank-wolfe [%d/%d]" % ( it+1,iterations ), file=stderr );

		# calculo mi version
		start_time = time.time()
		matFlow, myIterations = frank_wolfe( G, listOD, epsilon=epsilon, testing = True, maxIter=maxIter );
		myTime = time.time() - start_time;

		if isinstance(matFlow, float):
			fw_cv = objectiveFunctionVal([matFlow], G)
		elif isinstance(matFlow, int):
			fw_cv = objectiveFunctionVal([float(matFlow)], G)
		else:
			fw_cv = objectiveFunctionVal(matFlow, G)

		start_time = time.time()
		cflow, cIterations =conjugate_frankWolfe(G, listOD, epsilon=epsilon,maxIter=maxIter,testing=True)
		myTime_conj = time.time() -start_time

		if isinstance(cflow, float):
			cfw_cv = objectiveFunctionVal([cflow], G)
		elif isinstance(cflow, int):
			cfw_cv = objectiveFunctionVal([float(cflow)], G)
		else:
			cfw_cv = objectiveFunctionVal(cflow, G)

		tData.append((myIterations,myTime,fw_cv,cIterations,myTime_conj,cfw_cv));

	# imprimo las tablas para ver los datos bonitos
	printTable([("FW iter",12),("FW time",22),("FW conv",22),("CFW iter",12),("CFW time",22),("CFW conv",22)],tData,title="Tiempos (conjugate)Frank-Wolfe",numerated=False)
	print()

#####################################################################################################
############################# comparando con .tntp ##################################################
#####################################################################################################

def evaluateSolution( fname:str, epsilon:float=1e-6, maxIter:int=int_max_size,calcBounds:bool=True,update:bool=False ):
	G=readFile( fname+"_net.tntp" );
	obj = Objective()
	obj.dem = read_tripsTntp(fname+"_trips.tntp")

	raw_bestFlow = read_flowTntp( fname+"_flow.tntp", len(G.adj) )
	bestFlow = [0 for _ in range(len(G.edg))]
	for u in range(len(G.adj)):
		for eind in G.adj[u]:
			v = G.edg[eind]
			bestFlow[eind] = raw_bestFlow[u][v]


	listOD = obj.dem

	if(update):print("inicia FW...",file=stderr)

	start_time = time.time()
	flow,it = frank_wolfe(G, listOD , epsilon=epsilon, maxIter=maxIter, testing=True)
	ftime = time.time() -start_time

	if(update):print("inicia CFW...",file=stderr)
	start_time = time.time()
	cflow, cit = conjugate_frankWolfe(G, listOD, epsilon=epsilon, maxIter=maxIter, testing=True)
	ctime = time.time() -start_time

	"""
	ref_flow=[]
	for u in range(len(G.adj)):
		for e in G.adj[u]:
			v = G.edg[e]
			ref_flow.append((u+1,v+1,cflow[e],bestFlow[e],G.cap[e]))
	ref_flow.sort()
	for u,v,my_f,bst_f,cap in ref_flow:
		print(u,v,my_f,bst_f, abs(my_f-bst_f),cap)"""
	
	if isinstance(flow, float):
		fw_res = objectiveFunctionVal([flow], G)
	elif isinstance(flow, int):
		fw_res = objectiveFunctionVal([float(flow)], G)
	else:
		fw_res = objectiveFunctionVal(flow, G)

	if isinstance(cflow, float):
		cfw_res = objectiveFunctionVal([cflow], G)
	elif isinstance(cflow, int):
		cfw_res = objectiveFunctionVal([float(cflow)], G)
	else:
		cfw_res = objectiveFunctionVal(cflow, G)

	bst_res = objectiveFunctionVal([float(x) for x in bestFlow], G)
	tdata = [
	("Frank-Wolfe",abs(fw_res-bst_res)/bst_res ,fw_res, ftime,it),
	("Conjugate Frank-Wolfe",abs(cfw_res-bst_res)/bst_res, cfw_res, ctime,cit),
	("Optimal solution",-1,bst_res,-1,-1)
	]
	if ( calcBounds ):
		# TODO: checkMaxMinCost is not define
		if(update):print("Inicia maxMin best sol...",file=stderr)
		bmini,bmaxi=checkMaxMinCost(bestFlow,G,listOD)
		if(update):print("Inicia maxMin FW...",file=stderr)
		mini,maxi=checkMaxMinCost(flow,G, listOD)
		if(update):print("Inicia maxMin CFW...",file=stderr)
		cmini,cmaxi=checkMaxMinCost(cflow,G,listOD)

		data=[]
		for ind in range(len(listOD)):
			O,D,Demand = listOD[ind]
			data.append( (Demand,(bmini[ind],bmaxi[ind]),(mini[ind],maxi[ind]),(cmini[ind],cmaxi[ind])) )
		tmp = lambda x: "%.6f"%(x) if type(x)==float else ("%.6f _ %.6f"%(x[0],x[1])if type(x)==tuple else str(x))
		printTable( [("Demand",15),("Best bounds",33),("FW bounds",33),("CFW bounds",33)], data, title="Resultados convergencia (conjugate)frank-wolfe",fun=tmp,numerated=False )
		print()
	printTable([("Algoritmo",30),("ratio to best",30),("function value",30),("tiempo",25),("iteraciones",20)], tdata,title="Tiempos de los algoritmos usados")
	print()

if __name__ == "__main__":
	seed = 2165468
	# MATEO: Commented the '..' part, probably because the test is being run from the 
	#  	     .sh script that its outside this directory...
	# fname = os.path.join("..", "data", "graph", "SiouxFalls") #sioux
	fname = os.path.join( "data", "graph", "SiouxFalls") #sioux
	#fname = os.path.join("..", "data", "graph", "Winnipeg") # Winnipeg
	#fname = os.path.join("..", "data", "graph", "Anaheim") # Anaheim
	epsilon = 1e-8
	maxIter = int_max_size
	maxIter = 600
	update=True
	
	evaluateSolution( fname, epsilon=epsilon, maxIter=maxIter, calcBounds=False,update=update )
	
	#checkFrankWolfeRandom( seed=seed, iterations=5, dim=20, density=40,densOD=5, epsilon=epsilon, updates=update, maxIter=500 );
	#printAllMaxMinCostDif()
	pass