"""Test at-rule cases."""
from .. import util
from soupsieve import SelectorSyntaxError


class TestAtRule(util.TestCase):
    """Test at-rules."""

    def test_at_rule(self):
        """Test at-rule (not supported)."""

        for selector in ('@page :left', '@PAGE', '@p', '@media', '@font-face', '@--custom', r'@\6D edia', 'p @media'):
            with self.subTest(selector=selector):
                self.assert_raises(selector, NotImplementedError)

    def test_not_at_rule(self):
        """Test that an `@` that does not start an at-rule is a syntax error."""

        for selector in ('@', '@ media', '@1', 'p@'):
            with self.subTest(selector=selector):
                self.assert_raises(selector, SelectorSyntaxError)

    def test_at_in_value_or_escape(self):
        """Test that an `@` in a quoted value or an escape is not an at-rule."""

        markup = '<div><p id="1" class="@media" title="@media"></p></div>'
        for selector in ('[title="@media"]', r'.\@media'):
            with self.subTest(selector=selector):
                self.assert_selector(markup, selector, ['1'], flags=util.HTML)
