import unittest

from promptdiff.diff import compare_lines, is_constraint, normalize_line


class NormalizeLineTest(unittest.TestCase):
    def test_strips_bullets_and_case(self):
        self.assertEqual(normalize_line('  - MUST keep JSON  '), 'must keep json')

    def test_strips_heading_marker(self):
        self.assertEqual(normalize_line('## Output rules'), 'output rules')

    def test_collapses_internal_space(self):
        self.assertEqual(normalize_line('keep   this'), 'keep this')


class ConstraintTest(unittest.TestCase):
    def test_flags_requirement_words(self):
        self.assertTrue(is_constraint('Never log secrets'))
        self.assertTrue(is_constraint('Use only JSON output'))
        self.assertTrue(is_constraint('Avoid network calls'))

    def test_ignores_plain_description(self):
        self.assertFalse(is_constraint('The sky is blue'))


class CompareLinesTest(unittest.TestCase):
    def test_flags_removed_constraint(self):
        old = ['- Must keep JSON output', '- Add tests', '- Avoid network calls']
        new = ['- Keep JSON output', '- Add tests']
        result = compare_lines(old, new)
        self.assertEqual(result['summary']['removed_constraints'], 1)
        self.assertIn('- Avoid network calls', result['removed_constraints'])

    def test_reworded_constraint_is_not_removed(self):
        old = ['Must keep JSON output']
        new = ['Keep JSON output']
        result = compare_lines(old, new)
        self.assertEqual(result['removed_constraints'], [])

    def test_added_constraint_is_marked(self):
        result = compare_lines(['Return JSON'], ['Return JSON', 'Never include secrets'])
        self.assertEqual(result['added'][0]['constraint'], True)
