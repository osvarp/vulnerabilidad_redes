"""
Autor: Oscar Vargas Pabon

Este archivo busca realizar el I/O de 'vulnerability_allCombination.py' para hacer las pruebas

	Entradas y Salidas que soporta:

Input:
	un .txt que tiene las siguientes partes:
	<dim> <cantArcos>
	1. lectura grafo ( .tntp, .xlsx, .txt )
	2. lectura estrategia distribucion ( .xlsx, .txt )
	3. lectura preflujo (.xlsx, null)
	4. (para el caso operacional) lectura escenario (.txt)

	Los .xlsx los lee en el siguiente formato:
	<row> <column> <sheet-name>
		- en donde se asume que 'row' y 'column' especifican la esquina superior izquierda de una 
			matrix de 'dim'X'dim' en el archivo de excel

	Los .txt los lee en el mismo archivo
	
	El .txt de (1) lo lee como 
	<matriz t0>
	<matriz dist>

	el .txt de (2) lo lee como
	<k>
	<O_1> <D_1> <demanda_1> <delay_1>
	...
	<O_k> <D_k> <demanda_k> <delay_k>

	El .txt de (3) lo lee como
	<matriz preflujo>

	El .txt de (4) lo lee como
	<k>
	<u_1> <v_1> <rehabilitation-time_1>
	...
	<u_k> <v_k> <rehabilitation-time_k>



Output:
	* stdout: Imprime por cada caso las aristas irrumpidas seguido del valor/indice asociado

	* pyvis: Muestra el grafo visualizado en pyvis. Cada arco esta escalado (en grosor) segun
				el peso relativo del indice/valor y permite visualizar esta cantidad al poner el mouse.
	
	* excel (.xlsx): usando xlsxwriter imprimo las aristas irrumpidas en una columna y el valor/indice
						en otra.
			

Notas: 
	* la visualización por grafo solo está bien definida para casos en donde los escenarios solo constan
		de una arista.
	* Un repositorio con varios archivos .tntp disponibles esta en:
		https://github.com/bstabler/TransportationNetworks

"""

import os
from sys import path
from sys import maxsize as int_max_size
# https://stackoverflow.com/questions/5137497/find-the-current-directory-and-files-directory
dir_path = os.path.dirname(os.path.realpath(__file__))
"""path.insert(0, dir_path+'\\src' );
from model.vulnerability_allCombination import *
from model.vulnerability_randomCombination import *
from model.operational_allCombination import *
"""
path.insert(0, dir_path+'\\src' );

from vuln import Data, Model

from model.allCombinations import *
# añado \\utils al path para poder llamarlo

from sys import stdin, stderr, argv

from utils.network import Graph, Objective


from utils.visualization import *

from deprecated_stuff.initialModel.interface import pre_model as previous_model

def read_graph( fname:str, dim:int, indat:Data ):
	if ( ".tntp" in fname ):
		indat.read_netTntp( fname );
	elif( ".xlsx" in fname ):
		assert False, "Not corrected yet"
		st,en,sheetname = myGetLine()
		G.t0 = readExcelMat( fname, dim , (int(st),int(en)) ,sheetname )

		st,en,sheetname = myGetLine()
		G.dist = readExcelMat( fname, dim , (int(st),int(en)) ,sheetname )
	elif ( ".txt" in fname ):
		assert False, "Not corrected yet"
		G.t0 = readMatrix( dim )
		G.dist = readMatrix( dim )
	else:
		print("Error: no se sabe leer el grafo")

def read_distStrat( fname:str, dim:int,indat:Data ):
	if ( ".tntp" in fname ):
		indat.read_tripsTntp(fname)
	elif( ".xlsx" in fname ):
		assert False, "No he corregido esto"
		st,en,sheetname = myGetLine()
		obj.dem = readExcelMat( fname, dim , (int(st),int(en)) ,sheetname )
	elif ( ".txt" in fname ):
		n = int(myGetLine()[0])
		for _ in range(n):
			ln = myGetLine()
			u,v=map(int,ln[:2])
			demand,delay=map(float,ln[2:])
			u-=1; v-=1; # cambiar la indexacion
			indat.add_trip( u,v,dem=demand,delay=delay )
	else:
		print("Error: no se sabe leer la estrategia")
