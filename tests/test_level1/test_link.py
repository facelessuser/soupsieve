"""Test link selectors."""
from .. import util


class TestLink(util.TestCase):
    """Test link selectors."""

    MARKUP = """
    <div>
    <p>Some text <span id="1" class="foo:bar:foobar"> in a paragraph</span>.
    <a id="2" class="bar" href="http://google.com">Link</a>
    <a id="3">Placeholder text.</a>
    </p>
    </div>
    """

    def test_link(self):
        """Test link (all links are unvisited)."""

        self.assert_selector(
            self.MARKUP,
            ":link",
            ["2"],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            r":\liNk",
            ["2"],
            flags=util.HTML
        )

    def test_tag_and_link(self):
        """Test link and tag (all links are unvisited)."""

        self.assert_selector(
            self.MARKUP,
            "a:link",
            [],
            flags=util.XML
        )

    def test_link_svg(self):
        """Test that an SVG `a` with `href` or `xlink:href` is a link (all links are unvisited)."""

        markup = """
        <svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
        <a id="1" href="#frag">Link</a>
        <a id="2" xlink:href="#frag">Link</a>
        <a id="3">Placeholder text.</a>
        </svg>
        """

        self.assert_selector(
            markup,
            ":link",
            ["1", "2"],
            flags=util.HTML5
        )

        self.assert_selector(
            self.wrap_xhtml(markup),
            ":link",
            ["1", "2"],
            flags=util.XHTML
        )
