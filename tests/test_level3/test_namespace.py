"""Test namespace selectors."""
from .. import util
import soupsieve as sv


class TestNamespace(util.TestCase):
    """Test namespace selectors."""

    MARKUP = """
    <?xml version="1.0" encoding="UTF-8"?>
    <tag id="root">
      <head id="0"></head>
      <foo:other id="1" xmlns:foo="http://me.com/namespaces/foofoo"
             xmlns:bar="http://me.com/namespaces/foobar">
      <foo:head id="2">
        <foo:title id="3"></foo:title>
        <bar:title id="4"></bar:title>
      </foo:head>
      <body id="5">
        <foo:e1 id="6"></foo:e1>
        <bar:e1 id="7"></bar:e1>
        <e1 id="8"></e1>
        <foo:e2 id="9"></foo:e2>
        <bar:e2 id="10"></bar:e2>
        <e2 id="11"></e2>
        <foo:e3 id="12"></foo:e3>
        <bar:e3 id="13"></bar:e3>
        <e3 id="14"></e3>
      </body>
      </foo:other>
      <other id="15" xmlns="http://me.com/namespaces/other">
        <e4 id="16">Inherit</er>
      </other>
    </tag>
    """

    MARKUP_ATTR = """
    <div>
      <h1>A contrived example</h1>
      <svg viewBox="0 0 20 32" class="icon icon-1">
        <use id="0" xlink:href="images/sprites.svg#icon-undo"></use>
      </svg>
      <svg viewBox="0 0 30 32" class="icon icon-2">
        <use id="1" xlink:href="images/sprites.svg#icon-redo"></use>
      </svg>
      <svg viewBox="0 0 40 32" class="icon icon-3">
        <use id="2" xlink:href="images/sprites.svg#icon-forward"></use>
      </svg>
      <svg viewBox="0 0 50 32" class="icon icon-4">
        <use id="3" xlink:href="other/sprites.svg#icon-reply"></use>
      </svg>
      <svg viewBox="0 0 50 32" class="icon icon-4">
        <use id="4" :href="other/sprites.svg#icon-reply"></use>
      </svg>
      <svg viewBox="0 0 50 32" class="icon icon-4">
        <use id="5" other:href="other/sprites.svg#icon-reply" xlink:other="value doesn't match"></use>
      </svg>
    </div>
    """

    def wrap_xlink(self, content, xhtml=False):
        """Wrap with `xlink`."""

        xhtml_ns = 'xmlns="http://www.w3.org/1999/xhtml"' if xhtml else ''

        return f"""
        <?xml version="1.0" encoding="UTF-8"?>
        <!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN"
            "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
        <html {xhtml_ns} xmlns:xlink="http://www.w3.org/1999/xlink">
        <head>
        </head>
        <body>
        {content}
        </body>
        </html>
        """

    def test_namespace(self):
        """Test namespace."""

        self.assert_selector(
            self.MARKUP,
            "foo|title",
            ["3"],
            namespaces={
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar"
            },
            flags=util.XML
        )

    def test_namespace_case(self):
        """Test that namespaces are always case sensitive."""

        # These won't match
        self.assert_selector(
            self.MARKUP,
            "FOO|title",
            [],
            namespaces={
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar"
            },
            flags=util.XML
        )

        self.assert_selector(
            self.MARKUP,
            "foo|title",
            [],
            namespaces={
                "FOO": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar"
            },
            flags=util.XML
        )

    def test_namespace_with_universal_tag(self):
        """Test namespace with universal selector for the tag."""

        self.assert_selector(
            self.MARKUP,
            "bar|*",
            ["4", "7", "10", "13"],
            namespaces={
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar"
            },
            flags=util.XML
        )

    def test_no_namespace(self):
        """Test for tags with no namespace."""

        self.assert_selector(
            self.MARKUP,
            "|head",
            ["0"],
            namespaces={
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar"
            },
            flags=util.XML
        )

    def test_universal_namespace(self):
        """Test for a tag with a universal namespace selector."""

        self.assert_selector(
            self.MARKUP,
            "*|e2",
            ["9", "10", "11"],
            namespaces={
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar"
            },
            flags=util.XML
        )

    def test_namespace_no_default(self):
        """
        Test for a tag with without specifying a default namespace.

        Because we employ level 4 selectors
        E, when no default namespace is defined, will be read as *|E.
        """

        self.assert_selector(
            self.MARKUP,
            "e3",
            ["12", "13", "14"],
            namespaces={
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar"
            },
            flags=util.XML
        )

    def test_namespace_with_default(self):
        """Test for a tag with a default namespace."""

        # Now that we apply a default namespace. Null space.
        self.assert_selector(
            self.MARKUP,
            "e3",
            ["14"],
            namespaces={
                "": "",
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar"
            },
            flags=util.XML
        )

        self.assert_selector(
            self.MARKUP,
            "head",
            ["0"],
            namespaces={
                "": "",
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar"
            },
            flags=util.XML
        )

    def test_namespace_inherit(self):
        """Test for a tag namespace inheritance."""

        # Because no prefix is specified for "other" in the above document,
        # `e4` inherits the other namespace. The prefix in this case doesn't matter.
        # We specify `other` as prefix in our CSS just so we can use it to target the element.
        self.assert_selector(
            self.MARKUP,
            "e4",
            [],
            namespaces={
                "": "",
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar",
                "other": "http://me.com/namespaces/other"
            },
            flags=util.XML
        )

        self.assert_selector(
            self.MARKUP,
            "other|e4",
            ['16'],
            namespaces={
                "": "",
                "foo": "http://me.com/namespaces/foofoo",
                "bar": "http://me.com/namespaces/foobar",
                "other": "http://me.com/namespaces/other"
            },
            flags=util.XML
        )

    def test_default_namespace_with_combinators(self):
        """Test that a default namespace applies to every compound selector without a type selector."""

        markup = """
        <div class="chart" id="1">
          <svg id="2"><circle id="3"></circle></svg>
        </div>
        <p class="chart" id="4"></p>
        <svg id="5">
          <g class="chart" id="6"><circle id="7"></circle></g>
          <circle id="8"></circle>
          <circle id="9"></circle>
        </svg>
        """
        namespaces = {"": "http://www.w3.org/2000/svg"}

        for selector, expected in (
            (".chart circle", ["7"]),
            ("[class=chart] circle", ["7"]),
            (".chart > svg", []),
            (".chart > svg > circle", []),
            (".chart + svg", []),
            (".chart ~ svg", []),
            (".chart + circle", ["8"]),
            (".chart ~ circle", ["8", "9"]),
            (".chart > svg, .chart > circle", ["7"]),
            (".chart, .none", ["6"]),
            (":root circle", []),
            ("*|*:root circle", ["3", "7", "8", "9"]),
            ("*|*.chart circle", ["3", "7"]),
            ("*|body .chart circle", ["7"])
        ):
            with self.subTest(selector=selector):
                self.assert_selector(
                    markup,
                    selector,
                    expected,
                    namespaces=namespaces,
                    flags=util.HTML5
                )

    def test_default_namespace_in_pseudo_class(self):
        """Test that only the subject of a selector in a pseudo-class is exempt from the default namespace."""

        markup = """
        <div id="0">
          <div class="chart" id="1">
            <svg id="2"><circle id="3"></circle></svg>
          </div>
          <p class="chart" id="4"></p>
          <svg id="5">
            <g class="chart" id="6"><circle id="7"></circle></g>
            <circle id="8"></circle>
            <circle id="9"></circle>
          </svg>
        </div>
        """
        namespaces = {"": "http://www.w3.org/2000/svg"}
        custom = {":--chart": ".chart", ":--in-chart": ".chart circle"}

        for selector, expected in (
            # The subject is exempt, unless it has a type or universal selector
            ("*|*:is(.chart)", ["1", "4", "6"]),
            ("*|*:is(*.chart)", ["6"]),
            ("*|*:is(.none, .chart)", ["1", "4", "6"]),
            ("*|*[id]:not(.chart)", ["0", "2", "3", "5", "7", "8", "9"]),
            ("*|*[id]:has(> .chart)", ["0", "5"]),
            ("*|*[id]:has(> *.chart)", ["5"]),
            ("*|*:--chart", ["1", "4", "6"]),
            # Anything before a combinator is not
            ("circle:is(.chart circle)", ["7"]),
            ("circle:is(.none, .chart circle)", ["7"]),
            ("circle:is(*|*.chart circle)", ["3", "7"]),
            ("circle:is(.chart > circle, .chart > svg > circle)", ["7"]),
            ("circle:where(.chart circle)", ["7"]),
            ("circle:not(.chart circle)", ["3", "8", "9"]),
            ("circle:--in-chart", ["7"]),
            # There is no exemption in `of S`
            ("*|*[id]:nth-child(1 of .chart)", ["6"]),
            ("*|*[id]:nth-last-child(1 of .chart)", ["6"]),
            ("*|*[id]:nth-child(1 of *|*.chart)", ["1", "6"]),
            ("*|*[id]:nth-child(1 of :is(.chart))", ["6"]),
            ("circle:nth-child(1 of .chart circle)", ["7"])
        ):
            with self.subTest(selector=selector):
                self.assert_selector(
                    markup,
                    selector,
                    expected,
                    namespaces=namespaces,
                    custom=custom,
                    flags=util.HTML5
                )

    def test_default_namespace_in_complex_has(self):
        """Test the default namespace with the complex selectors in `:has()` that `NOSTRICT` allows."""

        markup = """
        <div id="0">
          <div class="chart" id="1"><svg id="2"></svg></div>
          <svg id="3"><g class="chart" id="4"><circle id="5"></circle></g></svg>
        </div>
        """

        for selector, expected in (
            ("*|*[id]:has(> .chart > svg)", []),
            ("*|*[id]:has(> *|*.chart > svg)", ["0"]),
            ("*|*[id]:has(> .chart > circle)", ["3"])
        ):
            with self.subTest(selector=selector):
                self.assert_selector(
                    markup,
                    selector,
                    expected,
                    namespaces={"": "http://www.w3.org/2000/svg"},
                    flags=util.HTML5,
                    options=sv.NOSTRICT
                )

    def test_undefined_namespace(self):
        """Test undefined namespace."""

        # Namespaces are defined wrong
        markup = """
        <tag id="1" xmlns:ns1=http://namespace1/ xmlns:ns2=http://namespace2/>
            <ns1:el id="2">...</ns1:el>
            <ns2:el id="3">...</ns2:el>
        </tag>
        """

        # We are not feeding in the namespaces so they shouldn't be found.
        self.assert_selector(
            markup,
            "ns1|el, ns2|el",
            [],
            flags=util.XML
        )

    def test_attribute_namespace(self):
        """Test attribute namespace."""

        self.assert_selector(
            self.MARKUP_ATTR,
            '[xlink|href*=forw],[xlink|href="images/sprites.svg#icon-redo"]',
            ['1', '2'],
            namespaces={"xlink": "http://www.w3.org/1999/xlink"},
            flags=util.HTML5
        )

    def test_attribute_namespace_plain_href(self):
        """A plain attribute has no namespace even when the parser does not record namespaces."""

        namespaces = {"xlink": "http://www.w3.org/1999/xlink", "empty": ""}
        for parser in util.available_parsers('html.parser', 'lxml', 'html5lib', 'xml'):
            soup = self.soup('<a href="target"></a>', parser)
            for selector in ('[xlink|href]', '[missing|href]', '[xlink|href=target]'):
                with self.subTest(parser=parser, selector=selector):
                    self.assertEqual(sv.select(selector, soup, namespaces=namespaces), [])
            for selector in ('[href]', '[|href]', '[*|href]', '[empty|href]'):
                with self.subTest(parser=parser, selector=selector):
                    self.assertEqual(sv.select(selector, soup, namespaces=namespaces), [soup.a])

    def test_escaped_wildcard_namespace_prefix(self):
        """An escaped asterisk in a namespace prefix is a literal prefix name, not a wildcard."""

        import pickle

        xml = """
        <root id="0" xmlns:a="http://example.com/a" xmlns:b="http://example.com/b">
          <a:item id="1" a:href="x" href="y"/>
          <b:item id="2" b:href="z"/>
          <item id="3" href="w"/>
        </root>
        """
        bound = {"*": "http://example.com/a"}
        empty = {"*": ""}

        for selector, namespaces, expected in (
            (r"\*|item", None, []),
            (r"\2a |item", None, []),
            (r"\*|item", bound, ["1"]),
            (r"\2a |item", bound, ["1"]),
            (r"\*|*", bound, ["1"]),
            (r"\*|item", empty, ["3"]),
            (r"[\*|href]", None, []),
            (r"[\2a |href]", None, []),
            (r"[\*|href]", bound, ["1"]),
            (r"[\2a |href]", bound, ["1"]),
            (r"[\*|href='x']", bound, ["1"]),
            (r"[\*|href='z']", bound, []),
            (r"[id][\*|href!='x']", bound, ["0", "2", "3"]),
            (r"[\*|href]", empty, ["1", "3"]),
            (r"[\*|href='w']", empty, ["3"])
        ):
            with self.subTest(mode="xml", selector=selector, namespaces=namespaces):
                self.assert_selector(xml, selector, expected, namespaces=namespaces, flags=util.XML)

        # Across HTML parsers, an unbound escaped prefix must never act as a wildcard.
        html = """
        <div>
          <a id="1" href="plain"></a>
          <svg xmlns:xlink="http://www.w3.org/1999/xlink">
            <a id="2" xlink:href="svglink"></a>
          </svg>
        </div>
        """
        for parser in util.available_parsers('html.parser', 'lxml', 'html5lib'):
            soup = self.soup(html, parser)
            for selector in (r"\*|a", r"\2a |a", r"[\*|href]", r"[\2a |href]"):
                with self.subTest(parser=parser, selector=selector):
                    self.assertEqual(sv.select(selector, soup), [])
            if parser == 'html5lib':
                self.assertEqual(
                    [el['id'] for el in sv.select(r"\*|a", soup, namespaces={"*": "http://www.w3.org/2000/svg"})],
                    ["2"]
                )
                self.assertEqual(
                    [
                        el['id']
                        for el in sv.select(r"[\*|href]", soup, namespaces={"*": "http://www.w3.org/1999/xlink"})
                    ],
                    ["2"]
                )

        # Compiled selectors distinguish escaped prefixes from a wildcard across pickle round trips.
        for wildcard_sel, escaped_sel in (("*|item", r"\*|item"), ("[*|href]", r"[\*|href]")):
            wildcard = sv.compile(wildcard_sel, namespaces=bound)
            escaped = sv.compile(escaped_sel, namespaces=bound)
            self.assertNotEqual(wildcard, escaped)
            self.assertEqual(pickle.loads(pickle.dumps(escaped)), escaped)
            if util.LXML_PRESENT:
                self.assertEqual(
                    [el['id'] for el in pickle.loads(pickle.dumps(escaped)).select(self.soup(xml, 'xml'))],
                    ["1"]
                )

        # Older pickles without `universal_prefix` keep wildcard behavior for `*` prefixes.
        self.assertTrue(sv.ct.SelectorTag('item', '*').universal_prefix)
        self.assertFalse(sv.ct.SelectorTag('item', 'a').universal_prefix)
        self.assertTrue(sv.ct.SelectorAttribute('href', '*', None, None, False).universal_prefix)
        self.assertFalse(sv.ct.SelectorAttribute('href', 'a', None, None, False).universal_prefix)

    def test_attribute_namespace_wildcard(self):
        """Test that `*|attr` matches the attribute in any namespace or in none."""

        self.assert_selector(
            self.MARKUP_ATTR,
            '[*|href],[*|id="5"]',
            ['0', '1', '2', '3', '5'],
            namespaces={"xlink": "http://www.w3.org/1999/xlink"},
            flags=util.HTML5
        )

        self.assert_selector(
            self.wrap_xlink(self.MARKUP_ATTR),
            '[*|href],[*|id="5"]',
            ['0', '1', '2', '3', '5'],
            namespaces={"xlink": "http://www.w3.org/1999/xlink"},
            flags=util.XHTML
        )

    def test_attribute_namespace_wildcard_several(self):
        """Test that `*|attr` with a value matches if any of the attributes with that local name do, in any order."""

        markup = """
        <svg>
        <a id="1" href="bar" xlink:href="foo"></a>
        <a id="2" xlink:href="foo" href="bar"></a>
        <a id="3" href="bar"></a>
        <a id="4"></a>
        </svg>
        """

        xml = """
        <root xmlns:x="http://example.com/x">
        <e id="1" href="bar" x:href="foo"/>
        <e id="2" x:href="foo" href="bar"/>
        <e id="3" href="bar"/>
        <e id="4"/>
        </root>
        """

        for selector, expected in (
            ('[*|href="foo"]', ['1', '2']),
            ('[*|href="bar"]', ['1', '2', '3']),
            ('[*|href$=o]', ['1', '2']),
            ('[*|href="FOO" i]', ['1', '2']),
            ('[id][*|href!=foo]', ['3', '4']),
            ('[id]:not([*|href="foo"])', ['3', '4']),
            ('[id][*|href!=bar]', ['4'])
        ):
            self.assert_selector(markup, selector, expected, flags=util.HTML5)
            self.assert_selector(xml, selector, expected, flags=util.XML)

    def test_attribute_namespace_escapes(self):
        """Test attribute namespace escapes."""

        self.assert_selector(
            self.MARKUP_ATTR,
            '[xlink\\:href*=forw]',
            ['2'],
            namespaces={"xlink": "http://www.w3.org/1999/xlink"},
            flags=util.HTML5
        )

        self.assert_selector(
            self.MARKUP_ATTR,
            '[\\:href]',
            ['4'],
            namespaces={"xlink": "http://www.w3.org/1999/xlink"},
            flags=util.HTML5
        )

    def test_invalid_namespace_attribute(self):
        """Test invalid namespace attributes."""

        self.assert_selector(
            self.MARKUP_ATTR,
            '[xlink\\:nomatch*=forw]',
            [],
            namespaces={"xlink": "http://www.w3.org/1999/xlink"},
            flags=util.HTML5
        )

        self.assert_selector(
            self.MARKUP_ATTR,
            '[bad|href*=forw]',
            [],
            namespaces={"xlink": "http://www.w3.org/1999/xlink"},
            flags=util.HTML5
        )

    def test_attribute_namespace_xhtml(self):
        """Test attribute namespace in XHTML."""

        self.assert_selector(
            self.wrap_xlink(self.MARKUP_ATTR, True),
            '[xlink|href*=forw],[xlink|href="images/sprites.svg#icon-redo"]',
            ['1', '2'],
            namespaces={"xlink": "http://www.w3.org/1999/xlink"},
            flags=util.XHTML
        )

    def test_attribute_namespace_xml(self):
        """Test attribute namespace in XML."""

        self.assert_selector(
            self.wrap_xlink(self.MARKUP_ATTR),
            '[xlink|href*=forw],[xlink|href="images/sprites.svg#icon-redo"]',
            ['1', '2'],
            namespaces={"xlink": "http://www.w3.org/1999/xlink"},
            flags=util.XHTML
        )

    @util.requires_html5lib
    def test_non_html_root(self):
        """Test that the namespaces a parser provides are used when the root is not an HTML element."""

        namespaces = {
            "svg": "http://www.w3.org/2000/svg",
            "html": "http://www.w3.org/1999/xhtml",
            "xlink": "http://www.w3.org/1999/xlink"
        }
        markup = """
        <svg id="1" xmlns:xlink="http://www.w3.org/1999/xlink">
        <a id="2" xlink:href="target"></a>
        <foreignObject id="3"><a id="4" href="target"></a></foreignObject>
        </svg>
        """
        svg = self.soup(markup, 'html5lib').svg.extract()

        for selector, expected in (('svg|a', ['2']), ('html|a', ['4']), ('[xlink|href]', ['2'])):
            self.assertEqual([el['id'] for el in sv.select(selector, svg, namespaces=namespaces)], expected)

    def test_non_html_root_no_namespaces(self):
        """Test that everything is treated as HTML when a parser does not provide namespaces."""

        namespaces = {"svg": "http://www.w3.org/2000/svg", "html": "http://www.w3.org/1999/xhtml"}
        markup = """<svg id="1"><a id="2"></a><foreignObject id="3"><a id="4"></a></foreignObject></svg>"""

        for parser in util.available_parsers('html.parser', 'lxml'):
            svg = self.soup(markup, parser).svg.extract()
            self.assertEqual(sv.select('svg|a', svg, namespaces=namespaces), [])
            self.assertEqual([el['id'] for el in sv.select('html|a', svg, namespaces=namespaces)], ['2', '4'])

    def test_added_elements(self):
        """Test that elements added without a namespace, such as with `new_tag()`, are HTML in an HTML document."""

        for parser in util.available_parsers('html.parser', 'lxml', 'html5lib'):
            soup = self.soup('<ul><li id="1"></li></ul><svg id="2"><a id="3"></a></svg>', parser)
            item = soup.new_tag('li', attrs={'id': '4'})
            item.append(soup.new_tag('a', attrs={'id': '5', 'href': 'target'}))
            item.append(soup.new_tag('input', attrs={'id': '6', 'type': 'CheckBox', 'checked': '', 'dir': 'rtl'}))
            soup.ul.append(item)

            for selector, expected in (
                ('li:last-of-type', ['4']),
                ('li:nth-of-type(2)', ['4']),
                ('LI > A', ['5']),
                (':link', ['5']),
                ('input[type=checkbox]', ['6']),
                (':checked', ['6']),
                (':dir(rtl)', ['6']),
                ('html|input', ['6']),
                ('|input', [])
            ):
                with self.subTest(parser=parser, selector=selector):
                    elements = sv.select(selector, soup, namespaces={'html': 'http://www.w3.org/1999/xhtml'})
                    self.assertEqual([el['id'] for el in elements], expected)

    @util.requires_lxml
    def test_added_elements_xml(self):
        """Test that elements added without a namespace have none in an XML document."""

        soup = self.soup('<html xmlns="http://www.w3.org/1999/xhtml"><body></body></html>', 'xml')
        soup.body.append(soup.new_tag('a', attrs={'id': '1', 'href': 'target'}))

        self.assertEqual(sv.select(':link', soup), [])
        self.assertEqual([el['id'] for el in sv.select('|a', soup)], ['1'])
