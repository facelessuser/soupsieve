"""Test `nth` child selectors."""
from .. import util
import soupsieve as sv
from soupsieve import SelectorSyntaxError


class TestNthChild(util.TestCase):
    """Test `nth` child selectors."""

    def test_nth_child(self):
        """Test `nth` child."""

        markup = """
        <body>
        <p id="0"></p>
        <p id="1"></p>
        <span id="2"></span>
        <span id="3"></span>
        <span id="4"></span>
        <span id="5"></span>
        <span id="6"></span>
        <p id="7"></p>
        <p id="8"></p>
        <p id="9"></p>
        <p id="10"></p>
        <span id="11"></span>
        </body>
        """

        self.assert_selector(
            markup,
            "p:nth-child(-2)",
            [],
            flags=util.HTML
        )

        self.assert_selector(
            markup,
            "p:nth-child(2)",
            ['1'],
            flags=util.HTML
        )

        self.assert_selector(
            markup,
            "p:NTH-CHILD(2)",
            ['1'],
            flags=util.HTML
        )

        self.assert_selector(
            markup,
            r"p:NT\H-CH\ILD(2)",
            ['1'],
            flags=util.HTML
        )

    def test_nth_child_odd(self):
        """Test `nth` child odd."""

        markup = """
        <body>
        <p id="0"></p>
        <p id="1"></p>
        <span id="2"></span>
        <span id="3"></span>
        <span id="4"></span>
        <span id="5"></span>
        <span id="6"></span>
        <p id="7"></p>
        <p id="8"></p>
        <p id="9"></p>
        <p id="10"></p>
        <span id="11"></span>
        </body>
        """

        self.assert_selector(
            markup,
            "p:nth-child(odd)",
            ['0', '8', '10'],
            flags=util.HTML
        )

        self.assert_selector(
            markup,
            "p:nth-child(ODD)",
            ['0', '8', '10'],
            flags=util.HTML
        )

    def test_nth_child_even(self):
        """Test `nth` child even."""

        markup = """
        <body>
        <p id="0"></p>
        <p id="1"></p>
        <span id="2"></span>
        <span id="3"></span>
        <span id="4"></span>
        <span id="5"></span>
        <span id="6"></span>
        <p id="7"></p>
        <p id="8"></p>
        <p id="9"></p>
        <p id="10"></p>
        <span id="11"></span>
        </body>
        """

        self.assert_selector(
            markup,
            "p:nth-child(even)",
            ['1', '7', '9'],
            flags=util.HTML
        )

        self.assert_selector(
            markup,
            "p:nth-child(EVEN)",
            ['1', '7', '9'],
            flags=util.HTML
        )

    def test_nth_child_complex(self):
        """Test `nth` child complex."""

        markup = """
        <body>
        <p id="0"></p>
        <p id="1"></p>
        <span id="2"></span>
        <span id="3"></span>
        <span id="4"></span>
        <span id="5"></span>
        <span id="6"></span>
        <p id="7"></p>
        <p id="8"></p>
        <p id="9"></p>
        <p id="10"></p>
        <span id="11"></span>
        </body>
        """

        self.assert_selector(
            markup,
            "p:nth-child(2n-5)",
            ['0', '8', '10'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "p:nth-child(2N-5)",
            ['0', '8', '10'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "p:nth-child(-2n+20)",
            ['1', '7', '9'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "p:nth-child(50n-20)",
            [],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "p:nth-child(-2n-2)",
            [],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "p:nth-child(9n - 1)",
            ['7'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "p:nth-child(2n + 1)",
            ['0', '8', '10'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "p:nth-child(-n+3)",
            ['0', '1'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "span:nth-child(-n+3)",
            ['2'],
            flags=util.HTML | util.NOCACHE
        )

        self.assert_selector(
            markup,
            "body *:nth-child(-n+3)",
            ['0', '1', '2'],
            flags=util.HTML | util.NOCACHE
        )

    def test_many_siblings(self):
        """Test many siblings."""

        import soupsieve as sv
        from bs4 import BeautifulSoup

        markup = "".join(f'<div class="c{i}">x</div>' for i in range(3200))
        soup = BeautifulSoup(markup, "html.parser")
        self.assertEqual(len(sv.select(":nth-of-type(2n+1):nth-of-type(2n+1)", soup)), 1600)

    def test_nth_child_no_parent(self):
        """Test `nth` child with no parent."""

        markup = """
        <body>
        <p id="0"></p>
        <p id="1"></p>
        <span id="2"></span>
        <span id="3"></span>
        <span id="4"></span>
        <span id="5"></span>
        <span id="6"></span>
        <p id="7"></p>
        <p id="8"></p>
        <p id="9"></p>
        <p id="10"></p>
        <span id="11"></span>
        </body>
        """

        for parser in util.available_parsers('html.parser', 'lxml', 'html5lib'):
            # Paragraph is the root. There is no document.
            markup = """<p id="1">text</p>"""
            soup = self.soup(markup, parser)
            fragment = soup.p.extract()
            self.assertTrue(sv.match("p:nth-child(1)", fragment, flags=sv.DEBUG))

    def test_nth_child_with_bad_parameters(self):
        """Test that pseudo class fails with bad parameters (basically it doesn't match)."""

        self.assert_raises(':nth-child(a)', SelectorSyntaxError)

    def test_nth_child_too_many_digits(self):
        """Test that a value with more digits than Python will convert is clamped, not an error."""

        import sys

        limit = sys.get_int_max_str_digits()
        if not limit:  # pragma: no cover
            self.skipTest('Integer string conversion is not limited')
        digits = '1' * (limit + 1)
        markup = """
        <div>
        <p id="1"></p>
        <p id="2"></p>
        <p id="3"></p>
        </div>
        """
        self.assert_selector(markup, f"p:nth-child({digits})", [], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child({digits}n)", [], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child({digits}n+1)", ['1'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child(-{digits}n+2)", ['2'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child(-n+{digits})", ['1', '2', '3'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child(n - {digits})", ['1', '2', '3'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-last-of-type(n+{digits})", [], flags=util.HTML)

    def test_nth_child_clamped(self):
        """Test that `A` and `B` are clamped to 2^31 - 1 in either direction, and smaller values are kept."""

        largest = 2 ** 31 - 1
        for value, expected in (
            (largest - 1, largest - 1),
            (largest, largest),
            (largest + 1, largest),
            (9999999999, largest),
            (10 ** 10, largest),
            (10 ** 100, largest)
        ):
            for sign, factor in (('', 1), ('+', 1), ('-', -1)):
                with self.subTest(value=value, sign=sign):
                    nth = sv.compile(f':nth-child({sign}{value}n)').selectors[0].nth[0]
                    self.assertEqual((nth.a, nth.b), (factor * expected, 0))
                    nth = sv.compile(f':nth-child({sign}{value})').selectors[0].nth[0]
                    self.assertEqual((nth.a, nth.b), (0, factor * expected))
            nth = sv.compile(f':nth-child(n - 000{value})').selectors[0].nth[0]
            self.assertEqual((nth.a, nth.b), (1, -expected))

    def test_nth_child_leading_zeros(self):
        """Leading zeros do not make a small `An+B` value too large."""

        import sys

        limit = sys.get_int_max_str_digits()
        if not limit:  # pragma: no cover
            self.skipTest('Integer string conversion is not limited')
        zeros = '0' * (limit + 1)
        markup = """
        <div>
        <p id="1"></p>
        <p id="2"></p>
        <p id="3"></p>
        </div>
        """
        self.assert_selector(markup, f"p:nth-child({zeros}1)", ['1'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child({zeros}2n+{zeros}1)", ['1', '3'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child(-{zeros}1n+{zeros}2)", ['1', '2'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child({zeros})", [], flags=util.HTML)

    def test_nth_child_huge_values(self):
        """Test `An+B` values too large for a float."""

        markup = """
        <div>
        <p id="1"></p>
        <p id="2"></p>
        <p id="3"></p>
        </div>
        """

        huge = '1' * 400
        self.assert_selector(markup, f"p:nth-child(n+{huge})", [], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child(n-{huge})", ['1', '2', '3'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child(-n+{huge})", ['1', '2', '3'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child(-n-{huge})", [], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child({huge}n+1)", ['1'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child(-{huge}n+2)", ['2'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-child(n+{huge} of p)", [], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-last-child(n-{huge})", ['1', '2', '3'], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-of-type(n+{huge})", [], flags=util.HTML)
        self.assert_selector(markup, f"p:nth-last-of-type(-n+{huge})", ['1', '2', '3'], flags=util.HTML)

    def test_nth_child_large_steps(self):
        """Test the step of `An+B` with a value at the clamping limit, 2^31 - 1, and one clamped to it."""

        markup = """
        <div>
        <p id="1"></p>
        <p id="2"></p>
        <p id="3"></p>
        <p id="4"></p>
        <p id="5"></p>
        <p id="6"></p>
        </div>
        """

        for value in ('2147483647', '100000000000000000'):
            with self.subTest(value=value):
                # `(index + 2^31 - 1) % 3 == 0`, so `index % 3 == 2`
                self.assert_selector(markup, f"p:nth-child(3n-{value})", ['2', '5'], flags=util.HTML)
                self.assert_selector(markup, f"p:nth-child(3n+{value})", [], flags=util.HTML)
                # `(2^31 - 1 - index) % 3 == 0`, so `index % 3 == 1`
                self.assert_selector(markup, f"p:nth-child(-3n+{value})", ['1', '4'], flags=util.HTML)
                self.assert_selector(markup, f"p:nth-child({value}n+3)", ['3'], flags=util.HTML)

    def test_nth_child_an_plus_b_boundaries(self):
        """Test `An+B` forms whose sequence steps onto index 0 or the last child."""

        markup = """
        <body>
        <i id="0"></i>
        <i id="1"></i>
        <i id="2"></i>
        <i id="3"></i>
        <i id="4"></i>
        </body>
        """

        # `B < 1` sequences whose first valid index is > 1 or is all indices
        self.assert_selector(markup, "i:nth-child(2n-2)", ['1', '3'], flags=util.HTML)
        self.assert_selector(
            markup, "i:nth-child(n-1)", ['0', '1', '2', '3', '4'], flags=util.HTML
        )
        # `B` equal to the child count (index lands on the last child)
        self.assert_selector(markup, "i:nth-child(n+5)", ['4'], flags=util.HTML)
        self.assert_selector(markup, "i:nth-child(2n+5)", ['4'], flags=util.HTML)
        # same boundaries, counted from the end
        self.assert_selector(
            markup, "i:nth-last-child(2n-2)", ['1', '3'], flags=util.HTML
        )
        self.assert_selector(markup, "i:nth-last-child(n+5)", ['0'], flags=util.HTML)
