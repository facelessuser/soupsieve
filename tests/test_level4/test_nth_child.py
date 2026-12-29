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

    def test_nth_child_escapes(self):
        """Test that the identifiers in `An+B of S` can be written with escapes, but numbers and delimiters can't."""

        markup = '<div>' + ''.join(f'<p id="{i}"></p>' for i in range(1, 9)) + '</div>'
        for escaped, plain in (
            (r'\6e', 'n'),
            (r'\n', 'n'),
            (r'\4E', 'n'),
            (r'+\6e', 'n'),
            ('+/**/n', 'n'),
            (r'+/**/\6e/**/-/**/2', 'n-2'),
            (r'2\6e+1', '2n+1'),
            (r'2\00006e+1', '2n+1'),
            (r'2\6e  + 1', '2n+1'),
            (r'3\6e -1', '3n-1'),
            (r'3n\2d 1', '3n-1'),
            (r'3n\2d  1', '3n-1'),
            (r'3n\2d/**/1', '3n-1'),
            (r'3n-\31', '3n-1'),
            (r'3\6e/* \2a\2f */-1', '3n-1'),
            (r'\2dn+3', '-n+3'),
            (r'\-\n+3', '-n+3'),
            (r'\65ven', 'even'),
            (r'\65\76\65\6e', 'even'),
            (r'\6f dd', 'odd'),
            (r'\4f\44\64', 'odd'),
            (r'2 \6f\66  p', '2 of p'),
            (r'2 o\66/**/p', '2 of p'),
            (r'2 \of p', '2 of p')
        ):
            with self.subTest(selector=escaped):
                expected = [el['id'] for el in self.soup(markup, 'html.parser').select(f'p:nth-child({plain})')]
                self.assertTrue(expected)
                self.assert_selector(markup, f'p:nth-child({escaped})', expected, flags=util.HTML)

        for selector in (
            r'\6fdd', r'\32n', r'\32', r'n\+1', r'n+\31', r'n- \31', r'\2d 2n', r'\2b n', r'\6e 5', r'\6e of p',
            '-/**/n', '+/**/2', '+ n', r'2 \6f\66 p', r'2 of\66 p', r'2\6e\6e'
        ):
            with self.subTest(selector=selector):
                self.assert_raises(f'p:nth-child({selector})', SelectorSyntaxError)