def read_preflow( fname:str, dim:int, indat:Data ):
	if (".tntp" in fname ):
		indat.read_tripsTntp(fname,demand=False)
	elif( ".xlsx" in fname ):
		assert False, "NOt done yet"
		st,en,sheetname = myGetLine()
		pref = readExcelMat( fname, dim , (int(st),int(en)) ,sheetname )
	elif ( ".txt" in fname ):
		assert False, "NOt done yet"
		pref = readMatrix( dim )
	elif ( "disperse" in fname ):
		n = int(myGetLine()[0]);
		for _ in range(n):
			u,v,demand=myGetLine();
			u = int(u)-1; v=int(v)-1; demand = float(demand);
			indat.add_pretrip( u, v, demand )
	elif ( fname == "null"):
		pass
	else:
		print("Error: no se sabe leer el preflujo")

def read_scenario( fname:str, dim:int, indat:Data ):
	#rt = [[0 for _ in range(dim)] for _ in range(dim)]
	if("null"==fname):
		return [];
	elif ( ".txt" in fname ):
		n = int(myGetLine()[0])
		
		scenario=[]
		for _ in range(n):
			u,v,reh_time = myGetLine()
			u=int(u)-1; v=int(v)-1; reh_time=float(reh_time)

			indat.upd_dedge( u, v, rt=reh_time )
			scenario.append( (u,v) )
	else:
		print("Error: no se sabe leer el escenario:",fname)
	return scenario
node_position=[]

def make_flows(indat:Data, md:Model, scenario,addit:str="",inter:str=""):
	global node_position
	dim:int=len(md._sdata.G.adj)
	for arc in scenario:
		raw_flow = md.UE_assignment( [arc] )
		pv_flow=[]; mat_flow = [[0 for _ in range(dim)] for _ in range(dim)]
		for e,flow in raw_flow.items():
			u,v=e
			pv_flow.append(([(u,v)],{'flow':flow}))
			mat_flow[u][v] = flow
		fname="data\\"+addit+"flow_mat_"+inter+".xlsx"
		sname="Irrumpe_(%d,%d)"%(arc[0]+1,arc[1]+1) if (len(arc)==2) else "base"
		create_clean_xlsx(fname,sname)
		writeTable(fname,mat_flow,(1,1),sheetName=sname,tableName="Flujo del caso "+sname,indexation=True)
		fname = "data\\"+addit+"flow_%d_%d_"%(arc[0]+1,arc[1]+1)+inter+".html" if (len(arc)==2) else "data\\"+addit+"flow_base_"+inter+".html"
		displayPyvis( pv_flow,indat.G,indat.Obj,node_position=node_position,fileName=fname,displayElement='flow' )


