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

    # Some of these only differ between HTML and XHTML: the HTML parser lowers names and does not bind prefixes
    # other than `xlink`, while XML is case sensitive and binds any prefix to its namespace. The expected results
    # match Chrome, Firefox, and Safari.
    MARKUP_SVG = """
    <svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
         xmlns:l="http://www.w3.org/1999/xlink" xmlns:other="urn:other">
    <a id="svg-href" href="#frag">Link</a>
    <a id="svg-xlink" xlink:href="#frag">Link</a>
    <a id="svg-empty" href="">Link</a>
    <a id="svg-upper" HREF="#frag">Link</a>
    <a id="svg-prefix" l:href="#frag">Link</a>
    <a id="svg-other-ns" other:href="#frag">Link</a>
    <a id="svg-none">Placeholder text.</a>
    <g id="svg-g" href="#frag"></g>
    </svg>
    <math xmlns="http://www.w3.org/1998/Math/MathML"><mi id="math-mi" href="#frag">x</mi></math>
    <a id="html-href" href="#frag">Link</a>
    <a id="html-xlink" xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="#frag">Link</a>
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
            ["svg-href", "svg-xlink", "svg-empty", "svg-upper", "html-href"],
            flags=util.HTML5
        )

    def test_anylink_svg_xhtml(self):
        """Test that an SVG `a` with `href` or `xlink:href` is a link in XHTML, where names are case sensitive."""

        self.assert_selector(
            self.wrap_xhtml(self.MARKUP_SVG),
            ":any-link",
            ["svg-href", "svg-xlink", "svg-empty", "svg-prefix", "html-href"],
            flags=util.XHTML
        )

    def test_anylink_svg_upper_xlink(self):
        """Test that the HTML parser lowers `XLINK:HREF` on an SVG `a` and puts it in the `XLink` namespace."""

        self.assert_selector(
            '<svg><a id="svg-xlink-upper" XLINK:HREF="#frag">Link</a></svg>',
            ":any-link",
            ["svg-xlink-upper"],
            flags=util.HTML5
        )

    def test_not_anylink_svg(self):
        """Test that an SVG `a` without a link attribute, and other SVG and MathML elements, are not links."""

        self.assert_selector(
            self.MARKUP_SVG,
            "[id]:not(:any-link)",
            ["svg-prefix", "svg-other-ns", "svg-none", "svg-g", "math-mi", "html-xlink"],
            flags=util.HTML5
        )

    def test_not_anylink_svg_xhtml(self):
        """Test that, in XHTML, `HREF` and an `href` in another namespace do not make an SVG `a` a link."""

        self.assert_selector(
            self.wrap_xhtml(self.MARKUP_SVG),
            "[id]:not(:any-link)",
            ["svg-upper", "svg-other-ns", "svg-none", "svg-g", "math-mi", "html-xlink"],
            flags=util.XHTML
        )
