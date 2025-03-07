"""
Autor: Oscar Vargas Pabon

Archivo de tests

Pruebo 2 cosas distintas:
	* que la funcion 'frank_wolfe' genere resultados coherentes
	* comparo 'frank_wolfe' con 'conjFrankWolfe' en un caso dado por un _flow.tntp (para compararlo con el resultado publicado)
"""
from sys import stderr
import time

import __init__
from model.numericalMethodsAndFunctions import evaluateIntBPR
from model.frank_wolfe import *
from model.conjFrankWolfe import *

from utils.visualization import *
from utils.network import *

from model.networkCost_model import sparseMat
from utils.pathAlgorithm import *

from testing_utilities import *

#######################################################################################################
##################### probamos la funcion que retorna verifica frank-wolfe ############################
#######################################################################################################

maxMinCostDif=[] # xd
def checkMaxMinCost( flowMat:list[list[float]], G:Graph, listOD:list[tuple] ) -> tuple[float]:
	"""
	Parameters
	----------
	flowMat : La matriz de flujo
	mImpedanciaT0 : La matriz de impedancia a flujo libre
	mCapacidad : La matriz con las capacidades de cada arco
	listOD : la lista con todos los (O,D,demand)

	Returns
	-------
	(a,b) donde
		a := el costo del camino de menor costo entre O y D ( de los que tienen flujo )
		b := el costo del camino de mayor costo entre O y D ( de los que tienen flujo )
	"""
	dim = len(flowMat)
	costMat= getCostMatrix( G, flowMat, [[0 for _ in range(dim)] for _ in range(dim)] );
	# construyo la lista de adyacencia
	adjG = matToAdj( flowMat )
	allMini,allMaxi=[],[]
	for O, D, _ in listOD:
		# calculo todos los caminos posibles
		costPth= pathSumBetween( adjG, costMat, O, D )
		#foundCost = getPathCost( flowMat, costMat, O, D );
		foundCost = -1; # este metodo ya no aplica

		# encuentro el camino de menor y mayor costo
		if ( len(costPth)>0 ):
			mini,maxi = min( costPth ), max(costPth);
		else:
			mini,maxi=-1,-1
		allMini.append(mini); allMaxi.append(maxi);
		maxMinCostDif.append( (mini,foundCost,maxi) );
	return allMini,allMaxi;


def printAllMaxMinCostDif():
	"""
	Imprime los caminos minimos, maximos y el encontrado por 'getPathCost' en todas las invocaciones
		de 'checkMaxMincost'
	"""
	tmp = lambda x: "%.16f"%(x);
	printTable([("minimal cost path",25),("found by 'getPathCost'",25), ("maximal cost path",25)],maxMinCostDif,title="Resultados 'getPathCost'",fun= tmp);


#######################################################################################################
############################# probamos la convergencia de frank-wolfe #################################
#######################################################################################################

def checkFrankWolfeRandom( seed:int, iterations:int, dim : int, density:float, densOD:float, epsilon:float=0.0000001, updates:bool=False, maxIter:int=float('inf') ):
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
		obj = Objective( dim )
		obj.dem = randomMatrix( dim, densOD, topeSuperior=10 );
		listOD = sparseMat( obj.dem )
		if ( updates ): print( "Progreso Frank-wolfe [%d/%d]" % ( it+1,iterations ), file=stderr );

		# calculo mi version
		start_time = time.time()
		matFlow, myIterations = frank_wolfe( G, listOD, epsilon=epsilon, testing = True, maxIter=maxIter );
		myTime = time.time() - start_time;

		mini, maxi = checkMaxMinCost( matFlow, G, listOD );

		start_time = time.time()
		cflow, cIterations =conjugate_frankWolfe(G, listOD, epsilon=epsilon,maxIter=maxIter,testing=True)
		myTime_conj = time.time() -start_time
		
		cmini, cmaxi = checkMaxMinCost( cflow, G, listOD )

		# guardo los datos
		for i in range(len(listOD)):
			rel_fun = lambda x,y: (x-y)/y
			dif = -1 if maxi[i] == 0 else rel_fun(maxi[i],mini[i]);
			cdif = -1 if cmaxi[i]==0 else rel_fun(cmaxi[i],cmini[i]);
			data.append( (it+1, dif, (mini[i],maxi[i]), cdif, (cmini[i],cmaxi[i]) ) );
		tData.append((myIterations,myTime,cIterations,myTime_conj));

	# imprimo las tablas para ver los datos bonitos
	tmp = lambda x: "%.10f"%(x) if type(x)==float else ("%.6f _ %.6f"%(x[0],x[1])if type(x)==tuple else str(x))
	printTable( [("run",8),("FW diff",20),("FW bounds",35),("CFW diff",20),("CFW bounds",35)], data, title="Resultados convergencia (conjugate)frank-wolfe",fun=tmp,numerated=False )
	print()
	printTable([("FW iter",20),("FW time",22),("CFW iter",20),("CFW time",22)],tData,title="Tiempos (conjugate)Frank-Wolfe",numerated=True)
	print()

