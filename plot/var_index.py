"""
Autor: Oscar Vargas Pabon

The idea is to generate some basic plots that may hint at some variables impact over the model

y-axis:index(or costs?)
x-axis:some variable to compare(preflow,flow,delay...)
"""
import matplotlib.pyplot as plt
import numpy as np
import os

import __init__
from vuln import Data,Model
from utils.visualization import convertPathString


def trip_rebalancer(trip:list[tuple],tot_fl:float)->None:
	"""
	If its a pre-load trip then a [(Origin,Destiny,flow)...]  is expected. Otherwise, a
		[(Origin,Destiny,flow,delay)...]
	"""
	act_fl:float=0;
	for od in trip: act_fl+=od[2];
	t_fact:float=tot_fl/act_fl;#transformation factor
	#print(t_fact)
	for i in range(len(trip)):
		od=trip[i];
		if(len(od)==3): trip[i]=(od[0],od[1],od[2]*t_fact);
		elif(len(od)==4): trip[i]=(od[0],od[1],od[2]*t_fact,od[3]);
		else: assert(False),"Error: something bad entered 'trip_rebalancer'"+str(od);
	#print(trip)
def delay_setter(trip:list[tuple],delay:float)->None:
	for i in range(len(trip)):
		od=trip[i];
		trip[i]=(od[0],od[1],od[2],delay);

def one_scenario_plot( dat:Data,mod:Model,scen, ran:tuple[float,float], change_fun, resolution:int=1000 ):
	xval = np.linspace(ran[0],ran[1],resolution)

	val=["logi","priv"]
	ival=[]
	yval =[[[]for _ in range(2)]for _ in range(len(val))]
	for x in xval:
		change_fun(dat,x)
		mod.set_data(dat)
		#print(dat.Obj.dem)
		res = mod.calculate_scenarioIndex(scen)
		if (res[0][0]!=scen[0]):res[0],res[1]=res[1],res[0];
		ival.append(res[0][1]['index'])
		for i in range(len(val)):
			for off in range(2):
				#print(res[off])
				yval[i][off].append(res[off][1][val[i]])
	#plt.plot(xval,ival); plt.show();
	plt.figure()
	#print(yval)
	
	for i in range(len(val)):
		plt.subplot(len(val)+1,1,i+1)
		plt.ticklabel_format(style="plain");
		plt.ylabel(val[i])
		for off in range(2):
			plt.plot(xval,yval[i][off])
	plt.subplot(len(val)+1,1,len(val)+1);
	plt.ticklabel_format(style="plain");
	plt.plot(xval,ival);plt.ylabel("index");
	plt.xlabel("total demand magnitude (in persons)")
	plt.show()

def all_edges_plot( dat:Data,mod:Model,scenario,ran:tuple[float,float], change_fun, resolution:int=1000 ):
	val="index";
	xval = np.linspace(ran[0],ran[1],resolution)
	yval={}
	for x in xval:
		change_fun(dat,x)
		mod.set_data(dat)
		res = mod.operational_allCombination(scenario)
		for scen,rval in res:
			if(scen not in yval):yval[scen]=[];
			yval[scen].append(rval[val]);
	if(val=="index" and () in yval):del yval[()];
	act_fl=0
	for od in dat.Obj.dem: act_fl+=od[2];
	print("Comparison of the edges",act_fl,ran[1])

	plt.ylabel(val);
	for scen,ys in yval.items():
		plt.plot(xval,ys,label=convertPathString((scen)));
	plt.legend();plt.show();


def my_case_2():
	net_file=os.path.join("..","data","graph","corr_lessCapacity_siouxFalls_net.tntp")
	dat=Data()
	dat.read_netTntp(net_file)
	dat.add_trip(9,1,1000)
	dat.add_trip(15,1,1000)
	dat.add_trip(16,1,1000)
	#scenario=[[(0,1)]]
	#scenario=[[(5,1)]]
	scenario=[(0,1),(5,1),(7,5)]
	## revisar la adicion de (4,3) en este caso


	demflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.dem,x)
	maxIter=1000;
	epsilon=1e-8
	mod=Model(dat,epsilon=epsilon,costTypes={"logi","priv"},allData=False,maxIter=maxIter)
	resolution=1000
	#one_scenario_plot(dat,mod,scenario,(0.2,10**8),demflow_changer,resolution=resolution)
	all_edges_plot(dat,mod,scenario,(0.2,3*10**4),demflow_changer,resolution=resolution)
def my_case_4():
	net_file=os.path.join("..","data","graph","corr_lessCapacity_siouxFalls_net.tntp")
	dat=Data()
	dat.read_netTntp(net_file)
	dat.add_trip(10,23,10000)
	dat.add_trip(3,23,10000)

	scenario=[(10,13),(11,12),(22,23),(12,23)]

	demflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.dem,x)
	maxIter=1000;
	epsilon=1e-8
	mod=Model(dat,epsilon=epsilon,costTypes={"logi","priv"},allData=False,maxIter=maxIter)
	resolution=1000
	#one_scenario_plot(dat,mod,scenario,(0.2,10**8),demflow_changer,resolution=resolution)
	all_edges_plot(dat,mod,scenario,(0.2,10**5),demflow_changer,resolution=resolution)


if __name__=="__main__":
	#my_case_2();
	my_case_4();

	net_file = os.path.join("..", "data", "graph", "grid_3x3_net.tntp")
	pre_file = os.path.join("..", "data", "graph", "grid_3x3_trips.tntp")

	scenario=[(0,4),(0,1),(0,3),(3,6),(3,4),(1,4),(1,2),(6,7),(2,5),(4,7),(4,5),(4,8),(7,8),(5,8)]
	scen=[[(0,4)]]

	#net_file = os.path.join("..", "data", "graph", "corr_siouxFalls_net.tntp")
	#pre_file = os.path.join("..", "data", "graph", "siouxFalls_trips.tntp")
	dat=Data()
	dat.read_netTntp(net_file)
	dat.read_tripsTntp(pre_file,demand=True)

	maxIter=100;
	epsilon=1e-8
	mod=Model(dat,epsilon=epsilon,costTypes={"logi","priv"},allData=False,maxIter=maxIter)

	#mod.set_alpha(0.5)

	preflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.predem,x)
	demflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.dem,x)
	delay_changer = lambda dt,x: delay_setter(dt.Obj.dem,x)

	resolution=1000
	#one_scenario_plot(dat,mod,scen,(0.2,10),preflow_changer,resolution=resolution)
	#one_scenario_plot(dat,mod,scen,(0.2,10**8),demflow_changer,resolution=resolution)
	#one_scenario_plot(dat,mod,scen,(0,10**2),delay_changer,resolution=resolution)

	#all_edges_plot(dat,mod,(0.2,10),preflow_changer,resolution=resolution)
	#all_edges_plot(dat,mod,(0.2,10**8),demflow_changer,scenario,resolution=resolution)
	#all_edges_plot(dat,mod,(0,10**2),delay_changer,resolution=resolution)







