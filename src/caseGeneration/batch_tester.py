"""
Autor: Oscar Vargas Pabon
La idea de este archivo es de hacer pruebas con casos generados aleatoriamente
"""
from itertools import combinations
#https://docs.python.org/3/library/itertools.html#itertools.combinations
import sys

from utils.network import Graph, Objective
from utils.randomDistributions import *
from caseGeneration.comp_maker import strategy_maker
from utils.visualization import readFile

myFile="..\\flowModel\\testing\\testFiles\\SiouxFalls_net.tntp"


def find_inversions( d1, d2, tol:float ) -> tuple[list[tuple[int]]]:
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
from flowModel.networkCost_model import scenario_index
def o_test(G,obj):
	dim=len(G.t0)
	cantArcos = 1
	allData=False
	maxIter=float("inf");
	epsilon=1e-8
	scenario = []
	for u in range(dim):
		for v in range(dim):
			if(G.t0[u][v]>0):
				scenario.append((u,v));
	allComb = combinations( scenario, cantArcos );
	toIndex={"priv","logi"}
	dat1 = scenario_index( G, obj, allComb, maxIter=maxIter, epsilon=epsilon,allData=allData, toIndex=toIndex );
	toIndex={"logi"} # para pruebas de logi vs social
	allComb = combinations( scenario, cantArcos );
	dat2 = scenario_index( G, obj, allComb, maxIter=maxIter, epsilon=epsilon,allData=allData, toIndex=toIndex );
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
	dim=len(G.t0)
	cantArcos = 1
	allData=False
	maxIter=10**2;
	epsilon=1e-8
	scenario = []
	for u in range(dim):
		for v in range(dim):
			if(G.t0[u][v]>0):
				scenario.append((u,v));	
	allComb = combinations( scenario, cantArcos );
	toIndex={"priv","logi"}
	dat1 = scenario_index( G, obj, allComb, maxIter=maxIter, epsilon=epsilon,allData=allData,toIndex=toIndex );
	dat2 = vulnerabilityAllCombination( G.t0, [[0 for _ in range(dim)] for _ in range(dim)], obj.dem, cantArcos );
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

def case_maker():
	global myFile
	G=readFile(myFile)
	n=10
	hh = 2*10**5
	dist_prob = UniformDistribution(2*hh,4*hh)
	beta=0.9
	obj = Objective(len(G.t0))
	obj.dem = strategy_maker( G.dist, n, dist_prob, beta,epsilon=1e-12 );
	return G, obj

def case_display( G, obj ):
	out =[]
	for u in range(len(obj.dem)):
		for v in range(len(obj.dem)):
			if ( obj.dem[u][v]>0 ):
				out.append("%d %d %f 0" % ( u+1, v+1, obj.dem[u][v] ))
	print( str(len(out))+"\n"+"\n".join(out) )

def meine_interactor( do, previs, tol:float, ask:bool=True):
	flag=False; cnt=0;
	while ( not flag ):
		G, obj = case_maker()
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
				case_display(G,obj)

		print("Terminamos el caso %d."%(cnt),file=sys.stderr)
		cnt += 1;

def refining_case( do, previs, tol:float = 0.1, disp_am:int=2):
	global myFile;
	G=readFile(myFile);
	n = int(sys.stdin.readline().strip());
	obj = Objective(len(G.t0))
	for _ in range(n):
		u,v,Dem,delay=sys.stdin.readline().split();
		u,v=int(u)-1,int(v)-1;
		Dem = float(Dem); delay = float(delay);
		# con delay no hago nada todavia
		obj.dem[u][v] = Dem;
		obj.delay[u][v] = delay;
		#print(u+1+1,v+1+1,Dem,0)
	dat = do(G,obj)
	previs( G,obj,dat,tol, disp_am )




if __name__=="__main__":
	import random
	#random.seed( 576263 );
	ask = False;
	disp_am=4;
	tol=0.1;

	###############################
	##### logistic vs. social #####
	###############################
	#refining_case( o_test,fast_vis_cas, tol=tol,disp_am=disp_am)
	#meine_interactor( o_test,fast_vis_cas,tol=tol,ask=ask )
	###############################
	#### flow vs. prev vs. AoN ####
	###############################
	refining_case( fpaon_cmp_test,fast_vis_3, tol=tol,disp_am=disp_am)
	#meine_interactor( fpaon_cmp_test,fast_vis_3,tol=tol,ask=ask )
