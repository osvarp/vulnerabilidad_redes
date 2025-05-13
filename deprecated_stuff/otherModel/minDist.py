"""
Autor: Oscar Vargas Pabon

Implementa la asignacion por min-dist
"""

from itertools import combinations
#https://docs.python.org/3/library/itertools.html#itertools.combinations

import __init__
from utils.network import Graph, Objective
from model.frank_wolfe import frank_wolfe,getCostMatrix
from utils.visualization import *

def costoTotalScenario( obj_dem, obj_predem, G:Graph,Obj,scenario=[] ) -> float:
	equivalenciaCamionAuto = 2.5
	toneladaPorCamion = 28; # tonelada cargada por camion
	costoPorToneladaPorKm = 0.5;

	edim:int = len(G.edg); dim:int = len(G.adj);
	preflow = frank_wolfe( G, obj_predem )
	flow = frank_wolfe( G, obj_dem, maxIter=-1, preflow=preflow )
	t_cost = getCostMatrix( G, preflow )
	cost = 0;
	for e in range(edim):
		###### opcion que entendi en la reunion
		cost += t_cost[e]*flow[e]
		#    $   = auto/(auto/camion) *    km    *    (ton/camion) * ($/(ton*km))
		#cost +=  flow[e]/equivalenciaCamionAuto *G.dist[e]*toneladaPorCamion*costoPorToneladaPorKm;
	"""
	name = "data\\flow_"+str(scenario[0][0]+1)+"_"+str(scenario[0][1]+1)+"_" if len(scenario)>0 else "flow_Base"
	inter = "_0"
	xlsx_name = "data\\flow_mat_minDist"+inter+".xlsx"
	create_clean_xlsx( xlsx_name, name )
	flow_mat = [[0 for _ in range(dim)] for _ in range(dim)]
	for u in range(dim):
		for e in G.adj[u]:
			flow_mat[u][G.edg[e]] = flow[e]
	writeTable( xlsx_name, flow_mat, (1,1),name, "matriz de flujos en autos", indexation=True )
	data = []
	for u in range(len(G.adj)):
		for e in G.adj[u]:
			v = G.edg[e];
			data.append(([(u,v)],{'flow':flow[e]}))
	displayPyvis( data, G,Obj,fileName=name+inter+'.html',displayElement='flow')
	"""
	return cost;


def scenario_index( G:Graph, Obj:Objective, allEdges, allData=False ):
	dim = len(G.t0)
	scenarios = combinations( allEdges,1 )
	# Calculo el costo Total del sistema base
	
	personaPorCamion = 28000/45;
	neo_obj = []
	for O,D,dem,delay in Obj.dem:
		neo_obj.append((O,D,dem/personaPorCamion,delay))

	ret_val= costoTotalScenario( neo_obj, Obj.predem, G,Obj );
	costoTotSistemaBase = ret_val
	dat = [((),(-1,ret_val))] if (allData) else [];
	for scen in scenarios:
		# Calculo el costo total del escenario
		ret_val = costoTotalScenario( neo_obj, Obj.predem, G.edg_subgraph(set(scen)),Obj,scen );
		costoTotSistemaEscenario = ret_val
		
		index = (costoTotSistemaEscenario-costoTotSistemaBase)/costoTotSistemaBase
		carga = (index,ret_val) if ( allData ) else index
		dat.append((scen,carga))
	return dat;