#####################################################################################################
############################# comparando con .tntp ##################################################
#####################################################################################################

def myReadLine_ccc(f):
	act = f.readline()
	if ( act == '' ): act = None;
	else : act = act.strip().split()
	return act

def read_tripsTntp( fname:str ):
	with open(fname+"_trips.tntp","r") as f:
		ln = lambda : myReadLine_ccc(f)
		act = ln()
		while ( act != None and ( len(act)<1 or act[0] != "<NUMBER" ) ):
			act = ln()
		dim:int=int(act[3]);
		matrizOD = [[0 for _ in range(dim)] for _ in range(dim)]
		while (act != None and (len(act)<1 or act[0] != "Origin" )  ):
			act = ln()
		while ( act != None ):
			node:int=int(act[1])-1
			act = ln()
			while ( act != None and (len(act)==0 or act[0] != "Origin" )):
				refin=[]
				isNum = lambda char : ord('0')<=ord(char) and ord(char) <= ord('9')
				for cad in act:
					if ( isNum(cad[0]) ):
						if ( isNum(cad[-1]) ):
							refin.append(cad)
						else:
							refin.append(cad[:-1])
				for ind in range(0,len(refin),2):
					matrizOD[node][int(refin[ind])-1] = float(refin[ind+1])
				act = ln()
				while (act!=None and len(act) == 0):
					act = ln()
	return matrizOD

def read_flowTntp( fname:str, dim:int ):
	with open(fname+"_flow.tntp","r") as f:
		ln = lambda : myReadLine_ccc(f)
		act = ln() # la que no tiene nada
		act = ln()
		flow=[[0 for _ in range(dim)] for _ in range(dim)]
		while ( act != None ):
			flow[int(act[0])-1][int(act[1])-1] = float(act[2])
			act = ln()
	return flow

def objectiveFunctionVal( flow:list[list[float]],G:Graph ) -> float:
	dim:int = len(G.t0)
	res:float =0;
	for u in range(dim):
		for v in range(dim):
			res += evaluateIntBPR( flow[u][v], G.t0[u][v], G.cap[u][v], G.rt[u][v] )
	return res;

def evaluateSolution( fname:str, epsilon:float=1e-6, maxIter:int=float("inf"),calcBounds:bool=True,update:bool=False ):
	G=readFile( fname+"_net.tntp" );
	dim = len(G.t0)
	obj = Objective( dim )
	obj.dem = read_tripsTntp(fname)
	bestFlow = read_flowTntp( fname, dim )

	listOD = sparseMat( obj.dem )

	if(update):print("inicia FW...",file=stderr)

	start_time = time.time()
	flow,it = frank_wolfe(G, listOD , epsilon=epsilon, maxIter=maxIter, testing=True)
	ftime = time.time() -start_time

	if(update):print("inicia CFW...",file=stderr)
	start_time = time.time()
	cflow, cit = conjugate_frankWolfe(G, listOD, epsilon=epsilon, maxIter=maxIter, testing=True)
	ctime = time.time() -start_time

	tdata = [
	("Frank-Wolfe",objectiveFunctionVal(flow,G), ftime,it),
	("Conjugate Frank-Wolfe",objectiveFunctionVal(cflow,G), ctime,cit),
	("Optimal solution",objectiveFunctionVal(bestFlow,G),-1,-1)
	]
	if ( calcBounds ):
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
	printTable([("Algoritmo",30),("function value",30),("tiempo",25),("iteraciones",20)], tdata,title="Tiempos de los algoritmos usados")
	print()

if __name__ == "__main__":
	seed = 2165468
	fname = "..\\data\\graph\\SiouxFalls" #sioux
	#fname = "..\\data\\graph\\Winnipeg" # Winnipeg
	#fname = "..\\data\\graph\\Anaheim" # Anaheim
	epsilon = 1e-15
	maxIter = float("inf")
	maxIter = 80
	update=True
	
	evaluateSolution( fname, epsilon=epsilon, maxIter=maxIter, calcBounds=False,update=update )
	
	checkFrankWolfeRandom( seed=seed, iterations=5, dim=20, density=40,densOD=5, epsilon=epsilon, updates=update, maxIter=500 );
	#printAllMaxMinCostDif()
	pass