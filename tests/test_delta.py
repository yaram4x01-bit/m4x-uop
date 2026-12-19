import json, subprocess, sys, tempfile, unittest
from pathlib import Path
DELTA = Path(__file__).resolve().parent.parent / "delta.py"
def run(*a, cwd=None):
    return subprocess.run([sys.executable, str(DELTA), *a], capture_output=True, text=True, cwd=cwd)
class TestDelta(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = Path(self.d.name)
        (self.p/"contrato.txt").write_text("contrato original\n")
    def tearDown(self): self.d.cleanup()
    def test_seal_verify(self):
        self.assertEqual(run("selar","contrato.txt",cwd=self.p).returncode,0)
        r=run("verificar","contrato.txt",cwd=self.p)
        self.assertEqual(r.returncode,0); self.assertIn("CONFERE",r.stdout)
    def test_tamper_detected(self):
        run("selar","contrato.txt",cwd=self.p)
        (self.p/"contrato.txt").write_text("rewritten yesterday\n")
        r=run("verificar","contrato.txt",cwd=self.p)
        self.assertEqual(r.returncode,1); self.assertIn("NÃO CONFERE",r.stdout)
    def test_hash_mode(self):
        import hashlib
        h=hashlib.sha256((self.p/"contrato.txt").read_bytes()).hexdigest()
        self.assertEqual(run("verificar","contrato.txt","--hash",h,cwd=self.p).returncode,0)
        self.assertEqual(run("verificar","contrato.txt","--hash","0"*64,cwd=self.p).returncode,1)
    def test_chain_across_folders(self):
        run("selar","contrato.txt",cwd=self.p)
        sub=self.p/"sub"; sub.mkdir(); (sub/"nota.txt").write_text("nota\n")
        run("selar","nota.txt","--previous","../contrato.txt.delta.json",cwd=sub)
        r=run("provar","nota.txt.delta.json",cwd=sub)
        self.assertEqual(r.returncode,0); self.assertIn("chain length: 2",r.stdout); self.assertIn("intact",r.stdout)
    def test_no_overwrite_without_force(self):
        run("selar","contrato.txt",cwd=self.p)
        self.assertEqual(run("selar","contrato.txt",cwd=self.p).returncode,2)
        self.assertEqual(run("selar","contrato.txt","--force",cwd=self.p).returncode,0)
    def test_broken_manifest(self):
        run("selar","contrato.txt",cwd=self.p)
        m=json.loads((self.p/"contrato.txt.delta.json").read_text()); m["sha256"]="0"*64
        (self.p/"contrato.txt.delta.json").write_text(json.dumps(m))
        self.assertEqual(run("verificar","contrato.txt",cwd=self.p).returncode,1)
    def test_anchor_verbatim(self):
        run("selar","contrato.txt",cwd=self.p)
        m=json.loads((self.p/"contrato.txt.delta.json").read_text())
        self.assertEqual(m["anchor"],"11:11:11:1111 ΔHØ ørïgēm ŸÅRA")
        self.assertIn("Unassailable Filed Intellectual Provenance E-Registry",m["registry"])
if __name__=="__main__": unittest.main()
