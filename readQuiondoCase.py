"""
Autor: Oscar Vargas Pabon

Este archivo se encarga de leer los datos del dato de aplicacion de Quiondio que 
	obtuve de Luis Macea.


"""
import os
from sys import stderr

from sys import path
# https://stackoverflow.com/questions/5137497/find-the-current-directory-and-files-directory
dir_path = os.path.dirname(os.path.realpath(__file__))
path.insert(0, dir_path+'\\src' );

from utils.network import Graph, Objective
from utils.visualization import *
from utils.randomDistributions import *
from caseGeneration.traffic_volume_estimation import traffic_volume_estimation

#################################################################
########################### I/O stuff ###########################
#################################################################

def readApplicationCase( filename:str="data\\graph\\casoAplicacionQuiondio.xlsx", sheetname:str="Matrices" ) -> tuple[Graph,Objective]:
	dim:int = 29;
	distancias = readExcelMat( filename, dim, (2,3), sheetname );
	tiempos_t0 = readExcelMat( filename, dim, (2,35), sheetname );
	matrizOD = readExcelMat( filename, dim, (2,67), sheetname );

	matrizCapacidad = [ [1800 for _ in range(dim)] for _ in range(dim) ]
	G = Graph( dim )
	for u in range(dim):
		for v in range(dim):
			if(tiempos_t0[u][v]>0):
				G.add_dedge(u,v,dist=distancias[u][v],t0=tiempos_t0[u][v])
	obj = Objective()
	for O in range(dim):
		for D in range(dim):
			if(matrizOD[O][D]>0):
				obj.add_trip(O,D,demand=matrizOD[O][D])
	return G, obj

def printMat( tmp ):
	dim = len(tmp)
	for i in range(dim):
		for j in range(dim):
			print( "%4.1f" % ( tmp[i][j] ), end = " " );
		print()
def print_net_tntp(G)->None:
	filename="data\\graph\\QuiondoGraph_cap1800_net.tntp"
	dim=len(G.adj); edim=len(G.t0);
	with open(filename,"w") as file:
		file.write("<NUMBER OF ZONES> %d\n"%(dim))
		file.write("<NUMBER OF NODES> %d\n"%(dim))
		file.write("<FIRST THRU NODE> 1\n")
		file.write("<NUMBER OF LINKS> %d\n"%(edim))
		file.write("""
<ORIGINAL HEADER>~ 	Init node 	Term node 	Capacity 	Length 	Free Flow Time 	B	Power	Speed limit 	Toll 	Type	;
<END OF METADATA>\n\n""")
		for u in range(dim):
			for eind in G.adj[u]:
				v=G.edg[eind];
				file.write("%2d %2d %f %f %f"%(u+1,v+1,G.cap[eind],G.dist[eind],G.t0[eind]))
				file.write(" -1 -1 -1 -1 -1 ;\n")
def print_flow_tntp(Obj:list,dim:int)->None:
	filename="data\\graph\\QuiondoPredem_trips.tntp"
	Obj.sort()
	with open(filename,"w") as file:
		file.write("<NUMBER OF ZONES> %d\n"%(dim));
		tot_dem=0;
		for i in range(len(Obj)):
			tot_dem+=Obj[i][2]
		file.write("<TOTAL OD FLOW> %f\n"%(tot_dem))
		file.write("<END OF METADATA>\n\n");
		prv=-1;
		for i in range(len(Obj)):
			O,D,dem=Obj[i][0],Obj[i][1],Obj[i][2]
			if(O!=prv):
				file.write("Origin %d\n"%(O+1))
			file.write("%d : %f ;\n"%(D+1,dem))
			prv=O
	pass
#################################################################
###################### predem stuff #############################
#################################################################

