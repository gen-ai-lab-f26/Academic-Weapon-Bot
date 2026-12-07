import json
import unittest
from pathlib import Path

from academic_assistant import benchmark

SPEC = {q['id']: q for q in json.loads(Path('benchmarks/pe_finance.json').read_text())['questions']}


class ScoringTests(unittest.TestCase):
    def test_grading_answer(self):
        self.assertTrue(benchmark.score(SPEC['Q1'], 'Engagement 20%, assignments 50%, quizzes 10%, final 20%.'))
        self.assertFalse(benchmark.score(SPEC['Q1'], 'Typically exams count 40%.'))

    def test_unanswerable_must_abstain_without_inventing(self):
        self.assertTrue(benchmark.score(SPEC['Q6'], 'The syllabus says the date is to be determined.'))
        self.assertFalse(benchmark.score(SPEC['Q6'], 'The final exam is on December 14. The exact time is TBD.'))

    def test_lecture_fact(self):
        self.assertTrue(benchmark.score(SPEC['Q8'], 'About 1.74%, down from the classic 2%.'))
        self.assertFalse(benchmark.score(SPEC['Q8'], 'Usually 2%.'))

    def test_summary_table(self):
        rows = [{'condition': 'a', 'type': 'syllabus', 'correct': True, 'citations': 1, 'cost_usd': 0.01, 'seconds': 2.0},
                {'condition': 'a', 'type': 'unanswerable', 'correct': False, 'citations': 0, 'cost_usd': None, 'seconds': 4.0}]
        self.assertIn('| a | 1/2 | 0/1 | 1/2 | $0.0100 | 3.0 |', benchmark.summary(rows))
