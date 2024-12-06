

import time
from testing import checkMaxMinCost 
import __init__

from numericalMethodsAndFunctions import evaluateIntBPR
from visualization import *
from network import *
from frank_wolfe import *
from conjFrankWolfe import *
from vulnerability_allCombination import sparseMat

from testing import printTable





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
			while ( act != None and act[0] != "Origin"):
				for ind in range(0,len(act),3):
					matrizOD[node][int(act[ind])-1] = float(act[ind+2][:-1])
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

def evaluateSolution( fname:str, epsilon:float=1e-6, maxIter:int=float("inf") ):
	G=readFile( fname+"_net.tntp" );
	dim = len(G.t0)
	obj = Objective( dim )
	obj.dem = read_tripsTntp(fname)
	bestFlow = read_flowTntp( fname, dim )

	listOD = sparseMat( obj.dem )

	start_time = time.time()
	flow,it = frank_wolfe(G, listOD , epsilon=epsilon, maxIter=maxIter, testing=True)
	ftime = time.time() -start_time

	start_time = time.time()
	cflow, cit = conjugate_frankWolfe(G, listOD, epsilon=epsilon, maxIter=maxIter, testing=True)
	ctime = time.time() -start_time

	tdata = [
	("Frank-Wolfe",objectiveFunctionVal(flow,G), ftime,it),
	("Conjugate Frank-Wolfe",objectiveFunctionVal(cflow,G), ctime,cit),
	("Optimal solution",objectiveFunctionVal(bestFlow,G),-1,-1)
	]

	bmini,bmaxi=checkMaxMinCost(bestFlow,G,listOD)
	mini,maxi=checkMaxMinCost(flow,G, listOD)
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
	fname = "testFiles\\SiouxFalls"
	epsilon = 1e-15
	maxIter = float("inf")
	maxIter = 1000
	evaluateSolution( fname, epsilon=epsilon, maxIter=maxIter )