def gen_trips():
	## this part is the raw data. Note its being
	## 	inserted 1-indexed
	raw_population={
	## population from the excel
		8:26023, 9:33697, 10:38680,
		11:270630, 12:71409, 16:28647,
		27:5809, 28:7557, 1:172981,
		4:120918, 5:427617, 29:456781
	}
	veh_volume=lambda vol,veh,bus,truck:(vol*veh/100+vol*bus/100*2+vol*truck/100*2.5)/2
	raw_volume={
	## Volume in edges as per the excel
		(1,"Bugalagrande"):veh_volume(11814,61,8,31),
		(2,"Bugalagrande"):veh_volume(7829,51,10,39),
		(2,18):veh_volume(614,62,19,19),
		(2,3):veh_volume(6902,48,11,41),
		(3,"Zarzal"):veh_volume(6231,65,9,26),
		("Zarzal","Obando"):veh_volume(4840,61,6,33),
		("Obando",4):veh_volume(7467,67,11,22),
		("Cerritos",4):veh_volume(7208,67,7,26),
		("Cerritos",5):veh_volume(14165,74,8,18),
		(5,6):veh_volume(1746,76,11,13),

		(12,"Cajamarca"):veh_volume(2932,31,6,63),
		("Cajamarca",29):veh_volume(3449,30,7,63),

		(12,11):veh_volume(12305,86,6,8),
		(12,13):veh_volume(4404,57,5,38),
		(13,11):veh_volume(5238,54,8,38),
		(18,24):veh_volume(1311,85,4,11),
		(5,8):veh_volume(4016,77,6,17),

		(13,"RioVerde"):veh_volume(3817,75,7,18),
		("RioVerde",24):veh_volume(1193,80,4,16),
		(4,6):veh_volume(1475,74,3,23),
		(3,16):veh_volume(4304,47,7,46),
		(11,10):veh_volume(7219,86,6,8),
		(10,9):veh_volume(3896,88,2,10),
		(9,6):veh_volume(2719,80,3,17),
		(11,8):veh_volume(10688,87,5,8),

		("RioVerde",28):veh_volume(451,86,4,10),

		(6,"Ulloa"):veh_volume(455,89,0,11),
		("Filandia",7):veh_volume(1074,85,6,9),

		(16,10):veh_volume(1464,83,2,15)
	}
	## TO ERASE
	# (1-2), replaced by 1-bugalagrande-2
	########## (13-14)(14-11),replaced by (11,13)
	# (12,29), replaced by 12-cajamarca-29
	# (3,4), replaced by 3-Zarzal-Obando-4
	# (4,5), replaced by 4-Cerritos-5
	########## (6,7), replaced by 6-Ulloa-Filandia-7

	## Nota: RioVerde es el nodo 26
	conversion={
		"RioVerde":26,
		"Filandia":-1, "Ulloa":-1,
		"Bugalagrande":-1,
		"Zarzal":-1, "Obando":-1,
		"Cerritos":-1,
		"Cajamarca":-1
	}
	G,_=readApplicationCase()
	raw_toErase={(1,2),(12,29),(3,4),(4,5),(13,24)}
	to_erase=set()
	for u,v in raw_toErase:
		to_erase.add((u-1,v-1))
		to_erase.add((v-1,u-1))
	dim:int=len(G.adj); net_dim:int=dim;
	er_t0={}
	for u in range(dim):
		for eind in G.adj[u]:
			v=G.edg[eind];
			if((u,v)in to_erase):
				er_t0[u+1,v+1]=G.t0[eind]
	#print(er_t0)
	G=G.edg_subgraph(to_erase)

	## Name all unnamed elements in 'conversion'
	for k in conversion.keys():
		if(conversion[k]==-1):
			dim+=1; conversion[k]=dim;
			G.adj.append([])
	ref_volume={};# first refinement
	for e,val in raw_volume.items():
		u,v=e;
		if(type(u)==str): u=conversion[u];
		if(type(v)==str): v=conversion[v];
		ref_volume[u,v]=val; ref_volume[v,u]=val;
	#### Now we add the corridor-edges
	c_t0=er_t0[1,2]/2;# (1-2), replaced by 1-bugalagrande-2
	G.add_dedge(1-1,conversion["Bugalagrande"]-1,t0=c_t0)
	G.add_dedge(conversion["Bugalagrande"]-1,1-1,t0=c_t0)
	G.add_dedge(conversion["Bugalagrande"]-1,2-1,t0=c_t0)
	G.add_dedge(2-1,conversion["Bugalagrande"]-1,t0=c_t0)

	c_t0=er_t0[12,29]/2;# (12,29), replaced by 12-cajamarca-29
	G.add_dedge(12-1,conversion["Cajamarca"]-1,t0=c_t0)
	G.add_dedge(conversion["Cajamarca"]-1,12-1,t0=c_t0)
	G.add_dedge(29-1,conversion["Cajamarca"]-1,t0=c_t0)
	G.add_dedge(conversion["Cajamarca"]-1,29-1,t0=c_t0)

	c_t0=er_t0[3,4]/3;# (3,4), replaced by 3-Zarzal-Obando-4
	G.add_dedge(3-1,conversion["Zarzal"]-1,t0=c_t0)
	G.add_dedge(conversion["Zarzal"]-1,3-1,t0=c_t0)
	G.add_dedge(conversion["Zarzal"]-1,conversion["Obando"]-1,t0=c_t0)
	G.add_dedge(conversion["Obando"]-1,conversion["Zarzal"]-1,t0=c_t0)
	G.add_dedge(4-1,conversion["Obando"]-1,t0=c_t0)
	G.add_dedge(conversion["Obando"]-1,4-1,t0=c_t0)

	c_t0=er_t0[4,5]/2;# (4,5), replaced by 4-Cerritos-5
	G.add_dedge(4-1,conversion["Cerritos"]-1,t0=c_t0)
	G.add_dedge(conversion["Cerritos"]-1,4-1,t0=c_t0)
	G.add_dedge(5-1,conversion["Cerritos"]-1,t0=c_t0)
	G.add_dedge(conversion["Cerritos"]-1,5-1,t0=c_t0)

	"""c_t0=er_t0[6,7]/3;# (6,7), replaced by 6-Ulloa-Filandia-7
	G.add_dedge(6-1,conversion["Ulloa"]-1,t0=c_t0)
	G.add_dedge(conversion["Ulloa"]-1,6-1,t0=c_t0)
	G.add_dedge(conversion["Ulloa"]-1,conversion["Filandia"]-1,t0=c_t0)
	G.add_dedge(conversion["Filandia"]-1,conversion["Ulloa"]-1,t0=c_t0)
	G.add_dedge(7-1,conversion["Filandia"]-1,t0=c_t0)
	G.add_dedge(conversion["Filandia"]-1,7-1,t0=c_t0)
	"""
	eind:int=len(G.edg);
	vol=[-1 for _ in range(eind) ]
	for u in range(dim):
		for eind in G.adj[u]:
			v=G.edg[eind];
			if((u+1,v+1)in ref_volume):
				vol[eind]=ref_volume[u+1,v+1];
	population=[-1 for _ in range(dim)];
	for nd,vl in raw_population.items():
		population[nd-1]=vl;
	#print(conversion)
	Obj=traffic_volume_estimation(G,vol,population,G.t0)
	#print(Obj.predem)
	print_flow_tntp(Obj.predem,net_dim)

def write_read():
	## transforms the data I have in the .xlsx into 
	## the formats I'm using
	G,od=readApplicationCase()
	print_net_tntp(G)
	print(len(od.dem))
	for O,D,dem,delay in od.dem:
		print(O+1,D+1,dem,delay)

if __name__ == "__main__":
	#write_read()
	gen_trips()
	

	pass;
	

