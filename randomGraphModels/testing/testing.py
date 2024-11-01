"""
Autor: Oscar Vargas Pabon

Este archivo es para visualizar los codigos que realize
No es muy legible que digamos, pero cumplio su proposito.

Este archivo no esta documentado
"""

from sys import stderr
import __init__

import networkx as nx
import matplotlib.pyplot as plt
import random

from graphModels import *
from fortuneAlgo import *
from voronoiNetwork import *

def printGraph(graph, lbl:bool=False):
	G = nx.Graph()
	nodeLabel = {}
	maxi, mini = 0, 1e9
	for act in range(len(graph)):
		G.add_node(act);
		#nodeLabel[act] = act+1;

	edgeWidth=[]
	for row in range(len(graph)):
		for col in range(len(graph[row])):
			if ( graph[row][col]!=0 ):
				G.add_edge( row,col );
	#plt.title('Con UE')
	nx.draw( G, with_labels=lbl) #, labels=nodeLabel, width=edgeWidth );
	plt.show();

def testBarabasiAlbert(n,m,seed=43536):
	random.seed(seed)
	G = barabasiAlbert( n,m );
	printGraph(G);
def testErdosRenyi(n,dens,seed=34456546):
	random.seed(seed)
	G = erdosRenyi( n,dens )
	printGraph(G);
def testVoronoiBasedNetwork( r, t, l, gamma, C, R, D, seed=4345, keepAllFaces=False,doPrintGraph=True ):
	random.seed(seed);
	G = voronoiBasedNetwork( r,t,l,gamma,C, R, D,keepAllFaces=keepAllFaces );
	#print("graph version ", len(G))
	if(doPrintGraph):printGraph(G)

def testFortune( n : int, seed=24354 ):
	random.seed(seed)
	down,up=0,10
	points = [ Point(random.random()*up,random.random()*up) for _ in range( n ) ];
	#points = [ Point(random.randint(down,up),random.randint(down,up)) for _ in range( n ) ];

	#print("points ", list(map(str,points)))

	dg = fortuneDelaunay( points );
	for u in range(n):
		plt.plot( points[u].x, points[u].y, "ro" );
		print("_",u);
		for v in dg[u]:
			plt.plot( [points[u].x,points[v].x], [points[u].y,points[v].y] );
			print(v);

	plt.show();

def testDiagram( n, seed=345345 ):
	random.seed( seed )
	down,up=-10,10
	points = [ Point(random.random()*(up-down)+down,random.random()*(up-down)+down) for _ in range( n ) ];
	#points = [ Point(random.randint(down,up),random.randint(down,up)) for _ in range( n ) ];
	dg = fortuneDelaunay( points )
	assert( len(dg) == len(points))
	polygon = [Point(down,down),Point(down,up),Point(up,up),Point(up,down)]
	vd = voronoiInPolygon( points, dg, polygon );
	realArea = polygonArea(polygon);
	print("area ",realArea );

	tot = 0;
	for pt in points:
		plt.plot(pt.x,pt.y,"ro");
	for lst in vd:
		displayPolygon( lst );
		tot += polygonArea( lst )
	print("tot ", tot )
	plt.show();
	assert( abs(realArea-tot) <= EPS )

def testVoronoiGraph( n : int, seed=42435, mode:bool=False ):
	random.seed(54576)
	down,up=-10,10

	points = [ Point(random.random()*(up-down)+down,random.random()*(up-down)+down) for _ in range( n ) ];

	#points = [ Point(random.randint(down,up),random.randint(down,up)) for _ in range( n ) ];

	polygon = [Point(down,down),Point(down,up),Point(up,up),Point(up,down)]
	up+=1;down-=1;
	polygon2 = [Point(down,down),Point(down,up),Point(up,up),Point(up,down)]


	#print("points ", list(map(str,points))
	delaunayGraph = fortuneDelaunay( points );
	voronoiPolygon = voronoiInPolygon( points, delaunayGraph, polygon );
	resPoints, vg =  createVoronoiGraph( voronoiPolygon );
	for i in range(len(vg)):
		plt.plot( resPoints[i].x, resPoints[i].y, "ro" );
		for j in vg[i]:
			plt.plot( [resPoints[i].x,resPoints[j].x], [resPoints[i].y,resPoints[j].y] );
		if(mode):displayPolygon( polygon2, True );
	if(not mode ):plt.show();


