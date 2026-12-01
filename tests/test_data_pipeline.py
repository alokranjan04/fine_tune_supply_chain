from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jsonschema import Draft202012Validator

from src.gen_data import (
    GenerationError,
    GenerationTask,
    _read_existing,
    build_tasks,
    generate_batch,
    load_intents,
    load_output_schema,
)
from src.prepare import (
    _presidio_engines,
    deduplicate_records,
    prepare_dataset,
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
        ambiguous = [task for task in tasks if task.scenario_group == "ambiguous"]
        self.assertTrue(all(task.target_intent is None for task in ambiguous))
        self.assertTrue(all(task.candidate_intents is not None for task in ambiguous))
        standard_escalations = [
            task for task in tasks
            if task.scenario_group == "standard" and task.review_reason is not None
        ]
        self.assertEqual(len(standard_escalations), 120)
        self.assertEqual(
            sum(task.scenario_topic == "dock_checkin" for task in tasks),
            45,
        )
        self.assertEqual(
            {
                priority: sum(
                    task.scenario_group == "other" and task.target_priority == priority
                    for task in tasks
                )
                for priority in ("low", "med", "high")
            },
            {"low": 210, "med": 75, "high": 15},
        )
        self.assertGreater(
            len({task.scenario_topic for task in tasks if task.scenario_group == "other"}),
            1,
        )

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
        invalid["examples"][0]["label"]["sku"] = "SKU-TEST-9"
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
        self.assertEqual(records[0]["label"]["order_no"], "SO-TEST-1")
        self.assertIsNone(records[0]["label"]["sku"])
        self.assertEqual(records[0]["entity_corrections"], ["order_no", "sku"])
        self.assertEqual(ollama_chat.call_count, 1)

    def test_ambiguous_generation_selects_from_candidate_pair(self) -> None:
        task = GenerationTask(
            0,
            "ambiguous",
            None,
            candidate_intents=("delivery_delay", "shipment_tracking"),
        )
        generated = {
            "examples": [
                {
                    "index": 0,
                    "ticket": "The parcel for SO-TEST-1 has no scan and may miss its date.",
                    "label": {
                        "intent": "shipment_tracking",
                        "order_no": "SO-TEST-1",
                        "plant": None,
                        "sku": None,
                        "priority": "med",
                        "needs_human": True,
                    },
                }
            ]
        }
        with patch("src.gen_data._ollama_chat", return_value=json.dumps(generated)):
            records = generate_batch(
                [task],
                self.intents,
                self.output_schema,
                "http://127.0.0.1:11434",
                "qwen3.5:9b",
                0.3,
                60,
            )
        self.assertEqual(records[0]["label"]["intent"], "shipment_tracking")
        self.assertEqual(records[0]["target_intent"], "shipment_tracking")
        self.assertEqual(
            records[0]["candidate_intents"],
            ["delivery_delay", "shipment_tracking"],
        )

    def test_generation_rejects_intent_name_leakage(self) -> None:
        task = GenerationTask(0, "standard", "master_data_change")
        generated = {
            "examples": [
                {
                    "index": 0,
                    "ticket": "Please process this master_data_change request.",
                    "label": {
                        "intent": "master_data_change",
                        "order_no": None,
                        "plant": None,
                        "sku": None,
                        "priority": "low",
                        "needs_human": False,
                    },
                }
            ]
        }
        with patch(
            "src.gen_data._ollama_chat",
            return_value=json.dumps(generated),
        ) as ollama_chat:
            with self.assertRaisesRegex(GenerationError, "contains intent label name"):
                generate_batch(
                    [task],
                    self.intents,
                    self.output_schema,
                    "http://127.0.0.1:11434",
                    "qwen3.5:9b",
                    0.3,
                    60,
                )
        self.assertEqual(ollama_chat.call_count, 2)

    def test_generation_rejects_explicit_ambiguous_label_question(self) -> None:
        task = GenerationTask(
            0,
            "ambiguous",
            None,
            candidate_intents=("delivery_delay", "shipment_tracking"),
        )
        generated = {
            "examples": [
                {
                    "index": 0,
                    "ticket": "Is this a delivery delay or just a tracking update?",
                    "label": {
                        "intent": "delivery_delay",
                        "order_no": None,
                        "plant": None,
                        "sku": None,
                        "priority": "med",
                        "needs_human": True,
                    },
                }
            ]
        }
        with patch(
            "src.gen_data._ollama_chat",
            return_value=json.dumps(generated),
        ) as ollama_chat:
            with self.assertRaisesRegex(
                GenerationError,
                "explicit classification question",
            ):
                generate_batch(
                    [task],
                    self.intents,
                    self.output_schema,
                    "http://127.0.0.1:11434",
                    "qwen3.5:9b",
                    0.3,
                    60,
                )
        self.assertEqual(ollama_chat.call_count, 2)

    def test_generation_backfills_a_unique_synthetic_sku(self) -> None:
        task = GenerationTask(0, "standard", "stock_shortage")
        generated = {
            "examples": [
                {
                    "index": 0,
                    "ticket": "We need SKU-TEST-113, but the available quantity is short.",
                    "label": {
                        "intent": "stock_shortage",
                        "order_no": None,
                        "plant": None,
                        "sku": None,
                        "priority": "med",
                        "needs_human": False,
                    },
                }
            ]
        }
        with patch("src.gen_data._ollama_chat", return_value=json.dumps(generated)):
            records = generate_batch(
                [task],
                self.intents,
                self.output_schema,
                "http://127.0.0.1:11434",
                "qwen3.5:9b",
                0.3,
                60,
            )
        self.assertEqual(records[0]["label"]["sku"], "SKU-TEST-113")
        self.assertEqual(records[0]["entity_corrections"], ["sku"])

    def test_other_generation_can_use_high_with_stated_disruption(self) -> None:
        task = GenerationTask(
            0,
            "other",
            "other",
            scenario_topic="dock_checkin",
            target_priority="high",
        )
        generated = {
            "examples": [
                {
                    "index": 0,
                    "ticket": (
                        "The inbound check-in area is closed and all unloading operations "
                        "are stopped until the site procedure is clarified."
                    ),
                    "label": {
                        "intent": "other",
                        "order_no": None,
                        "plant": None,
                        "sku": None,
                        "priority": "high",
                        "needs_human": True,
                    },
                }
            ]
        }
        with patch("src.gen_data._ollama_chat", return_value=json.dumps(generated)):
            records = generate_batch(
                [task],
                self.intents,
                self.output_schema,
                "http://127.0.0.1:11434",
                "qwen3.5:9b",
                0.3,
                60,
            )
        self.assertEqual(records[0]["label"]["priority"], "high")

    def test_resume_rejects_previous_prompt_version(self) -> None:
        task = GenerationTask(0, "standard", "order_status")
        with tempfile.TemporaryDirectory() as temporary_directory:
            resume_path = Path(temporary_directory) / "synthetic.jsonl"
            resume_path.write_text(
                json.dumps(
                    {
                        "id": "syn-000001",
                        "prompt_version": 4,
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "prompt version differs"):
                _read_existing(resume_path, [task], self.output_schema)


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

    def test_annotation_allows_approved_standard_review_reasons(self) -> None:
        record = {
            "id": "syn-000002",
            "ticket": "Invoice INV-TEST-1 does not match PO-TEST-1; impact is unknown.",
            "scenario_group": "standard",
            "review_reason": "unclear_business_impact",
            "label": {
                "intent": "invoice_mismatch",
                "order_no": "PO-TEST-1",
                "plant": None,
                "sku": None,
                "priority": "med",
                "needs_human": True,
            },
        }
        validate_annotation(record, self.validator, self.intent_ids)

    def test_annotation_rejects_unclear_impact_without_med_fallback(self) -> None:
        record = {
            "id": "syn-000003",
            "ticket": "Invoice INV-TEST-2 does not match PO-TEST-2; impact is unknown.",
            "scenario_group": "standard",
            "review_reason": "unclear_business_impact",
            "label": {
                "intent": "invoice_mismatch",
                "order_no": "PO-TEST-2",
                "plant": None,
                "sku": None,
                "priority": "low",
                "needs_human": True,
            },
        }
        with self.assertRaisesRegex(ValueError, "priority=med"):
            validate_annotation(record, self.validator, self.intent_ids)

    def test_prepare_manifest_reports_review_and_other_distributions(self) -> None:
        records = []
        routine_tickets = (
            "Confirm the north-region order queue for the morning shift.",
            "Please check the weekly processing batch for the east warehouse.",
            "Could you verify order intake status for the retail replenishment run?",
            "The regional planning desk needs a routine status confirmation.",
            "Please confirm yesterday's processing summary for the central team.",
            "Check the scheduled order workflow for the coastal distribution group.",
            "The operations desk requests a standard update on today's intake.",
            "Please verify the routine fulfillment status for the western region.",
        )
        for index, ticket in enumerate(routine_tickets):
            records.append(
                {
                    "id": f"syn-{index + 1:06d}",
                    "ticket": ticket,
                    "scenario_group": "standard",
                    "label": {
                        "intent": "order_status",
                        "order_no": None,
                        "plant": None,
                        "sku": None,
                        "priority": "low",
                        "needs_human": False,
                    },
                }
            )
        unclear_impact_tickets = (
            "The billed freight amount differs from the receipt, and warehouse impact is unknown.",
            "An invoice tax total conflicts with the purchase record; operations cannot assess the consequence.",
        )
        for index, ticket in enumerate(unclear_impact_tickets):
            records.append(
                {
                    "id": f"syn-{index + 9:06d}",
                    "ticket": ticket,
                    "scenario_group": "standard",
                    "review_reason": "unclear_business_impact",
                    "label": {
                        "intent": "invoice_mismatch",
                        "order_no": None,
                        "plant": None,
                        "sku": None,
                        "priority": "med",
                        "needs_human": True,
                    },
                }
            )
        records.append(
            {
                "id": "syn-000011",
                "ticket": "The requested plant identifier conflicts between two forms.",
                "scenario_group": "standard",
                "review_reason": "conflicting_identifiers",
                "conflicting_entity_field": "plant",
                "label": {
                    "intent": "address_change",
                    "order_no": None,
                    "plant": None,
                    "sku": None,
                    "priority": "low",
                    "needs_human": True,
                },
            }
        )
        other_examples = (
            (
                "low",
                "dock_checkin",
                "How should visiting drivers reserve the receiving bay for a future delivery?",
            ),
            (
                "med",
                "cycle_count_planning",
                "The quarterly inventory count schedule is due tomorrow and the team needs a procedure.",
            ),
            (
                "high",
                "packaging_handling",
                "The packaging handling procedure is blocking all active packing lines at the facility.",
            ),
        )
        for index, (priority, topic, ticket) in enumerate(
            other_examples,
            start=12,
        ):
            records.append(
                {
                    "id": f"syn-{index:06d}",
                    "ticket": ticket,
                    "scenario_group": "other",
                    "scenario_topic": topic,
                    "target_priority": priority,
                    "label": {
                        "intent": "other",
                        "order_no": None,
                        "plant": None,
                        "sku": None,
                        "priority": priority,
                        "needs_human": True,
                    },
                }
            )

        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            input_path = root / "raw.jsonl"
            output_dir = root / "processed"
            input_path.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            manifest = prepare_dataset(input_path, output_dir, seed=7)

        self.assertEqual(
            manifest["standard_review_reason_counts"],
            {"conflicting_identifiers": 1, "unclear_business_impact": 2},
        )
        self.assertEqual(
            manifest["other_priority_counts"],
            {"high": 1, "low": 1, "med": 1},
        )
        self.assertEqual(
            manifest["other_topic_counts"],
            {"cycle_count_planning": 1, "dock_checkin": 1, "packaging_handling": 1},
        )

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
