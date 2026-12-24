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
        """Test that a value with more digits than Python will convert is a syntax error."""

        import sys

        limit = sys.get_int_max_str_digits()
        if not limit:  # pragma: no cover
            self.skipTest('Integer string conversion is not limited')
        digits = '1' * (limit + 1)
        self.assert_raises(f':nth-child({digits})', SelectorSyntaxError)
        self.assert_raises(f':nth-child({digits}n)', SelectorSyntaxError)
        self.assert_raises(f':nth-last-of-type(n+{digits})', SelectorSyntaxError)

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

    def test_nth_child_imprecise_float_values(self):
        """Test `An+B` values above 2^53, which a float can't hold exactly."""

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

        # `(index + 10^17) % 3 == 0`, so `index % 3 == 2`
        self.assert_selector(markup, "p:nth-child(3n-100000000000000000)", ['2', '5'], flags=util.HTML)
        self.assert_selector(markup, "p:nth-child(3n+100000000000000000)", [], flags=util.HTML)
        # `(10^17 - index) % 3 == 0`, so `index % 3 == 1`
        self.assert_selector(markup, "p:nth-child(-3n+100000000000000000)", ['1', '4'], flags=util.HTML)
        self.assert_selector(markup, "p:nth-child(100000000000000000n+3)", ['3'], flags=util.HTML)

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