def displayPolygon( lst:list[Point], sh=False):
	# recibe un poligono
	for u in range(len(lst)):
		v = (u+1)%len(lst)
		plt.plot( [lst[u].x,lst[v].x], [lst[u].y,lst[v].y] );
	if(sh):plt.show()
def displayArea( allPoly:list[list[Point]], sh=False):
	# recibe un arreglo de poligonos
	for poly in allPoly:
		displayPolygon( poly );
	if(sh):plt.show();

def testSubdividePolygon( n,m, seed=23434565 ):
	random.seed( seed )
	D, R = UniformDistribution(1,5), UniformDistribution(0.4,2);
	down=-10;up=10;
	allPoly=[[Point(down,down),Point(down,up),Point(up,up),Point(up,down)]]
	for _ in range(n):
		ind = random.randrange( 0, len(allPoly) );
		tmp = subdividePolygon( allPoly[ind], m, D, R );
		allPoly.pop( ind );
		allPoly.extend( tmp );
	displayArea( allPoly, True );

def displayVoronoiGraph(G,points, pAll=False, unpack=True):
	for i in range(len(G)):
		plt.plot( points[i].x, points[i].y, "ro" );
		if(pAll):print("_______________",points[i]);
		for j in G[i]:
			if (unpack): j = j[0];
			plt.plot( [points[i].x,points[j].x], [points[i].y,points[j].y] );
			if(pAll):print("* ", points[j]);
		if(pAll):plt.show()
	plt.show();

def testRoadNetwork( l, seed=34234, keepAllFaces=False ):
	random.seed(seed)

	points, vg = voronoiRoadNetwork( l, gamma,C,R,D, keepAllFaces=keepAllFaces );
	displayVoronoiGraph( vg, points, unpack=False )
	
def testVoronoiBasedNetwork2d( r, t, l, gamma, C, R, D, seed=4345, keepAllFaces=False, pAll=False ):
	random.seed(seed)
	G, points = voronoiBasedNetworkAdj( r,t,l,gamma,C, R, D,keepAllFaces=keepAllFaces,testing=True );
	#print("2d len ", len(points ) );
	displayVoronoiGraph( G, points,pAll=pAll )

if __name__ == "__main__":
	seed= 68732168
	#seed=random.randint(0,2343654);
	r = 1.5
	t = 5;
	l = 3;
	gamma=[1,0.7,0.6]
	C = [UniformDistribution(2,7),UniformDistribution(1,5),UniformDistribution(0.5,4)]
	R = [UniformDistribution(2,4),UniformDistribution(1,2),UniformDistribution(0.5,1)]
	D = [UniformDistribution(0.5,1.5),UniformDistribution(0.5,1),UniformDistribution(0.5,2.5)]

	keepAllFaces=False
	testDiagram( 20,seed=seed );
	testVoronoiGraph( 20, seed=seed );

	testFortune( 10, seed=seed );
	testSubdividePolygon( 5, 50, seed=seed )

	testRoadNetwork( 3, seed=seed, keepAllFaces=keepAllFaces );
	testVoronoiBasedNetwork2d( r=r,t=t,l=l,gamma=gamma,C=C,R=R,D=D, seed=seed, keepAllFaces=keepAllFaces, pAll=False );

	testBarabasiAlbert( 15,2 )
	testErdosRenyi( 15,30 );
	testVoronoiBasedNetwork( r=r, t=t, l=l, gamma=gamma, C=C, R=R, D=D, seed=seed, keepAllFaces=keepAllFaces )
	pass