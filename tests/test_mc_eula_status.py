from __future__ import annotations
import json,subprocess,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mc_eula_status import inspect
class EulaTests(unittest.TestCase):
 def setUp(self): self.tmp=tempfile.TemporaryDirectory(prefix="eula check "); self.path=Path(self.tmp.name)/"eula.txt"
 def tearDown(self): self.tmp.cleanup()
 def put(self,text,encoding="utf-8"): self.path.write_text(text,encoding=encoding)
 def test_true_value_and_comments(self):
  self.put("# generated file\n# eula=false\neula=true\n"); r=inspect(self.path); self.assertEqual(r["status"],"true"); self.assertEqual(r["effective_line"],3); self.assertFalse(r["needs_review"])
 def test_false_value(self): self.put("eula=false\n"); self.assertEqual(inspect(self.path)["status"],"false")
 def test_case_and_whitespace(self): self.put("  EULA : TRUE  \n"); self.assertEqual(inspect(self.path)["status"],"true")
 def test_duplicate_uses_last_and_flags_review(self):
  self.put("eula=true\neula=false\n"); r=inspect(self.path); self.assertEqual(r["status"],"false"); self.assertEqual(r["duplicate_entries"],1); self.assertTrue(r["needs_review"])
 def test_invalid_value(self): self.put("eula=maybe\n"); self.assertEqual(inspect(self.path)["status"],"invalid")
 def test_missing_entry(self): self.put("# no setting\nserver-port=25565\n"); self.assertEqual(inspect(self.path)["status"],"missing")
 def test_malformed_eula_line(self): self.put("eula true\n"); self.assertEqual(len(inspect(self.path)["malformed_lines"]),1)
 def test_utf8_bom(self): self.put("eula=true\n","utf-8-sig"); self.assertEqual(inspect(self.path)["status"],"true")
 def test_does_not_modify_file(self):
  original="eula=false\n"; self.put(original); before=self.path.read_bytes(); inspect(self.path); self.assertEqual(self.path.read_bytes(),before)
 def test_cli_json(self):
  self.put("eula=true\n"); script=str(Path(__file__).resolve().parents[1]/"mc_eula_status.py")
  p=subprocess.run([sys.executable,script,str(self.path),"--format","json"],capture_output=True,text=True,encoding="utf-8")
  self.assertEqual(p.returncode,0,p.stderr); self.assertEqual(json.loads(p.stdout)["status"],"true")
 def test_missing_file_exit_two(self):
  script=str(Path(__file__).resolve().parents[1]/"mc_eula_status.py")
  p=subprocess.run([sys.executable,script,str(self.path)],capture_output=True,text=True,encoding="utf-8")
  self.assertEqual(p.returncode,2)
 def test_duplicate_value_exits_one_for_review(self):
  self.put("eula=true\neula=true\n"); script=str(Path(__file__).resolve().parents[1]/"mc_eula_status.py")
  p=subprocess.run([sys.executable,script,str(self.path)],capture_output=True,text=True,encoding="utf-8")
  self.assertEqual(p.returncode,1)
