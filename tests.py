import unittest
from engine import scheduling,memory,paging,bankers,disk
class TestEngine(unittest.TestCase):
 def test_fcfs_idle(self):
  r=scheduling([{'pid':'P1','arrival':3,'burst':2},{'pid':'P2','arrival':4,'burst':1}]);self.assertEqual(r['metrics']['makespan'],6);self.assertEqual(r['timeline'][0]['pid'],'IDLE')
 def test_rr(self):
  r=scheduling([{'pid':'P1','arrival':0,'burst':5},{'pid':'P2','arrival':0,'burst':2}],'RR',2);self.assertEqual(r['rows'][0]['completion'],7)
 def test_srtf(self):
  r=scheduling([{'pid':'P1','arrival':0,'burst':8},{'pid':'P2','arrival':1,'burst':1}],'SRTF');self.assertEqual(r['rows'][1]['completion'],2)
 def test_invalid(self):
  with self.assertRaises(ValueError):scheduling([{'pid':'P1','arrival':0,'burst':0}])
 def test_memory(self):
  r=memory([100,200],[90,150,70]);self.assertEqual(r['unallocated'],1)
 def test_paging(self):
  r=paging([1,2,1,3,1],2,'LRU');self.assertEqual(r['faults'],3)
 def test_bankers(self):
  r=bankers([1],[[0],[1]],[[1],[2]]);self.assertTrue(r['safe'])
 def test_unsafe(self):
  r=bankers([0],[[1],[1]],[[2],[2]]);self.assertFalse(r['safe'])
 def test_disk(self):
  r=disk([10,20],15,'FCFS');self.assertEqual(r['total_movement'],15)
 def test_disk_invalid(self):
  with self.assertRaises(ValueError):disk([300],0)
if __name__=='__main__':unittest.main()