def main( name:str="", maxIter:int=int_max_size,paral:bool=True,epsilon:float=1e-6,prnt:int=1,allData:bool=False,model:int=0, costTypes={"priv","logi"} ):
	global node_position
	dim, cantArcos = map(int,myGetLine());
	indat = Data(dim)

	fname = myGetLine()[0]
	read_graph( fname, dim, indat )
	fname = myGetLine()[0]
	read_distStrat( fname, dim, indat )
	fname = myGetLine()[0]
	read_preflow( fname, dim, indat )

	if ( model !=1 and model!=5 and model!=6):
		fname = myGetLine()[0]
		scenario = read_scenario( fname,dim,indat )
	algorithm="CFW"
	#algorithm="FW"
	instance_model = lambda mdata: Model(mdata,maxIter=maxIter, epsilon=epsilon,allData=allData,paralel=paral,costTypes=costTypes,algorithm=algorithm)
	md = instance_model(indat)
	#md.set_alpha(0.5)
	g_disp:bool=False
	if ( model == 0 ):
		print("aplicamos el modelo operacional",costTypes)
		data = md.operational_allCombination( scenario, cantArcos )
		g_disp = cantArcos==1
		"""res=0;
		for o,d,demand in indat.Obj.predem:
			res += demand;
		print("Demanda total",res)"""
	elif ( model == 1 ):
		print("aplicamos el modelo de vulnerabilidad")
		data = md.vulnerability_allCombination( cantArcos )
		g_disp = cantArcos==1
	elif ( model == 2 ):
		g_disp =True;
		print("costTypes",costTypes)
		
		inter = "2"
		#inter = "flowMod"
		#inter+="_0"

		print("Aplicamos la version experimental",costTypes,inter);
		data = md.operational_allCombination( scenario, cantArcos )
		scenario.append(())
		#make_flows(indat,md,scenario,inter=inter)
	elif ( model == 3 ):
		# el caso actual vs. anterior
		g_disp=cantArcos==1
		
		scenario=[()];
		for u in range(len(indat.G.adj)):
			for eind in indat.G.adj[u]:
				v=indat.G.edg[eind];
				scenario.append((u,v))
		if(prnt&8==8):make_flows(indat,md,scenario,addit="actual")
		
		data_act = md.vulnerability_allCombination( cantArcos )
		data_prev= previous_model(indat,cantArcos)
		if(prnt&1==1):
			tope=6;
			#tope=len(indat.G.edg)
			stdoutOutput(data_act[:tope],title="ActualModel results");
			stdoutOutput(data_prev[:tope],title="PreviousModel results");
		if(prnt&4==4):
			excelDatOutput(data_act,sheetname="ActualModel results",fileName="data\\comparison_index.xlsx")
			excelDatOutput(data_prev,sheetname="PreviousModel results",fileName="data\\comparison_index.xlsx")
		if(prnt&2==2 and g_disp):
			displayMatplotlib(data_act,indat.G,indat.Obj,node_position=node_position,filename="actualModel.png");
			displayMatplotlib(data_prev,indat.G,indat.Obj,node_position=node_position,filename="previousModel.png");
			displayPyvis(data_act,indat.G,indat.Obj,node_position=node_position,fileName="data\\actualModel.html")
			displayPyvis(data_prev,indat.G,indat.Obj,node_position=node_position,fileName="data\\previousModel.html")

		#print(data_act)
		#print(data_prev);
		return;
	elif (model==4):
		### this is social costs vs logistic costs
		###### but industrial version
		g_disp=cantArcos==1
		instance_model_types = lambda act_type: Model(indat,maxIter=maxIter, epsilon=epsilon,allData=allData,paralel=paral,costTypes=act_type,algorithm=algorithm)
		
		scenario=[()];
		for u in range(len(indat.G.adj)):
			for eind in indat.G.adj[u]:
				v=indat.G.edg[eind];
				scenario.append((u,v))
		if(prnt&8==8):make_flows(indat,md,scenario,addit="Ambos")
		
		md_social=instance_model_types({"priv","logi"})
		md_privat=instance_model_types({"logi"})

		data_social = md_social.vulnerability_allCombination( cantArcos )
		data_privat = md_privat.vulnerability_allCombination( cantArcos )
		
		if(prnt&1==1):
			tope=6;
			#tope=len(indat.G.edg)
			stdoutOutput(data_social[:tope],title="SocialModel results");
			stdoutOutput(data_privat[:tope],title="PrivatModel results");
		if(prnt&4==4):
			excelDatOutput(data_social,sheetname="SocialModel results",fileName="data\\comparison_index.xlsx")
			excelDatOutput(data_privat,sheetname="PrivatModel results",fileName="data\\comparison_index.xlsx")
		if(prnt&2==2 and g_disp):
			displayMatplotlib(data_social,indat.G,indat.Obj,node_position=node_position,filename="SocialModel.png");
			displayMatplotlib(data_privat,indat.G,indat.Obj,node_position=node_position,filename="PrivatModel.png");
			displayPyvis(data_social,indat.G,indat.Obj,node_position=node_position,fileName="data\\SocialModel.html")
			displayPyvis(data_privat,indat.G,indat.Obj,node_position=node_position,fileName="data\\PrivatModel.html")
		return;
	elif (model==5):
		data = md.vulnerability_allCombination( cantArcos )
		
		sheetname="model_results";filename="data\\excel_res.xlsx";
		excelDatOutput(data,fileName=filename,sheetName=sheetname)

		#print(type(data),data)
		md._sdata.Obj.dem=[];
		map_flow = md.UE_assignment( [] )
		f_dat=[]
		for scen,_ in data:
			if(scen==()):
				f_dat.append((-1,"()"))
			else:
				f_dat.append((map_flow[scen[0]], convertPathString(scen)));

		writeTable(filename, f_dat,(6,2), sheetName=sheetname,tableName="flow")
		return;
	elif (model==6):
		## comparison with other metrics
		mod_data = md.vulnerability_allCombination( cantArcos )
		import networkx as nx
		nxdG=nx.DiGraph()
		nxuG=nx.Graph()
		nxdG.add_nodes_from(i for i in range(dim))
		nxuG.add_nodes_from(i for i in range(dim))
		for u in range(dim):
			for eind in indat.G.adj[u]:
				v   =indat.G.edg [eind]
				t0  =indat.G.t0  [eind]
				rt  =indat.G.rt  [eind]
				dist=indat.G.dist[eind]
				cap =indat.G.cap [eind]
				nxuG.add_edge(u,v,t0=t0,rt=rt,dist=dist,cap=cap)
				nxdG.add_edge(u,v,t0=t0,rt=rt,dist=dist,cap=cap)
		edge_metrics=[
		nx.edge_betweenness_centrality(nxdG,weight=t0  ),
		#nx.edge_betweenness_centrality(nxdG,weight=dist),
		nx.edge_current_flow_betweenness_centrality(nxuG,weight=t0  ),
		#nx.edge_current_flow_betweenness_centrality(nxuG,weight=dist),
		#nx.trophic_differences(nxdG,weight=t0  ),
		#nx.trophic_differences(nxdG,weight=dist)
		];edge_metrics_names=["edge_betweeness_centrality(t0)",
		#"edge_betweeness_centrality(t0)",
		"edge_current_flow_betweenness_centrality(t0,undirected)",
		#"edge_current_flow_betweenness_centrality(dist,undirected)",
		#"trophic_differences(t0)",
		#"trophic_differences(dist)",
			]
		graph_metrics_fun=[	
		lambda gd,gu:nx.average_clustering(gd,weight="t0"),
		lambda gd,gu:nx.average_clustering(gd,weight="dist"),
		lambda gd,gu:sum(nx.eigenvector_centrality_numpy(gd,weight="t0"))/dim,
		lambda gd,gu:sum(nx.eigenvector_centrality_numpy(gd,weight="dist"))/dim,
		lambda gd,gu:nx.estrada_index(gu),
		lambda gd,gu:nx.degree_assortativity_coefficient(gd,weight="t0"),
		lambda gd,gu:nx.degree_assortativity_coefficient(gd,weight="dist"),
		lambda gd,gu:sum(nx.katz_centrality_numpy(gd,weight="t0"))/dim,
		lambda gd,gu:sum(nx.katz_centrality_numpy(gd,weight="dist"))/dim,
		#lambda gd,gu:nx.trophic_incoherence_parameter(gd,weight="t0"),
		#lambda gd,gu:nx.trophic_incoherence_parameter(gd,weight="dist")
		]
		graph_metrics=[{} for _ in range(len(graph_metrics_fun))]
		graph_metrics=[]
		graph_metrics_names=[
		"average_clustering(t0)",
		"average_clustering(dist)",
		"Average(eigenvector_centrality_numpy(t0))",
		"Average(eigenvector_centrality_numpy(dist))",
		"estrada_index(topological,undirected)",
		"degree_assortativity_coefficient(t0)",
		"degree_assortativity_coefficient(dist)",
		"Average(katz_centrality_numpy(t0))",
		"Average(katz_centrality_numpy(dist))",
		#"trophic_incoherence_parameter(t0)",
		#"trophic_incoherence_parameter(dist)"
		]
		graph_metrics_names=[]
		all_dedges=set(nxdG.edges)
		all_uedges=set(nxuG.edges)
		for raw_pth,_ in mod_data:
			if(raw_pth!=()):
				apth=raw_pth[0]
				all_dedges.remove(apth)
				if(apth not in all_uedges):
					apth=(apth[1],apth[0])
				all_uedges.remove(apth)
			nxdGsub=nxdG.edge_subgraph(all_dedges)
			nxuGsub=nxuG.edge_subgraph(all_uedges)
			if(raw_pth!=()):
				apth=raw_pth[0]
				all_dedges.add(apth)
				if(apth not in all_uedges):
					apth=(apth[1],apth[0])
				all_uedges.add(apth)
			for i in range(len(graph_metrics)):
				apth=() if raw_pth==() else raw_pth[0]
				graph_metrics[i][apth]=graph_metrics_fun[i](nxdGsub,nxuGsub)
		data=[]
		data.append(["edge(u,v)","vulnModel(our model,social cost)"]+edge_metrics_names+graph_metrics_names)
		metrics=edge_metrics+graph_metrics
		from utils.visualization import convertPathString
		for i in range(len(mod_data)):
			raw_pth,value=mod_data[i]
			str_pth = convertPathString( raw_pth );
			data.append([str_pth,value["index"]])
			for amet in metrics:
				if(raw_pth==()):
					data[-1].append(-1)
				else:
					apth=raw_pth[0]
					## is this the best way to deal with
					## undirected only metrics???
					if(apth not in amet):apth=(apth[1],apth[0])
					data[-1].append(amet[apth])
		filename="data\\excel_res.xlsx";
		sheetname=name;
		create_clean_xlsx(filename,sheetname)
		writeTable(filename,data,(1,1),sheetName=sheetname,tableName="comparison")
		displayPyvis(mod_data,indat.G,indat.Obj,node_position=node_position)
		return
	elif(model==7):
		from plot.var_index import trip_rebalancer
		from model.functionsAndFormulas import evaluateBPR
		from utils.visualization import convertPathString
		tot_demand=[1,5000,10000,15000,20000,25000,30000,35000,40000,45000,50000,55000,60000]
		Case=1 if name=="scenario1" else 2
		print("Running on case %d "%(Case),costTypes)
		edg1=[(6-1,2-1),(8-1,6-1),(1-1,2-1)]## for cas1
		in_edg1={edg1[2],edg1[0]}
		edg2=[(23-1,24-1),(13-1,24-1),(3-1,12-1),(11-1,12-1)]##for cas2
		in_edg2={edg2[1],edg2[0]}
		edg=edg1 if Case==1 else edg2
		in_edg=in_edg1 if Case==1 else in_edg2
		raw_data={e:[] for e in edg}
		for tot_dem in tot_demand:
			trip_rebalancer(indat.Obj.dem,tot_dem)
			md.set_data(indat)
			mod_data =md.vulnerability_allCombination( 1 )
			#print(mod_data)
			base_flow=md.UE_assignment([])
			tot_flujo_base=0
			for ee,fl in base_flow:
				tot_flujo_base+=fl 
			for e in edg:
				raw_data[e].append({})
				adat=raw_data[e][-1]
				disr_flow=md.UE_assignment([e])
				rank=0
				#print("searching ",(e,))
				while(mod_data[rank][0]!=(e,)):
					rank+=1
				i=0
				while( indat.G.edg[indat.G.adj[e[0]][i]]!=e[1] ):
					i+=1
				eind=indat.G.adj[e[0]][i]
				t0  =indat.G.t0 [eind]
				cap =indat.G.cap[eind]
				rt  =indat.G.rt [eind]

				adat['enlace']=convertPathString([e])

				pseudo_assert=0
				for _,_,Dem,_ in indat.Obj.dem:
					pseudo_assert+=Dem
				assert(abs(pseudo_assert-tot_dem)/tot_dem<= 1e-12),"ps %f td %f dif %f"%(pseudo_assert,tot_dem,abs(pseudo_assert-tot_dem)/tot_dem)
				adat['demanda_total']    =tot_dem
				adat['vulnerabilidad_ls']=mod_data[rank][1]['index']
				adat['rango']            =rank

				adat['flujo_base_enlace']=base_flow[e]
				adat['tiempo_base_enlace']=evaluateBPR(base_flow[e],t0,cap,rt,md._config)
				adat['vc_base']=base_flow[e]/cap
				adat['utilizacion_relativa']=base_flow[e]/tot_flujo_base
				

				in_flow_base=0
				for ein in in_edg:
					in_flow_base+=base_flow[ein]
				adat['participacion_flujo_entrada_destino']=base_flow[e]/in_flow_base if e in in_edg else float("nan")
				

				assert(mod_data[-1][0]==())
				logi_base=mod_data[ -1 ][1]['logi']
				logi_disr=mod_data[rank][1]['logi']

				priv_base=mod_data[ -1 ][1]['priv']
				priv_disr=mod_data[rank][1]['priv']

				adat['SocialCost_base']=logi_base+priv_base
				adat['SocialCost_disr']=logi_disr+priv_disr

				adat['logistics_cost_base']=logi_base
				adat['logistics_cost_disr']=logi_disr

				adat['deprivation_cost_base']=priv_base
				adat['deprivation_cost_disr']=priv_disr

				adat['delta_logistics_cost']=logi_disr-logi_base
				adat['percentage_logistics_cost']=(logi_disr-logi_base)/logi_base

				adat["delta_deprivation_cost"]=priv_disr-priv_base
				adat["percentage_deprivation_cost"]=(priv_disr-priv_base)/priv_base

				adat["delta_SocialCost"]=(logi_disr+priv_disr)-(logi_base+priv_base)
				adat["percentage_SocialCost"]=((logi_disr+priv_disr)-(logi_base+priv_base))/(logi_base+priv_base)

				redi_index=0
				for ee in base_flow.keys():
					if(ee not in disr_flow):disr_flow[ee]=0
					redi_index+=abs(disr_flow[ee]-base_flow[ee])
				adat["indice_redistribucion"]=redi_index/2

		order=["enlace","demanda_total","vulnerabilidad_ls","rango",
		"flujo_base_enlace", "tiempo_base_enlace", "vc_base",
		"utilizacion_relativa",
		"participacion_flujo_entrada_destino",

		"SocialCost_base","SocialCost_disr",
		"logistics_cost_base","logistics_cost_disr",
		"deprivation_cost_base","deprivation_cost_disr",
		"delta_logistics_cost","percentage_logistics_cost",
		"delta_deprivation_cost","percentage_deprivation_cost",
		"delta_SocialCost","percentage_SocialCost",
		"indice_redistribucion"
		]
		data=[order]
		for e in edg:
			for i in range(len(tot_demand)):
				assert(tot_demand[i]==raw_data[e][i]['demanda_total'])
				data.append([])
				for vl in order:
					data[-1].append(raw_data[e][i][vl])
		filename="data\\excel_res.xlsx";
		sheetname=name;
		create_clean_xlsx(filename,sheetname)
		writeTable(filename,data,(1,1),sheetName=sheetname)
		return
	else:
		print("Error: no se sabe que modelo aplicar")
	if (prnt&1==1): stdoutOutput( data )
	if (prnt&2==2 and g_disp ): 
		#displayMatplotlib(data,indat.G,indat.Obj,node_position=node_position);
		displayPyvis(data, indat.G, indat.Obj, node_position=node_position)
	if (prnt&4==4): excelDatOutput(data)
	#print(data)



