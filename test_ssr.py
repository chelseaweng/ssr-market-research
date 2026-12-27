import unittest, math
from score_ssr import cosine, pmf, compute, check_records
class TestSSR(unittest.TestCase):
 def test_shift(self):
  self.assertEqual(pmf([.3,.4,.5,.6,.7])[1],False)
  p,_=pmf([-.8,-.7,-.6,-.5,-.4])
  for x,y in zip(p,[0,.1,.2,.3,.4]): self.assertAlmostEqual(x,y)
 def test_equal_guard(self): self.assertEqual(pmf([.4]*5),([.2]*5,True))
 def test_cos(self):
  self.assertAlmostEqual(cosine([1,2],[1,2]),1)
  self.assertAlmostEqual(cosine([1,0],[-1,0]),-1)
  for a,b in [([0,0],[1,2]),([1],[1,2]),([float('nan'),1],[1,2])]:
   with self.assertRaises(ValueError):cosine(a,b)
 def test_exact_fixture(self):
  anchors=[[float(i==j) for i in range(5)] for j in range(5)]*6
  d=compute([0,0,0,0,1],anchors)
  self.assertEqual(d['p'],[0,0,0,0,1]);self.assertAlmostEqual(d['mean'],5)
  self.assertEqual(d['fallback_sets'],0)
  self.assertEqual(len(d['sets']),6)
 def test_missing_duplicate(self):
  prompts=[{'request_id':'P|A'}]
  self.assertEqual(check_records(prompts,[{'request_id':'P|A','response':'先想一想'}])['P|A']['response'],'先想一想')
  for r in [[],[{'request_id':'P|A','response':''}],[{'request_id':'P|A','response':'a'},{'request_id':'P|A','response':'b'}],[{'request_id':'P|B','response':'a'}]]:
   with self.assertRaises(ValueError):check_records(prompts,r)
if __name__=='__main__':unittest.main()
