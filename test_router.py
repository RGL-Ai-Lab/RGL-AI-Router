import unittest
from router import plan,scores
A={"id":"local","local":True,"max_cost_micro":0,"capabilities":["chat"]}
B={"id":"cloud","local":False,"max_cost_micro":6,"capabilities":["chat","json"]}
C={"id":"other","local":False,"max_cost_micro":6,"capabilities":["chat"]}
class Tests(unittest.TestCase):
    def ids(self,r):return [a["id"] for a in r["attempt_plan"]]
    def test_default(self):self.assertEqual(self.ids(plan([A,B],[],100,10)),["local","cloud"])
    def test_local(self):self.assertEqual(self.ids(plan([A,B],[],100,10,True)),["local"])
    def test_budget(self):self.assertEqual(self.ids(plan([B,C],[],100,10)),["cloud"])
    def test_capability(self):self.assertEqual(self.ids(plan([A,B],[],100,10,False,"json")),["cloud"])
    def test_cooldown(self):self.assertEqual(self.ids(plan([{**A,"cooldown_until":101}],[],100,10)),[])
    def test_unknown_cost(self):self.assertEqual(self.ids(plan([{**A,"max_cost_micro":None}],[],100,10)),[])
    def test_ranking(self):
        s=[{"route":r,"task":str(i),"at":99,"seconds":sec,"ok":True} for r,sec in [("local",8),("cloud",1)] for i in range(10)]
        self.assertEqual(self.ids(plan([A,B],s,100,10)),["cloud","local"])
    def test_duplicate_samples(self):
        s=[{"route":"local","task":"x","at":99,"seconds":1,"ok":True}]*20
        self.assertFalse(scores(s,100)["local"]["qualified"])
    def test_duplicate_route(self):
        with self.assertRaises(ValueError):plan([A,A],[],100,10)
    def test_no_calls(self):
        r=plan([A,B],[],100,10);self.assertEqual(r["provider_calls"],0);self.assertFalse(r["reservation_committed"])