if __name__ == "__main__":
	epsilon=1e-20
	maxIter=float("inf")
	maxIter=1000
	allData = True
	paral = True
	costTypes={'logi','priv'}
	#costTypes={'logi'}

	thePrnt=0  ######### thePrnt codigos
	thePrnt|=1 # el 2^0 = 1 para imprimir en stdout
	#thePrnt|=2 # el 2^1 = 2 para visualizar en pyvis
	#thePrnt|=4 # el 2^2 = 4 para imprimir en excel
	#thePrnt|=8 # el 2^3 = 8 para imprimir los flujos (en algunos casos)

	siouxFalls_node = read_nodeTntp( os.path.join("data", "graph", "SiouxFalls_node.tntp"), 24,reescale=True)
	siouxFalls2_node = read_nodeTntp( os.path.join("data", "graph", "corr_SiouxFalls_node.tntp"), 24)
	quiondo_node = read_nodeTntp( os.path.join("data", "graph", "QuiondoGraph_node.tntp"), 29,reescale=True)
	node_position=siouxFalls2_node
	for i in range(len(node_position)):
		x,y=node_position[i]
		node_position[i]=(y,-x)
	
	if ( len(argv)>=2 ): thePrnt=int(argv[1]);

	theModel = 6;
	if ( len(argv) >= 3 ): theModel=int(argv[2]);

	name=""
	if ( len(argv) >= 3 ): name=argv[3];

	if(name=="quiondo_base"):node_position=quiondo_node
	#os.path.join("data", "cases", "handmade_casC2.txt")#flowVsEnum;socialVsPrivat
	#os.path.join("data", "cases", "handmade_casC4.txt")#flowVsEnum;socialVsPrivat
	#os.path.join("data", "cases",    "prev_papier.txt")## sioux base
	#os.path.join("data", "cases",   "quiondo_case.txt")## quiondo full
	main(name=name,epsilon=epsilon,maxIter=maxIter,allData=allData,paral=paral,model=theModel,prnt=thePrnt,costTypes=costTypes)
