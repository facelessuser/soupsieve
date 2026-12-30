"""Test attribute selector."""
from .. import util
from soupsieve import SelectorSyntaxError
from bs4 import BeautifulSoup


class TestAttribute(util.TestCase):
    """Test attribute selector."""

    MARKUP = """
    <div id="div">
    <p id="0">Some text <span id="1"> in a paragraph</span>.</p>
    <a id="2" href="http://google.com">Link</a>
    <span id="3">Direct child</span>
    <pre id="pre">
    <span id="4">Child 1</span>
    <span id="5">Child 2</span>
    <span id="6">Child 3</span>
    </pre>
    </div>
    """

    MARKUP_CONTAINS = """
    <div id="div">
    <p id="0" class="test1 test2 test3">Some text <span id="1"> in a paragraph</span>.</p>
    <a id="2" href="http://google.com">Link</a>
    <span id="3">Direct child</span>
    <pre id="pre" class="test-a test-b">
    <span id="4">Child 1</span>
    <span id="5">Child 2</span>
    <span id="6">Child 3</span>
    </pre>
    </div>
    """

    # Browsers normally replace NULL with `\uFFFD`, but some of the parsers
    # we test just strip out NULL, so we will simulate and just insert `\uFFFD` directly
    # to ensure consistent behavior in our tests across parsers.
    MARKUP_NULL = """
    <div id="div">
    <p id="0">Some text <span id="1"> in a paragraph</span>.</p>
    <a id="2" href="http://google.com">Link</a>
    <span id="3">Direct child</span>
    <pre id="\ufffdpre">
    <span id="4">Child 1</span>
    <span id="5">Child 2</span>
    <span id="6">Child 3</span>
    </pre>
    </div>
    """

    def test_attribute(self):
        """Test attribute."""

        self.assert_selector(
            self.MARKUP,
            "[href]",
            ["2"],
            flags=util.HTML
        )

    def test_attribute_with_spaces(self):
        """Test attribute with spaces."""

        # With spaces
        self.assert_selector(
            self.MARKUP,
            "[   href   ]",
            ["2"],
            flags=util.HTML
        )

    def test_multi_attribute(self):
        """Test multiple attribute."""

        self.assert_selector(
            """
            <div id="div">
            <p id="0">Some text <span id="1"> in a paragraph</span>.</p>
            <a id="2" href="http://google.com">Link</a>
            <span id="3">Direct child</span>
            <pre id="pre">
            <span id="4" class="test">Child 1</span>
            <span id="5" class="test" data-test="test">Child 2</span>
            <span id="6">Child 3</span>
            <span id="6">Child 3</span>
            </pre>
            </div>
            """,
            "span[id].test[data-test=test]",
            ["5"],
            flags=util.HTML
        )

    def test_attribute_equal_no_quotes(self):
        """Test attribute with value that equals specified value (with no quotes)."""

        # No quotes
        self.assert_selector(
            self.MARKUP,
            '[id=\\35]',
            ["5"],
            flags=util.HTML
        )

    def test_attribute_equal_with_quotes(self):
        """Test attribute with value that equals specified value (with quotes)."""

        # Single quoted
        self.assert_selector(
            self.MARKUP,
            "[id='5']",
            ["5"],
            flags=util.HTML
        )

    def test_attribute_equal_with_double_quotes(self):
        """Test attribute with value that equals specified value (with double quotes)."""

        # Double quoted
        self.assert_selector(
            self.MARKUP,
            '[id="5"]',
            ["5"],
            flags=util.HTML
        )

    def test_attribute_equal_quotes_and_spaces(self):
        """Test attribute with value that equals specified value (quotes and spaces)."""

        # With spaces
        self.assert_selector(
            self.MARKUP,
            '[  id  =  "5"  ]',
            ["5"],
            flags=util.HTML
        )

    def test_attribute_equal_case_insensitive_attribute(self):
        """Test attribute with value that equals specified value (case insensitive attribute)."""

        self.assert_selector(
            self.MARKUP,
            '[ID="5"]',
            ["5"],
            flags=util.HTML
        )

    def test_attribute_bad(self):
        """Test attribute with a bad attribute."""

        self.assert_selector(
            '<span bad="5"></span>',
            '[  id  =  "5"  ]',
            [],
            flags=util.HTML
        )

    def test_attribute_escaped_newline(self):
        """Test attribute with escaped new line in quoted string."""

        self.assert_selector(
            self.MARKUP,
            '[id="pr\\\ne"]',
            ["pre"],
            flags=util.HTML
        )

    def test_attribute_escaped_newline_at_end(self):
        """Test attribute with an escaped new line that ends the quoted string."""

        self.assert_selector(
            self.MARKUP,
            '[id="pre\\\n"]',
            ["pre"],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            '[id][id!="pre\\\n"]',
            ["div", "0", "1", "2", "3", "4", "5", "6"],
            flags=util.HTML
        )

    def test_attribute_hex_escape_followed_by_newline(self):
        """Test a hex escape followed by a new line in a quoted attribute value."""

        for selector in (
            '[id="\\70\nre"]',
            "[id='\\70\r\nre']",
            '[id="\\70\rre"]',
            '[id="\\70\fre"]',
            '[id="\\000070\nre"]',
            '[id="\\70\n\\72\ne"]',
            '[id="pr\\65\n"]',
            '[id="pr\\65\r\n"]',
            '[id="p\\72\ne"]'
        ):
            self.assert_selector(self.MARKUP, selector, ["pre"], flags=util.HTML)

        markup = '<p id="Jab"></p>'
        self.assert_selector(markup, '[id="\\4A\nab"]', ["Jab"], flags=util.HTML)
        self.assert_selector(markup, "[id='\\4A\r\nab']", ["Jab"], flags=util.HTML)

        # Only a single white space character is consumed after a hex escape.
        for bad in (
            '[id="\\70 \nre"]',
            '[id="\\70\n\nre"]',
            '[id="\\70\r\n\nre"]',
            '[id="\\000070r\ne"]'
        ):
            self.assert_raises(bad, SelectorSyntaxError)

    def test_attribute_equal_trailing_newline(self):
        """Test attribute value with a trailing newline does not equal the value without it."""

        markup = """
        <input id="0" type="hidden">
        <input id="1" type="hidden&#10;">
        <p id="2" title="foo&#10;"></p>
        """

        self.assert_selector(markup, '[type="hidden"]', ["0"], flags=util.HTML)
        self.assert_selector(markup, '[title="foo"]', [], flags=util.HTML)
        self.assert_selector(
            '<r><p id="0" type="a"/><p id="1" type="a&#10;"/></r>',
            '[type="a"]',
            ["0"],
            flags=util.XML
        )

    def test_attribute_equal_literal_null(self):
        """Test attribute with value that equals specified value with a literal null character."""

        self.assert_selector(
            self.MARKUP_NULL,
            '[id="\x00pre"]',
            ["\ufffdpre"],
            flags=util.HTML
        )

    def test_attribute_equal_escaped_null(self):
        """Test attribute with value that equals specified value with an escaped null character."""

        self.assert_selector(
            self.MARKUP_NULL,
            r'[id="\0 pre"]',
            ["\ufffdpre"],
            flags=util.HTML
        )

    def test_invalid_tag(self):
        """
        Test invalid tag.

        Tag must come first.
        """

        self.assert_raises('[href]p', SelectorSyntaxError)

    def test_malformed(self):
        """Test malformed."""

        # Malformed attribute
        self.assert_raises('div[attr={}]', SelectorSyntaxError)

    def test_attribute_type_html(self):
        """Type is treated as case insensitive in HTML."""

        markup = """
        <html>
        <body>
        <div id="div">
        <p type="TEST" id="0">Some text <span id="1"> in a paragraph</span>.</p>
        <a type="test" id="2" href="http://google.com">Link</a>
        <span id="3">Direct child</span>
        <pre id="pre">
        <span id="4">Child 1</span>
        <span id="5">Child 2</span>
        <span id="6">Child 3</span>
        </pre>
        </div>
        </body>
        </html>
        """

        self.assert_selector(
            markup,
            '[type="test"]',
            ["0", '2'],
            flags=util.HTML
        )

    def test_attribute_html_case_insensitive_values(self):
        """Values of the attributes listed by the HTML specification are case insensitive in HTML."""

        markup = """
        <form id="0" method="POST"></form>
        <a id="1" rel="NoFollow" href="#">Link</a>
        <p id="2" lang="EN-us" dir="RTL">Text</p>
        <div id="3" title="ABC"></div>
        """

        self.assert_selector(markup, '[method="post"]', ["0"], flags=util.HTML)
        self.assert_selector(markup, '[rel~="nofollow"]', ["1"], flags=util.HTML)
        self.assert_selector(markup, '[lang|="en"][dir="rtl"]', ["2"], flags=util.HTML)
        self.assert_selector(markup, '[title="abc"]', [], flags=util.HTML)

    def test_attribute_html_case_insensitive_values_foreign(self):
        """Case insensitive attribute values only apply to HTML elements."""

        markup = """
        <input id="0" type="CheckBox">
        <svg>
        <filter><feTurbulence id="1" type="fractalNoise"></feTurbulence></filter>
        <a id="2" rel="NoFollow"></a>
        </svg>
        """

        self.assert_selector(markup, '[type="checkbox"]', ["0"], flags=util.HTML5)
        self.assert_selector(markup, '[type="fractalnoise"]', [], flags=util.HTML5)
        self.assert_selector(markup, '[type="fractalNoise"]', ["1"], flags=util.HTML5)
        self.assert_selector(markup, '[rel="nofollow"]', [], flags=util.HTML5)

    def test_attribute_name_case_foreign(self):
        """Attribute names are only case insensitive on HTML elements in HTML documents."""

        markup = """
        <div id="0" data-Q="1" HREF="x"></div>
        <svg id="1" viewBox="0 0 1 1" data-Q="1" HREF="x" xlink:href="y">
        <g id="2" definitionURL="u"></g>
        </svg>
        <math id="3" definitionURL="u"><mi id="4" mathvariant="bold"></mi></math>
        """

        # The HTML parser converts attribute names to lowercase, then restores the case of some SVG and MathML ones.
        for selector, expected in (
            ('[viewBox]', ['1']),
            ('[viewbox]', []),
            ('[VIEWBOX^="0"]', []),
            ('[data-q]', ['0', '1']),
            ('[data-Q]', ['0']),
            ('[DATA-Q="1"]', ['0']),
            ('[HREF]', ['0']),
            ('[|HREF]', ['0']),
            ('[*|href]', ['0', '1']),
            ('[*|HREF]', ['0']),
            ('[definitionURL]', ['3']),
            ('[definitionurl]', ['2']),
            ('[MATHVARIANT]', []),
            ('[ID]', ['0'])
        ):
            self.assert_selector(markup, selector, expected, flags=util.HTML5)

        # Without namespaces, as with `html.parser`, every element is an HTML element.
        self.assert_selector(markup, '[VIEWBOX]', ['1'], flags=util.PYHTML)
        self.assert_selector(markup, '[ID]', ['0', '1', '2', '3', '4'], flags=util.PYHTML)

    @util.requires_html5lib
    def test_foreign_attribute_names(self):
        """Every selector that reads an attribute uses the same name case rules as attribute selectors."""

        soup = self.soup('<div></div><svg><g/></svg>', 'html5lib')
        # The HTML parser converts these names to lowercase, so set them after parsing.
        for tag in (soup.div, soup.g):
            tag['ID'] = 'item'
            tag['CLASS'] = 'icon'
            tag['LANG'] = 'de'

        for selector in ('#item', '.icon', ':lang(de)', '[id=item]', '[class~=icon]', '[lang=de]'):
            with self.subTest(selector=selector):
                self.assertEqual(soup.select(selector), [soup.div])

    def test_attribute_html_case_insensitive_values_are_ascii_only(self):
        """Default HTML attribute folding does not equate non-ASCII letters to ASCII ones."""

        markup = '<a id="x" rel="\u017ftylesheet"></a>'
        self.assert_selector(markup, '[rel~="stylesheet"]', [], flags=util.HTML5)

    def test_attribute_xml_fallback_matches_across_newlines(self):
        """The case-sensitive fallback matches across newlines in XML attribute values."""

        markup = '<r><a id="x" rel="pre&#10;match"/></r>'
        self.assert_selector(markup, '[rel*="match"]', ["x"], flags=util.XML)

    def test_attribute_type_xml(self):
        """Type is treated as case sensitive in XML."""

        markup = """
        <html>
        <body>
        <div id="div">
        <p type="TEST" id="0">Some text <span id="1"> in a paragraph</span>.</p>
        <a type="test" id="2" href="http://google.com">Link</a>
        <span id="3">Direct child</span>
        <pre id="pre">
        <span id="4">Child 1</span>
        <span id="5">Child 2</span>
        <span id="6">Child 3</span>
        </pre>
        </div>
        </body>
        </html>
        """

        self.assert_selector(
            markup,
            '[type="test"]',
            ['2'],
            flags=util.XML
        )

    def test_attribute_type_xhtml(self):
        """Type is treated as case insensitive in XHTML."""

        markup = """
        <?xml version="1.0" encoding="UTF-8"?>
        <!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN"
            "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
        <html lang="en" xmlns="http://www.w3.org/1999/xhtml">
        <head>
        </head>
        <body>
        <div id="div">
        <p type="TEST" id="0">Some text <span id="1"> in a paragraph</span>.</p>
        <a type="test" id="2" href="http://google.com">Link</a>
        <span id="3">Direct child</span>
        <pre id="pre">
        <span id="4">Child 1</span>
        <span id="5">Child 2</span>
        <span id="6">Child 3</span>
        </pre>
        </div>
        </body>
        </html>
        """

        self.assert_selector(
            markup,
            '[type="test"]',
            ['2'],
            flags=util.XHTML
        )

    def test_attribute_start_dash(self):
        """Test attribute whose dash separated value starts with the specified value."""

        self.assert_selector(
            """
            <div id="div">
            <p id="0" lang="en-us">Some text <span id="1"> in a paragraph</span>.</p>
            <a id="2" href="http://google.com">Link</a>
            <span id="3">Direct child</span>
            <pre id="pre">
            <span id="4">Child 1</span>
            <span id="5">Child 2</span>
            <span id="6">Child 3</span>
            </pre>
            </div>
            """,
            "[lang|=en]",
            ["0"],
            flags=util.HTML
        )

    def test_attribute_start_dash_trailing_newline(self):
        """Test attribute value with a trailing newline does not equal a dash separated value without it."""

        self.assert_selector(
            '<p id="0" lang="en&#10;"></p><p id="1" lang="en-us&#10;"></p>',
            "[lang|=en]",
            ["1"],
            flags=util.HTML
        )

    def test_attribute_contains_space_middle(self):
        """Test attribute whose space separated list contains the specified value in the middle of the list."""

        # Middle of list
        self.assert_selector(
            self.MARKUP_CONTAINS,
            "[class~=test2]",
            ["0"],
            flags=util.HTML
        )

    def test_attribute_contains_space_start(self):
        """Test attribute whose space separated list contains the specified value at the start of the list."""

        # Start of list
        self.assert_selector(
            self.MARKUP_CONTAINS,
            "[class~=test-a]",
            ["pre"],
            flags=util.HTML
        )

    def test_attribute_contains_space_end(self):
        """Test attribute whose space separated list contains the specified value at the end of the list."""

        # End of list
        self.assert_selector(
            self.MARKUP_CONTAINS,
            "[class~=test-b]",
            ["pre"],
            flags=util.HTML
        )

    def test_attribute_contains_cannot_have_spaces(self):
        """Test attribute `~=` will match nothing when spaces are included."""

        # Shouldn't match anything
        self.assert_selector(
            self.MARKUP_CONTAINS,
            '[class~="test1 test2"]',
            [],
            flags=util.HTML
        )

    def test_attribute_contains_cannot_have_empty(self):
        """Test attribute `~=` will match nothing when value is empty."""

        self.assert_selector(
            self.MARKUP_CONTAINS,
            '[class~=""]',
            [],
            flags=util.HTML
        )

    def test_attribute_contains_cannot_have_escaped_spaces(self):
        """Test attribute `~=` will match nothing when escaped spaces are included."""

        self.assert_selector(
            self.MARKUP_CONTAINS,
            '[class~="test1\\ test2"]',
            [],
            flags=util.HTML
        )

    def test_none_inputs(self):
        """Test weird inputs."""

        soup = BeautifulSoup('<span>text</span>', 'html.parser')
        soup.span['foo'] = None
        self.assertEqual(len(soup.select('span[foo]')), 1)

    def test_nested_sequences(self):
        """Nested sequences will crash and burn due to the way BeautifulSoup handles them."""

        # The exact exception is not important as it can fail in various locations for different reasons
        with self.assertRaises(Exception):  # noqa: B017
            soup = BeautifulSoup('<span>text</span>', 'html.parser')
            soup.span['foo'] = [['1']]
            soup.select("span['foo']")

    def test_unclosed_attribute_cases(self):
        """Test unclosed attribute."""

        import soupsieve as sv

        for n in (1000, 2000, 4000, 8000):
            with self.assertRaises(sv.SelectorSyntaxError):
                sv.compile("[a=" + "a" * n)
