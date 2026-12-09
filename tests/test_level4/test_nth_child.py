"""Test `nth` child selectors."""
from .. import util
from soupsieve import SelectorSyntaxError


class TestNthChild(util.TestCase):
    """Test `nth` child selectors."""

    MARKUP = """
    <p id="0"></p>
    <p id="1"></p>
    <span id="2" class="test"></span>
    <span id="3"></span>
    <span id="4" class="test"></span>
    <span id="5"></span>
    <span id="6" class="test"></span>
    <p id="7"></p>
    <p id="8" class="test"></p>
    <p id="9"></p>
    <p id="10" class="test"></p>
    <span id="11"></span>
    """

    def test_nth_child_of_s_simple(self):
        """Test `nth` child with selector (simple)."""

        self.assert_selector(
            self.MARKUP,
            ":nth-child(-n+3 of p)",
            ['0', '1', '7'],
            flags=util.HTML
        )

    def test_nth_child_of_s_complex(self):
        """Test `nth` child with selector (complex)."""

        self.assert_selector(
            self.MARKUP,
            ":nth-child(2n + 1 of :is(p, span).test)",
            ['2', '6', '10'],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            ":nth-child(2n + 1 OF :is(p, span).test)",
            ['2', '6', '10'],
            flags=util.HTML
        )

    def test_nth_child_of_s_comment_separator(self):
        """Test that a comment can separate `of` from what comes around it, as white space can."""

        for selector in (
            ":nth-child(2n + 1/**/of :is(p, span).test)",
            ":nth-child(2n + 1 of/**/:is(p, span).test)",
            ":nth-child(2n + 1/**/of/**/:is(p, span).test)",
            ":nth-child(2n + 1 /**/ of /**/ :is(p, span).test)",
        ):
            self.assert_selector(
                self.MARKUP,
                selector,
                ['2', '6', '10'],
                flags=util.HTML
            )

    def test_nth_child_of_s_no_space_after_of(self):
        """Test that `of` needs no white space after it when the selector does not start with a name."""

        self.assert_selector(
            self.MARKUP,
            ":nth-child(2n + 1 of:is(p, span).test)",
            ['2', '6', '10'],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            ":nth-child(odd of.test)",
            ['2', '6', '10'],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            "span:nth-child(-n+3 of*)",
            ['2'],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            ":nth-child(odd of[class])",
            ['2', '6', '10'],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            ":nth-last-child(odd of.test)",
            ['2', '6', '10'],
            flags=util.HTML
        )

    def test_nth_child_of_s_bad_separator(self):
        """Test that `of` must be a keyword of its own."""

        for selector in (
            ":nth-child(2n+1of p)",
            ":nth-child(oddof p)",
            ":nth-child(odd ofp)",
            ":nth-child(odd of-p)",
            ":nth-child(odd of\\70)",
            ":nth-child(odd of)",
            ":nth-child(odd/**/of)",
        ):
            self.assert_raises(selector, SelectorSyntaxError)
