"""
Autor: Oscar Vargas Pabon

Implementa la asignacion por min-dist
"""

from itertools import combinations
#https://docs.python.org/3/library/itertools.html#itertools.combinations

import __init__
from network import Graph, Objective
from frank_wolfe import frank_wolfe
from visualization import *

toneladaPorCamion = 28; # tonelada cargada por camion
costoPorToneladaPorKm = 0.5 # costo en dolares de mover una tonelada un kilometro


def costoTotalScenario( scenario:list[tuple[int]], obj:Objective, G:Graph ) -> float:
	global costoPorToneladaPorKm, toneladaPorCamion
	scenarioEdges=[None for _ in range(len(scenario))]
	for ind in range(len(scenario)):
		u,v=scenario[ind];
		scenarioEdges[ind] = (G.t0[u][v],G.dist[u][v],G.cap[u][v],G.rt[u][v] );
		G.t0[u][v], G.dist[u][v], G.cap[u][v], G.rt[u][v] =0,0,0,0;

	dim = len(G.t0)
	listOD=[]
	for i in range(dim):
		for j in range(dim):
			if ( obj.dem[i][j] > 0 ):
				listOD.append((i,j,obj.dem[i][j]))

	flow = frank_wolfe( G, listOD, maxIter=-1 )
	cost = 0;
	for i in range(dim):
		for j in range(dim):
			###### opcion que entendi en la reunion
			#cost += G.dist[i][j]*flow[i][j]
			#    $   =    km    *   camion  * (ton/camion) * ($/(ton*km))
			cost += G.dist[i][j]*flow[i][j] *toneladaPorCamion*costoPorToneladaPorKm;
	"""
	name = "flow_"+str(scenario[0][0]+1)+"_"+str(scenario[0][1]+1)+"_" if len(scenario)>0 else "flow_Base"
	create_clean_xlsx( "outFiles\\flow_mats.xlsx", name )
	writeTable( "outFiles\\flow_mats.xlsx", flow, (1,1),name, "matriz de flujos en camiones", indexation=True )
	displayFromMat( flow, obj.dem, G=G.t0, filePrefix="outFiles\\"+name  )
	"""
	
	for ind in range(len(scenario)):
		u,v=scenario[ind];
		G.t0[u][v], G.dist[u][v], G.cap[u][v], G.rt[u][v] = scenarioEdges[ind];
	return cost;


def scenario_index( G:Graph, obj:Objective, allEdges ):
	dim = len(G.t0)
	scenarios = combinations( allEdges,1 )
	# Calculo el costo Total del sistema base
	ret_val= costoTotalScenario( (), obj, G );
	costoTotSistemaBase = ret_val

	#dat = [((),(-1,ret_val))];
	dat=[]
	for scen in scenarios:
		# Calculo el costo total del escenario
		ret_val = costoTotalScenario( scen, obj, G );
		costoTotSistemaEscenario = ret_val
		
		index = (costoTotSistemaEscenario-costoTotSistemaBase)/costoTotSistemaBase
		#carga = (index,ret_val)
		carga=index

		dat.append((scen,carga))
	return dat;
