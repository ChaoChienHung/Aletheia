"""Checks that the reasoning baseline preserves verdict/evidence scoring."""

import unittest

from verifier.model import (COT_SFT_SYSTEM, NATIVE_THINKING_CONF_SYSTEM,
                            REASONING_SYSTEM, TAG_NATIVE_THINKING_CONF_SYSTEM,
                            adapter_label, score)


class ReasoningScoreTest(unittest.TestCase):
    def test_experiment_adapter_label_keeps_run_identity(self):
        path = "../experiments/sft-direct-from-base-qwen3p5-2b-5895-samples/runs/run2/artifacts/checkpoints"
        self.assertEqual(adapter_label(path), "sft-direct-from-base-qwen3p5-2b-5895-samples_run2")
        self.assertEqual(adapter_label("verifier/data/train/sft/fever-oracle-full"),
                         "fever-oracle-full")

    def test_reasoning_output_keeps_existing_verdict_metrics(self):
        claim = {"id": 7, "claim": "Ada wrote a book.", "label": "SUPPORTS",
                 "evidence": [[[0, 0, "Ada", 0]]]}
        context = {"shown": [("E1", "Ada", 0, "Ada wrote a book.")],
                   "gold_page_retrieved": True, "gold_in_context": True}
        generation = {"text": '{"reasoning":"E1 supports the claim.","verdict":"SUPPORTED",'
                              '"evidence":["E1"],"confidence":0.8}',
                      "tokens": [], "provider": "test", "in_tokens": 10, "out_tokens": 30}
        result = score(claim, context, generation)
        self.assertTrue(result["correct"])
        self.assertTrue(result["fever_score"])
        self.assertEqual(result["cited"], [("Ada", 0)])
        self.assertEqual(result["reasoning_cited_ids"], ["E1"])
        self.assertTrue(result["reasoning_citations_valid"])
        self.assertIn('"reasoning"', REASONING_SYSTEM)

    def test_unshown_reasoning_citation_is_flagged(self):
        claim = {"id": 7, "claim": "Ada wrote a book.", "label": "SUPPORTS",
                 "evidence": [[[0, 0, "Ada", 0]]]}
        context = {"shown": [("E1", "Ada", 0, "Ada wrote a book.")],
                   "gold_page_retrieved": True, "gold_in_context": True}
        generation = {"text": '{"reasoning":"E9 proves it.","verdict":"SUPPORTED",'
                              '"evidence":["E1"],"confidence":0.8}',
                      "tokens": [], "provider": "test", "in_tokens": 10, "out_tokens": 30}
        self.assertFalse(score(claim, context, generation)["reasoning_citations_valid"])

    def test_cot_sft_format_does_not_require_unsupported_confidence_label(self):
        claim = {"id": 7, "claim": "Ada wrote a book.", "label": "SUPPORTS",
                 "evidence": [[[0, 0, "Ada", 0]]]}
        context = {"shown": [("E1", "Ada", 0, "Ada wrote a book.")],
                   "gold_page_retrieved": True, "gold_in_context": True}
        generation = {"text": '{"reasoning":"E1 directly supports the claim.",'
                              '"verdict":"SUPPORTED","evidence":["E1"]}',
                      "tokens": [], "provider": "test", "in_tokens": 10, "out_tokens": 30}
        result = score(claim, context, generation, require_confidence=False)
        self.assertTrue(result["format_ok"])
        self.assertFalse(result["confidence_required"])
        self.assertIsNone(result["stated_conf"])
        self.assertFalse(score(claim, context, generation)["format_ok"])
        self.assertNotIn('"confidence"', COT_SFT_SYSTEM)

    def test_native_cot_confidence_is_required_in_both_final_formats(self):
        claim = {"id": 7, "claim": "Ada wrote a book.", "label": "SUPPORTS",
                 "evidence": [[[0, 0, "Ada", 0]]]}
        context = {"shown": [("E1", "Ada", 0, "Ada wrote a book.")],
                   "gold_page_retrieved": True, "gold_in_context": True}
        final_answers = (
            ('<think>Consider E1.</think>{"verdict":"SUPPORTED",'
             '"evidence":["E1"],"confidence":0.8}', NATIVE_THINKING_CONF_SYSTEM),
            ('<think>Consider E1.</think><evidence>E1</evidence>'
             '<verdict>SUPPORTED</verdict><confidence>0.8</confidence>',
             TAG_NATIVE_THINKING_CONF_SYSTEM),
        )
        for answer, prompt in final_answers:
            with self.subTest(prompt=prompt[:30]):
                generation = {"text": answer, "tokens": [], "provider": "test",
                              "in_tokens": 10, "out_tokens": 30}
                result = score(claim, context, generation)
                self.assertTrue(result["format_ok"])
                self.assertTrue(result["fever_score"])
                self.assertEqual(result["stated_conf"], 0.8)
                self.assertTrue(result["confidence_required"])
                without_confidence = answer.replace(',"confidence":0.8', '').replace(
                    '<confidence>0.8</confidence>', '')
                generation["text"] = without_confidence
                self.assertFalse(score(claim, context, generation)["format_ok"])


if __name__ == "__main__":
    unittest.main()
