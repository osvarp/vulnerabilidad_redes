"""
Autor: Oscar Vargas Pabon

This is to interface this model with how data works in the other model.
"""
from sys import path
import os
# https://stackoverflow.com/questions/5137497/find-the-current-directory-and-files-directory
dir_path = os.path.dirname(os.path.realpath(__file__))
path.insert(0, "\\".join(dir_path.split("\\")[:-1]) );
path.insert(0, "\\".join(dir_path.split("\\")[:-2])+"\\src" );

from vuln import Data
from initialModel.vulnerability_allCombination import vulnerabilityAllCombination
def pre_model( dat:Data, cantArcos:int ):
	n=len(dat.G.adj)
	mImpedancia,mImpedanciaAerea,matrizOD=[ [[0 for _ in range(n)] for _ in range(n)] for _ in range(3)]
	for u in range(n):
		for eind in dat.G.adj[u]:
			v=dat.G.edg[eind];
			mImpedancia[u][v]=dat.G.t0[eind];
	for O,D,Demand,Delay in dat.Obj.dem:
		matrizOD[O][D]=Demand;
	res= vulnerabilityAllCombination(mImpedancia,mImpedanciaAerea,matrizOD,cantArcos)
	res.sort(key=lambda x:-x[1]);
	for i in range(len(res)):
		res[i]=(res[i][0],{"index":res[i][1]})
	return res;

class pModel:
	def __init__(self,dat:Data):
		n=len(dat.G.adj)
		self._mImpedancia,self._mImpedanciaAerea,self._matrizOD=[ [[0 for _ in range(n)] for _ in range(n)] for _ in range(3)]
		for u in range(n):
			for eind in dat.G.adj[u]:
				v=dat.G.edg[eind];
				mImpedancia[u][v]=dat.G.t0[eind];
		for O,D,Demand,Delay in dat.Obj.dem:
			matrizOD[O][D]=Demand;
	def allComb(cantArcos:int):
		res= vulnerabilityAllCombination(self._mImpedancia,self._mImpedanciaAerea,self._matrizOD,cantArcos);
		res.sort(key=lambda x:-x[1]);
		for i in range(len(res)):
			res[i]=(res[i][0],{"index":res[i][1]})
		return res;


if __name__ == '__main__':
	#pre_model(Data(),1)
	pass
