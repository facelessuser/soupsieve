"""Test enabled selectors."""
from .. import util


class TestEnabled(util.TestCase):
    """Test enabled selectors."""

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
      <optgroup id="opt-enable">
        <option id="7" disabled>option</option>
      </optgroup>
      <optgroup id="8" disabled>
        <option id="9">option</option>
      </optgroup>
      <a href="" id="link">text</a>
    </form>
    </body>
    """

    MAKRUP_NESTED = """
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
      <optgroup id="opt-enable">
        <option id="7" disabled>option</option>
      </optgroup>
      <optgroup id="8" disabled>
        <option id="9">option</option>
      </optgroup>
      <a href="" id="link">text</a>
    </form>
    </body>
    """

    def test_enable_html5(self):
        """
        Test enable in the HTML5 parser.

        `:any-link`
        Form elements that have `disabled`.
        Form elements that are children of a disabled `fieldset`, but not it's `legend`.
        """

        self.assert_selector(
            self.MARKUP,
            ":enabled",
            ['1', '2', 'opt-enable'],
            flags=util.HTML5
        )

    def test_enable_lxml(self):
        """
        Test enable in the `lxml` HTML parser.

        `:any-link`
        Form elements that have `disabled`.
        Form elements that are children of a disabled `fieldset`, but not it's `legend`.
        """

        self.assert_selector(
            self.MARKUP,
            ":enabled",
            ['1', 'opt-enable'],
            flags=util.LXML_HTML
        )

    def test_enable_python(self):
        """
        Test enable in the built-in HTML parser.

        `:any-link`
        Form elements that have `disabled`.
        Form elements that are children of a disabled `fieldset`, but not it's `legend`.
        """

        self.assert_selector(
            self.MARKUP,
            ":enabled",
            ['1', '2', 'opt-enable'],
            flags=util.PYHTML
        )

    def test_enable_with_nested_disabled_form_html5(self):
        """Test enable in the HTML5 parser."""

        self.assert_selector(
            self.MAKRUP_NESTED,
            ":enabled",
            ['1', '2', 'opt-enable', 'b', '3'],
            flags=util.HTML5
        )

    def test_enable_with_nested_disabled_form_lxml(self):
        """Test enable in the `lxml` HTML parser."""

        self.assert_selector(
            self.MAKRUP_NESTED,
            ":enabled",
            ['1', 'opt-enable'],
            flags=util.LXML_HTML
        )

    def test_enable_with_nested_disabled_form_python(self):
        """Test enable in the built-in HTML parser."""

        self.assert_selector(
            self.MAKRUP_NESTED,
            ":enabled",
            ['1', '2', 'opt-enable', 'b', '3'],
            flags=util.PYHTML
        )

    def test_enable_select(self):
        """Test `:enabled` skips the `option` and `optgroup` elements of a disabled `select`."""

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
              <select id="9">
                <option id="10"></option>
              </select>
            </fieldset>
            </form>
            """,
            ":enabled",
            ['4', '5', '6', '7'],
            flags=util.HTML
        )

    def test_enable_hidden_input(self):
        """Test `:enabled` matches a hidden `input` that is not disabled."""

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
            ":enabled",
            ['0', '1', '6'],
            flags=util.HTML
        )

    def test_enable_optgroup_wrapper(self):
        """Test `:enabled` skips an `option` in a disabled `optgroup` through a wrapper, but not past a boundary."""

        self.assert_selector(
            """
            <form>
            <select id="0">
              <optgroup id="1" disabled>
                <div><option id="2"></option></div>
              </optgroup>
              <optgroup id="3">
                <div><option id="4"></option></div>
              </optgroup>
            </select>
            <optgroup id="5" disabled>
              <datalist><option id="6"></option></datalist>
            </optgroup>
            </form>
            """,
            ":enabled",
            ['0', '3', '4', '6'],
            flags=util.HTML
        )
