"""Check that generated status words match the displayed categories."""
import runpy
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def sample_index(labels, gate_count):
    total = sum(labels.values())
    return {"source_commit": "a"*40, "generated_at":"2026-12-24T00:00:00Z",
            "repository":"fixture", "stages":[],
            "counts":{"cards":total,"dead_ends":0,"cards_and_dead_ends":total,
                      "links":0,"crosslinks":0,"legacy":0,"with_gate":gate_count,
                      "card_labels":labels,"link_labels":{},"crosslink_labels":{}}}

def check_snapshot(test, module, site, labels, gate_count):
    index = sample_index(labels, gate_count)
    render = module["render_html"]
    home = render((site / "templates/index.html").read_text(), index)
    registry = render((site / "templates/registry.html").read_text(), index)
    test.assertIn(f'{labels.get("FAILED", 0)} failed predictions', home)
    test.assertIn(f'{labels.get("DEAD-END", 0)} abandoned branches', home)
    test.assertIn(f'{labels.get("INERT-BY-CONSTRUCTION", 0)} controls identical by construction', home)
    test.assertIn(f'Cards with a nonempty gate record in this snapshot: {gate_count}.', registry)
    test.assertIn("This counts records, not independently verified signatures", registry)
    test.assertNotIn("No card in this snapshot carries a gate signature", registry)
    test.assertNotIn("failed or abandoned and kept", home)
    for token in ("N_FAILED","N_ABANDONED","N_INERT","N_GATE_RECORDS"):
        test.assertNotIn("{{" + token + "}}", home+registry)

class TestSiteStatusSummary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = ROOT / "site"
        cls.module = runpy.run_path(str(cls.site / "build.py"))
    def test_reported_counts(self):
        check_snapshot(self, self.module, self.site, {
            "FAILED":208,"DEAD-END":4,"INERT-BY-CONSTRUCTION":47,
            "CONJECTURE":97,"DIFFERS":1}, 1)
    def test_empty_counts(self):
        check_snapshot(self,self.module,self.site,{},0)
    def test_changed_counts(self):
        check_snapshot(self,self.module,self.site,{
            "FAILED":2,"DEAD-END":6,"INERT-BY-CONSTRUCTION":70,
            "REPRODUCED":3,"CONJECTURE":101},3)
    def test_llms_header_uses_current_registry(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            out=root/"out"
            out.mkdir()
            (root/"llms.txt").write_text("fixture\n")
            self.module["copy_llms"](root,out)
            result=(out/"llms.txt").read_text()
            self.assertNotIn("98 gate-prototype cards",result)
            self.assertIn("current labels and gate-record count",result)
            self.assertTrue(result.endswith("fixture\n"))
