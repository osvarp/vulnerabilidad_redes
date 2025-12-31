"""
Autor: Oscar Vargas Pabon

The idea on this file is to generate an estimation
	of the traffic demand based on edge volumes.
	Idea from "Modelling Transport" 12.4.3 
	"Transport model Estimation from Traffic Counts"
"""

from utils.pathAlgorithm import floydWarshal
from utils.network import Graph,Objective
import scipy
def estimate_alpha(
		G:Graph,
		vol:list[float],
		population:list[int],
		dmat:list[list[float]],
		W:list[float])->float:
	dim:int=len(dmat); edim:int=len(vol);
	X=[0 for _ in range(edim)];

	def dfs(nd:int,D:int,x:float):
		## updates the X of the 
		# chosen edges
		nonlocal dmat,X,W
		if(dmat[nd][D]==float("inf")):return;
		while(nd!=D):
			for eind in G.adj[nd]:
				e=G.edg[eind];
				# I want to prevent cases where the best
				# path nd->e doesnt use (nd,e)\in E
				#print(W[eind]+dmat[e][D],dmat[nd][D],nd,e)
				if(W[eind]+dmat[e][D]<=dmat[nd][D]+1e-9):
					X[eind]+=x;nd=e;break;

	for O in range(dim):
		if(population[O]==-1):continue;
		for D in range(dim):
			if(population[D]==-1 or O==D):continue;
			dem=population[O]*population[D]/(dmat[O][D]**2)
			dfs(O,D,dem)
	clean_y=[];clean_x=[];
	for eind in range(edim):
		if(vol[eind]==-1 or X[eind]<=0):continue;
		clean_y.append(vol[eind])
		clean_x.append(X[eind])
	rs=scipy.stats.linregress(clean_x,clean_y)
	alpha=rs.slope
	print(rs)
	return alpha
def generate_traffic_demand(
		population:list[int],
		dmat:list[list[float]],
		alpha:float)->Objective:
	dim:int=len(dmat); Obj:Objective=Objective();
	for O in range(dim):
		if(population[O]==-1):continue;
		for D in range(dim):
			if(population[D]==-1 or O==D):continue;
			dem=population[O]*population[D]/(dmat[O][D]**2)
			Obj.add_pretrip(O,D,alpha*dem)
	return Obj
def traffic_volume_estimation(
		G:Graph,
		vol:list[float],
		population:list[int],
		W:list[float])->Objective:
	dmat=floydWarshal(G,G.edg,W);
	alpha=estimate_alpha(G,vol,population,dmat,W);
	Obj=generate_traffic_demand(population,dmat,alpha)
	return Obj