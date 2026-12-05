import unittest

from app.assistant.cache_policy import QueryKind, allows_shared_response_cache, classify


class CachePolicyTests(unittest.TestCase):
    def test_personal_signals_are_not_cache_eligible(self):
        self.assertEqual(classify("Quantos dias de férias eu tenho?"), QueryKind.PERSONAL)
        self.assertFalse(allows_shared_response_cache(QueryKind.PERSONAL))

    def test_corporate_policy_questions_remain_shareable(self):
        self.assertEqual(classify("Qual o valor do vale-refeição?"), QueryKind.CORPORATE)
        self.assertTrue(allows_shared_response_cache(QueryKind.CORPORATE))

    def test_mixed_question_is_conservatively_personal(self):
        question = "Qual o valor do vale-refeição e quantos dias de férias eu tenho?"
        self.assertEqual(classify(question), QueryKind.PERSONAL)


if __name__ == "__main__":
    unittest.main()
