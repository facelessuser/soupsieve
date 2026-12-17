"""Test any link selectors."""
from .. import util


class TestAnyLink(util.TestCase):
    """Test any link selectors."""

    MARKUP = """
    <div id="div">
    <p id="0">Some text <span id="1" class="foo:bar:foobar"> in a paragraph</span>.
    <a id="2" class="bar" href="http://google.com">Link</a>
    <a id="3">Placeholder text.</a>
    </p>
    </div>
    """

    MARKUP_SVG = """
    <svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
    <a id="svg-href" href="#frag">Link</a>
    <a id="svg-xlink" xlink:href="#frag">Link</a>
    <a id="svg-empty" href="">Link</a>
    <a id="svg-none">Placeholder text.</a>
    <g id="svg-g" href="#frag"></g>
    </svg>
    <math xmlns="http://www.w3.org/1998/Math/MathML"><mi id="math-mi" href="#frag">x</mi></math>
    <a id="html-href" href="#frag">Link</a>
    """

    def test_anylink(self):
        """Test any link (all links are unvisited)."""

        self.assert_selector(
            self.MARKUP,
            ":any-link",
            ["2"],
            flags=util.HTML
        )

    def test_anylink_xml(self):
        """Test that any link will not match in XML (all links are unvisited)."""

        self.assert_selector(
            self.MARKUP,
            "a:any-link",
            [],
            flags=util.XML
        )

    def test_anylink_xhtml(self):
        """Test that any link will not match in XHTML (all links are unvisited)."""

        self.assert_selector(
            self.wrap_xhtml(self.MARKUP),
            "a:any-link",
            ['2'],
            flags=util.XHTML
        )

    def test_not_anylink(self):
        """Test the inverse of any link (all links are unvisited)."""

        self.assert_selector(
            self.MARKUP,
            ":not(a:any-link)",
            ["div", "0", "1", "2", "3"],
            flags=util.XML
        )

    def test_anylink_svg(self):
        """Test that an SVG `a` with `href` or `xlink:href` is a link when the parser keeps namespaces."""

        self.assert_selector(
            self.MARKUP_SVG,
            ":any-link",
            ["svg-href", "svg-xlink", "svg-empty", "html-href"],
            flags=util.HTML5
        )

    def test_anylink_svg_xhtml(self):
        """Test that an SVG `a` with `href` or `xlink:href` is a link in XHTML."""

        self.assert_selector(
            self.wrap_xhtml(self.MARKUP_SVG),
            ":any-link",
            ["svg-href", "svg-xlink", "svg-empty", "html-href"],
            flags=util.XHTML
        )

    def test_not_anylink_svg(self):
        """Test that an SVG `a` without a link attribute, and other SVG and MathML elements, are not links."""

        self.assert_selector(
            self.MARKUP_SVG,
            "[id]:not(:any-link)",
            ["svg-none", "svg-g", "math-mi"],
            flags=util.HTML5
        )
