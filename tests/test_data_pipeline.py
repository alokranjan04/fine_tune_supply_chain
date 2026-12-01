from __future__ import annotations

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from jsonschema import Draft202012Validator

from src.gen_data import (
    GenerationError,
    GenerationTask,
    build_tasks,
    generate_batch,
    load_intents,
    load_output_schema,
)
from src.prepare import (
    _presidio_engines,
    deduplicate_records,
    scrub_record,
    split_records,
    validate_annotation,
)


ROOT = Path(__file__).resolve().parents[1]


class GenerationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.intents, cls.business_intents = load_intents()
        cls.output_schema = load_output_schema()

    def test_build_tasks_uses_disjoint_exact_quotas(self) -> None:
        tasks = build_tasks(
            count=3000,
            business_intents=self.business_intents,
            other_fraction=0.1,
            ambiguous_fraction=0.1,
            seed=42,
        )
        groups = [task.scenario_group for task in tasks]
        self.assertEqual(len(tasks), 3000)
        self.assertEqual(groups.count("other"), 300)
        self.assertEqual(groups.count("ambiguous"), 300)
        self.assertEqual(groups.count("standard"), 2400)
        self.assertEqual(len({task.index for task in tasks}), len(tasks))
        self.assertTrue(all(task.target_intent != "other" for task in tasks if task.scenario_group == "ambiguous"))

    def test_generation_rejects_intent_that_does_not_match_task(self) -> None:
        task = GenerationTask(0, "standard", "delivery_delay")
        generated = {
            "examples": [
                {
                    "index": 0,
                    "ticket": "The parcel is late for SO-TEST-1.",
                    "label": {
                        "intent": "shipment_tracking",
                        "order_no": "SO-TEST-1",
                        "plant": None,
                        "sku": None,
                        "priority": "med",
                        "needs_human": False,
                    },
                }
            ]
        }
        with patch("src.gen_data._ollama_chat", return_value=json.dumps(generated)):
            with self.assertRaisesRegex(GenerationError, "does not match requested intent"):
                generate_batch(
                    [task],
                    self.intents,
                    self.output_schema,
                    "http://127.0.0.1:11434",
                    "qwen3.5:9b",
                    0.3,
                    60,
                )

    def test_generation_nulls_ungrounded_entity_and_records_correction(self) -> None:
        task = GenerationTask(0, "standard", "delivery_delay")
        valid = {
            "examples": [
                {
                    "index": 0,
                    "ticket": "The parcel for SO-TEST-1 is late today.",
                    "label": {
                        "intent": "delivery_delay",
                        "order_no": "SO-TEST-1",
                        "plant": None,
                        "sku": None,
                        "priority": "med",
                        "needs_human": False,
                    },
                }
            ]
        }
        invalid = json.loads(json.dumps(valid))
        invalid["examples"][0]["label"]["order_no"] = "SO-TEST-2"
        with patch(
            "src.gen_data._ollama_chat",
            return_value=json.dumps(invalid),
        ) as ollama_chat:
            records = generate_batch(
                [task],
                self.intents,
                self.output_schema,
                "http://127.0.0.1:11434",
                "qwen3.5:9b",
                0.3,
                60,
            )
        self.assertEqual(len(records), 1)
        self.assertIsNone(records[0]["label"]["order_no"])
        self.assertEqual(records[0]["entity_corrections"], ["order_no"])
        self.assertEqual(ollama_chat.call_count, 1)


class PreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.output_schema = load_output_schema()
        cls.intent_ids = {item["id"] for item in load_intents()[0]}
        cls.validator = Draft202012Validator(cls.output_schema)

    def test_annotation_requires_escalation_for_ambiguous_group(self) -> None:
        record = {
            "id": "syn-000001",
            "ticket": "SO-TEST-1 may be late or only awaiting a scan.",
            "scenario_group": "ambiguous",
            "label": {
                "intent": "delivery_delay",
                "order_no": "SO-TEST-1",
                "plant": None,
                "sku": None,
                "priority": "med",
                "needs_human": False,
            },
        }
        with self.assertRaisesRegex(ValueError, "must be in-catalog and escalated"):
            validate_annotation(record, self.validator, self.intent_ids)

    def test_splits_are_deterministic_and_preserve_every_record(self) -> None:
        records = [
            {
                "id": f"syn-{index:06d}",
                "scenario_group": "standard",
                "label": {"intent": "order_status"},
            }
            for index in range(100)
        ]
        first = split_records(records, seed=7)
        second = split_records(records, seed=7)
        self.assertEqual(
            {name: [record["id"] for record in values] for name, values in first.items()},
            {name: [record["id"] for record in values] for name, values in second.items()},
        )
        self.assertEqual(
            {name: len(values) for name, values in first.items()},
            {"train": 80, "validation": 10, "test": 10},
        )
        self.assertEqual(sum(map(len, first.values())), len(records))

    def test_splits_balance_sparse_strata_to_requested_global_sizes(self) -> None:
        records = [
            {
                "id": f"syn-{index:06d}",
                "scenario_group": ("standard", "ambiguous", "other")[index % 3],
                "label": {"intent": f"intent_{index}"},
            }
            for index in range(20)
        ]
        splits = split_records(records, seed=7)
        self.assertEqual(
            {name: len(values) for name, values in splits.items()},
            {"train": 16, "validation": 2, "test": 2},
        )
        self.assertEqual(
            {record["id"] for values in splits.values() for record in values},
            {record["id"] for record in records},
        )

    def test_splits_balance_remainders_after_all_strata_base_counts(self) -> None:
        records = [
            {
                "id": f"syn-{index:06d}",
                "scenario_group": f"group_{index // 7}",
                "label": {"intent": "order_status"},
            }
            for index in range(20)
        ]
        splits = split_records(records, seed=7)
        self.assertEqual(
            {name: len(values) for name, values in splits.items()},
            {"train": 16, "validation": 2, "test": 2},
        )

    def test_minhash_dedup_removes_exact_duplicate(self) -> None:
        records = [
            {"id": "a", "ticket": "Shipment for SO-TEST-1 is late today."},
            {"id": "b", "ticket": "Shipment for SO-TEST-1 is late today."},
        ]
        unique, removed = deduplicate_records(records)
        self.assertEqual([record["id"] for record in unique], ["a"])
        self.assertEqual(removed, 1)

    def test_presidio_scrubs_pii_like_ticket_text(self) -> None:
        analyzer, anonymizer = _presidio_engines()
        record = {
            "id": "syn-000001",
            "ticket": (
                "Contact alice@example.com, TEST-SUP-001@example.com, and "
                "bob+TEST-002@example.com about order PO-TEST-9982 and "
                "SKU TEST-SKU-112."
            ),
            "scenario_group": "other",
            "target_intent": "other",
            "label": {
                "intent": "other",
                "order_no": "PO-TEST-9982",
                "plant": None,
                "sku": "TEST-SKU-112",
                "priority": "low",
                "needs_human": True,
            },
        }
        scrubbed, detections = scrub_record(record, analyzer, anonymizer)
        self.assertGreater(detections, 0)
        self.assertNotIn("alice@example.com", scrubbed["ticket"])
        self.assertNotIn("@example.com", scrubbed["ticket"])
        self.assertIn("PO-TEST-9982", scrubbed["ticket"])
        self.assertIn("TEST-SKU-112", scrubbed["ticket"])
        self.assertEqual(scrubbed["label"]["order_no"], "PO-TEST-9982")
        self.assertEqual(scrubbed["label"]["sku"], "TEST-SKU-112")


if __name__ == "__main__":
    unittest.main()
