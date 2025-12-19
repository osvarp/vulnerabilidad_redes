"""
Autor: Oscar Vargas Pabon

The cases that involve doing Demand Vs Index plots
"""
This_cases_xlabel="Total number of beneficiaries to be served at the destination nodes"
from var_index import *
def my_case_2():
	net_file=os.path.join("..","data","graph","corr_lessCapacity_siouxFalls_net.tntp")
	dat=Data()
	dat.read_netTntp(net_file)
	dat.add_trip(9,1,1000)
	dat.add_trip(15,1,1000)
	dat.add_trip(16,1,1000)
	#scenario=[[(0,1)]]
	#scenario=[[(5,1)]]
	scenario=[(0,1),(5,1),(7,5),(4,3),(3,2),(15,7)]
	## revisar la adicion de (4,3) en este caso


	demflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.dem,x)
	maxIter=100;
	epsilon=1e-10
	
	mod=Model(dat,epsilon=epsilon,costTypes={"logi","priv"},allData=False,maxIter=maxIter)
	resolution=1000
	#one_scenario_plot(dat,mod,scenario,(0.2,10**8),demflow_changer,resolution=resolution)
	file="My_case_2_________"+str(resolution)+".txt"
	ran=(0.2,3*10**4)
	yval=all_edges_plot(dat,mod,scenario,ran,demflow_changer,resolution=resolution,file=file)
	#print(yval)
	del yval["(16-8)"]
	print("(5-4)==(4-3) ",yval["(5-4)"]==yval["(4-3)"],"But they are almost equal")
	del yval["(5-4)"]
	del yval["(4-3)"]
	real_plotter(yval,poly_deg=-1,window=-1,tope=10**100,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,filename="demandVsIndex_cas2_unfiltered.png");
	xval = np.linspace(ran[0],ran[1],resolution)

	polinomial_fit=np.poly1d(np.polyfit(xval,yval["(6-2)"],3))
	yval["(6-2)"]=[polinomial_fit(x) for x in xval]

	polinomial_fit=np.poly1d(np.polyfit(xval,yval["(8-6)"],2))
	yval["(8-6)"]=[polinomial_fit(x) for x in xval]

	yval["(1-2)"]=scipy.signal.savgol_filter(yval["(1-2)"],300,5)
	#yval["(4-3)"]=scipy.signal.savgol_filter(yval["(4-3)"],100,5)


	#real_plotter(yval,poly_deg=5,window=300,tope=10**100,ran=ran,resolution=resolution,x_label=This_cases_xlabel);
	real_plotter(yval,poly_deg=-1,window=-1,tope=10**100,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,filename="demandVsIndex_cas2.png");
def my_case_4():
	net_file=os.path.join("..","data","graph","corr_lessCapacity_siouxFalls_net.tntp")
	dat=Data()
	dat.read_netTntp(net_file)
	dat.add_trip(10,23,10000)
	dat.add_trip(3,23,10000)

	scenario=[(10,13),(11,12),(22,23),(12,23),(13,22),(3,2),(2,11),(10,11)]

	demflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.dem,x)
	maxIter=1000;
	epsilon=1e-10
	mod=Model(dat,epsilon=epsilon,costTypes={"logi","priv"},allData=False,maxIter=maxIter)
	resolution=1000

	file="My_case_4_________"+str(resolution)+".txt"
	#one_scenario_plot(dat,mod,scenario,(0.2,10**8),demflow_changer,resolution=resolution)
	ran=(0.2,10**5)
	yval=all_edges_plot(dat,mod,scenario,ran,demflow_changer,resolution=resolution,file=file)
	#print(yval.keys())

	print("¿(13-24)==(12-13)? ",yval["(13-24)"]==yval["(12-13)"])
	print("¿(23-24)==(11-14)? ",yval["(23-24)"]==yval["(11-14)"])
	print("¿(14-23)==(11-14)? ",yval["(14-23)"]==yval["(11-14)"])
	print("¿ (3-12)== (4-3) ? ",yval["(3-12)"]==yval["(4-3)"])

	del yval["(12-13)"]
	del yval["(11-14)"]
	del yval["(14-23)"]
	del yval["(4-3)"]
	real_plotter(yval,poly_deg=5,window=-1,tope=60000,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,filename="demandVsIndex_cas4.png");
	real_plotter(yval,poly_deg=-1,window=-1,tope=60000,ran=ran,resolution=resolution,
		x_label=This_cases_xlabel,filename="demandVsIndex_cas4_unfiltered.png");
	
if __name__=="__main__":
	my_case_2();
	my_case_4();