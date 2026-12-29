import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from aiops import Index, load_chunks
from aiops import analyze_reports, grounded, triage
from aiops import Model, ModelError
from demo_data import create

TEMP = tempfile.TemporaryDirectory()
ROOT = Path(TEMP.name)
create(ROOT)
KB = ROOT / "examples/knowledge"
REPORTS = ROOT / "examples/reports"

class LabTests(unittest.TestCase):
    def test_network_retrieval(self):
        hits = Index(load_chunks(KB)).search("169.254 DHCP APIPA")
        self.assertIn("network", hits[0][0].file)
    def test_no_evidence(self):
        result = grounded("zebra astrophysics", KB)
        self.assertEqual(result["sources"], [])
    def test_source_line_range(self):
        result = grounded("MFA password", KB)
        source = result["sources"][0]
        lines = (KB/source["file"]).read_text().splitlines()
        self.assertEqual(source["text"], "\n".join(lines[source["lines"][0]-1:source["lines"][1]]).strip())
    def test_valid_citation(self):
        model = Mock()
        model.complete.return_value = "Verify identity first. [S1]"
        result = grounded("password reset", KB, model)
        self.assertEqual(result["citation_check"], "reference_ids_valid_not_entailment")
    def test_invalid_citation_rejected(self):
        model = Mock()
        model.complete.return_value = "A claim [S99]"
        with self.assertRaises(ModelError):
            grounded("password reset", KB, model)
    def test_missing_citation_rejected(self):
        model = Mock()
        model.complete.return_value = "A claim without citations."
        with self.assertRaises(ModelError):
            grounded("password reset", KB, model)
    def test_reject_nonexistent_id_with_leading_zero(self):
        model = Mock()
        model.complete.return_value = "Evidence [S01]"
        with self.assertRaises(ModelError):
            grounded("password reset", KB, model)
    def test_model_abstention(self):
        model = Mock()
        model.complete.return_value = "Insufficient evidence in supplied passages."
        result = grounded("password reset", KB, model)
        self.assertEqual(result["citation_check"], "abstained")
    def test_no_match_skips_model(self):
        model = Mock()
        grounded("zebra astrophysics", KB, model)
        model.complete.assert_not_called()
    def test_reports(self):
        result = analyze_reports(REPORTS)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["flagged_count"], 3)
        self.assertEqual(result[0]["flagged"][0]["line"], 3)
    def test_report_model(self):
        model = Mock()
        model.complete.return_value = "Synthetic analysis"
        results = analyze_reports(REPORTS, model)
        self.assertEqual(model.complete.call_count, 2)
        self.assertIn("analysis", results[0])
        system, payload = model.complete.call_args_list[0].args
        self.assertIn("[L4]", system)
        self.assertNotIn("[S1]", system)
        parsed = json.loads(payload)
        self.assertEqual(parsed["included_lines"], len(parsed["excerpt"]))
        self.assertEqual(parsed["excerpt"][0]["line"], 1)
    def test_security_escalation(self):
        result = triage("User reports malware and a lost password", KB)
        self.assertEqual(result["category"], "security")
        self.assertEqual(result["suggested_priority"], "urgent")
    def test_scope_escalation(self):
        self.assertEqual(triage("Network down for all users", KB)["suggested_priority"], "urgent")
    def test_overlap_validity(self):
        with self.assertRaises(ValueError):
            load_chunks(KB, 3, 3)
    def test_chunk_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"long.txt"
            p.write_text("\n".join(str(i) for i in range(25)))
            chunks=load_chunks(tmp, 10, 2)
            self.assertEqual(chunks[-1].end, 25)
            self.assertEqual(chunks[1].start, 9)
    def test_endpoint_validation(self):
        with self.assertRaises(ValueError):
            Model("file:///etc/passwd", "test")

if __name__ == "__main__":
    unittest.main()
