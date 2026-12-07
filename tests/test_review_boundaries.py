import json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from academic_assistant import benchmark,tutor
class ReviewBoundaries(unittest.TestCase):
 def test_benchmark_answers_stay_private_and_runs_do_not_overwrite(self):
  with tempfile.TemporaryDirectory() as root:
   spec=Path(root)/'spec.json';spec.write_text(json.dumps({'class_name':'Fictional course','questions':[{'id':'x','type':'lecture','question':'topic','all':['answer']}]}))
   private=Path(root)/'private'
   with patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':str(private)}),patch.object(benchmark,'load_secrets'),patch.object(benchmark.materials,'library',return_value={'courses':[{'id':'c','name':'Fictional course'}]}),patch.object(benchmark,'class_context',return_value='FICTIONAL_ONLY'),patch.object(benchmark,'_app',return_value=('answer',None,1)):
    benchmark.run(spec,('academic_weapon',));benchmark.run(spec,('academic_weapon',))
   files=list((private/'benchmarks').glob('results-*.json'));self.assertEqual(len(files),2)
   for file in files:self.assertEqual(file.stat().st_mode&0o777,0o600)
   self.assertEqual(list(Path(root).glob('results-*.json')),[])
