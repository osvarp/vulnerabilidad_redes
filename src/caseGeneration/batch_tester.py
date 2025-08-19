"""
Autor: Oscar Vargas Pabon
La idea de este archivo es de hacer pruebas con casos generados aleatoriamente
"""
from itertools import combinations
#https://docs.python.org/3/library/itertools.html#itertools.combinations
import sys
import os

import __init__
from utils.network import Graph, Objective
from utils.randomDistributions import *
from caseGeneration.comp_maker import strategy_maker, preflow_maker
from utils.visualization import readFile, read_tripsTntp
from model.networkIndex_model import scenario_index

myFile = os.path.join("..", "..", "data", "graph", "corr_siouxFalls_net.tntp")
myFile_preflow = os.path.join("..", "..", "data", "graph", "SiouxFalls_trips.tntp")

def find_inversions( d1, d2, tol:float ) -> list[tuple[tuple[int], tuple[int], float]]:
	ren={}
	for nm,_ in d1:
		ren[nm]=len(ren)
	res=[]
	for i in range(len(d2)):
		for j in range(i):
			ii = ren[d2[i][0]]; jj = ren[d2[j][0]];
			assert(d2[i][0]==d1[ii][0])
			df1=abs(d1[ii][1]-d1[jj][1])
			df2=abs(d2[i][1]-d2[j][1])
			if ( df1>tol and df2>tol and ii<jj ):
				res.append( ((ii,jj),(i,j),min(df1,df2)) );
	return res;


##################################################################################################
#################################### Logistica vs. social ########################################
##################################################################################################


def o_test(G,obj):
	dim=len(G.adj); edim=len(G.edg);
	cantArcos = 1
	allData=False
	maxIter=1000;
	epsilon=1e-8
	paral=False
	scenario = []
	for u in range(dim):
		for e in G.adj[u]:
			v = G.edg[e]
			scenario.append((u,v));
	allComb = combinations( scenario, cantArcos );
	toIndex={"priv","logi"}
	dat1 = scenario_index( G, obj, allComb, maxIter=maxIter, epsilon=epsilon,allData=allData, toIndex=toIndex,paral=paral );
	toIndex={"logi"} # para pruebas de logi vs social
	allComb = combinations( scenario, cantArcos );
	dat2 = scenario_index( G, obj, allComb, maxIter=maxIter, epsilon=epsilon,allData=allData, toIndex=toIndex,paral=paral );
	dat1.sort( key=lambda x: (x[1],x[0]) )
	dat2.sort(key=lambda x: (x[1],x[0]) )
	return dat1, dat2;

def fast_vis_cas( G, obj,data,tol,disp_am=2 ) -> bool:
	d1,d2 = data
	prnt = find_inversions( d1, d2, tol );

	res=False
	if ( len(prnt)>0 ):
		res=True
		prnt.sort(key=lambda x: x[2])
		print("Nota: Esta indexado en 0",file=sys.stderr)
		for ind1,ind2,_ in prnt[max(-disp_am,-len(prnt)):]:
			i,j = ind1; ii,jj=ind2;
			print("------------------",file=sys.stderr)
			print(d1[i],"<->",d2[ii],file=sys.stderr)
			print(d1[j],"<->",d2[jj],file=sys.stderr)
			print("------------------",file=sys.stderr)
	return res

##################################################################################################
#################################### flow vs. prev vs. AoN #######################################
##################################################################################################
from initialModel.vulnerability_allCombination import vulnerabilityAllCombination
from otherModel.minDist import scenario_index as minDist_index

