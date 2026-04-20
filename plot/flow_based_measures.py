"""
Autor: Oscar Vargas Pabon

testing v/c and redistribution index
"""
from var_index import *
def get_values_plot( dat:Data,mod:Model,scenario,ran:tuple[float,float], 
	change_fun, resolution:int=1000,file:str="tmp.txt",save=True ):
	#global MOD,CHANGE_FUN,SCENARIO
	#MOD=mod;CHANGE_FUN=change_fun;SCENARIO=scenario;

	xval = np.linspace(ran[0],ran[1],resolution)
	val_redindex={}
	val_vc={}
	if os.path.exists(file):
		with open(file,'r') as fl:
			mfile=fl.read()
			buf_vc,buf_redindex=mfile.split("$")
		buf_vc=buf_vc.split('\n')
		buf_redindex=buf_redindex.split('\n')
		for el in buf_vc:
			scen,mval=el.split('|')
			val_vc[scen]=[float(act) for act in mval.split(";")]
		for el in buf_redindex:
			scen,mval=el.split('|')
			val_redindex[scen]=[float(act) for act in mval.split(";")]
	else:
		capa={}
		for u in range(len(dat.G.adj)):
			for eind in dat.G.adj[u]:
				v=dat.G.edg[eind]
				if((u,v)in scenario):
					capa[u,v]=dat.G.cap[eind]
		for x in xval:
			change_fun(dat,x)
			mod.set_data(dat)
			base_flow = mod.UE_assignment([])
			for e in scenario:
				disr_flow= mod.UE_assignment([e])
				indice_redistribucion=0
				for ee in base_flow.keys():
					if(ee not in disr_flow):disr_flow[ee]=0
					indice_redistribucion+=abs(disr_flow[ee]-base_flow[ee])
				indice_redistribucion/=2
				if(e not in val_vc):val_vc[e]=[];
				val_vc[e].append(base_flow[e]/capa[e])
				if(e not in val_redindex):val_redindex[e]=[];
				val_redindex[e].append(indice_redistribucion)
		true_val_vc={}; buf_vc=[];
		true_val_redindex={};buf_redindex=[];
		for scen,ys in val_vc.items():
			neo_scen=convertPathString([scen])
			true_val_vc[neo_scen]=ys.copy()
			ys=[str(act) for act in ys]
			buf_vc.append(neo_scen+'|'+";".join(ys))
		buf_vc='\n'.join(buf_vc);
		for scen,ys in val_redindex.items():
			neo_scen=convertPathString([scen])
			true_val_redindex[neo_scen]=ys.copy()
			ys=[str(act) for act in ys]
			buf_redindex.append(neo_scen+'|'+";".join(ys))
		buf_redindex='\n'.join(buf_redindex)
		val_vc,val_redindex=true_val_vc,true_val_redindex
		if(not save):return val_vc,val_redindex;
		with open(file,'w') as fl:fl.write(buf_vc+"$"+buf_redindex);
	return val_vc,val_redindex;
This_cases_xlabel="Total number of beneficiaries to be served at the destination nodes"
def my_scenario1():
	net_file=os.path.join("..","data","graph","corr_lessCapacity_siouxFalls_net.tntp")
	dat=Data()
	dat.read_netTntp(net_file)
	dat.add_trip(9,1,1000)
	dat.add_trip(15,1,1000)
	dat.add_trip(16,1,1000)
	scenario=[(0,1),(5,1),(7,5)]

	demflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.dem,x)
	maxIter=100;
	epsilon=1e-10

	mod=Model(dat,epsilon=epsilon,costTypes={"logi","priv"},allData=False,maxIter=maxIter)
	resolution=1000
	#one_scenario_plot(dat,mod,scenario,(0.2,10**8),demflow_changer,resolution=resolution)
	file="My_scenario1_________"+str(resolution)+".txt"
	ran=(0.2,3*10**4)
	val_vc,val_redindex=get_values_plot(dat,mod,scenario,ran,demflow_changer,resolution=resolution,file=file,
		save=True)

	order=["(6-2)","(8-6)","(1-2)"]
	real_plotter(val_vc,poly_deg=-1,window=-1,tope=10**100,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,y_label="Volume-to-Capacity Congestion Threshold",order=order,
		filename="demandVs_vc_scenario1_unfiltered.png");
	real_plotter(val_redindex,poly_deg=-1,window=-1,tope=10**100,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,y_label="Redistribution Index",order=order,
		filename="demandVs_redistributionIndex_scenario1_unfiltered.png");

	xval = np.linspace(ran[0],ran[1],resolution)

	polinomial_fit=np.poly1d(np.polyfit(xval,val_vc["(6-2)"],3))
	val_vc["(6-2)"]=[polinomial_fit(x) for x in xval]

	polinomial_fit=np.poly1d(np.polyfit(xval,val_vc["(1-2)"],3))
	val_vc["(1-2)"]=[polinomial_fit(x) for x in xval]

	val_vc["(8-6)"]=scipy.signal.savgol_filter(val_vc["(8-6)"],400,3)


	#val_redindex["(1-2)"]=scipy.signal.savgol_filter(val_redindex["(1-2)"],200,3)


	real_plotter(val_vc,poly_deg=-1,window=-1,tope=10**100,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,y_label="Volume-to-Capacity Congestion Threshold",order=order,
		filename="demandVs_vc_scenario1_suave.png");
	real_plotter(val_redindex,poly_deg=3,window=400,tope=10**100,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,y_label="Redistribution Index",order=order,
		filename="demandVs_redistributionIndex_scenario1_suave.png");
def my_scenario2():
	net_file=os.path.join("..","data","graph","corr_lessCapacity_siouxFalls_net.tntp")
	dat=Data()
	dat.read_netTntp(net_file)
	dat.add_trip(10,23,10000)
	dat.add_trip(3,23,10000)

	scenario=[(22,23),(12,23),(2,11),(10,11)]

	demflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.dem,x)
	maxIter=1000;
	epsilon=1e-10
	mod=Model(dat,epsilon=epsilon,costTypes={"logi","priv"},allData=False,maxIter=maxIter)
	resolution=1000

	file="My_scenario2_________"+str(resolution)+".txt"
	#one_scenario_plot(dat,mod,scenario,(0.2,10**8),demflow_changer,resolution=resolution)
	ran=(0.2,10**5)
	val_vc,val_redindex=get_values_plot(dat,mod,scenario,ran,demflow_changer,resolution=resolution,file=file,
		save=True)
	tope=60000
	order=["(23-24)","(13-24)","(3-12)","(11-12)"]
	real_plotter(val_vc,poly_deg=-1,window=-1,tope=tope,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,y_label="Volume-to-Capacity Congestion Threshold",order=order,
		filename="demandVs_vc_scenario2_unfiltered.png");
	real_plotter(val_redindex,poly_deg=-1,window=-1,tope=tope,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,y_label="Redistribution Index",order=order,
		filename="demandVs_redistributionIndex_scenario2_unfiltered.png");


	real_plotter(val_vc,poly_deg=4,window=-1,tope=tope,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,y_label="Volume-to-Capacity Congestion Threshold",order=order,
		filename="demandVs_vc_scenario2_suave.png");
	real_plotter(val_redindex,poly_deg=5,window=-1,tope=tope,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,y_label="Redistribution Index",order=order,
		filename="demandVs_redistributionIndex_scenario2_suave.png");

if __name__ == '__main__':
	my_scenario1()
	my_scenario2()