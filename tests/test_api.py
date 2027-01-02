"""Test Soup Sieve API."""
import soupsieve as sv
from . import util
import copy
import random
import pytest
import pickle
from unittest.mock import patch


class TestSoupSieve(util.TestCase):
    """Test Soup Sieve."""

    def test_ignore(self):
        """Test ignore."""

        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile('*:has(a)', ignore=[':has'])

    def test_ignore_compiled_pattern(self):
        """Test that `ignore` and `max_selectors` cannot be bypassed with a compiled pattern."""

        pattern = sv.compile('*:has(a)')
        with self.assertRaises(ValueError):
            sv.compile(pattern, ignore=[':has'])
        with self.assertRaises(ValueError):
            sv.compile(pattern, max_selectors=1)
        # Explicitly setting the limit is rejected, even if it happens to be the default.
        with self.assertRaises(ValueError):
            sv.compile(pattern, max_selectors=8192)
        # `None` is the same as not setting them.
        self.assertIs(sv.compile(pattern, ignore=None, max_selectors=None), pattern)

    def test_unknown_keyword_arguments(self):
        """Test that an unknown keyword argument is not silently ignored.

        A misspelled `ignore` or `max_selectors` used to be swallowed by `**kwargs`, so the
        restriction it was meant to set was bypassed without any error.
        """

        soup = self.soup('<div id="1"><p id="2"></p></div>', 'html.parser')
        calls = (
            lambda: sv.compile('div:has(p)', ignroe=[':has']),
            lambda: sv.select('div:has(p)', soup, max_selector=1),
            lambda: sv.select_one('div', soup, bogus=1),
            lambda: list(sv.iselect('div', soup, bogus=1)),
            lambda: sv.match('div', soup.div, bogus=1),
            lambda: sv.closest('div', soup.div, bogus=1),
            lambda: sv.filter('div', [soup.div], bogus=1)
        )
        for call in calls:
            with self.assertRaises(TypeError):
                call()

    def test_max_selectors_default(self):
        """Test that not setting `max_selectors` uses the default limit, and shares its cached pattern."""

        sv.purge()
        pattern = sv.compile('p, a')
        self.assertIs(sv.compile('p, a', max_selectors=None), pattern)
        self.assertIs(sv.compile('p, a', max_selectors=8192), pattern)

        with self.assertRaises(ValueError):
            sv.compile(','.join(['a'] * 8193), max_selectors=None)

    def test_ignore_escaped_and_cased_names(self):
        """Test that an ignored pseudo-class can't be used by writing its name with escapes or another case."""

        for ignore, selector in (
            ([':has'], '*:h\\61 s(a)'),
            ([':has'], '*:\\68 as(a)'),
            ([':has'], '*:HAS(a)'),
            ([':HAS'], '*:has(a)'),
            ([':has'], '*:/**/has(a)'),
            ([':has'], '*:/* a *//**/h\\61 s(a)'),
            ([':nth-child'], 'p:/**/nth-child(2)'),
            ([':root'], ':/**/root'),
            ([':has'], 'div:not(:h\\61 s(span))'),
            ([':lang'], ':l\\61 ng(en)'),
            ([':lang'], ':is(:LANG(en))'),
            ([':nth-child'], 'p:n\\74 h-child(2)'),
            ([':-soup-contains'], ':-soup-\\63 ontains(text)'),
            ([':l\\61 ng'], ':lang(en)')
        ):
            sv.purge()
            with self.assertRaises(sv.SelectorSyntaxError, msg=selector):
                sv.compile(selector, ignore=ignore)

    def test_ignore_names_with_a_null_or_a_non_ascii_letter(self):
        """Test that a name with a null or a non-ASCII letter is ignored as the parser reads the name."""

        # `:--Uberschrift` and `:--uberschrift`, with `U+00DC` and `U+00FC`.
        upper = ':--Überschrift'
        lower = ':--überschrift'
        custom = {upper: 'h1', lower: 'h2', ':--foo\x00bar': 'p'}

        for ignore, selector in (
            ([upper], upper),
            ([lower], lower),
            ([':--foo\x00bar'], ':--foo\x00bar'),
            ([':--foo�bar'], ':--foo\x00bar'),
            ([r':--foo\0 bar'], ':--foo\x00bar')
        ):
            sv.purge()
            with self.subTest(selector=selector), self.assertRaises(sv.SelectorSyntaxError):
                sv.compile(selector, custom=custom, ignore=ignore)

        # Only ASCII letters are lowered, so these are two different pseudo-classes.
        sv.purge()
        sv.compile(lower, custom=custom, ignore=[upper])
        sv.compile(upper, custom=custom, ignore=[lower])

    def test_names_agree(self):
        """Test that a name means the same as a custom selector name, an `ignore` name and in a selector."""

        names = (
            ':--foo', ':--FOO', r':--f\6f o', r':--\66 oo', ':--foo\x00', r':--foo\0 ', ':--foo�',
            ':--Über', ':--über', r':--\00dc ber', ':--x', r':\--x', r':-\-x'
        )
        for defined in names:
            for used in names:
                for ignored in names:
                    with self.subTest(defined=defined, used=used, ignored=ignored):
                        sv.purge()
                        same_def = sv.cp.normalize_name(defined) == sv.cp.normalize_name(used)
                        same_ign = sv.cp.normalize_name(ignored) == sv.cp.normalize_name(used)
                        try:
                            custom = sv.CustomSelectors({defined: 'p'})
                        except sv.SelectorSyntaxError:
                            continue
                        try:
                            sv.compile(used, custom=custom, ignore=[ignored])
                        except sv.SelectorSyntaxError:
                            # Blocked when it is ignored, otherwise undefined or not a custom name.
                            self.assertTrue(same_ign or not same_def)
                        else:
                            self.assertTrue(same_def and not same_ign)

    def test_ignore_invalid_names(self):
        """Test that a name in `ignore` that could never match a pseudo-class is refused."""

        for name in ('has', ':has()', ':has(', ' :has', ':has ', '::before', ':', ''):
            sv.purge()
            with self.subTest(name=name), self.assertRaises(ValueError):
                sv.compile('div:has(p)', ignore=[name])
            with self.subTest(name=name), self.assertRaises(ValueError):
                sv.CustomSelectors({':--a': 'p'}, ignore=[name])

        for name in (None, 3, b':has'):
            sv.purge()
            with self.subTest(name=name), self.assertRaises(TypeError):
                sv.compile('div:has(p)', ignore=[name])  # type: ignore[list-item]

    def test_ignore_aliases(self):
        """Test that an alias of a pseudo-class must be ignored separately."""

        sv.purge()
        with self.assertWarns(FutureWarning):
            sv.compile(':contains(text)', ignore=[':-soup-contains'])
        sv.compile(':matches(p)', ignore=[':is'])
        for selector in (':contains(text)', ':-soup-contains(text)'):
            with self.assertRaises(sv.SelectorSyntaxError, msg=selector):
                sv.compile(selector, ignore=[':-soup-contains', ':contains'])

    def test_select(self):
        """Test select."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        ids = [el.attrs['id'] for el in sv.select('span[id]', soup)]

        self.assertEqual(sorted(['5', 'some-id']), sorted(ids))

    def test_select_order(self):
        """Test select order."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        ids = [el.attrs['id'] for el in sv.select('[id]', soup.body)]

        self.assertEqual(['1', '2', '3', '4', '5', 'some-id', '6'], ids)

    def test_select_limit(self):
        """Test select limit."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')

        ids = [el.attrs['id'] for el in sv.select('span[id]', soup, limit=1)]

        self.assertEqual(sorted(['5']), sorted(ids))

    def test_select_one(self):
        """Test select one."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        self.assertEqual(
            sv.select('span[id]', soup, limit=1)[0].attrs['id'],
            sv.select_one('span[id]', soup).attrs['id']
        )

    def test_select_one_none(self):
        """Test select one returns none for no match."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        self.assertEqual(None, sv.select_one('h1', soup))

    def test_iselect(self):
        """Test select iterator."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')

        ids = [el.attrs['id'] for el in sv.iselect('span[id]', soup)]

        self.assertEqual(sorted(['5', 'some-id']), sorted(ids))

    def test_iselect_order(self):
        """Test select iterator order."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        ids = [el.attrs['id'] for el in sv.iselect('[id]', soup)]

        self.assertEqual(['1', '2', '3', '4', '5', 'some-id', '6'], ids)

    def test_match(self):
        """Test matching."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        nodes = sv.select('span[id]', soup)
        self.assertTrue(sv.match('span#\\35', nodes[0]))
        self.assertFalse(sv.match('span#\\35', nodes[1]))

    def test_filter_tag(self):
        """Test filter tag."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        nodes = sv.filter('pre#\\36', soup.html.body)
        self.assertEqual(len(nodes), 1)
        self.assertEqual(nodes[0].attrs['id'], '6')

    def test_filter_tag_order(self):
        """Test filter tag order."""

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        ids = [tag['id'] for tag in sv.filter('[id]', soup.html.body.p)]
        self.assertEqual(['2', '3'], ids)

    def test_filter_list(self):
        """
        Test filter list.

        Even if a list is created from the content of a tag, as long as the
        content is document nodes, filter will still handle it.  It doesn't have
        to be just tags.
        """

        markup = """
        <!-- before header -->
        <html>
        <head>
        </head>
        <body>
        <!-- comment -->
        <p id="1"><code id="2"></code><img id="3" src="./image.png"/></p>
        <pre id="4"></pre>
        <p><span id="5" class="some-class"></span><span id="some-id"></span></p>
        <pre id="6" class='ignore'>
            <!-- don't ignore -->
        </pre>
        </body>
        </html>
        """

        soup = self.soup(markup, 'html.parser')
        nodes = sv.filter('pre#\\36', list(soup.html.body.children))
        self.assertEqual(len(nodes), 1)
        self.assertEqual(nodes[0].attrs['id'], '6')

    def test_filter_list_mixed(self):
        """Test filtering a list of tags from different documents, detached tags, and the contents of a `template`."""

        soup1 = self.soup(
            '<div id="1" lang="en"><p id="2">ab</p><template><p id="3">ab</p></template></div>', 'html.parser'
        )
        soup2 = self.soup('<div id="4" lang="fr"><p id="5">ab</p></div><p id="6">cd</p>', 'html.parser')
        detached = self.soup('<p id="7">ab</p>', 'html.parser').p.extract()
        nodes = [
            soup2.find(id='5'), soup1, detached, soup1.find(id='2'), soup2.find(id='6'), soup1.template.p,
            soup1.div, soup1.find(id='2').string, soup2.div
        ]

        self.assertEqual([n['id'] for n in sv.filter('p:-soup-contains(ab)', nodes)], ['5', '7', '2', '3'])
        self.assertEqual([n['id'] for n in sv.filter(':lang(en)', nodes)], ['2', '1'])
        self.assertEqual([n['id'] for n in sv.filter(':has(> p)', nodes)], ['1', '4'])
        # Each top level element of a fragment is a root, and so is a detached tag.
        self.assertEqual([n['id'] for n in sv.filter(':root', nodes)], ['7', '1'])
        # Each tag is its own scope.
        self.assertEqual([n['id'] for n in sv.filter(':scope', nodes)], ['5', '7', '2', '6', '3', '1', '4'])
        self.assertEqual([n['id'] for n in sv.filter('div:has(:scope)', nodes)], [])

    def test_filter_list_shares_matcher(self):
        """Test that the tags of a list that are in the same document share one matcher and its caches."""

        from bs4 import BeautifulSoup
        n = 32
        soup = BeautifulSoup('<ul>' + '<li>x' * n, 'html.parser')
        other = BeautifulSoup('<ul>' + '<li>x' * n, 'html.parser')
        nodes = soup.find_all(True) + other.find_all(True)
        init = sv.css_match.CSSMatch.__init__
        for selector, matches, matchers in (
            ('li:-soup-contains(x)', 2 * n, 2),
            (':has(li)', 2 * (n - 1) + 2, 2),
            (':scope', 2 * (n + 1), 2 * (n + 1))
        ):
            with patch.object(sv.css_match.CSSMatch, '__init__', autospec=True, side_effect=init) as patched:
                self.assertEqual(len(sv.filter(selector, nodes)), matches)
            self.assertEqual(patched.call_count, matchers)

    def test_filter_list_top_level_shares_matcher(self):
        """Test that the top level elements of a fragment, which are siblings, share one matcher and its caches."""

        from bs4 import BeautifulSoup
        n = 32
        soup = BeautifulSoup('<div><p>x</p></div>' * n, 'html.parser')
        detached = BeautifulSoup('<div><p>x</p></div>', 'html.parser').div.extract()
        nodes = soup.find_all(True) + detached.find_all(True) + [detached]
        init = sv.css_match.CSSMatch.__init__
        # The last or first `div` of the fragment, every `p`, and the detached `div` and its `p`.
        for selector, matches in (
            (':nth-child(2n)', n // 2),
            (':nth-last-child(1)', n + 3),
            (':first-of-type', n + 3),
            ('div:nth-of-type(n+3)', n - 2),
            (':nth-child(n of p)', n + 1),
            (':root', 1),
        ):
            with patch.object(sv.css_match.CSSMatch, '__init__', autospec=True, side_effect=init) as patched:
                self.assertEqual(len(sv.filter(selector, nodes)), matches, selector)
            # One for the fragment, and one for the detached tree.
            self.assertEqual(patched.call_count, 2, selector)
            self.assertEqual(
                sv.filter(selector, nodes), [node for node in nodes if sv.match(selector, node)], selector
            )

    def test_filter_list_top_level_linear(self):
        """Test that filtering the tags of a fragment with many top level elements counts each sibling once."""

        from bs4 import BeautifulSoup
        n = 200
        soup = BeautifulSoup('<div><p>x</p></div>' * n, 'html.parser')
        nodes = soup.find_all(True)
        candidate = sv.css_match.CSSMatch.match_nth_candidate
        for selector in (':nth-child(2n)', ':nth-last-child(n)', ':first-of-type', ':nth-of-type(n)'):
            expected = sv.select(selector, soup)
            with patch.object(
                sv.css_match.CSSMatch, 'match_nth_candidate', autospec=True, side_effect=candidate
            ) as patched:
                self.assertEqual(sv.filter(selector, nodes), expected, selector)
            # Each of the `2n` elements is counted among its siblings once.
            self.assertLessEqual(patched.call_count, 2 * n, selector)

    def test_document_strings_not_retained(self):
        """Test that names and values from a document are not held by a cache after the document is released."""

        from bs4 import BeautifulSoup
        import gc

        size = 64 * 1024
        count = 8
        cases = (
            (':dir(ltr)', '<div dir="{}">x</div>'),
            (':placeholder-shown', '<input type="{}" placeholder="x">'),
            (':read-write', '<div contenteditable="{}">x</div>'),
            (':lang(en)', '<html><head><meta http-equiv="{}" content="en"></head><body><p>x</p></body></html>'),
            ('div', '<{0}>x</{0}><div>x</div>'),
            ('[data-x]', '<div {}="x" data-x>x</div>'),
        )
        def run(pattern: sv.SoupSieve, markup: str, value: str) -> None:
            soup = BeautifulSoup(markup.format(value), 'html.parser')
            pattern.select(soup)
            pattern.filter(soup)
            [pattern.match(el) for el in soup.find_all(True)]

        for case, (selector, markup) in enumerate(cases):
            pattern = sv.compile(selector)
            # Values distinct across all cases, with uppercase letters, which are lowered for comparison.
            values = [f'X{case}x{i:06d}' for i in range(count + 1)]
            # Run once before measuring, so memory that is only allocated the first time, such as by coverage, is
            # not counted.
            run(pattern, markup, values.pop().ljust(size, 'A'))
            gc.collect()
            with util.TracedMemory() as memory:
                for value in values:
                    run(pattern, markup, value.ljust(size, 'A'))
                gc.collect()
            # A cache shared by every call would hold one or two copies of each value.
            self.assertLess(memory.current, size, selector)

    def test_util_lower_not_cached(self):
        """Test that `util.lower()`, kept for code outside Soup Sieve, lowers ASCII letters only and holds nothing."""

        self.assertEqual(sv.util.lower('DIV-É'), 'div-É')
        self.assertFalse(hasattr(sv.util.lower, 'cache_info'))
        size = 64 * 1024
        with util.TracedMemory() as memory:
            for i in range(8):
                sv.util.lower(f'X{i:06d}'.ljust(size, 'A'))
        self.assertLess(memory.current, size)

    def test_keyword_limit(self):
        """Test that values only compared to keywords are lowered up to the longest keyword, and not past it."""

        self.assertEqual(sv.util.ascii_lower('Content-Language', 16), 'content-language')
        value = 'X' * 17
        self.assertIs(sv.util.ascii_lower(value, 16), value)
        self.assertEqual(sv.util.ascii_lower(value), 'x' * 17)

        keywords = (
            *sv.css_match.DIR_MAP, *sv.css_match.NON_AUTO_DIR_INPUT_TYPES, 'plaintext-only', 'content-language'
        )
        self.assertGreaterEqual(sv.css_match.KEYWORD_LIMIT, max(len(k) for k in keywords))

        # A keyword as long as the limit still matches without case sensitivity, and a longer value is invalid.
        long = 'RTL' + ' ' * 64
        markup = f"""
        <html><head><meta http-equiv="Content-Language" content="en"></head>
        <body>
        <div id="0" dir="{long}">x</div>
        <div id="1" contenteditable="TRUE{' ' * 64}">x</div>
        <input id="2" type="DATETIME-LOCAL" dir="auto" value="שלום">
        <input id="3" type="TEXT{' ' * 64}" dir="auto" value="שלום">
        </body></html>
        """
        self.assert_selector(markup, 'p, div:lang(en)', ['0', '1'], flags=util.HTML)
        self.assert_selector(markup, 'div:dir(ltr)', ['0', '1'], flags=util.HTML)
        self.assert_selector(markup, 'div:read-write', [], flags=util.HTML)
        self.assert_selector(markup, 'input:dir(ltr)', ['2'], flags=util.HTML)
        self.assert_selector(markup, 'input:dir(rtl)', ['3'], flags=util.HTML)

    def test_long_values_not_copied(self):
        """
        Test that long values only compared to keywords are not copied, so their size does not add to the cost.

        Each case matches only the element `#t`, while the long value is on another element that is checked on the
        way, such as an ancestor or another control of a form. Attribute selectors, such as `[type=submit]`, are not
        covered: a case insensitive value is lowered whole to be matched against its pattern, but only for the element
        being matched, so once for each element.
        """

        from bs4 import BeautifulSoup

        size = 256 * 1024
        long = 'X' * size
        cases = (
            (':dir(ltr)', f'<div dir="{long}"><div><p id="t">x</p></div></div>'),
            (':dir(ltr)', f'<div id="t" dir="auto"><span dir="{long}">x</span></div>'),
            (':dir(ltr)', f'<input id="t" type="{long}" dir="auto" value="x">'),
            (':read-write', f'<div contenteditable="true"><div contenteditable="{long}"><p id="t">x</p></div></div>'),
            (
                ':lang(en)',
                f'<html><head><meta http-equiv="{long}" content="fr"><meta http-equiv="content-language" content="en">'
                '</head><body><p id="t">x</p></body></html>'
            ),
            (':default', f'<form><input type="{long}"><button id="t">x</button></form>'),
            (
                ':checked',
                f'<form><input type="{long}" name="a" checked><input id="t" type="radio" name="a" checked></form>'
            ),
        )
        for selector, markup in cases:
            soup = BeautifulSoup(markup, 'html.parser')
            target = soup.find(id='t')
            pattern = sv.compile(selector, flags=sv.NOCACHE)
            # Also a run before measuring, so memory that is only allocated the first time is not counted.
            self.assertTrue(pattern.match(target), selector)
            with util.TracedMemory() as memory:
                pattern.match(target)
            # Lowering the value would copy it at least once.
            self.assertLess(memory.peak, size, selector)

    def test_lowercase_names_not_copied(self):
        """Test that names that are already lowercase, as HTML parsers make them, are cached without a copy."""

        from bs4 import BeautifulSoup
        import gc

        soup = BeautifulSoup('<div></div>', 'html.parser')
        matcher = sv.css_match.CSSMatch(sv.compile('div').selectors, soup, None, 0)
        name = 'my-element'
        self.assertIs(matcher.lower(name), name)
        self.assertIs(matcher.lower(name), name)
        upper = 'My-Element'
        self.assertEqual(matcher.lower(upper), 'my-element')
        self.assertIsNot(matcher.lower(upper), upper)

        # Many large distinct names, all lowercase after parsing, would each be copied during the call otherwise.
        size = 32 * 1024
        names = [f'x{i:04d}'.ljust(size, 'A') for i in range(64)]
        soup = BeautifulSoup(''.join(f'<{n}></{n}>' for n in names) + '<div></div>', 'html.parser')
        del names
        pattern = sv.compile('div')
        # Run once before measuring, so memory that is only allocated the first time is not counted.
        pattern.select(soup)
        gc.collect()
        with util.TracedMemory() as memory:
            pattern.select(soup)
        # Each name is still lowered to compare it, but the copy is freed right away, so only one is alive at a time.
        # Without that, all 64 would be alive at the end.
        self.assertLess(memory.peak, 8 * size)

    def test_select_skips_tag_names_without_caching_them(self):
        """Test that skipping elements by tag name in `select()` doesn't cache the names of the elements it skips."""

        from bs4 import BeautifulSoup

        n = 8000
        soup = BeautifulSoup('<div>' + ''.join(f'<t{i}></t{i}>' for i in range(n)) + '<p></p></div>', 'html.parser')
        matcher = sv.css_match.CSSMatch(sv.compile('p').selectors, soup, None, 0)
        self.assertEqual([el.name for el in matcher.select()], ['p'])
        # Only names of the length of `p` are lowered, as matching would, so the other names are never cached.
        self.assertLessEqual(set(matcher.lower_cache), {'p'})

    @util.requires_lxml
    def test_select_skips_tag_names_exactly_in_xml(self):
        """Test that skipping elements by tag name in `select()` compares names exactly in XML."""

        from bs4 import BeautifulSoup

        # In XML, names are compared exactly, so a name that differs only in case is skipped.
        soup = BeautifulSoup('<root><P/><q/><p/></root>', 'xml')
        matcher = sv.css_match.CSSMatch(sv.compile('p').selectors, soup, None, 0)
        self.assertEqual([el.name for el in matcher.select()], ['p'])

    def test_select_by_tag_name_only(self):
        """A list of type selectors need not match each tag a second time."""

        soup = self.soup('<p id="a"></p><span id="b"></span><p id="c"></p>', 'html.parser')
        with patch.object(sv.css_match.CSSMatch, 'match_selectors') as match:
            for pattern, expected in (
                ('p', ['a', 'c']), ('p, :focus', ['a', 'c']), ('SPAN, p, P', ['a', 'b', 'c']), ('*', ['a', 'b', 'c'])
            ):
                self.assertEqual([el['id'] for el in sv.select(pattern, soup)], expected, pattern)
            match.assert_not_called()

    def test_select_without_tag_candidates(self):
        """Do not check other selector conditions if the name filter skips every tag."""

        soup = self.soup('<p><strong>Title</strong><a>Link</a></p>', 'html.parser')
        with patch.object(sv.css_match.CSSMatch, 'get_decided_names') as check:
            self.assertEqual(sv.select('h1, h2, h3, h4, h5, h6', soup), [])
            check.assert_not_called()

    @util.requires_html5lib
    def test_select_tag_names_in_html_and_svg(self):
        """Keep exact SVG names even when the name filter folds their case."""

        soup = self.soup('<p></p><svg><linearGradient></linearGradient><path></path></svg>', 'html5lib')
        self.assertEqual([el.name for el in sv.select('P, linearGradient', soup)], ['p', 'linearGradient'])
        self.assertEqual([el.name for el in sv.select('P, lineargradient', soup)], ['p'])
        self.assertEqual([el.name for el in sv.select('P, *', soup.svg)], ['linearGradient', 'path'])

    def test_select_tag_names_with_other_conditions(self):
        """A tag name alone is not enough if any selector has another condition."""

        soup = self.soup('<p id="a" class="x" lang="en">A</p><span id="b"></span><p id="c"></p>', 'html.parser')
        for pattern in (
            'span, p#a', 'span, p.x', 'span, p[id=a]', 'span, p:first-child', 'span, p:not(#c)',
            'span, p:has(+ span)', 'span, p:-soup-contains(A)', 'span, p:lang(en)'
        ):
            with self.subTest(pattern=pattern):
                self.assertEqual([el['id'] for el in sv.select(pattern, soup)], ['a', 'b'])
        self.assertEqual([el['id'] for el in sv.select('span, p:empty', soup)], ['b', 'c'])
        self.assertEqual([el['id'] for el in sv.select('span, span + p', soup)], ['b', 'c'])
        self.assertEqual(sv.select('p, span', soup, namespaces={'': 'urn:other'}), [])
        self.assertEqual(sv.select('|p, span', soup), [soup.span])

    def test_select_skips_elements_without_attributes(self):
        """Test that `select()` only skips elements without attributes when every selector needs one."""

        from bs4 import BeautifulSoup

        soup = BeautifulSoup('<div><p></p><p id="a"></p><p class="b"></p><p title=""></p></div>', 'html.parser')
        div, plain, with_id, with_class, with_title = soup.find_all(True)
        for pattern, needed, expected in (
            ('#a', True, [with_id]),
            ('.b', True, [with_class]),
            ('[title]', True, [with_title]),
            ('[*|title]', True, [with_title]),
            ('[title=""]', True, [with_title]),
            ('#a, p.b', True, [with_id, with_class]),
            ('.b, :focus', True, [with_class]),
            ('[title!=x][id]', True, [with_id]),
            ('div > .b', True, [with_class]),
            # An element without attributes can match any of these.
            ('.b, div', False, [div, with_class]),
            ('[title], div', False, [div, with_title]),
            ('p[title!=""]', False, [plain, with_id, with_class]),
            ('p[*|title!=""]', False, [plain, with_id, with_class]),
            ('p:not(.b)', False, [plain, with_id, with_title]),
            ('div:has(.b)', False, [div]),
            (':is(.b, div)', False, [div, with_class])
        ):
            with self.subTest(pattern=pattern):
                compiled = sv.compile(pattern)
                matcher = sv.css_match.CSSMatch(compiled.selectors, soup, None, 0)
                self.assertEqual(matcher.needs_attributes(), needed)
                self.assertEqual([id(el) for el in compiled.select(soup)], [id(el) for el in expected])

    def test_select_skips_matching_when_the_name_decides(self):
        """Test that elements matched by a universal or type selector alone are not matched again."""

        from bs4 import BeautifulSoup

        soup = BeautifulSoup('<div><p class="a"></p><span></span></div>', 'html.parser')
        svg = 'http://www.w3.org/2000/svg'
        for pattern, namespaces, matched in (
            ('p', None, []),
            ('div, span', None, []),
            ('*', None, []),
            ('*|p', {'': svg}, []),
            ('P', None, []),
            ('*|p', None, []),
            ('p, span.a', None, ['span']),
            ('p.a', None, ['p']),
            ('div p', None, ['p']),
            ('p:first-child', None, ['p']),
            ('p', {'': svg}, ['p']),
            ('*', {'': svg}, ['div', 'p', 'span'])
        ):
            with self.subTest(pattern=pattern, namespaces=namespaces):
                compiled = sv.compile(pattern, namespaces)
                expected = [el for el in soup.find_all(True) if compiled.match(el)]
                match = sv.css_match.CSSMatch.match
                with patch.object(sv.css_match.CSSMatch, 'match', autospec=True, side_effect=match) as spy:
                    self.assertEqual([id(el) for el in compiled.select(soup)], [id(el) for el in expected])
                self.assertEqual([call.args[1].name for call in spy.call_args_list], matched)

    def test_iselect_attributes_changed_while_iterating(self):
        """Test that an element is only checked for attributes when `iselect()` reaches it."""

        from bs4 import BeautifulSoup

        soup = BeautifulSoup('<p class="a"></p><p></p><p class="a"></p>', 'html.parser')
        first, second, third = soup.find_all('p')
        matches = sv.iselect('.a', soup, flags=sv.util.NOCACHE)
        self.assertIs(next(matches), first)
        second['class'] = 'a'
        del third['class']
        self.assertIs(next(matches), second)
        self.assertEqual(list(matches), [])

    def test_uses_scope(self):
        """Test finding `:scope` or `&` in any part of a selector, nested ones included."""

        custom = {':--div': 'div', ':--scoped': ':scope > p'}
        for selector, expected in (
            ('p', False),
            (':scope', True),
            ('& > p', True),
            ('div p > span ~ b', False),
            (':is(div, :not(:scope p))', True),
            ('div:has(> :scope)', True),
            ('p:nth-child(2n of :scope li)', True),
            ('p:nth-child(2n of li)', False),
            (':is()', False),
            (':is(), :scope', True),
            (':--div p :--div', False),
            (':--div, :--scoped, :--scoped', True)
        ):
            pattern = sv.compile(selector, custom=custom, flags=sv.NOSTRICT)
            self.assertEqual(sv.css_match.uses_scope(pattern.selectors), expected, selector)

    def test_closest_match_parent(self):
        """Test match parent closest."""

        markup = """
        <article id="article">
          <div id="div-01">Here is div-01
            <div id="div-02">Here is div-02
              <div id="div-04">Here is div-04</div>
              <div id="div-03">Here is div-03</div>
            </div>
            <div id="div-05">Here is div-05</div>
          </div>
        </article>
        """

        soup = self.soup(markup, 'html.parser')
        el = sv.select_one('#div-03', soup)
        self.assertTrue(sv.closest('#div-02', el).attrs['id'] == 'div-02')

    def test_closest_match_complex_parent(self):
        """Test closest match complex parent."""

        markup = """
        <article id="article">
          <div id="div-01">Here is div-01
            <div id="div-02">Here is div-02
              <div id="div-04">Here is div-04</div>
              <div id="div-03">Here is div-03</div>
            </div>
            <div id="div-05">Here is div-05</div>
          </div>
        </article>
        """

        soup = self.soup(markup, 'html.parser')
        el = sv.select_one('#div-03', soup)
        self.assertTrue(sv.closest('article > div', el).attrs['id'] == 'div-01')
        self.assertTrue(sv.closest(':not(div)', el).attrs['id'] == 'article')

    def test_closest_match_self(self):
        """Test closest match self."""

        markup = """
        <article id="article">
          <div id="div-01">Here is div-01
            <div id="div-02">Here is div-02
              <div id="div-04">Here is div-04</div>
              <div id="div-03">Here is div-03</div>
            </div>
            <div id="div-05">Here is div-05</div>
          </div>
        </article>
        """

        soup = self.soup(markup, 'html.parser')
        el = sv.select_one('#div-03', soup)
        self.assertTrue(sv.closest('div div', el).attrs['id'] == 'div-03')

    def test_closest_must_be_parent(self):
        """Test that closest only matches parents or self."""

        markup = """
        <article id="article">
          <div id="div-01">Here is div-01
            <div id="div-02">Here is div-02
              <div id="div-04">Here is div-04</div>
              <div id="div-03">Here is div-03</div>
            </div>
            <div id="div-05">Here is div-05</div>
          </div>
        </article>
        """

        soup = self.soup(markup, 'html.parser')
        el = sv.select_one('#div-03', soup)
        self.assertTrue(sv.closest('div #div-05', el) is None)
        self.assertTrue(sv.closest('a', el) is None)

    def test_escape_hyphen(self):
        """Test escape hyphen cases."""

        self.assertEqual(r'\-', sv.escape('-'))
        self.assertEqual(r'--', sv.escape('--'))

    def test_escape_numbers(self):
        """Test escape hyphen cases."""

        self.assertEqual(r'\33 ', sv.escape('3'))
        self.assertEqual(r'-\33 ', sv.escape('-3'))
        self.assertEqual(r'--3', sv.escape('--3'))

    def test_escape_null(self):
        """Test escape null character."""

        self.assertEqual('\ufffdtest', sv.escape('\x00test'))

    def test_escape_ctrl(self):
        """Test escape control character."""

        self.assertEqual(r'\1 test', sv.escape('\x01test'))

    def test_escape_special(self):
        """Test escape special character."""

        self.assertEqual(r'\{\}\[\]\ \(\)', sv.escape('{}[] ()'))

    def test_escape_wide_unicode(self):
        """Test handling of wide Unicode."""

        self.assertEqual('Emoji\\ \U0001F60D', sv.escape('Emoji \U0001F60D'))

    def test_escape_non_ascii_ident(self):
        """Test that non-ASCII identifier code points are not escaped."""

        for c in (
            '\u00b7', '\u00c0', '\u00f8', '\u037f', '\u200c', '\u203f',
            '\u2070', '\u2c00', '\u3001', '\uf900', '\ufdf0', '\ufffd'
        ):
            self.assertEqual(c, sv.escape(c))

    def test_escape_non_ascii_non_ident(self):
        """Test that non-ASCII code points that are not identifier code points are escaped."""

        for c in (
            '\x80', '\x9f', '\u00a0', '\u00d7', '\u00f7', '\u037e',
            '\u2000', '\u2028', '\u3000', '\ue000', '\ufdd0', '\ufffe'
        ):
            self.assertEqual('\\' + c, sv.escape(c))

    def test_escape_round_trip(self):
        """Test that escaped identifiers can be parsed and match the original value."""

        soup = self.soup('<div></div>', 'html.parser')
        el = soup.div
        for cp in range(0x01, 0x10000):
            if 0xD800 <= cp <= 0xDFFF:
                continue
            value = f'a{chr(cp)}'
            el['id'] = value
            self.assertTrue(sv.match(f'#{sv.escape(value)}', el), f'Failed to round trip U+{cp:04X}')

    def test_unescaped_non_ascii_identifiers(self):
        """Test that, like browsers, any unescaped non-ASCII code point is allowed in an identifier."""

        soup = self.soup('<div></div>', 'html.parser')
        el = soup.div
        for cp in range(0x80, 0x10000):
            if 0xD800 <= cp <= 0xDFFF:
                continue
            c = chr(cp)
            for value in (c, f'-{c}', f'a{c}b'):
                el['id'] = value
                self.assertTrue(sv.match(f'#{value}', el), f'Failed to match unescaped U+{cp:04X} in {value!r}')

    def test_escape_del_c1_ctrl(self):
        """Test escape DEL and C1 control characters."""

        for codepoint in range(0x7F, 0xA0):
            ident = f'a{chr(codepoint)}b'
            soup = self.soup(f'<p id="{ident}"></p>', 'html.parser')
            self.assertTrue(sv.match('#' + sv.escape(ident), soup.p))

    def test_copy_pickle(self):
        """Test copy and pickle."""

        # Test that we can pickle and unpickle
        # We force a pattern that contains all custom types:
        # `Selector`, `NullSelector`, `SelectorTag`, `SelectorAttribute`,
        # `SelectorNth`, `SelectorLang`, `SelectorList`, `Namespaces`,
        # `SelectorContains`, and `CustomSelectors`.
        p1 = sv.compile(
            'p.class#id[id]:nth-child(2):lang(en):focus:-soup-contains("text", "other text")',
            {'html': 'http://www.w3.org/TR/html4/'},
            custom={':--header': 'h1, h2, h3, h4, h5, h6'}
        )
        sp1 = pickle.dumps(p1)
        pp1 = pickle.loads(sp1)
        self.assertTrue(pp1 == p1)

        # Test that we pull the same one from cache
        p2 = sv.compile(
            'p.class#id[id]:nth-child(2):lang(en):focus:-soup-contains("text", "other text")',
            {'html': 'http://www.w3.org/TR/html4/'},
            custom={':--header': 'h1, h2, h3, h4, h5, h6'}
        )
        self.assertTrue(p1 is p2)

        # Test that we compile a new one when providing a different flags
        p3 = sv.compile(
            'p.class#id[id]:nth-child(2):lang(en):focus:-soup-contains("text", "other text")',
            {'html': 'http://www.w3.org/TR/html4/'},
            custom={':--header': 'h1, h2, h3, h4, h5, h6'},
            flags=0x10
        )
        self.assertTrue(p1 is not p3)
        self.assertTrue(p1 != p3)

        # Test that the copy is equivalent, but not same.
        p4 = copy.copy(p1)
        self.assertTrue(p4 is not p1)
        self.assertTrue(p4 == p1)

        p5 = copy.copy(p3)
        self.assertTrue(p5 is not p3)
        self.assertTrue(p5 == p3)
        self.assertTrue(p5 is not p4)

    def test_pickle_mapping_hash(self):
        """Test that mappings loaded from a pickle recompute their hashes instead of keeping the pickled ones."""

        namespaces = {'m': 'urn:example'}
        custom = {':--entry': 'div, p'}
        expected = sv.compile('m|item:--entry', namespaces, custom=custom)

        # A pickle from another process carries hashes made with that process's hash seed.
        # Simulate it by giving fresh mappings a cached hash that does not match their content.
        ns = sv.ct.Namespaces(namespaces)
        cs = sv.ct.CustomSelectors(custom)
        ns._hash = hash(ns) + 1
        cs._hash = hash(cs) + 1
        stale = sv.cm.SoupSieve(expected.pattern, expected.selectors, ns, cs, expected.flags)
        self.assertNotEqual(stale, expected)

        actual = pickle.loads(pickle.dumps(stale))
        self.assertEqual(hash(actual.namespaces), hash(expected.namespaces))
        self.assertEqual(hash(actual.custom), hash(expected.custom))
        self.assertEqual(actual, expected)
        self.assertIn(actual, {expected})

    def test_custom_hash_selector_limit(self):
        """Test that equal compiled mappings hash alike regardless of their original selector limits."""

        custom = {':--entry': 'div, p'}
        a = sv.CustomSelectors(custom)
        b = sv.CustomSelectors(custom, max_selectors=10)
        self.assertEqual(a, b)
        self.assertIn(a, {b})

    def test_pickle_nested(self):
        """Test pickling selectors that contain nested selector objects."""

        # Avoid "no match" pseudo-classes, such as `:focus`, as they reduce the entire compound
        # selector to `ct.Null`, and none of the nested objects would be pickled.
        markup = """
        <div>
        <p id="id" class="class a" lang="en">some text<span class="b"></span></p>
        <p id="other" class="class" lang="en">some text<span class="b"></span></p>
        </div>
        <h1 id="header"></h1>
        """

        p1 = sv.compile(
            'div > p.class#id[id]:nth-child(1 of .class):lang(en):-soup-contains("text"):has(> span:is(.a, .b)), '
            ':--header',
            {'html': 'http://www.w3.org/TR/html4/'},
            custom={':--header': 'h1, h2'}
        )
        pp1 = pickle.loads(pickle.dumps(p1))
        self.assertTrue(pp1 is not p1)
        self.assertTrue(pp1 == p1)

        # Deep copies are made in the same way as pickling.
        p2 = copy.deepcopy(p1)
        self.assertTrue(p2 is not p1)
        self.assertTrue(p2 == p1)

        soup = self.soup(markup, 'html.parser')
        ids = ['id', 'header']
        self.assertEqual([el.attrs['id'] for el in p1.select(soup)], ids)
        self.assertEqual([el.attrs['id'] for el in pp1.select(soup)], ids)
        self.assertEqual([el.attrs['id'] for el in p2.select(soup)], ids)

    def test_pickle_null_and_selector(self):
        """Test pickling a selector list that mixes null selectors with real selectors."""

        # `:focus` can never match, so the first selector is `ct.Null`, while the second is a real selector.
        p1 = sv.compile('p:focus, div')
        self.assertTrue(p1.selectors[0] is sv.ct.Null)
        self.assertTrue(isinstance(p1.selectors[1], sv.ct.Selector))

        pp1 = pickle.loads(pickle.dumps(p1))
        self.assertTrue(pp1 == p1)
        self.assertTrue(pp1.selectors[0] is sv.ct.Null)
        self.assertTrue(isinstance(pp1.selectors[1], sv.ct.Selector))
        self.assertTrue(pp1.selectors[1] is not p1.selectors[1])

    def test_pickle_shared(self):
        """Test that objects shared within a selector are still shared after pickling."""

        # The built-in selector list for `:checked` is reused each time it is referenced.
        p1 = sv.compile(':checked:checked')
        first, second = p1.selectors[0].selectors
        self.assertTrue(first is second)

        pp1 = pickle.loads(pickle.dumps(p1))
        self.assertTrue(pp1 == p1)
        first, second = pp1.selectors[0].selectors
        self.assertTrue(first is second)
        self.assertTrue(first is not p1.selectors[0].selectors[0])

        # A shared object is only stored once, so referencing it twice doesn't add to what is pickled.
        _, (nodes1,) = sv.ct._pickle(p1)
        _, (nodes2,) = sv.ct._pickle(sv.compile(':checked'))
        self.assertEqual(len(nodes1), len(nodes2))

    def test_equal_shared(self):
        """Test equality of distinct selectors that share nested objects."""

        # Different namespaces cause separate compiles, but the built-in selector list for `:checked`
        # is reused by both, so the comparison reaches the same nested object on both sides.
        p1 = sv.compile(':checked').selectors
        p2 = sv.compile(':checked', namespaces={'x': 'y'}).selectors
        self.assertTrue(p1 is not p2)
        self.assertTrue(p1[0].selectors[0] is p2[0].selectors[0])
        self.assertTrue(p1 == p2)
        self.assertFalse(p1 != p2)

    @pytest.mark.skipif(hash(-1) != hash(-2), reason='requires `-1` and `-2` to have the same hash')
    def test_equal_hash_collision(self):
        """Test that selectors with the same hash, but different values, are not equal."""

        # `-1` and `-2` have the same hash in CPython (and PyPy), so these selectors only differ by `a`
        # in `an+b`, which isn't reflected in the hash. Equality must compare the values.
        # This is an implementation detail, so the test is skipped where it doesn't hold.
        p1 = sv.compile(':nth-child(-n+3)').selectors
        p2 = sv.compile(':nth-child(-2n+3)').selectors
        self.assertEqual(p1[0].nth[0].a, -1)
        self.assertEqual(p2[0].nth[0].a, -2)
        self.assertEqual(hash(p1), hash(p2))
        self.assertFalse(p1 == p2)
        self.assertTrue(p1 != p2)

    def test_cache(self):
        """Test cache."""

        sv.purge()
        self.assertEqual(sv.cp._cached_css_compile.cache_info().currsize, 0)
        for _x in range(1000):
            value = f'[value="{random.randint(1, 10000)!s}"]'
            p = sv.compile(value)
            self.assertTrue(p.pattern == value)
            self.assertTrue(sv.cp._cached_css_compile.cache_info().currsize > 0)
        self.assertTrue(sv.cp._cached_css_compile.cache_info().currsize == 500)
        sv.purge()
        self.assertEqual(sv.cp._cached_css_compile.cache_info().currsize, 0)

    def test_nocache_tree_changes_during_iselect(self):
        """With `NOCACHE`, each element is matched against the tree as it is at that point of an `iselect()`."""

        from bs4 import BeautifulSoup

        # The content language in the header.
        soup = BeautifulSoup(
            '<html><head><meta http-equiv="content-language" content="en"></head>'
            '<body><p id="1"></p><p id="2"></p></body></html>',
            'html.parser'
        )
        found = []
        for el in sv.iselect('p:lang(en)', soup, flags=sv.NOCACHE):
            found.append(el['id'])
            soup.meta['content'] = 'fr'
        self.assertEqual(found, ['1'])

        # The checked radio button of a group, which ends it being indeterminate.
        soup = BeautifulSoup(
            '<form><input id="1" type="radio" name="a"><input id="2" type="radio" name="a">'
            '<input id="3" type="radio" name="a"></form>',
            'html.parser'
        )
        found = []
        for el in sv.iselect(':indeterminate', soup, flags=sv.NOCACHE):
            found.append(el['id'])
            soup.find(id='3')['checked'] = ''
        self.assertEqual(found, ['1'])

        # The selected option of a `select`.
        soup = BeautifulSoup(
            '<select><option id="1">a</option><option id="2">b</option><option id="3">c</option></select>',
            'html.parser'
        )
        found = []
        for el in sv.iselect('option:checked', soup, flags=sv.NOCACHE):
            found.append(el['id'])
            soup.find(id='3')['selected'] = ''
        self.assertEqual(found, ['1', '3'])

    def test_recompile(self):
        """If you feed through the same object, it should pass through unless you change parameters."""

        p1 = sv.compile('p[id]')
        p2 = sv.compile(p1)
        self.assertTrue(p1 is p2)

        with pytest.raises(ValueError):
            sv.compile(p1, flags=sv.DEBUG)

        with pytest.raises(ValueError):
            sv.compile(p1, namespaces={"": ""})

        with pytest.raises(ValueError):
            sv.compile(p1, custom={":--header": 'h1, h2, h3, h4, h5, h6'})

    def test_immutable_dict_size(self):
        """Test immutable dictionary."""

        idict = sv.ct.ImmutableDict({'a': 'b', 'c': 'd'})
        self.assertEqual(2, len(idict))


