"""Test escapes."""
from .. import util


class TestEscapes(util.TestCase):
    """Test escapes."""

    def test_escapes(self):
        """Test escapes."""

        markup = """
        <div>
        <p>Some text <span id="1" class="foo:bar:foobar"> in a paragraph</span>.
        <a id="2" class="bar" href="http://google.com">Link</a>
        </p>
        </div>
        """

        self.assert_selector(
            markup,
            ".foo\\:bar\\3a foobar",
            ["1"],
            flags=util.HTML
        )

    def test_surrogate_escape_is_replacement(self):
        """A surrogate escape is `U+FFFD`, and so is a code point past Unicode."""

        from soupsieve.css_parser import css_unescape

        self.assertEqual(css_unescape('\\d800'), '\ufffd')
        self.assertEqual(css_unescape('\\DFFF'), '\ufffd')
        self.assertEqual(css_unescape('\\0'), '\ufffd')
        self.assertEqual(css_unescape('\\110000'), '\ufffd')
        self.assertEqual(css_unescape('\\61'), 'a')
        self.assertEqual(css_unescape('\\10FFFF'), '\U0010ffff')
        markup = '<div><p id="1" class="\ufffd">t</p></div>'
        self.assert_selector(markup, '.\\d800', ['1'], flags=util.HTML)

    def test_unescape_backslash_before_trailing_newline(self):
        """A backslash before a newline that ends an unquoted name is not an escaped EOF."""

        from soupsieve.css_parser import css_unescape

        self.assertEqual(css_unescape('foo\\'), 'foo\ufffd')
        self.assertEqual(css_unescape('foo\\\n'), 'foo\\\n')
        self.assertEqual(css_unescape('"foo\\\n"'), 'foo')

    def test_uppercase_hex_escape_before_space(self):
        """The space after an uppercase hex escape belongs to the escape in every kind of token."""

        import soupsieve as sv

        markup = '<div><p id="Jx" class="Jx" lang="en" dir="ltr">Jx</p></div>'
        for selector in (
            r'p.\4A x',
            r'p#\4A x',
            r'\50 ',
            r'p[\4C ang]',
            r'p[class=\4A x]',
            r'p[class="\4A x"]',
            r'p:-soup-contains(\4A x)',
            r'p:-soup-contains("\4A x")',
            r'p:lang(e\4E )',
            r'p:dir(\4C tr)',
            r'p:\4E th-child(1)',
            r'p:\4E th-of-type(1)',
            r'p:\4E ot(div)',
            r'p:--\4A x'
        ):
            with self.subTest(selector=selector):
                self.assert_selector(markup, selector, ['Jx'], custom={':--jx': 'p'}, flags=util.HTML)

        # The name is also resolved when checking disallowed selectors
        with self.assertRaisesRegex(sv.SelectorSyntaxError, 'disallowed'):
            sv.compile(r'p:\4E ot(div)', ignore=[':not'])

    def test_uppercase_nth(self):
        """The `nth` syntax is not case sensitive."""

        markup = '<div><p id="1"></p><p id="2"></p><p id="3"></p></div>'
        for selector, ids in (
            ('p:nth-child(2N+1)', ['1', '3']),
            ('p:nth-child(N+2)', ['2', '3']),
            ('p:nth-child(EVEN)', ['2']),
            ('p:nth-child(Odd)', ['1', '3']),
            ('p:nth-child(2 OF p)', ['2']),
            ('p:nth-of-type(2N)', ['2']),
            ('p:nth-of-type(ODD)', ['1', '3'])
        ):
            with self.subTest(selector=selector):
                self.assert_selector(markup, selector, ids, flags=util.HTML)

    def test_unescape_hex_before_comment(self):
        """A hex escape only consumes a single trailing whitespace character, never a CSS comment."""

        import soupsieve as sv
        from soupsieve.css_parser import css_unescape

        self.assertEqual(css_unescape(r'\61/*comment*/'), 'a/*comment*/')
        self.assertEqual(css_unescape(r'\61 /*comment*/'), 'a/*comment*/')
        self.assertEqual(css_unescape('\\61\r\n/*comment*/'), 'a/*comment*/')
        # A name in `ignore` with a comment after an escape is not a pseudo-class name, so it is refused as such.
        with self.assertRaisesRegex(ValueError, 'not a pseudo-class name'):
            sv.compile('div', ignore=[r':\61/*comment*/'])
