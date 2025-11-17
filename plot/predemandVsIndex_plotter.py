"""
Autor: Oscar Vargas Pabon

The cases that involve doing Predemand Vs Index plots
"""
from var_index import *
def precase_neutral():
	net_file = os.path.join("..", "data", "graph", "siouxFalls_net.tntp")
	pre_file = os.path.join("..", "data", "graph", "siouxFalls_trips.tntp")
	dat=Data()
	dat.read_netTntp(net_file)
	dat.read_tripsTntp(pre_file,demand=False)

	preflow_changer=lambda dt,x: trip_rebalancer(dt.Obj.predem,x)
	maxIter=200;
	epsilon=1e-10
	mod=Model(dat,epsilon=epsilon,costTypes={"logi","priv"},allData=False,maxIter=maxIter)
	return mod,dat,preflow_changer
def precase0():
	mod,dat,preflow_changer=precase_neutral()

	dat.add_trip(4-1,24-1,10**3)
	dat.add_trip(11-1,24-1,10**3)
	scenario=[(12-1,13-1),(14-1,23-1),(15-1,22-1),(22-1,21-1),(10-1,17-1),(11-1,12-1)]
	tope=300000
	#tope=10**100

	resolution=10**3
	save=True;file="precase0__"+str(resolution)+".txt"
	ran=(0.2,3.5*10**5);paral=True;
	ys=all_edges_plot(dat,mod,scenario,ran,preflow_changer,resolution=resolution,save=save,file=file,paral=paral)
	#del ys["(12-13)"]
	del ys["(10-17)"]; del ys["(11-12)"]; del ys["(22-21)"];#zero shenanigans

	real_plotter(ys,poly_deg=5,window=200,ran=ran,tope=tope,resolution=resolution)
	real_plotter(ys,poly_deg=-1,window=-1,ran=ran,tope=tope,resolution=resolution)
def precase1():
	mod,dat,preflow_changer=precase_neutral()
	
	dat.add_trip(20-1,3-1,10**3)
	dat.add_trip(22-1,3-1,10**3)
	scenario=[(4-1,3-1),(11-1,12-1),(13-1,12-1),(15-1,10-1),(1-1,3-1)]

	paral=True;
	resolution=10**3;ran=(0.2,10**6)
	#resolution=10;ran=(0.2,360600.0)
	save=True;file="precase1__"+str(resolution)+".txt"
	tope=300000
	ys=all_edges_plot(dat,mod,scenario,ran,preflow_changer,resolution=resolution,save=save,file=file,paral=paral)

	del ys["(1-3)"]
	del ys["(15-10)"]#hard to get a clear tendency

	xval = np.linspace(ran[0],ran[1],resolution)

	#polinomial_fit=np.poly1d(np.polyfit(xval,ys["(13-12)"],2))# 2 seems too artificial
	#ys["(13-12)"]=[polinomial_fit(x) for x in xval]

	ys["(13-12)"]=scipy.signal.savgol_filter(ys["(13-12)"],150,6)

	real_plotter(ys,poly_deg=4,window=50,tope=tope,ran=ran,resolution=resolution)
	#real_plotter(ys,poly_deg=-1,window=-1,tope=tope,ran=ran,resolution=resolution)
def precase2():
	mod,dat,preflow_changer=precase_neutral()
	
	dat.add_trip(11-1,22-1,10**4)##not that interesting
	dat.add_trip(16-1,22-1,10**4)
	scenario=[(15-1,22-1),(23-1,22-1),(20-1,22-1),(10-1,17-1),(17-1,19-1)]

	resolution=10**3
	save=True;file="precase2__"+str(resolution)+".txt"
	ran=(0.2,10**6);paral=True;
	tope=300000

	ys=all_edges_plot(dat,mod,scenario,ran,preflow_changer,resolution=resolution,save=save,file=file,paral=paral)
	#del ys["(15-22)"]
	del ys["(10-17)"]
	del ys["(17-19)"]


	real_plotter(ys,poly_deg=4,window=100,ran=ran,tope=tope,resolution=resolution)
	#real_plotter(ys,poly_deg=-1,window=-1,ran=ran,tope=tope,resolution=resolution)
def precase3():
	mod,dat,preflow_changer=precase_neutral()
	
	dat.add_trip(13-1,5-1,10**4)##not that interesting
	dat.add_trip(13-1,18-1,10**4)
	dat.add_trip(13-1,8-1,10**4)
	scenario=[(13-1,12-1),(13-1,24-1),(4-1,5-1),(9-1,8-1),(20-1,18-1),(24-1,23-1),(12-1,11-1),(12-1,3-1),(3-1,1-1)]
	## (9-1,5-1),(16-1,8-1) #zero shenanigans

	#preflow_changer(dat,20000)
	#from utils.visualization import read_nodeTntp,displayPyvis
	#node_position = read_nodeTntp( os.path.join("..","data", "graph", "SiouxFalls_node.tntp"), 24)
	#data=mod.vulnerability_allCombination( 1 )
	#displayPyvis(data,dat.G,dat.Obj,node_position=node_position,fileName="..\\data\\SocialModel.html")

	resolution=10**3
	save=True;file="precase3__"+str(resolution)+".txt"
	tope=300000
	#tope=10**100
	ran=(0.2,3.5*10**5);paral=True;
	ys=all_edges_plot(dat,mod,scenario,ran,preflow_changer,resolution=resolution,save=save,file=file,paral=paral)
	
	real_plotter(ys,poly_deg=5,window=2*100,tope=tope,ran=ran,resolution=resolution)
	real_plotter(ys,poly_deg=-1,window=-1,ran=ran,tope=tope,resolution=resolution)
	del ys["(13-12)"]#explodes too fast

	real_plotter(ys,poly_deg=5,window=2*100,tope=tope,ran=ran,resolution=resolution)
	real_plotter(ys,poly_deg=-1,window=-1,ran=ran,tope=tope,resolution=resolution)
if __name__=="__main__":
	precase0()
	#precase1()# a bit too mesy and difficult to analize
	#precase2()#uninteresting
	precase3()