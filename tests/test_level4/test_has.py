"""Test has selectors."""
from .. import util
import soupsieve as sv
from soupsieve import SelectorSyntaxError, NOSTRICT


class TestHas(util.TestCase):
    """Test has selectors."""

    MARKUP = """
    <div id="0" class="aaaa">
        <p id="1" class="bbbb"></p>
        <p id="2" class="cccc"></p>
        <p id="3" class="dddd"></p>
        <div id="4" class="eeee">
        <div id="5" class="ffff">
        <div id="6" class="gggg">
            <p id="7" class="hhhh"></p>
            <p id="8" class="iiii zzzz"></p>
            <p id="9" class="jjjj"></p>
            <div id="10" class="kkkk">
                <p id="11" class="llll zzzz"></p>
            </div>
        </div>
        </div>
        </div>
    </div>
    """

    MARKUP2 = """
    <div id="0" class="aaaa">
        <p id="1" class="bbbb"></p>
    </div>
    <div id="2" class="cccc">
        <p id="3" class="dddd"></p>
    </div>
    <div id="4" class="eeee">
        <p id="5" class="ffff"></p>
    </div>
    <div id="6" class="gggg">
        <p id="7" class="hhhh"></p>
    </div>
    <div id="8" class="iiii">
        <p id="9" class="jjjj"></p>
        <span id="10"></span>
    </div>
    """

    def test_has_descendant(self):
        """Test has descendant."""

        self.assert_selector(
            self.MARKUP,
            'div:not(.aaaa):has(.kkkk > p.llll)',
            ['4', '5', '6'],
            flags=util.HTML | util.NOCACHE,
            options=NOSTRICT
        )

    def test_has_next_sibling(self):
        """Test has next sibling."""

        self.assert_selector(
            self.MARKUP,
            'p:has(+ .dddd:has(+ div .jjjj))',
            ['2'],
            flags=util.HTML | util.NOCACHE,
            options=NOSTRICT
        )

    def test_has_subsequent_sibling(self):
        """Test has subsequent sibling."""

        self.assert_selector(
            self.MARKUP,
            'p:has(~ .jjjj)',
            ['7', '8'],
            flags=util.HTML | util.NOCACHE
        )

    def test_has_child(self):
        """Test has2."""

        self.assert_selector(
            self.MARKUP2,
            'div:has(> .bbbb)',
            ['0'],
            flags=util.HTML | util.NOCACHE
        )

    def test_has_case(self):
        """Test has case insensitive."""

        self.assert_selector(
            self.MARKUP,
            'div:NOT(.aaaa):HAS(.kkkk > p.llll)',
            ['4', '5', '6'],
            flags=util.HTML | util.NOCACHE,
            options=NOSTRICT
        )

    def test_has_mixed(self):
        """Test has mixed."""

        self.assert_selector(
            self.MARKUP2,
            'div:has(> .bbbb, .ffff, .jjjj)',
            ['0', '4', '8'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            self.MARKUP2,
            'div:has(.ffff, > .bbbb, .jjjj)',
            ['0', '4', '8'],
            flags=util.HTML | util.NOCACHE
        )

    def test_has_nested_pseudo(self):
        """Test has with nested pseudo."""

        self.assert_selector(
            self.MARKUP2,
            'div:has(> :not(.bbbb, .ffff, .jjjj))',
            ['2', '6', '8'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            self.MARKUP2,
            'div:not(:has(> .bbbb, .ffff, .jjjj))',
            ['2', '6'],
            flags=util.HTML | util.NOCACHE
        )

    def test_has_no_match(self):
        """Test has with a non-matching selector."""

        self.assert_selector(
            self.MARKUP2,
            'div:has(:paused)',
            [],
            flags=util.HTML | util.NOCACHE
        )

    def test_many_siblings(self):
        """Test many siblings case."""

        import soupsieve as sv
        from bs4 import BeautifulSoup

        selector = "div:has(a ~ b)"
        for n in (1000, 2000, 4000, 8000):
            html = "<div>" + ("<a></a>" * n) + "</div>"
            soup = BeautifulSoup(html, "html.parser")
            self.assertEqual(len(sv.select(selector, soup, flags=sv.NOSTRICT)), 0)

    def test_many_siblings_late_match(self):
        """Test many siblings case where the matching sibling is in the middle."""

        import soupsieve as sv
        from bs4 import BeautifulSoup

        selector = "a:has(~ b)"
        for n in (1000, 2000, 4000, 8000):
            html = "<div>" + ("<a></a> " * n) + "<b></b> " + ("<a></a> " * n) + "</div>"
            soup = BeautifulSoup(html, "html.parser")
            self.assertEqual(len(sv.select(selector, soup)), n)

    def test_shared_descendants(self):
        """Test that the result for a descendant does not leak into elements that have other descendants."""

        markup = """
        <section id="1">
          <div id="2"><p id="3"><span id="4"></span></p></div>
          <p id="5"></p>
        </section>
        <div id="6"><p id="7"><span id="8"></span></p></div>
        <div id="9"><section id="10"><p id="11"><span id="12"></span></p></section></div>
        """

        self.assert_selector(markup, "div:has(span)", ["2", "6", "9"], flags=util.HTML | util.NOCACHE)
        self.assert_selector(markup, "section:has(div)", ["1"], flags=util.HTML | util.NOCACHE)
        self.assert_selector(markup, "section:has(p)", ["1", "10"], flags=util.HTML | util.NOCACHE)
        self.assert_selector(markup, "div:has(div)", [], flags=util.HTML | util.NOCACHE)
        self.assert_selector(markup, ":has(> p)", ["1", "2", "6", "10"], flags=util.HTML | util.NOCACHE)
        self.assert_selector(markup, "div :not(:has(span))", ["4", "8", "12"], flags=util.HTML | util.NOCACHE)
        self.assert_selector(
            markup, "div:has(span), p:has(span)", ["2", "3", "6", "7", "9", "11"], flags=util.HTML | util.NOCACHE
        )
        self.assert_selector(markup, "div:has(span):has(+ p)", ["2"], flags=util.HTML | util.NOCACHE)

    def test_many_nested_has(self):
        """Test that `:has()` searches each descendant once in a deeply nested document."""

        import soupsieve as sv
        from bs4 import BeautifulSoup
        from unittest import mock

        n = 32
        match = sv.css_match.CSSMatch._match_selectors
        for markup, selector, matches in (
            ("<div>" * n, "div:has(p)", 0),
            ("<div>" * n + "<span></span>", "div:has(span)", n),
            ("<div>" * n, "div:not(:has(p))", n)
        ):
            soup = BeautifulSoup(markup, "html.parser")
            with mock.patch.object(
                sv.css_match.CSSMatch, "_match_selectors", autospec=True, side_effect=match
            ) as patched:
                self.assertEqual(len(sv.select(selector, soup)), matches)
            self.assertLessEqual(patched.call_count, 5 * n)

    def test_has_sibling_nth_of_s(self):
        """Test `nth` selectors inside `:has()` with a subsequent-sibling combinator."""

        markup = """
        <div>
        <p id="0" class="x"></p>
        <p id="1"></p>
        <p id="2" class="x"></p>
        <span id="3" class="x"></span>
        <p id="4"></p>
        <p id="5" class="x"></p>
        <p id="6"></p>
        </div>
        """

        self.assert_selector(
            markup,
            "p:has(~ :nth-child(2n of .x))",
            ['0', '1', '2', '4'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            ":nth-child(odd of :has(~ :nth-child(n of p.x)))",
            ['0', '2', '4'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "p:not(:has(~ :nth-last-child(-n+2 of .x)))",
            ['5', '6'],
            flags=util.HTML | util.NOCACHE
        )

    def test_has_sibling_nth_of_s_evaluates_siblings_once(self):
        """
        Test that `nth` selectors inside `:has()` with a subsequent-sibling combinator evaluate each sibling once.

        The `:has()` search restarts at the next sibling of each element it is evaluated on, so the `nth` selector
        is looked up out of document order. The `nth` cache must handle that, or the work is quadratic in the number
        of siblings.

        Only the cached path is tested as matching without the cache is expected to be slow here.
        """

        import soupsieve as sv
        from bs4 import BeautifulSoup
        from unittest import mock

        n = 50
        soup = BeautifulSoup('<div>' + '<p></p>' * n + '</div>', 'html.parser')
        match = sv.css_match.CSSMatch._match_selectors
        for selector, matches in (
            ('p:has(~ :nth-child(n of p.x))', 0),
            ('p:not(:has(~ :nth-child(n of p.x)))', n),
            (':nth-child(n of :has(~ :nth-child(n of p.x)))', 0)
        ):
            with mock.patch.object(
                sv.css_match.CSSMatch, '_match_selectors', autospec=True, side_effect=match
            ) as patched:
                self.assertEqual(len(sv.select(selector, soup)), matches, selector)
            self.assertLessEqual(patched.call_count, 6 * n, selector)

    def test_complex_has(self):
        """Test that complex selectors are allowed without `NOSTRICT`."""

        markup = '<div id="1"><p id="2"><a id="3"></a></p><span id="4"></span></div>'
        soup = self.soup(markup, 'html.parser')

        for selector, expected in (
            ('div:has(p a)', ['1']),
            ('div:has(> p > a)', ['1']),
            ('div:has(p ~ span)', ['1']),
            ('div:has(> p + span)', ['1']),
            ('div:has(a p)', []),
            # The whole selector is relative to the anchor, so `div` can't be the anchor itself.
            ('div:has(div a)', [])
        ):
            with self.subTest(selector=selector):
                self.assertEqual([el['id'] for el in sv.select(selector, soup)], expected)

        for selector in (':has(a >)', ':has(a ~ , b)', ':has(a > > b)'):
            with self.subTest(selector=selector):
                with self.assertRaises(SelectorSyntaxError):
                    sv.compile(selector)

    def test_complex_has_is_linear(self):
        """
        Test that complex selectors in `:has()` don't repeat work as a document grows.

        These are the shapes behind earlier security advisories about quadratic matching.
        """

        from bs4 import BeautifulSoup
        from unittest import mock

        match = sv.css_match.CSSMatch._match_selectors

        def count(markup, selector):
            soup = BeautifulSoup(markup, 'html.parser')
            with mock.patch.object(
                sv.css_match.CSSMatch, '_match_selectors', autospec=True, side_effect=match
            ) as patched:
                sv.select(selector, soup)
            return patched.call_count

        def deep(n):
            return '<div>' * n

        def wide(n):
            return '<div>' + '<a></a>' * n + '</div>'

        def items(n):
            return '<ul>' + '<li></li>' * n + '</ul>'

        for make, selector in (
            (wide, 'div:has(a ~ b)'),
            (wide, 'div:has(a ~ a ~ b)'),
            (wide, 'div:has(> a ~ b)'),
            (wide, 'div:has(> a b) > a'),
            (deep, 'div:has(div p)'),
            (deep, 'div:has(> div p)'),
            (deep, 'div:has(div > p)'),
            (deep, 'div:has(div p) div'),
            (items, ':nth-child(n of :has(~ li ~ p))'),
            (items, ':nth-last-child(n of :has(+ li:nth-last-child(n) ~ p))')
        ):
            with self.subTest(selector=selector):
                self.assertLessEqual(count(make(128), selector), 2 * count(make(64), selector) + 10)

    def test_has_empty(self):
        """Test has with empty slot due to no selectors."""

        self.assert_raises('div:has()', SelectorSyntaxError)
        self.assert_raises('div:has(,a)', SelectorSyntaxError)
        self.assert_raises('div:has(a,)', SelectorSyntaxError)
        self.assert_raises('div:has(a,,a)', SelectorSyntaxError)

    def test_invalid_incomplete_has(self):
        """Test `:has()` fails with just a combinator."""

        self.assert_raises(':has(>)', SelectorSyntaxError)

    def test_invalid_has_double_combinator(self):
        """Test `:has()` fails with consecutive combinators."""

        self.assert_raises(':has(>> has a)', SelectorSyntaxError)
        self.assert_raises(':has(> has, >> a)', SelectorSyntaxError)
        self.assert_raises(':has(> has >> a)', SelectorSyntaxError)

    def test_invalid_has_trailing_combinator(self):
        """Test `:has()` fails with trailing combinator."""

        self.assert_raises(':has(> has >)', SelectorSyntaxError)

    def test_nested_has(self):
        """Test `:has()` being nested under `:has()`."""

        from bs4 import BeautifulSoup

        text = """
        <div>
        <!-- These are animals -->
        <p class="a">Cat</p>
        <p class="b">Dog</p>
        <p class="c">Mouse</p>
        </div>
        """
        soup = BeautifulSoup(text, 'html.parser')

        with self.assertRaises(SelectorSyntaxError):
            soup.select_one('div:has(> p:has(+ .b))')

        tag = soup.select_one('div:has(> p:has(+ .b))', flags=NOSTRICT)
        self.assertEqual(tag.name, 'div')

    def test_only_later_siblings_valid(self):
        """Test that earlier siblings do not count."""

        self.assert_selector(
            '<div id="1"><a id="2"></a><b id="3"></b><c id="4"></c></div>',
            "div > :has(~ b)",
            ['2'],
            flags=util.HTML
        )

    def test_only_later_siblings_valid_preceding(self):
        """Test that the sibling immediately before the match is not excluded."""

        self.assert_selector(
            '<div id="0"><x id="1"></x><a id="2"></a><b id="3"></b><c id="4"></c></div>',
            "div > :has(~ b)",
            ['1', '2'],
            flags=util.HTML
        )

    def test_only_later_siblings_valid_multiple(self):
        """Test general sibling matching with multiple candidate siblings."""

        self.assert_selector(
            '<div><a id="1"></a><b id="2"></b><a id="3"></a><b id="4"></b><a id="5"></a></div>',
            "div > :has(~ b)",
            ['1', '2', '3'],
            flags=util.HTML
        )

    def test_nested_has_invalid(self):
        """Test that `:has()` nested at any depth is invalid where nothing forgives it."""

        for selector in (
            ':has(:has(a))',
            ':has(:not(:has(a)))',
            ':has(:not(:not(:has(a))))',
            ':has(:nth-child(1 of :has(a)))',
            ':has(:nth-child(1 of :not(:has(a))))',
            ':has(a, :has(b))',
            ':has(:has(a), b)',
            ':not(:has(:not(:has(a))))',
            ':has(:is(:has(a)):has(b))',
            ':has(:is(:has(:has(a))):has(b))',
            ':has(:is(:has(a)) > :has(b))'
        ):
            with self.subTest(selector=selector):
                with self.assertRaises(SelectorSyntaxError):
                    sv.compile(selector)

    def test_nested_has_forgiven(self):
        """Test that `:is()` and `:where()` only drop the selector with a nested `:has()`."""

        markup = '<div id="1"><p id="2"><a id="3"></a></p><span id="4"></span></div><div id="5"></div>'

        for selector, expected in (
            ('div:has(:is(:has(a)))', []),
            ('div:has(:where(:has(a)))', []),
            ('div:has(:is(:has(a), span))', ['1']),
            ('div:has(:is(span, :has(a)))', ['1']),
            ('div:has(:is(p:has(a), span))', ['1']),
            ('div:has(:not(:is(:has(a))))', ['1']),
            ('div:has(:is(:not(:has(a)), span))', ['1']),
            ('div:has(:is(:not(:has(a))))', []),
            ('div:has(:is(:nth-child(1 of :has(a))))', []),
            ('div:has(:is(:is(:has(a), span)))', ['1']),
            ('div:is(:has(:has(a)), [id="5"])', ['5']),
            ('div:has(a):is(:has(span))', ['1'])
        ):
            with self.subTest(selector=selector):
                self.assertEqual([el['id'] for el in sv.select(selector, self.soup(markup, 'html.parser'))], expected)

    def test_nested_has_custom(self):
        """Test a custom selector that uses `:has()` inside `:has()`."""

        custom = {':--parent': ':has(a)', ':--wrapped': ':is(p:--parent, span)', ':--plain': 'a'}
        soup = self.soup('<div id="1"><p><a></a></p><span></span></div>', 'html.parser')

        for selector in ('div:has(:--parent)', 'div:has(:--wrapped)', 'div:has(:not(:--parent))'):
            with self.subTest(selector=selector):
                with self.assertRaises(SelectorSyntaxError):
                    sv.compile(selector, custom=custom)

        for selector, expected in (
            ('div:has(:--plain)', ['1']),
            ('div:has(:is(:--parent))', []),
            ('div:has(:is(:--parent, span))', ['1']),
            ('div:--parent', ['1'])
        ):
            with self.subTest(selector=selector):
                self.assertEqual([el['id'] for el in sv.select(selector, soup, custom=custom)], expected)
            with self.subTest(selector=selector, flags='NOSTRICT'):
                sv.compile(selector, custom=custom, flags=NOSTRICT)

    def test_nested_has_custom_search(self):
        """Test that `:has()` is found wherever it is in a custom selector."""

        custom = {':--empty': ':is()', ':--nth': ':nth-child(1 of :has(a))', ':--plain-nth': ':nth-child(1 of p)'}
        soup = self.soup('<div id="1"><p><a></a></p></div>', 'html.parser')

        # A forgiven empty selector has nothing to search.
        self.assertEqual(sv.select('div:has(:--empty)', soup, custom=custom), [])
        self.assertEqual([el['id'] for el in sv.select('div:has(:--plain-nth)', soup, custom=custom)], ['1'])
        with self.assertRaises(SelectorSyntaxError):
            sv.compile('div:has(:--nth)', custom=custom)

    def test_nested_has_nostrict(self):
        """Test that `NOSTRICT` still allows nesting."""

        soup = self.soup('<div id="1"><p><a></a></p></div>', 'html.parser')
        for selector in ('div:has(:has(a))', 'div:has(:is(:has(a)))'):
            with self.subTest(selector=selector):
                self.assertEqual([el['id'] for el in sv.select(selector, soup, flags=NOSTRICT)], ['1'])
