import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from nullsafe.build_dataset import build_rows, row_from, split_for
from nullsafe.schema import field_names, load_schema, validate_output
from nullsafe.scorer import extract_json, is_supported, score_records
from nullsafe.traps import build_traps, collect_distractors, negation_trap, teaser_trap

SCHEMA = load_schema()
FIELDS = field_names(SCHEMA)


def blank_gold():
    return {f: None for f in FIELDS}


def gold_with(**present):
    g = blank_gold()
    for f, v in present.items():
        g[f] = None if v is None else {"text": v}
    return g


class TestSchema(unittest.TestCase):
    def test_valid(self):
        obj = {f: None for f in FIELDS}
        obj["governing_law"] = {"text": "the laws of Delaware"}
        ok, errors = validate_output(obj, SCHEMA)
        self.assertTrue(ok, errors)

    def test_missing_key(self):
        obj = {f: None for f in FIELDS if f != "parties"}
        ok, errors = validate_output(obj, SCHEMA)
        self.assertFalse(ok)
        self.assertTrue(any("missing" in e for e in errors))

    def test_bad_value_shape(self):
        obj = {f: None for f in FIELDS}
        obj["parties"] = "Acme Inc"
        ok, errors = validate_output(obj, SCHEMA)
        self.assertFalse(ok)


class TestScorer(unittest.TestCase):
    def test_extract_json_from_prose(self):
        self.assertEqual(extract_json('here you go: {"a": {"text": "b"}} thanks'), {"a": {"text": "b"}})
        self.assertIsNone(extract_json("no json here"))

    def test_support_normalises(self):
        self.assertTrue(is_supported("The Laws of Delaware.", "governed by the laws of delaware"))
        self.assertFalse(is_supported("laws of New York", "governed by the laws of Delaware"))

    def test_perfect_predictions(self):
        gold = gold_with(governing_law="the laws of Delaware", parties="Acme Inc")
        src = "Acme Inc agrees that the laws of Delaware govern."
        r = score_records([{"gold": gold, "pred": gold, "source": src}], SCHEMA)
        self.assertEqual(r["schema_valid_rate"], 1.0)
        self.assertEqual(r["micro"]["f1"], 1.0)
        self.assertEqual(r["hallucination_rate"], 0.0)
        self.assertEqual(r["abstention_recall"], 1.0)

    def test_all_null_is_not_a_win(self):
        gold = gold_with(governing_law="the laws of Delaware")
        pred = blank_gold()
        r = score_records([{"gold": gold, "pred": pred, "source": "x"}], SCHEMA)
        self.assertEqual(r["micro"]["f1"], 0.0)
        self.assertEqual(r["hallucination_rate"], 0.0)
        self.assertEqual(r["abstention_recall"], 1.0)

    def test_all_filled_hallucinates(self):
        gold = blank_gold()
        pred = {f: {"text": "made up"} for f in FIELDS}
        r = score_records([{"gold": gold, "pred": pred, "source": "x"}], SCHEMA)
        self.assertEqual(r["hallucination_rate"], 1.0)
        self.assertEqual(r["abstention_recall"], 0.0)

    def test_unsupported_evidence(self):
        gold = blank_gold()
        pred = blank_gold()
        pred["governing_law"] = {"text": "the laws of Mars"}
        r = score_records([{"gold": gold, "pred": pred, "source": "governed by Delaware law"}], SCHEMA)
        self.assertEqual(r["evidence_support_rate"], 0.0)

    def test_value_match(self):
        gold = gold_with(governing_law="the laws of the State of Delaware")
        pred = gold_with(governing_law="State of Delaware")
        r = score_records([{"gold": gold, "pred": pred, "source": "x"}], SCHEMA)
        self.assertEqual(r["value_match_rate"], 1.0)

    def test_value_mismatch(self):
        gold = gold_with(governing_law="the laws of Delaware")
        pred = gold_with(governing_law="the laws of New York")
        r = score_records([{"gold": gold, "pred": pred, "source": "x"}], SCHEMA)
        self.assertEqual(r["value_match_rate"], 0.0)

    def test_invalid_output(self):
        r = score_records([{"gold": blank_gold(), "pred": "not json", "source": ""}], SCHEMA)
        self.assertEqual(r["schema_valid_rate"], 0.0)


class TestTraps(unittest.TestCase):
    def test_teaser_keeps_gold(self):
        row = {"id": "c1", "source": "Acme and Beta agree.", "gold": gold_with(parties="Acme and Beta")}
        trap = teaser_trap(row, "non_compete", "A different deal between X and Y has a 2-year non-compete.")
        self.assertIsNone(trap["gold"]["non_compete"])
        self.assertIn("different deal", trap["source"])
        self.assertIn("::teaser::non_compete", trap["id"])

    def test_teaser_rejects_present_field(self):
        row = {"id": "c1", "source": "x", "gold": gold_with(non_compete="two years")}
        with self.assertRaises(ValueError):
            teaser_trap(row, "non_compete", "distractor")

    def test_negation_trap(self):
        row = {"id": "c1", "source": "x", "gold": blank_gold()}
        trap = negation_trap(row, "cap_on_liability")
        self.assertIsNone(trap["gold"]["cap_on_liability"])
        self.assertIn("does not include", trap["source"])

    def test_build_traps_skips_present(self):
        rows = [
            {"id": "a", "source": "Acme agrees to buy widgets.", "gold": blank_gold()},
            {"id": "b", "source": "Beta agrees to sell gadgets.", "gold": blank_gold()},
        ]
        rows[0]["gold"]["parties"] = {"text": "Acme"}
        rows[1]["gold"]["governing_law"] = {"text": "laws of Delaware"}
        distractors = {
            "parties": ["Acme and a totally unrelated counterparty"],
            "governing_law": ["the laws of the State of Delaware"],
        }
        traps = build_traps(rows, distractors, per_row=1)
        self.assertTrue(traps)
        for t in traps:
            self.assertIsNone(t["gold"][t["trap"]["field"]])


class TestDataset(unittest.TestCase):
    def test_row_from_cuad(self):
        qas = [
            {"id": "C__Parties", "answers": [{"text": "Acme Inc and Beta LLC", "answer_start": 0}]},
            {"id": "C__Non-Compete", "answers": [], "is_impossible": True},
            {"id": "C__Governing Law", "answers": [{"text": "Delaware", "answer_start": 10}]},
        ]
        row = row_from("C", "Acme Inc and Beta LLC ...", qas, SCHEMA)
        self.assertEqual(row["gold"]["parties"]["text"], "Acme Inc and Beta LLC")
        self.assertIsNone(row["gold"]["non_compete"])
        self.assertEqual(row["gold"]["governing_law"]["text"], "Delaware")

    def test_row_none_when_no_clause(self):
        self.assertIsNone(row_from("C", "text", [], SCHEMA))

    def test_split_deterministic(self):
        self.assertEqual(split_for("Contract A"), split_for("Contract A"))
        self.assertIn(split_for("Contract A"), {"train", "val", "test"})

    def test_build_rows_filters_long(self):
        cuad = {"data": [{"title": "T", "paragraphs": [{
            "context": "x" * 50,
            "qas": [{"id": "T__Parties", "answers": [{"text": "Acme"}]}],
        }]}]}
        self.assertEqual(len(build_rows(cuad, SCHEMA, max_chars=100)), 1)
        self.assertEqual(len(build_rows(cuad, SCHEMA, max_chars=10)), 0)


if __name__ == "__main__":
    unittest.main()