def fpaon_cmp_test( G:Graph, obj:Objective ):
	dim:int=len(G.adj);
	cantArcos = 1
	allData=False
	maxIter=10**2;
	epsilon=1e-8
	scenario = []
	for u in range(dim):
		for e in G.adj[u]:
			v = G.edg[e]
			scenario.append((u,v));	
	allComb = combinations( scenario, cantArcos );
	toIndex={"priv","logi"}
	dat1 = scenario_index( G, obj, allComb, maxIter=maxIter, epsilon=epsilon,allData=allData,toIndex=toIndex );
	matod = [[0 for _ in range(dim)] for _ in range(dim)]
	for o,d,dem,_ in obj.dem:
		matod[o][d] = dem;
	mimpedanciat0 = [[0 for _ in range(dim)] for _ in range(dim)]
	for u in range(dim):
		for e in G.adj[u]:
			v = G.edg[e];
			mimpedanciat0[u][v] = G.t0[e]
	dat2 = vulnerabilityAllCombination( mimpedanciat0, [[0 for _ in range(dim)] for _ in range(dim)], matod, cantArcos );
	dat3 = minDist_index( G, obj, scenario );
	dat1.sort( key=lambda x: (x[1],x[0]) )
	dat2.sort(key=lambda x: (x[1],x[0]) )
	dat3.sort( key=lambda x: (x[1],x[0]) )
	return dat1,dat2,dat3;

def fast_vis_3( G:Graph, obj:Objective, data, tol:float, disp_am:int=2  )->bool:
	p1 = find_inversions( data[0], data[1], tol );
	p2 = find_inversions( data[0], data[2], tol );
	#print(p1,p2)
	#print(data[0])
	#print(data[2])
	m1 = { act[0] : (act[1],act[2]) for act in p1 };
	prnt = []
	for act in p2:
		ind0, ind2, val = act;
		if ( ind0 in m1 ):
			prnt.append( (ind0,m1[ind0][0],ind2,min(val,m1[ind0][1])) );
	res=False;
	if ( len(prnt)>0 ):
		res = True;
		prnt.sort( key = lambda x:x[3] );
		print("Nota: Esta indexado en 0",file=sys.stderr)
		for ind0,ind1, ind2, val in prnt[max(-disp_am,-len(prnt)):]:
			i0,j0=ind0;i1,j1=ind1;i2,j2=ind2;
			ln = "-"*20
			print(ln+"flow model"+ln+"prev model"+ln+"min dist"+ln,file=sys.stderr)
			print(data[0][i0],"<->",data[1][i1],"<->",data[2][i2],file=sys.stderr)
			print(data[0][j0],"<->",data[1][j1],"<->",data[2][j2],file=sys.stderr)
			print(ln*6,file=sys.stderr)
	return res;


##################################################################################################
####################################### Generic stuff ############################################
##################################################################################################

def case_maker( G, obj, preflow_case=False ):
	if ( preflow_case ): obj.predem=[]
	else: obj.dem=[] # reset the demand
	dim:int=len(G.adj)
	personaPorCamion = 28000/45;

	n=8
	##  camion * (persona/camion) = persona
	hh =  5 * personaPorCamion
	dist_prob = UniformDistribution(hh*3/2,hh)
	beta=0.8
	raw_delay=0

	dist_prob = UniformDistribution(200, 300)
	
	mat_dist = [[0 for _ in range(dim)] for _ in range(dim)]
	for u in range(dim):
		for e in G.adj[u]:
			v = G.edg[e];
			mat_dist[u][v] = G.dist[e]
	if ( preflow_case ):
		mat_dem = preflow_maker( mat_dist, dist_prob, beta, epsilon=1e-12 );
	else:
		mat_dem = strategy_maker( mat_dist, n, dist_prob, beta,epsilon=1e-12 );
	for o in range(dim):
		for d in range(dim):
			if ( mat_dem[o][d] > 1e-6 ):
				if ( preflow_case ):
					obj.add_pretrip(o,d,demand=mat_dem[o][d])
				else:
					obj.add_trip(o,d,demand=mat_dem[o][d],delay=raw_delay);

