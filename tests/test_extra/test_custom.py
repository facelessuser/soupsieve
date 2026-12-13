"""Test custom selector aliases."""
from .. import util
import soupsieve as sv


class TestCustomSelectors(util.TestCase):
    """Test custom selector aliases."""

    MARKUP = """
    <body>
    <h1 id="1">Header 1</h1>
    <h2 id="2">Header 2</h2>
    <p id="3"></p>
    <p id="4"><span>child</span></p>
    </body>
    """

    def test_custom_select(self):
        """Ensure custom is properly passed via the API."""

        import bs4
        soup = bs4.BeautifulSoup(self.MARKUP, 'html.parser')

        custom_selectors = {
            ":--headers": "h1, h2, h3, h4, h5, h6"
        }
        tags = sv.select(':--headers', soup, custom=custom_selectors)
        self.assertEqual([t['id'] for t in tags], ['1', '2'])

    def test_custom_selectors(self):
        """Test custom selectors."""

        custom_selectors = {
            ":--headers": "h1, h2, h3, h4, h5, h6",
            ":--parent": ":has(> *|*)"
        }

        self.assert_selector(
            self.MARKUP,
            ':--headers',
            ['1', '2'],
            custom=custom_selectors,
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            ':--headers:nth-child(2)',
            ['2'],
            custom=custom_selectors,
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            'p:--parent',
            ['4'],
            custom=custom_selectors,
            flags=util.HTML
        )

    def test_custom_escapes(self):
        """Test custom selectors with escapes."""

        custom_selectors = {
            r":--Header\s": "h1, h2, h3, h4, h5, h6"
        }

        self.assert_selector(
            self.MARKUP,
            r':--\HeaderS',
            ['1', '2'],
            custom=custom_selectors,
            flags=util.HTML
        )

    def test_custom_selectors_exotic(self):
        """Test custom selectors."""

        custom_selectors = {":--": "h1, h2, h3, h4, h5, h6"}

        self.assert_selector(
            self.MARKUP,
            ':--',
            ['1', '2'],
            custom=custom_selectors,
            flags=util.HTML
        )

    def test_custom_dependency(self):
        """Test custom selector dependency on other custom selectors."""

        custom_selectors = {
            ":--parent": ":has(> *|*)",
            ":--parent-paragraph": "p:--parent"
        }

        self.assert_selector(
            self.MARKUP,
            ':--parent-paragraph',
            ['4'],
            custom=custom_selectors,
            flags=util.HTML
        )

    def test_custom_dependency_out_of_order(self):
        """Test custom selector out of order dependency."""

        custom_selectors = {
            ":--parent-paragraph": "p:--parent",
            ":--parent": ":has(> *|*)"
        }

        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile(':--parent-paragraph', custom = custom_selectors)

    def test_custom_dependency_recursion(self):
        """Test that we fail on dependency recursion."""

        custom_selectors = {
            ":--parent-paragraph": "p:--parent",
            ":--parent": "p:--parent-paragraph"
        }

        self.assert_raises(':--parent', sv.SelectorSyntaxError, custom=custom_selectors)

    def test_bad_custom(self):
        """Test that a bad custom raises a syntax error."""

        custom_selectors = {
            ":--parent": ":has(> *|*)",
            ":--parent-paragraph": "p:--parent"
        }

        self.assert_raises(':--wrong', sv.SelectorSyntaxError, custom=custom_selectors)

    def test_bad_custom_syntax(self):
        """Test that a custom selector with bad syntax in its name fails."""

        self.assert_raises('div', sv.SelectorSyntaxError, custom={":--parent.": ":has(> *|*)"})

    def test_bad_custom_trailing_newline(self):
        """Test that a custom selector name cannot end with a newline, escaped or not."""

        self.assert_raises('div', sv.SelectorSyntaxError, custom={":--parent\\\n": ":has(> *|*)"})
        self.assert_raises('div', sv.SelectorSyntaxError, custom={":--parent\n": ":has(> *|*)"})

    def test_pseudo_class_collision(self):
        """Test that a custom selector cannot match an already existing pseudo-class name."""

        self.assert_raises('div', sv.SelectorSyntaxError, custom={":hover": ":has(> *|*)"})

    def test_custom_collision(self):
        """Test that a custom selector cannot match an already existing custom name."""

        self.assert_raises('div', KeyError, custom={":--parent": ":has(> *|*)", ":--PARENT": ":has(> *|*)"})

    def test_custom_escaped_special_chars(self):
        """Test that custom selector names with escaped punctuation, spaces, and hex escapes are accepted."""

        for key, selector in (
            (r':--foo\.bar', r':--foo\.bar'),
            (r':--foo\.bar', r':--foo\2e bar'),
            (r':--foo\:bar', r':--foo\:bar'),
            (r':--foo\20 bar', r':--foo\ bar'),
            (r':--foo\4A ', ':--fooj'),
            (r':--foo\4A' + '\nbar', ':--foojbar'),
            (r':--foo\\bar', r':--foo\5c bar'),
            (f":--{sv.escape('foo.bar')}", f":--{sv.escape('foo.bar')}")
        ):
            self.assert_selector(
                self.MARKUP,
                selector,
                ['1', '2'],
                custom={key: 'h1, h2'},
                flags=util.HTML
            )

        # Collisions across different escape forms for the same name are still detected.
        self.assert_raises('div', KeyError, custom={r':--foo\.bar': 'h1', r':--FOO\2e bar': 'h2'})

    def test_custom_escaped_dashes(self):
        """Test that the leading dashes may be escaped, both when defining and when using a custom selector."""

        names = (
            ':--foo',
            r':-\-foo',
            r':\--foo',
            r':\-\-foo',
            r':\2d -foo',
            r':\2D\2D foo',
            r':-\2d foo',
            r':\02d -foo',
            r':\00002d-foo',
            r':\00002d\00002Dfoo',
            ':\\2d\r\n-foo'
        )
        for name in names:
            with self.subTest(name=name):
                self.assert_selector(self.MARKUP, ':--foo', ['1', '2'], custom={name: 'h1, h2'}, flags=util.HTML)
                self.assert_selector(self.MARKUP, name, ['1', '2'], custom={':--foo': 'h1, h2'}, flags=util.HTML)
                if name != ':--foo':
                    self.assert_raises('div', KeyError, custom={':--foo': 'h1', name: 'h2'})

    def test_custom_null_preprocessing(self):
        """Test that null characters in custom selector names are replaced with `U+FFFD`, matching selector parsing."""

        for key, selector in (
            (':--foo\\\x00', ':--foo\\\x00'),
            (':--foo\\\x00', r':--foo\0'),
            (':--foo\x00', ':--foo\x00'),
            (':--foo\x00', ':--foo\ufffd'),
        ):
            self.assert_selector(
                self.MARKUP,
                selector,
                ['1', '2'],
                custom={key: 'h1, h2'},
                flags=util.HTML
            )

        self.assert_raises('div', KeyError, custom={':--foo\\\x00': 'h1', r':--foo\0': 'h2'})
        self.assert_raises('div', KeyError, custom={':--foo\\\x00': 'h1', ':--foo\ufffd': 'h2'})
        self.assert_raises('div', KeyError, custom={':--foo\x00': 'h1', r':--foo\0': 'h2'})
        self.assert_raises('div', KeyError, custom={':--foo\x00': 'h1', ':--foo\ufffd': 'h2'})

    def test_bad_custom_invalid_escapes_and_quotes(self):
        """Test that custom selector names are validated before resolving CSS escapes."""

        for bad_name in (
            r':--foo\5c .',
            r':\2d foo',
            r':-\2dfoo',
            r':\2da-foo',
            r':\-foo',
            r'\3a --foo',
            '":--foo"',
            "':--fooX",
            r':--a\61/*comment*/',
            ':--foo bar'
        ):
            self.assert_raises('div', sv.SelectorSyntaxError, custom={bad_name: 'div'})

    def test_custom_ignore(self):
        """Test that `ignore` applies to custom selectors that are compiled along with the pattern."""

        custom = {':--parent': ':has(> *)', ':--parent-paragraph': 'p:--parent'}

        for selector in (':--parent', ':--parent-paragraph', 'p:not(:--parent)'):
            with self.subTest(selector=selector):
                sv.compile(selector, custom=custom)
                with self.assertRaises(sv.SelectorSyntaxError):
                    sv.compile(selector, custom=custom, ignore=[':has'])

        # Custom selectors are compiled up front, so it does not matter if they are used.
        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile('p', custom=custom, ignore=[':has'])

        sv.compile(':--parent', custom=custom, ignore=[':is'])

    def test_custom_ignore_iterator(self):
        """Test that an iterator of ignored names applies to every custom selector and the pattern."""

        custom = {':--a': 'a', ':--b': 'b:has(> a)'}

        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile('p', custom=custom, ignore=iter([':has']))
        with self.assertRaises(sv.SelectorSyntaxError):
            sv.CustomSelectors(custom, ignore=iter([':has']))
        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile(':has(a)', custom={':--a': 'a'}, ignore=iter([':has']))

    def test_precompiled_custom_ignore(self):
        """Test that precompiled custom selectors use their own `ignore`, and not the one of the pattern."""

        custom = {':--parent': ':has(> *)'}

        for name in (':has', ':HAS', r':h\61 s'):
            with self.subTest(name=name), self.assertRaises(sv.SelectorSyntaxError):
                sv.CustomSelectors(custom, ignore=[name])

        # What is already compiled is used as it is, but the pattern is still checked.
        compiled = sv.CustomSelectors(custom)
        sv.compile(':--parent', custom=compiled, ignore=[':has'])
        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile(':--parent:has(a)', custom=compiled, ignore=[':has'])

    def test_custom_flags(self):
        """Test that `flags` apply to custom selectors when they are compiled."""

        custom = {':--nested': 'div:has(> p:has(> span))'}

        with self.assertRaises(sv.SelectorSyntaxError):
            sv.compile(':--nested', custom=custom)
        with self.assertRaises(sv.SelectorSyntaxError):
            sv.CustomSelectors(custom)

        compiled = sv.CustomSelectors(custom, flags=sv.NOSTRICT)
        soup = self.soup('<div id="1"><p><span></span></p></div><div id="2"><p></p></div>', 'html.parser')
        for kwargs in (
            {'custom': custom, 'flags': sv.NOSTRICT},
            {'custom': compiled},
            {'custom': compiled, 'flags': sv.NOSTRICT}
        ):
            with self.subTest(kwargs=kwargs):
                self.assertEqual([el['id'] for el in sv.select(':--nested', soup, **kwargs)], ['1'])
