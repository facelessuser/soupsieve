"""Test type selectors."""
from .. import util
from soupsieve import SelectorSyntaxError


class TestType(util.TestCase):
    """Test type selectors."""

    MARKUP = """
    <Tag id="1">
    <tag id="2"></tag>
    <TAG id="3"></TAG>
    </Tag>
    """

    def test_basic_type(self):
        """Test type."""

        self.assert_selector(
            """
            <div>
            <p>Some text <span id="1"> in a paragraph</span>.</p>
            <a id="2" href="http://google.com">Link</a>
            </div>
            """,
            "span",
            ["1"],
            flags=util.HTML
        )

    def test_type_html(self):
        """Test type for HTML."""

        self.assert_selector(
            self.MARKUP,
            "tag",
            ["1", "2", "3"],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            "Tag",
            ["1", "2", "3"],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            "TAG",
            ["1", "2", "3"],
            flags=util.HTML
        )

    def test_type_xhtml(self):
        """Test type for XHTML."""

        self.assert_selector(
            self.wrap_xhtml(self.MARKUP),
            "tag",
            ["2"],
            flags=util.XHTML
        )

        self.assert_selector(
            self.wrap_xhtml(self.MARKUP),
            "Tag",
            ["1"],
            flags=util.XHTML
        )

        self.assert_selector(
            self.wrap_xhtml(self.MARKUP),
            "TAG",
            ["3"],
            flags=util.XHTML
        )

    def test_type_xml(self):
        """Test type for XML."""

        self.assert_selector(
            self.MARKUP,
            "tag",
            ["2"],
            flags=util.XML
        )

        self.assert_selector(
            self.MARKUP,
            "Tag",
            ["1"],
            flags=util.XML
        )

        self.assert_selector(
            self.MARKUP,
            "TAG",
            ["3"],
            flags=util.XML
        )

    def test_type_case_foreign(self):
        """Element names are only case insensitive on HTML elements in HTML documents."""

        markup = """
        <div id="0"></div>
        <svg id="1"><linearGradient id="2"></linearGradient><clipPath id="3"></clipPath>
        <foreignObject id="4"><p id="5"></p></foreignObject></svg>
        <math id="6"><mi id="7"></mi></math>
        """

        # The HTML parser converts tag names to lowercase, then restores the case of some SVG ones.
        for selector, expected in (
            ('linearGradient', ['2']),
            ('lineargradient', []),
            ('LINEARGRADIENT', []),
            ('clipPath', ['3']),
            ('clippath', []),
            ('foreignObject', ['4']),
            ('foreignobject', []),
            ('svg|clipPath', ['3']),
            ('svg|clippath', []),
            ('DIV', ['0']),
            ('P', ['5']),
            ('MI', []),
            # The `svg` and `math` elements are not HTML elements either.
            ('svg', ['1']),
            ('SVG', []),
            ('math', ['6']),
            ('MATH', [])
        ):
            self.assert_selector(
                markup,
                selector,
                expected,
                namespaces={'svg': 'http://www.w3.org/2000/svg'},
                flags=util.HTML5
            )

        # Without namespaces, as with `html.parser`, every element is an HTML element.
        self.assert_selector(markup, 'CLIPPATH', ['3'], flags=util.PYHTML)
        self.assert_selector(markup, 'MI', ['7'], flags=util.PYHTML)

    def test_invalid_syntax(self):
        """Test invalid syntax."""

        self.assert_raises('div?', SelectorSyntaxError)
        self.assert_raises('-', SelectorSyntaxError)

    def test_long_tag(self):
        """Test long tag."""

        import soupsieve as sv

        for n in (1000, 2000, 4000, 8000):
            with self.assertRaises(sv.SelectorSyntaxError):
                sv.compile("a" * n + "!")
