import unittest,json
from pathlib import Path
from studio.motion import sample
from studio.script33 import compile_script
from studio.cut import compile_text
from studio.director import plan
D=Path(__file__).resolve().parents[1]
class Shots(unittest.TestCase):
 def setUp(self):
  self.doc=json.loads((D/'Mau-kich-ban.json').read_text('utf8'))
  self.shot=self.doc['cảnh'][0]['cú_máy'][0]
 def test_silence(self):
  d,r=compile_script(self.doc)
  self.assertEqual(len(r['lines']),3)
  self.assertEqual(d['shots'][0]['speaker'],'@narrator')
  self.assertTrue(d['shots'][2]['silent'])
  self.assertEqual(plan(d)['frames'],374)
 def test_duplicate(self):
  self.shot['hình'][1]['vai']=' MÂY '
  with self.assertRaises(ValueError):compile_script(self.doc)
 def test_identical_costume(self):
  with self.assertRaisesRegex(ValueError,'tạo hình'):plan({'actors':{'double':{'size':.65}},'shots':[{'companions':[{'actor':'double'}]}]})
 def test_overlap(self):
  self.shot['hình'][1]['x']=-.74
  with self.assertRaises(ValueError):compile_script(self.doc)
 def test_actor(self):
  self.shot['lời']['vai']='Bác lạ'
  with self.assertRaises(ValueError):compile_script(self.doc)
 def test_rest(self):
  for name in ['nod','shake_head','idle']:
   for t in [1,2,4,10]:self.assertAlmostEqual(sample(name,t,.9)['head'],0)
 def test_text(self):
  v=compile_text(*[(D/'tet'/x).read_text('utf-8-sig') for x in ['story.txt','source.srt']])
  self.assertEqual((len(v['lines']),len(v['scenes'])),(53,19))
  self.assertEqual(sum(x['speaker']=='may' for x in v['lines']),24)