class TestInvalid(util.TestCase):
    """Test invalid."""

    def test_immutable_object(self):
        """Test immutable object."""

        obj = sv.ct.Immutable()

        with self.assertRaises(AttributeError):
            obj.member = 3

    def test_immutable_dict_read_only(self):
        """Test immutable dictionary is read only."""

        idict = sv.ct.ImmutableDict({'a': 'b', 'c': 'd'})
        with self.assertRaises(TypeError):
            idict['a'] = 'f'

    def test_immutable_dict_hashable_value(self):
        """Test immutable dictionary has a hashable value."""

        with self.assertRaises(TypeError):
            sv.ct.ImmutableDict([[3, {}]])

    def test_immutable_dict_hashable_key(self):
        """Test immutable dictionary has a hashable key."""

        with self.assertRaises(TypeError):
            sv.ct.ImmutableDict([[{}, 3]])

    def test_immutable_dict_hashable_value_dict(self):
        """Test immutable dictionary has a hashable value."""

        with self.assertRaises(TypeError):
            sv.ct.ImmutableDict({3: {}})

    def test_invalid_namespace_hashable_value(self):
        """Test namespace has hashable value."""

        with self.assertRaises(TypeError):
            sv.ct.Namespaces({'a': {}})

    def test_invalid_namespace_hashable_key(self):
        """Test namespace key is hashable."""

        with self.assertRaises(TypeError):
            sv.ct.Namespaces({{}: 'string'})

    def test_invalid_namespace_key(self):
        """Test custom selector key is hashable."""

        with self.assertRaises(TypeError):
            sv.ct.Namespaces({3: 'string'})

    def test_invalid_custom_hashable_value(self):
        """Test custom selector has hashable value."""

        with self.assertRaises(TypeError):
            sv.ct.CustomSelectors({':--a': {}})

    def test_invalid_custom_hashable_key(self):
        """Test custom selector key is hashable."""

        with self.assertRaises(TypeError):
            sv.ct.CustomSelectors({{}: 'string'})

    def test_invalid_custom_key(self):
        """Test custom selector key is hashable."""

        with self.assertRaises(TypeError):
            sv.ct.CustomSelectors({3: 'string'})

    def test_invalid_type_input_match(self):
        """Test bad input into the match API."""

        flags = sv.DEBUG

        with self.assertRaises(TypeError):
            sv.match('div', "not a tag", flags=flags)

    def test_invalid_type_input_select(self):
        """Test bad input into the select API."""

        flags = sv.DEBUG

        with self.assertRaises(TypeError):
            sv.select('div', "not a tag", flags=flags)

    def test_invalid_type_input_filter(self):
        """Test bad input into the filter API."""

        flags = sv.DEBUG

        with self.assertRaises(TypeError):
            sv.filter('div', "not a tag", flags=flags)

    def test_excessive_selectors(self):
        """Test excessive selectors."""

        # Build a 500 KB selector string: "a,a,a,...,a" (250,000 items)
        count = 10000
        selector = ",".join("a" for _ in range(count))

        # Compile the selector
        with self.assertRaises(ValueError):
            sv.compile(selector)

    def test_excessive_group_selectors(self):
        """Test excessive selectors in `:is()` and `:where()`."""

        count = 10000
        selector = f':is({"," * count})'

        # Compile the selector
        with self.assertRaises(ValueError):
            sv.compile(selector)

        selector = f':where({"," * count})'

        # Compile the selector
        with self.assertRaises(ValueError):
            sv.compile(selector)

    def test_excessive_custom_selectors(self):
        """Test excessive custom selectors."""

        # Build a 500 KB selector string: "a,a,a,...,a" (250,000 items)
        count = 10000
        selector = ",".join("a" for _ in range(count))

        # Compile the selector
        with self.assertRaises(ValueError):
            sv.compile('div:--custom', custom={':--custom': selector})

    def test_excessive_custom_and_normal_selectors(self):
        """Test excessive custom and normal selectors."""

        count = 5000
        selector = ",".join("a" for _ in range(count))

        # Compile the selector
        with self.assertRaises(ValueError):
            sv.compile(f':is({selector}):--custom', custom={':--custom': selector})


