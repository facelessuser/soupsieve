"""Test disabled selectors."""
from .. import util


class TestDisabled(util.TestCase):
    """Test disabled selectors."""

    MARKUP = """
    <body>
    <form action="#">
      <fieldset id='a' disabled>
        <legend>
          Simple fieldset <input type="radio" id="1" checked>
          <fieldset id='b' disabled>
            <legend>Simple fieldset <input type="radio" id="2" checked></legend>
            <input type="radio" id="3" checked>
            <label for="radio">radio</label>
          </fieldset>
        </legend>
        <fieldset id='c' disabled>
          <legend>Simple fieldset <input type="radio" id="4" checked></legend>
          <input type="radio" id="5" checked>
          <label for="radio">radio</label>
        </fieldset>
        <input type="radio" id="6" checked>
        <label for="radio">radio</label>
      </fieldset>
      <optgroup>
        <option id="7" disabled>option</option>
      </optgroup>
      <optgroup id="8" disabled>
        <option id="9">option</option>
      </optgroup>
    </form>
    </body>
    """

    MARKUP_NESTED = """
    <body>
    <form action="#">
      <fieldset id='a' disabled>
        <legend>
          Simple fieldset <input type="radio" id="1" checked>
          <fieldset id='b'>
            <legend>Simple fieldset <input type="radio" id="2" checked></legend>
            <input type="radio" id="3" checked>
            <label for="radio">radio</label>
          </fieldset>
        </legend>
        <fieldset id='c' disabled>
          <legend>Simple fieldset <input type="radio" id="4" checked></legend>
          <input type="radio" id="5" checked>
          <label for="radio">radio</label>
        </fieldset>
        <input type="radio" id="6" checked>
        <label for="radio">radio</label>
      </fieldset>
      <optgroup>
        <option id="7" disabled>option</option>
      </optgroup>
      <optgroup id="8" disabled>
        <option id="9">option</option>
      </optgroup>
    </form>
    </body>
    """

    def test_disabled_html5(self):
        """
        Test disabled for HTML5 parser.

        Form elements that have `disabled`.
        `option` that is child of disabled `optgroup`.
        Form elements that are children of a disabled `fieldset`, but not it's `legend`.
        """

        self.assert_selector(
            self.MARKUP,
            ":disabled",
            ['3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c'],
            flags=util.HTML5
        )

    def test_disabled_lxml(self):
        """
        Test disabled for `lxml` HTML parser.

        Form elements that have `disabled`.
        `option` that is child of disabled `optgroup`.
        Form elements that are children of a disabled `fieldset`, but not it's `legend`.
        """

        self.assert_selector(
            self.MARKUP,
            ":disabled",
            ['2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c'],
            flags=util.LXML_HTML
        )

    def test_disabled_python(self):
        """
        Test disabled for the built-in HTML parser.

        Form elements that have `disabled`.
        `option` that is child of disabled `optgroup`.
        Form elements that are children of a disabled `fieldset`, but not it's `legend`.
        """

        self.assert_selector(
            self.MARKUP,
            ":disabled",
            ['3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c'],
            flags=util.PYHTML
        )

    def test_disabled_with_nested_disabled_form_html5(self):
        """Test disabled (with nested disabled forms) in the built-in HTML parser."""

        self.assert_selector(
            self.MARKUP_NESTED,
            ":disabled",
            ['4', '5', '6', '7', '8', '9', 'a', 'c'],
            flags=util.HTML5
        )

    def test_disabled_with_nested_disabled_form_lxml(self):
        """Test disabled (with nested disabled forms) in the `lxml` HTML parser."""

        self.assert_selector(
            self.MARKUP_NESTED,
            ":disabled",
            ['2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c'],
            flags=util.LXML_HTML
        )

    def test_disabled_with_nested_disabled_form_python(self):
        """Test disabled (with nested disabled forms) the built-in HTML parser."""

        self.assert_selector(
            self.MARKUP_NESTED,
            ":disabled",
            ['4', '5', '6', '7', '8', '9', 'a', 'c'],
            flags=util.PYHTML
        )

    def test_disabled_with_nested_optgroup(self):
        """Test `:disabled` only selects `option` elements whose closest `optgroup` parent is disabled."""

        self.assert_selector(
            """
            <optgroup id="0" disabled>
               <option id="1"></option>
               <optgroup id="3">
                   <option id="4"></option>
               </optgroup>
            </optgroup>
            """,
            ":disabled",
            ['0', '1'],
            flags=util.HTML
        )

    def test_disabled_select(self):
        """Test `:disabled` selects the `option` and `optgroup` elements of a disabled `select`."""

        self.assert_selector(
            """
            <form>
            <select id="0" disabled>
              <option id="1"></option>
              <optgroup id="2">
                <option id="3"></option>
              </optgroup>
            </select>
            <select id="4">
              <option id="5"></option>
              <optgroup id="6">
                <option id="7"></option>
              </optgroup>
            </select>
            <fieldset id="8" disabled>
              <legend>
                <select id="9">
                  <option id="10"></option>
                </select>
              </legend>
              <select id="11">
                <option id="12"></option>
              </select>
              <div>
                <select id="13">
                  <optgroup id="14">
                    <option id="15"></option>
                  </optgroup>
                </select>
              </div>
            </fieldset>
            <datalist id="16">
              <option id="17"></option>
            </datalist>
            <select id="18" disabled>
              <div>
                <option id="19"></option>
              </div>
            </select>
            </form>
            """,
            ":disabled",
            ['0', '1', '2', '3', '8', '11', '12', '13', '14', '15', '18', '19'],
            flags=util.HTML
        )

    def test_disabled_hidden_input(self):
        """Test `:disabled` matches a hidden `input` that is disabled directly or by a disabled `fieldset`."""

        self.assert_selector(
            """
            <form>
            <input type="hidden" id="0">
            <input type="HIDDEN" id="1">
            <input type="hidden" id="2" disabled>
            <fieldset id="3" disabled>
              <input type="hidden" id="4">
            </fieldset>
            <fieldset id="5" disabled>
              <legend><input type="hidden" id="6"></legend>
            </fieldset>
            </form>
            """,
            ":disabled",
            ['2', '3', '4', '5'],
            flags=util.HTML
        )

    def test_disabled_optgroup_wrapper(self):
        """Test `:disabled` selects an `option` in a disabled `optgroup` through a wrapper, but not past a boundary."""

        self.assert_selector(
            """
            <form>
            <select>
              <optgroup id="0" disabled>
                <div><option id="1"></option></div>
                <option id="2"></option>
              </optgroup>
              <optgroup id="3">
                <div><option id="4"></option></div>
              </optgroup>
            </select>
            <optgroup id="5" disabled>
              <span><option id="6"></option></span>
              <datalist id="7"><option id="8"></option></datalist>
              <div><select id="9"><option id="10"></option></select></div>
            </optgroup>
            </form>
            """,
            ":disabled",
            ['0', '1', '2', '5', '6'],
            flags=util.HTML
        )

    def test_disabled_nesting_xhtml(self):
        """
        Test `:disabled` with an `option` or `optgroup` nested in another element in XHTML.

        Only the nearest `optgroup` of an `option` disables it, and an `option` or an `optgroup` that is nested
        in another `option` or `optgroup`, or in a `hr` or `datalist`, is not in the `select`.
        """

        markup = self.wrap_xhtml("""
        <select id="0" disabled="disabled">
          <optgroup id="1">
            <option id="2"/>
            <optgroup id="3"><option id="4"/></optgroup>
          </optgroup>
          <option id="5">
            <optgroup id="6"/>
            <option id="7"/>
          </option>
          <hr><option id="8"/></hr>
          <datalist id="9"><option id="10"/></datalist>
        </select>
        <optgroup id="11" disabled="disabled">
          <optgroup id="12"><option id="13"/></optgroup>
          <option id="14"><option id="15"/></option>
        </optgroup>
        <optgroup id="16">
          <select id="17"><option id="18"/></select>
        </optgroup>
        """)

        self.assert_selector(
            markup,
            ":disabled",
            ['0', '1', '2', '5', '11', '14'],
            flags=util.XHTML
        )

    def test_disabled_option_in_legend(self):
        """Test `:disabled` with an `option` in the first or a later `legend` of a disabled `fieldset`."""

        self.assert_selector(
            """
            <form>
            <fieldset id="0" disabled>
              <div></div>
              <legend>
                <select id="1"><optgroup id="2"><option id="3"></option></optgroup></select>
              </legend>
              <legend>
                <select id="4"><optgroup id="5"><option id="6"></option></optgroup></select>
              </legend>
            </fieldset>
            </form>
            """,
            ":disabled",
            ['0', '4', '5', '6'],
            flags=util.HTML
        )

    MARKUP_FOREIGN = """
    <fieldset id="0" disabled>
      <legend><svg><foreignObject><input id="1"></foreignObject></svg></legend>
      <svg>
        <foreignObject>
          <input id="2" type="number" min="1" value="0">
          <div><button id="3"></button></div>
          <fieldset id="4"><legend><input id="5"></legend></fieldset>
        </foreignObject>
      </svg>
      <math><annotation-xml encoding="text/html"><textarea id="6"></textarea></annotation-xml></math>
      <legend><input id="7"></legend>
    </fieldset>
    <fieldset id="8"><svg><foreignObject><input id="9"></foreignObject></svg></fieldset>
    """

    def test_disabled_fieldset_foreign(self):
        """Test `:disabled` in a disabled `fieldset` when an SVG or MathML element is in between."""

        self.assert_selector(
            self.MARKUP_FOREIGN,
            ":disabled",
            ['0', '2', '3', '4', '5', '6', '7'],
            flags=util.HTML
        )

    def test_disabled_fieldset_foreign_dependents(self):
        """Test the pseudo-classes that depend on `:disabled` when an SVG or MathML element is in between."""

        for selector, ids in (
            (":enabled", ['1', '8', '9']),
            ("input:read-write", ['1', '9']),
            (":out-of-range", [])
        ):
            with self.subTest(selector=selector):
                self.assert_selector(self.MARKUP_FOREIGN, selector, ids, flags=util.HTML)

    def test_disabled_fieldset_foreign_legend(self):
        """Test `:disabled` when an SVG `legend` comes before the first HTML `legend` of a disabled `fieldset`."""

        self.assert_selector(
            self.wrap_xhtml("""
            <fieldset id="0" disabled="disabled">
              <legend xmlns="http://www.w3.org/2000/svg"><input xmlns="http://www.w3.org/1999/xhtml" id="1"/></legend>
              <legend><input id="2"/></legend>
              <legend><input id="3"/></legend>
            </fieldset>
            """),
            ":disabled",
            ['0', '1', '3'],
            flags=util.XHTML
        )

    def test_disabled_fieldset_foreign_select(self):
        """Test `:disabled` agrees on a `select` and its options when an SVG element is in between."""

        self.assert_selector(
            """
            <fieldset id="0" disabled>
              <svg><foreignObject>
                <select id="1"><optgroup id="2"><option id="3"></option></optgroup></select>
              </foreignObject></svg>
            </fieldset>
            """,
            ":disabled",
            ['0', '1', '2', '3'],
            flags=util.HTML
        )

    def test_disabled_fieldset_nested_legend(self):
        """Test `:disabled` only exempts a `legend` that is a child of the disabled `fieldset`."""

        self.assert_selector(
            """
            <fieldset id="0" disabled>
              <svg><foreignObject><legend><input id="1"></legend></foreignObject></svg>
              <div><legend><input id="2"></legend></div>
              <legend><input id="3"></legend>
            </fieldset>
            """,
            ":disabled",
            ['0', '1', '2'],
            flags=util.HTML
        )

    def test_disabled_foreign_fieldset(self):
        """Test `:disabled` ignores a `fieldset` and form elements that are not HTML elements."""

        self.assert_selector(
            self.wrap_xhtml("""
            <fieldset xmlns="http://www.w3.org/2000/svg" id="0" disabled="disabled">
              <input xmlns="http://www.w3.org/1999/xhtml" id="1"/>
            </fieldset>
            <fieldset id="2" disabled="disabled">
              <input xmlns="http://www.w3.org/2000/svg" id="3" disabled="disabled"/>
            </fieldset>
            """),
            ":disabled",
            ['2'],
            flags=util.XHTML
        )
