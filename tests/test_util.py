"""Test utility functions."""
import unittest

import soupsieve as sv


class GetPatternContextTest(unittest.TestCase):
    """Test pattern context in selector syntax errors."""

    def test_error_at_end_of_multiline_pattern(self):
        """Errors at the very end of a multi-line pattern point at the last line."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            sv.compile('div\n:not(')

        message = str(cm.exception)
        self.assertEqual(cm.exception.line, 2)
        self.assertIn('--> :not(', message)
        self.assertIn('      ^', message)

    def test_error_at_end_of_three_line_pattern(self):
        """Errors at the very end of a three-line pattern point at the last line."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            sv.compile('a\nb\n:has(')

        self.assertEqual(cm.exception.line, 3)
        self.assertIn('--> :has(', str(cm.exception))
        self.assertIn('      ^', str(cm.exception))


if __name__ == "__main__":
    unittest.main()