class TestSyntaxErrorReporting(util.TestCase):
    """Test reporting of syntax errors."""

    def test_syntax_error_has_text_and_position(self):
        """Test that selector syntax errors contain the position."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            sv.compile('input.field[type=42]')
        e = cm.exception
        self.assertEqual(e.context, 'input.field[type=42]\n           ^')
        self.assertEqual(e.line, 1)
        self.assertEqual(e.col, 12)

    def test_syntax_error_with_multiple_lines(self):
        """Test that multiline selector errors have the right position."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            sv.compile(
                'input\n'
                '.field[type=42]')
        e = cm.exception
        self.assertEqual(e.context, '    input\n--> .field[type=42]\n          ^')
        self.assertEqual(e.line, 2)
        self.assertEqual(e.col, 7)

    def test_syntax_error_on_third_line(self):
        """Test that multiline selector errors have the right position."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            sv.compile(
                'input:is(\n'
                '  [name=foo]\n'
                '  [type=42]\n'
                ')\n'
            )
        e = cm.exception
        self.assertEqual(e.line, 3)
        self.assertEqual(e.col, 3)

    def test_syntax_error_at_end_of_multiple_lines(self):
        """Test that an error at the end of a multiline selector has the right position."""

        for newline in ('\n', '\r\n'):
            with self.assertRaises(sv.SelectorSyntaxError) as cm:
                sv.compile(f'div{newline}:is(p')
            e = cm.exception
            self.assertEqual(e.context, '    div\n--> :is(p\n         ^')
            self.assertEqual(e.line, 2)
            self.assertEqual(e.col, 6)

    def test_simple_syntax_error(self):
        """Test a simple syntax error (no context)."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            raise sv.SelectorSyntaxError('Syntax Message')

        e = cm.exception
        self.assertEqual(e.context, None)
        self.assertEqual(e.line, None)
        self.assertEqual(e.col, None)
        self.assertEqual(str(e), 'Syntax Message')

    def test_syntax_error_messages(self):
        """Test that the message says what is wrong."""

        for selector, message in (
            (':has(> > a)', 'Multiple combinators in a row at position 7'),
            (':has(, a)', "Expected a selector before the combinator ',' at position 5"),
            ('a|', 'Malformed type selector at position 0'),
            ('ns|', 'Malformed type selector at position 0'),
            ('*|', 'Malformed type selector at position 0'),
            ('|', 'Malformed type selector at position 0'),
            ('a||b', 'Malformed type selector at position 0'),
            ('/*', 'Unclosed comment at position 0'),
            ('p/* comment', 'Unclosed comment at position 1'),
            ('p!', "Invalid character '!' at position 1"),
            ('p/', "Invalid character '/' at position 1"),
            (':not', "Pseudo-class ':not' at position 0 requires arguments"),
            ('p:nth-child', "Pseudo-class ':nth-child' at position 1 requires arguments"),
            (':root()', "Pseudo-class ':root' at position 0 does not take arguments"),
            (':first-child(2)', "Pseudo-class ':first-child' at position 0 does not take arguments"),
            (':lang(en', "Unclosed pseudo-class ':lang' at position 8"),
            (':lang(")"', "Unclosed pseudo-class ':lang' at position 9"),
            (':lang("en)', "Unclosed pseudo-class ':lang' at position 10"),
            (':dir(ltr /* )', "Unclosed pseudo-class ':dir' at position 13"),
            (':nth-child(', "Unclosed pseudo-class ':nth-child' at position 11"),
            (':lang()', "Invalid argument for pseudo-class ':lang' at position 0"),
            (':dir(a b)', "Invalid argument for pseudo-class ':dir' at position 0"),
            ('p:nth-child(x)', "Invalid argument for pseudo-class ':nth-child' at position 1"),
            (':nth-of-type(1 of a)', "Invalid argument for pseudo-class ':nth-of-type' at position 0"),
            (':lang(/* ) */)', "Invalid argument for pseudo-class ':lang' at position 0"),
            ('p:before', "Pseudo-elements are not supported, found ':before' at position 1"),
            ('p:AFTER', "Pseudo-elements are not supported, found ':after' at position 1"),
            (':first-line', "Pseudo-elements are not supported, found ':first-line' at position 0"),
            (':first-letter', "Pseudo-elements are not supported, found ':first-letter' at position 0"),
            (':before(', "':before' was detected as a pseudo-class")
        ):
            with self.subTest(selector=selector):
                with self.assertRaises(sv.SelectorSyntaxError) as cm:
                    sv.compile(selector)
                self.assertEqual(str(cm.exception).split('\n')[0][:len(message)], message)

    def test_syntax_error_disallowed_message(self):
        """Test the message for an ignored pseudo-class."""

        with self.assertRaises(sv.SelectorSyntaxError) as cm:
            sv.compile('p:has(a)', ignore={':has'})
        self.assertEqual(str(cm.exception).split('\n')[0], "The selector ':has' at position 1 has been disallowed")