def case_display( G, obj, preflow_case=True ):
	out =[]
	if ( not preflow_case ):
		for u,v,dem,delay in obj.dem:
			out.append("%d %d %f %f" % ( u+1, v+1, dem,delay ))
	else:
		for u,v,dem in obj.predem:
			out.append("%d %d %f" % ( u+1, v+1, dem ))
	print( str(len(out))+"\n"+"\n".join(out) )

def meine_interactor( do, previs, tol:float, read_trip=True, preflow_case=False, ask:bool=True):
	global myFile, myFile_preflow
	G=readFile(myFile)
	raw_obj = read_tripsTntp(myFile_preflow) if read_trip else []
	obj = Objective()
	for o,d,dem in raw_obj:
		if ( not preflow_case ):
			obj.add_pretrip(o,d,dem)
		else:
			obj.add_trip(o,d,dem, 0 )

	flag=False; cnt=0;
	while ( not flag ):
		case_maker(G,obj,preflow_case=preflow_case)
		ans = do(G, obj )
		#print(len(dat1),len(dat2))
		if ( previs(G,obj,ans,tol) ):
			if ( ask ):
				print("Guardar?[Y/N]",file=sys.stderr);
				rr = sys.stdin.readline().strip().lower();
				flag = 'q' in rr;
				rr = 'y' in rr;
			else:
				rr = True;
			if ( rr ):
				case_display(G,obj,preflow_case=preflow_case)

		print("Terminamos el caso %d."%(cnt),file=sys.stderr)
		cnt += 1;

def refining_case( do, previs, tol:float = 0.1, disp_am:int=2,preflow_case=True,read_trip=True):
	global myFile;
	G=readFile(myFile);
	n = int(sys.stdin.readline().strip());
	raw_obj = read_tripsTntp(myFile_preflow) if read_trip else []
	obj = Objective()
	for o,d,dem in raw_obj:
		if ( preflow_case ):
			obj.add_trip(o,d,dem, 0)
		else:
			obj.add_pretrip(o,d,dem)
	for _ in range(n):
		if ( preflow_case ):
			u,v,Dem=sys.stdin.readline().split();
		else:
			u,v,Dem,delay=sys.stdin.readline().split();
		u,v=int(u)-1,int(v)-1;
		Dem = float(Dem);
		if ( not preflow_case ):delay = float(delay);
		# con delay no hago nada todavia
		if ( preflow_case ):
			obj.add_pretrip(u,v,demand=Dem)
		else:
			obj.add_trip(u,v,demand=Dem,delay=delay)
		#print(u+1+1,v+1+1,Dem,delay)
	dat = do(G,obj)
	#print(dat)
	previs( G,obj,dat,tol, disp_am )




if __name__=="__main__":
	import random
	#random.seed( 576263 );
	ask = False;
	disp_am=4;
	tol=0.01; 
	#tol=0
	paral=False
	
	preflow_case=True
	read_trip=True

	#myFile = os.path.join("..", "..", "data", "graph", "corr_siouxFalls_net.tntp")
	#myFile_preflow = os.path.join("..", "..", "data", "graph", "SiouxFalls_trips.tntp")
	myFile = os.path.join("..", "..", "data", "graph", "grid_3x3_net.tntp")
	myFile_preflow = os.path.join("..", "..", "data", "graph", "grid_3x3_trips.tntp")

	###############################
	##### logistic vs. social #####
	###############################
	refining_case( o_test,fast_vis_cas, tol=tol,disp_am=disp_am,preflow_case=preflow_case,read_trip=read_trip)
	#meine_interactor( o_test,fast_vis_cas,tol=tol,ask=ask,preflow_case=preflow_case,read_trip=read_trip )
	###############################
	#### flow vs. prev vs. AoN ####
	###############################
	#refining_case( fpaon_cmp_test,fast_vis_3, tol=tol,disp_am=disp_am,preflow_case=preflow_case,read_trip=read_trip)
	#meine_interactor( fpaon_cmp_test,fast_vis_3,tol=tol,ask=ask,preflow_case=preflow_case,read_trip=read_trip )
