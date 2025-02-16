"""
Autor: Oscar Vargas Pabon
La idea de este archivo es de hacer pruebas con casos generados aleatoriamente
"""
from itertools import combinations
#https://docs.python.org/3/library/itertools.html#itertools.combinations
import __init__
from networkCost_model import scenario_index
from network import Graph, Objective
from randomDistributions import *
from comp_maker import strategy_maker
from visualization import readFile

myFile="..\\flowModel\\testing\\testFiles\\SiouxFalls_net.tntp"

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



def case_maker():
	global myFile
	G=readFile(myFile)
	n=7
	dist_prob = UniformDistribution(5000,10000)
	beta=0.75
	obj = Objective(len(G.t0))
	obj.dem = strategy_maker( G.dist, n, dist_prob, beta );
	return G, obj

def my_display( G, obj ):
	out =[]
	for u in range(len(obj.dem)):
		for v in range(len(obj.dem)):
			if ( obj.dem[u][v]>0 ):
				out.append("%d %d %f 0" % ( u+1, v+1, obj.dem[u][v] ))
	print( str(len(out))+"\n"+"\n".join(out) )


import sys


def fast_vis_cas( G, obj,d1,d2,tol,disp_am=2 ):
	ren={}
	for nm,_ in d1:
		ren[nm]=len(ren)
	prnt=[]
	for i in range(len(d2)):
		for j in range(i):
			ii = ren[d2[i][0]]; jj = ren[d2[j][0]];
			assert(d2[i][0]==d1[ii][0])
			df1=abs(d1[ii][1]-d1[jj][1])
			df2=abs(d2[i][1]-d2[j][1])
			if ( df1>tol and df2>tol and ii<jj ):
				prnt.append( (i,j,min(df1,df2)) )
	res=False
	if ( len(prnt)>0 ):
		res=True
		prnt.sort(key=lambda x: x[2])
		print("Nota: Esta indexado en 0")
		for i,j,_ in prnt[max(-disp_am,-len(prnt)):]:
			ii = ren[d2[i][0]]; jj = ren[d2[j][0]];
			#print(ii,jj,i,j,file=sys.stderr)
			print("------------------",file=sys.stderr)
			print(d1[ii],"<->",d2[i],file=sys.stderr)
			print(d1[jj],"<->",d2[j],file=sys.stderr)
			print("------------------",file=sys.stderr)
	return res



def meine_interactor( build, do, displ , previs, tol):
	flag=False; cnt=0;
	while ( not flag ):
		G, obj = build()
		dat1, dat2 = do(G, obj )
		#print(len(dat1),len(dat2))
		if ( previs(G,obj,dat1,dat2,tol) ):
			print("Guardar?[Y/N]",file=sys.stderr)
			rr = sys.stdin.readline().strip()
			if ( rr[0] == 'Y' ):
				displ(G,obj)
			flag = rr=="YQ"

		print("Terminamos el caso %d."%(cnt),file=sys.stderr)
		cnt += 1;

def refining_case( tol = 0.1, disp_am=2):
	global myFile;
	G=readFile(myFile);
	n = int(sys.stdin.readline().strip());
	obj = Objective(len(G.t0))
	for _ in range(n):
		u,v,Dem,delay=sys.stdin.readline().split();
		u,v=int(u)-1,int(v)-1;
		Dem = float(Dem)
		# con delay no hago nada todavia
		obj.dem[u][v] = Dem;
		#print(u+1+1,v+1+1,Dem,0)
	d1,d2 =o_test(G,obj)
	fast_vis_cas( G,obj,d1,d2,tol, disp_am )




if __name__=="__main__":
	import random
	#random.seed( 576263 );
	refining_case(tol=0.0,disp_am=4)
	#meine_interactor( case_maker,o_test,my_display,fast_vis_cas,tol=0.1 )
