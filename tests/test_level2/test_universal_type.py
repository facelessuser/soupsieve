"""Test universal type selector."""
from .. import util


class TestUniversal(util.TestCase):
    """Test universal type selector."""

    def test_escaped_star(self):
        """An escaped asterisk is a type name, not the universal selector."""

        import soupsieve as sv

        markup = '<div><p id="p"></p><span id="s"></span></div>'
        self.assert_selector(markup, 'div > ' + sv.escape('*'), [], flags=util.HTML)
        self.assert_selector(markup, r'div > :not(\2a)', ['p', 's'], flags=util.HTML)
        self.assert_selector(markup, 'div > *', ['p', 's'], flags=util.HTML)

    def test_literal_star_tag(self):
        """A programmatically created tag can have the literal name '*'."""

        import bs4
        import soupsieve as sv

        soup = bs4.BeautifulSoup('<p></p>', 'html.parser')
        star = soup.new_tag('*')
        soup.append(star)
        self.assertEqual(sv.select(r'\*', soup), [star])
        self.assertTrue(sv.match(r'\2a', star))
        self.assertFalse(sv.match(r'\2a', soup.p))

    def test_universal_type(self):
        """Test universal type."""

        self.assert_selector(
            """
            <body>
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
            </body>
            """,
            "body *",
            ["0", "1", "2", "3", "4", "5", "6", "div", "pre"],
            flags=util.HTML
        )
