"""
Autor: Oscar Vargas Pabon

The idea is to generate some basic plots that may hint at some variables impact over the model

y-axis:index(or costs?)
x-axis:some variable to compare(preflow,flow,delay...)
"""
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "serif"##changes font
plt.rcParams["font.serif"] = ["Times New Roman"] + plt.rcParams["font.serif"]
plt.rcParams["font.size"] = 12 # Optional: Set a default font size
import numpy as np
import os
import scipy
import pathos.multiprocessing as multiprocessing #multiprocessing but doesnt cry as much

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
		#continue;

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

class PARALEL_STUFF:
	def __init__(self,xval,mod,change_fun,scenario):
		self.xval=xval;self.rmod=mod;self.change_fun=change_fun;self.scenario=scenario;
	def worker(self,x):
		val="index";

		mod=self.rmod
		mod._sdata.Obj=self.rmod._sdata.Obj.copy()
		self.change_fun(mod._sdata,x)
		res = mod.operational_allCombination(self.scenario)
		rans=[]
		for scen,rval in res:
			scen=(scen[0][0],scen[0][1]) if scen!=() else ()
			#print(scen)
			#if(scen not in yval):yval[scen]=[];
			rans.append((scen,rval[val]));
		return rans
	def execute(self):
		with multiprocessing.Pool() as pool:
			tval=pool.map(self.worker,self.xval)
		yval={}
		for ac in tval:
			for scen,rval in ac:
				if(scen not in yval):yval[scen]=[];
				yval[scen].append(rval)
		return yval

def all_edges_plot( dat:Data,mod:Model,scenario,ran:tuple[float,float], 
	change_fun, resolution:int=1000,file:str="tmp.txt",save=True,paral=False ):
	#global MOD,CHANGE_FUN,SCENARIO
	#MOD=mod;CHANGE_FUN=change_fun;SCENARIO=scenario;
	val="index"

	xval = np.linspace(ran[0],ran[1],resolution)
	yval={}
	if os.path.exists(file):
		with open(file,'r') as fl:
			buf=fl.read()
		buf=buf.split('\n')
		#print(buf)
		for el in buf:
			#print(el)
			scen,mval=el.split('|')
			yval[scen]=[float(act) for act in mval.split(";")]
	else:
		if(paral):
			prl=PARALEL_STUFF(xval,mod,change_fun,scenario)
			yval=prl.execute()
		else:
			for x in xval:
				change_fun(dat,x)
				mod.set_data(dat)
				res = mod.operational_allCombination(scenario)
				for scen,rval in res:
					scen=(scen[0][0],scen[0][1]) if scen!=() else ()
					#print(scen)
					if(scen not in yval):yval[scen]=[];
					yval[scen].append(rval[val]);
		if(val=="index" and () in yval):del yval[()];
		true_yval={}; buf=[];
		for scen,ys in yval.items():
			#print(scen)
			neo_scen=convertPathString([scen])
			true_yval[neo_scen]=ys.copy()
			ys=[str(act) for act in ys]
			buf.append(neo_scen+'|'+";".join(ys))
		buf='\n'.join(buf);
		if(not save):return true_yval;
		with open(file,'w') as fl:fl.write(buf);
		yval=true_yval
	return yval;
def real_plotter(
	yval,poly_deg=-1,window=-1,
	tope=10**100,ran:tuple[float,float]=(0.1,100),resolution:int=1000,
	the_size:int=16, # size of the font on the figure
	y_label="Vulnerability assesment",
	x_label="-_-",
	filename="",order:list[str]=None):
	if(order is None):order=list(yval.keys())
	val="index";
	xval = np.linspace(ran[0],ran[1],resolution)

	xtp=0;
	while(xtp<len(xval)and xval[xtp]<tope):xtp+=1;

	new_resolve=10**5; new_x=np.linspace(ran[0],min(xval[-1],tope),new_resolve);
	
	plt.ylabel(y_label,size=the_size);
	plt.xlabel(x_label,size=the_size)
	for scen in order:
		ys=yval[scen]
		#print(scen)
		if(window!=-1and poly_deg!=-1):
			#print(window,poly_deg,scen,xtp,len(xval))
			neo=scipy.signal.savgol_filter(ys,window,poly_deg)
			sind=0;
			while(sind<xtp and neo[sind]<0 ):sind+=1;
			plt.plot(xval[sind:xtp],neo[sind:xtp],label=scen)
		elif(poly_deg!=-1):
			polinomial_fit=np.poly1d(np.polyfit(xval,ys,poly_deg))
			neo=[polinomial_fit(x) for x in new_x];
			sind=0;
			while(sind<len(new_x) and neo[sind]<0 ):sind+=1;
			plt.plot(new_x[sind:],neo[sind:],label=scen);
		else:
			##sind=0;while(sind<xtp and ys[sind]<0 ):sind+=1;
			plt.plot(xval[:xtp],ys[:xtp],label=scen)
	plt.legend();
	if(filename!=""):
		p_file=os.path.join("..","data",filename)
		plt.savefig(p_file,dpi=1200)
		plt.clf()
	else:
		plt.show();
if __name__=="__main__":
	#net_file = os.path.join("..", "data", "graph", "grid_3x3_net.tntp")
	#pre_file = os.path.join("..", "data", "graph", "grid_3x3_trips.tntp")

	scenario=[(0,4),(0,1),(0,3),(3,6),(3,4),(1,4),(1,2),(6,7),(2,5),(4,7),(4,5),(4,8),(7,8),(5,8)]
	scen=[[(0,4)]]

	net_file = os.path.join("..", "data", "graph", "siouxFalls_net.tntp")
	pre_file = os.path.join("..", "data", "graph", "siouxFalls_trips.tntp")
	dat=Data()
	dat.read_netTntp(net_file)
	dat.read_tripsTntp(pre_file,demand=False)

	maxIter=150;
	epsilon=1e-9
	mod=Model(dat,epsilon=epsilon,costTypes={"logi","priv"},allData=False,maxIter=maxIter)

	#mod.set_alpha(0.5)

	preflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.predem,x)
	demflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.dem,x)
	delay_changer = lambda dt,x: delay_setter(dt.Obj.dem,x)

	resolution=10
	save=False
	#one_scenario_plot(dat,mod,scen,(0.2,10**5),preflow_changer,resolution=resolution)
	#one_scenario_plot(dat,mod,scen,(0.2,10**5),demflow_changer,resolution=resolution)
	#one_scenario_plot(dat,mod,scen,(0,10**2),delay_changer,resolution=resolution)
	ran=(0.2,5*10**5)
	#ys=all_edges_plot(dat,mod,scenario,ran,preflow_changer,resolution=resolution,save=save)
	#real_plotter(ys,ran=ran,resolution=resolution)
	#all_edges_plot(dat,mod,(0.2,10**8),demflow_changer,scenario,resolution=resolution)
	#all_edges_plot(dat,mod,(0,10**2),delay_changer,resolution=resolution)







