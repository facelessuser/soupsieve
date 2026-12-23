"""Test contains selectors."""
from .. import util
from bs4 import BeautifulSoup
import soupsieve as sv


class TestSoupContainsOwn(util.TestCase):
    """Test soup-contains-own selectors."""

    MARKUP = """
    <body>
    <div id="1">
    Testing
    <span id="2"> that </span>
    contains works.
    </div>
    </body>
    """

    def test_contains_own_descendants(self):
        """Test contains-own won't match text if contained in descendants."""

        self.assert_selector(
            self.MARKUP,
            'body div:-soup-contains-own(that)',
            [],
            flags=util.HTML
        )

    def test_contains_own(self):
        """Test contains-own."""

        self.assert_selector(
            self.MARKUP,
            'body *:-soup-contains-own(that)',
            ['2'],
            flags=util.HTML
        )

    def test_contains_own_mixed(self):
        """Keep descendant and own text separate in compound selectors."""

        markup = '<div id="1">own text<span>child text</span></div>'
        selectors = (
            'div:-soup-contains("child text"):-soup-contains-own("own text")',
            'div:-soup-contains-own("own text"):-soup-contains("child text")',
            'div:-soup-contains("child"):-soup-contains-own("own")'
            ':-soup-contains("text"):-soup-contains-own("text")',
            'div:-soup-contains-own("own"):-soup-contains("child")'
            ':-soup-contains-own("text"):-soup-contains("text")',
            'div:-soup-contains("absent", "child"):-soup-contains-own("absent", "own")'
        )
        for selector in selectors:
            with self.subTest(selector=selector):
                self.assert_selector(markup, selector, ['1'], flags=util.HTML | util.NOCACHE)

    def test_contains_own_mixed_text_boundaries(self):
        """Do not match descendant text or join separate own text nodes."""

        markup = '<div id="1">alpha<span>beta</span>gamma</div>'
        selectors = (
            'div:-soup-contains("beta"):-soup-contains-own("b")',
            'div:-soup-contains("beta"):-soup-contains-own("alphagamma")',
            'div:-soup-contains-own("alpha"):-soup-contains("missing")'
        )
        for selector in selectors:
            with self.subTest(selector=selector):
                self.assert_selector(markup, selector, [], flags=util.HTML | util.NOCACHE)

    def test_contains_own_mixed_empty(self):
        """An empty own-text pattern still requires a direct text node."""

        markup = '<div id="1"><span>child</span></div><div id="2">own</div><div id="3"></div>'
        for selector in (
            'div:-soup-contains(""):-soup-contains-own("")',
            'div:-soup-contains-own(""):-soup-contains("")'
        ):
            with self.subTest(selector=selector):
                self.assert_selector(markup, selector, ['2'], flags=util.HTML | util.NOCACHE)

    def test_contains_own_mixed_nested(self):
        """Apply mixed text conditions inside relational and negated selectors."""

        markup = '<section id="1"><div>own text<span>child text</span></div></section>'
        for selector, expected in (
            ('section:has(> div:-soup-contains("child"):-soup-contains-own("own"))', ['1']),
            ('section:not(:has(> div:-soup-contains-own("own"):-soup-contains("child")))', [])
        ):
            with self.subTest(selector=selector):
                self.assert_selector(markup, selector, expected, flags=util.HTML | util.NOCACHE)

    def test_contains_own_cdata_html5(self):
        """Test contains CDATA in HTML5."""

        markup = """
        <body><div id="1">Testing that <span id="2"><![CDATA[that]]></span>contains works.</div></body>
        """

        self.assert_selector(
            markup,
            'body *:-soup-contains-own("that")',
            ['1'],
            flags=util.HTML5
        )

    def test_contains_own_cdata_py_html(self):
        """Test contains CDATA in Python HTML parser."""

        markup = """
        <body><div id="1">Testing that <span id="2"><![CDATA[that]]></span>contains works.</div></body>
        """

        self.assert_selector(
            markup,
            'body *:-soup-contains-own("that")',
            ['1'],
            flags=util.PYHTML
        )

    @util.requires_lxml
    def test_contains_own_cdata_lxml_html(self):
        """Test contains CDATA in `lxml` HTML."""

        markup = """
        <body><div id="1">Testing that <span id="2"><![CDATA[that]]></span>contains works.</div></body>
        """

        # CDATA is not text in HTML: `libxml2` drops it, or as of 2.14, turns it into a comment.
        self.assert_selector(
            markup,
            'body *:-soup-contains-own("that")',
            ['1'],
            flags=util.LXML_HTML
        )

    def test_contains_own_cdata_xml(self):
        """Test contains-own CDATA in XML."""

        markup = """
        <div id="1">Testing that <span id="2"><![CDATA[that]]></span>contains works.</div>
        """

        self.assert_selector(
            markup,
            '*:-soup-contains-own("that")',
            ['1', '2'],
            flags=util.XML
        )

    def test_contains_own_text_split_by_a_comment(self):
        """Test contains-own on own text that a comment splits."""

        markup = """
        <body>
        <div id="1">cat<!--note-->alog</div>
        <div id="2">cat<span>x</span>alog</div>
        </body>
        """

        self.assert_selector(
            markup,
            'div:-soup-contains-own("catalog")',
            ['1'],
            flags=util.HTML | util.NOCACHE
        )

    def test_contains_own_adjacent_text_nodes(self):
        """Test contains-own on text nodes left side by side after the tree is edited."""

        soup = BeautifulSoup('<div>cat<span>x</span>alog</div>', 'html.parser')
        div = soup.div
        self.assertFalse(sv.match(':-soup-contains-own("catalog")', div))

        soup.span.decompose()
        self.assertEqual(div.contents, ['cat', 'alog'])
        self.assertTrue(sv.match(':-soup-contains-own("catalog")', div))

    def test_contains_own_invalid_values(self):
        """Test that values that are not identifiers or quoted strings are not parsed as a selector."""

        for values in ('that span', '.that', '#\\32', '[id]', 'span > span', 'that, .that', '*', ''):
            with self.subTest(values=values):
                self.assert_raises(f'span:-soup-contains-own({values})', sv.SelectorSyntaxError)

    def test_contains_own_invalid_position(self):
        """Test that the error points at the first thing that is not a valid value."""

        for values, offset in (
            ('that span', 5),
            ('.that', 0),
            ('2024', 0),
            ('that.span', 4),
            ('"that" span', 7),
            ('that, "span", .that', 14),
            ('that,', 5),
            ('that,, span', 5),
            ('"that', 0),
            ('/* comment */ that /* comment */ span', 33),
            ('', 0)
        ):
            with self.subTest(values=values):
                start = 'span:-soup-contains-own('
                with self.assertRaisesRegex(sv.SelectorSyntaxError, 'must be quoted') as cm:
                    sv.compile(f'{start}{values})')
                self.assertEqual(cm.exception.col, len(start) + offset + 1)

    def test_contains_own_unclosed(self):
        """Test that valid values that are not closed are reported as such."""

        for values in ('', 'that', '"that span"', 'that, ', 'that, span '):
            with self.subTest(values=values):
                pattern = f'span:-soup-contains-own({values}'
                with self.assertRaisesRegex(sv.SelectorSyntaxError, 'Unclosed pseudo-class') as cm:
                    sv.compile(pattern)
                self.assertEqual(cm.exception.col, len(pattern) + 1)

    def test_contains_own_with_broken_text(self):
        """Test contains-own to see how it matches a broken text."""

        markup = """
        <body>
        <div id="1"> A simple test <div id="2"> to </div> show the broken text case. </div>
        </body>
        """
        self.assert_selector(
            markup,
            'body div:-soup-contains-own("test  show")',
            [],
            flags=util.HTML
        )
