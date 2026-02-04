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
		W:list[float]):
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
					#if(D==5-1):print(x,nd+1,e+1,X[eind],"xxxdxdxd")
					X[eind]+=x;nd=e;break;

	for O in range(dim):
		if(population[O]==-1):continue;
		for D in range(dim):
			if(population[D]==-1 or O==D):continue;
			dem=population[O]*population[D]/(dmat[O][D]**2)
			if(D==11-1 or True):print(O+1,D+1,dem,dmat[O][D],"________________")
			dfs(O,D,dem)

	elem=[]
	#for eind in range(edim):
	#	if(vol[eind]==-1 or X[eind]<=0):continue;
	#	elem.append((X[eind],vol[eind]))
	prm=0;cnt=0;
	for u in range(dim):
		for eind in G.adj[u]:
			v=G.edg[eind];
			# y = alpha*x
			x,y=(X[eind],vol[eind])
			#if(x>0 and y<0):print(u+1,v+1,"????????????????");
			if(x<=0 or y<=0):continue;
			
			#if(v!=29-1 and u!=12-1):continue;
			#if(u==12-1 and v<29):continue;

			elem.append((x,y))
			#print("esteemed alpha", y/x, u+1,v+1, x,y )
			cnt+=1;prm+=y/x;
	#return prm/cnt,0
	#elem=list(set(elem))
	elem.sort();
	while(len(elem)>0 and elem[0][0]<0):
		elem.pop(0)
	while(len(elem)>0 and elem[-1][0]>500000000):
		elem.pop();


	clean_x,clean_y=zip(*elem);

	rs=scipy.stats.linregress(clean_x,clean_y)
	alpha=rs.slope
	beta=rs.intercept

	import numpy as np
	clean_x=np.array(clean_x);x_col = clean_x[:, np.newaxis] ;
	slope, residuals, rank, s = np.linalg.lstsq(x_col,np.array(clean_y), rcond=None)

	

	
	"""import matplotlib.pyplot as plt
	print(clean_x,clean_y)
	plt.plot(clean_x,clean_y,"o")
	other_y=[rs.intercept + rs.slope*x for x in clean_x]
	plt.plot(clean_x, other_y, 'r', label='fitted line')
	other_y=[slope*x for x in clean_x]
	plt.plot(clean_x, other_y, 'r', label='fitted line_2')
	plt.show()"""

	


	print(rs)
	return float(slope),0
	#return alpha,0
	return alpha, beta
def generate_traffic_demand(
		population:list[int],
		dmat:list[list[float]],
		alpha:float,beta:float)->Objective:
	dim:int=len(dmat); Obj:Objective=Objective();
	for O in range(dim):
		if(population[O]==-1):continue;
		for D in range(dim):
			if(population[D]==-1 or O==D):continue;
			#if(O!=29-1 and D!=29-1):continue;
			x=population[O]*population[D]/(dmat[O][D]**2)
			dem=alpha*x+beta
			#dem/=5000/500
			Obj.add_pretrip(O,D,dem)
	return Obj
def traffic_volume_estimation(
		G:Graph,
		vol:list[float],
		population:list[int],
		W:list[float])->Objective:
	dmat=floydWarshal(G,G.edg,W);
	#print("termina esto")
	alpha,beta=estimate_alpha(G,vol,population,dmat,W);
	#print(alpha,beta)
	Obj=generate_traffic_demand(population,dmat,alpha,beta)
	return Obj