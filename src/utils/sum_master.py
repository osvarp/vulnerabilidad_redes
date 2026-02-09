"""
Autor: Oscar Vargas Pabon
Summation
"""
import math

class neutral_sum:
	"""
	The error of this method is e*N (where 'e' is the machine epsilon).
		This method is basically the standard
	"""
	def __init__(self):
		self._acum:float = 0;
	def add( self, summand:float ):
		self._acum += summand;
	def __iadd__(self, summand:float):
		self.add(summand)
		return self
	def retrieve( self ) -> float:
		return self._acum;
class tree_sum:
	"""
	The error of this method is e*lg N (where 'e' is the machine epsilon).
		This method is one that works with amortized time, but only 1 
		float-point addition per summand.
	"""
	def __init__(self):
		self._acum=[ float("nan") ]
	def add( self, summand:float ):
		## works in O(1) amortized
		ind:int=0;
		while ( not math.isnan(self._acum[ind]) ):
			summand += self._acum[ind];
			self._acum[ind] = float("nan");
			if ( ind+1>=len(self._acum) ): self._acum.append(float("nan"));
			ind += 1;
		self._acum[ind] = summand;
	def __iadd__(self,summand:float):
		self.add(summand)
		return self
	def retrieve( self ) -> float:
		## works in O(lg N) where N is the amount of items to sum
		res:float=0;
		for act in self._acum:
			if ( not math.isnan(act) ): res += act;
		return res;

class kahan_sum:
	"""
	The error of this method is e*2 (where 'e' is the machine epsilon).
		It works in constant time, but it has several float-point additions
		per summand
	"""
	def __init__( self ):
		self._acum = 0;
		self._c = 0;
	def add( self, summand:float ):
		## works in O(1)
		y = summand-self._c;
		t = self._acum+y;
		self._c = ( t - self._acum ) - y;
		self._acum = t;
	def __iadd__( self, summand:float ):
		self.add( summand );
		return self
	def retrieve( self ) -> float :
		## works in O(1)
		return self._acum;
#sum_abstr = kahan_sum;
sum_abstr = neutral_sum
#sum_abstr = tree_sum