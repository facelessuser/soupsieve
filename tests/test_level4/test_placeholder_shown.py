"""Test placeholder shown selectors."""
from .. import util
import soupsieve as sv


class TestPlaceholderShown(util.TestCase):
    """Test placeholder shown selectors."""

    def test_placeholder_shown(self):
        """Test placeholder shown."""

        markup = """
        <!-- These have a placeholder, even an empty one. -->
        <input id="0" placeholder="This is some text">
        <textarea id="1" placeholder="This is some text"></textarea>
        <input id="2" placeholder="">

        <!-- This does not have a placeholder. -->
        <input id="3">

        <!-- All types that should register has having a placeholder. -->
        <input id="4" type="email" placeholder="This is some text">
        <input id="5" type="number" placeholder="This is some text">
        <input id="6" type="password" placeholder="This is some text">
        <input id="7" type="search" placeholder="This is some text">
        <input id="8" type="tel" placeholder="This is some text">
        <input id="9" type="text" placeholder="This is some text">
        <input id="10" type="url" placeholder="This is some text">
        <input id="11" type="" placeholder="This is some text">
        <input id="12" type placeholder="This is some text">

        <!-- Types that should not register has having a placeholder. -->
        <input id="13" type="button" placeholder="This is some text">
        <input id="14" type="checkbox" placeholder="This is some text">
        <input id="15" type="color" placeholder="This is some text">
        <input id="16" type="date" placeholder="This is some text">
        <input id="17" type="datetime-local" placeholder="This is some text">
        <input id="18" type="file" placeholder="This is some text">
        <input id="19" type="hidden" placeholder="This is some text">
        <input id="20" type="image" placeholder="This is some text">
        <input id="21" type="month" placeholder="This is some text">
        <input id="22" type="radio" placeholder="This is some text">
        <input id="23" type="range" placeholder="This is some text">
        <input id="24" type="reset" placeholder="This is some text">
        <input id="25" type="submit" placeholder="This is some text">
        <input id="26" type="time" placeholder="This is some text">
        <input id="27" type="week" placeholder="This is some text">

        <!-- Value will not override this instance as value is empty. -->
        <input id="28" type placeholder="This is some text" value="">

        <!-- Value will override this input -->
        <input id="29" type placeholder="This is some text" value="Actual value">

        <!-- Text area content overrides the placehold-->
        <textarea id="30" placeholder="This is some text">Value</textarea>
        <textarea id="31" placeholder="This is some text">


        </textarea>

        <!-- Text area is still considered empty with a single new line (does not include carriage return). -->
        <textarea id="32" placeholder="This is some text">
        </textarea>
        """

        self.assert_selector(
            markup,
            ":placeholder-shown",
            ['0', '1', '2', '4', '5', '6', '7', '8', '9', '10', '11', '12', '28', '32'],
            flags=util.HTML
        )

    def test_placeholder_shown_textarea_line_feeds(self):
        """Only the first line feed in an HTML textarea can be ignored."""
        markup = (
            '<textarea id="0" placeholder="hint">\n</textarea>'
            '<textarea id="1" placeholder="hint">\n\n</textarea>'
        )
        self.assert_selector(markup, ':placeholder-shown', ['0'], flags=util.HTML | util.NOCACHE)

    @util.requires_html5lib
    def test_placeholder_shown_textarea_html5lib_element(self):
        """Use the document's parser even when matching a single element."""
        soup = self.soup('<textarea placeholder="hint">\n\n</textarea>', 'html5lib')
        self.assertFalse(sv.match(':placeholder-shown', soup.textarea))

    def test_placeholder_shown_empty_placeholder(self):
        """Test that an empty placeholder is shown when there is no value, as in browsers."""

        markup = """
        <!-- An empty placeholder is still shown. -->
        <input id="0" placeholder="">
        <input id="1" placeholder>
        <input id="2" type="search" placeholder="">
        <input id="3" type="password" placeholder="">
        <input id="4" type="text" placeholder="" value="">
        <textarea id="5" placeholder=""></textarea>
        <textarea id="6" placeholder></textarea>

        <!-- A value still hides it. -->
        <input id="7" placeholder="" value="Actual value">
        <textarea id="8" placeholder="">Value</textarea>

        <!-- Types that don't take a placeholder still don't match. -->
        <input id="9" type="checkbox" placeholder="">
        <input id="10" type="date" placeholder="">
        """

        self.assert_selector(
            markup,
            ":placeholder-shown",
            ['0', '1', '2', '3', '4', '5', '6'],
            flags=util.HTML
        )

    def test_placeholder_shown_unknown_type(self):
        """Test that an `input` with an unknown `type` is a text input."""

        markup = """
        <input id="0" type="foo" placeholder="This is some text">
        <input id="1" type="datetime" placeholder="This is some text">
        <input id="2" type=" text" placeholder="This is some text">
        <input id="3" type="CHECKBOX" placeholder="This is some text">
        """

        self.assert_selector(
            markup,
            ":placeholder-shown",
            ['0', '1', '2'],
            flags=util.HTML
        )

    def test_placeholder_shown_type_case_xhtml(self):
        """Test that the `type` of an `input` is not case sensitive in XHTML, as it is an enumerated attribute."""

        markup = self.wrap_xhtml("""
        <input id="0" type="Text" placeholder="This is some text"/>
        <input id="1" type="Number" placeholder="This is some text" value="abc"/>
        <input id="2" type="CheckBox" placeholder="This is some text"/>
        <input id="3" type="Search" placeholder="This is some text"/>
        <input id="4" type="URL" placeholder="This is some text"/>
        <input id="5" type="Tel" placeholder="This is some text"/>
        <input id="6" type="Email" placeholder="This is some text"/>
        <input id="7" type="Password" placeholder="This is some text"/>
        <input id="8" type="Date" placeholder="This is some text"/>
        <input id="9" type="Month" placeholder="This is some text"/>
        <input id="10" type="Week" placeholder="This is some text"/>
        <input id="11" type="Time" placeholder="This is some text"/>
        <input id="12" type="DateTime-Local" placeholder="This is some text"/>
        <input id="13" type="Hidden" placeholder="This is some text"/>
        """)

        self.assert_selector(
            markup,
            ":placeholder-shown",
            ['0', '1', '3', '4', '5', '6', '7'],
            flags=util.XHTML
        )

    def test_placeholder_shown_sanitized_value(self):
        """Test that an input's value is sanitized before checking that it is empty."""

        markup = """
        <!-- Line breaks are removed from the value. -->
        <input id="0" type="text" placeholder="This is some text" value="&#10;">
        <input id="1" type="password" placeholder="This is some text" value="&#13;&#10;">
        <input id="2" type="text" placeholder="This is some text" value=" ">

        <!-- Leading and trailing whitespace is removed from a URL or an email. -->
        <input id="3" type="url" placeholder="This is some text" value=" ">
        <input id="4" type="email" placeholder="This is some text" value="&#9;&#10;">
        <input id="5" type="email" placeholder="This is some text" value=" a@b ">

        <!-- A number that is not a valid floating-point number is removed. -->
        <input id="6" type="number" placeholder="This is some text" value="abc">
        <input id="7" type="number" placeholder="This is some text" value=" 7 ">
        <input id="8" type="number" placeholder="This is some text" value="+1">
        <input id="9" type="number" placeholder="This is some text" value="1.">
        <input id="10" type="number" placeholder="This is some text" value="Infinity">
        <input id="11" type="number" placeholder="This is some text" value="-.5e2">

        <!-- A number that overflows a double is removed, as in all browsers. -->
        <input id="12" type="number" placeholder="This is some text" value="1e9999">
        <input id="13" type="number" placeholder="This is some text" value="-1e9999">

        <!-- A large number that still fits in a double is kept. -->
        <input id="14" type="number" placeholder="This is some text" value="1e308">
        <input id="15" type="number" placeholder="This is some text" value="-1e308">
        """

        self.assert_selector(
            markup,
            ":placeholder-shown",
            ['0', '1', '3', '4', '6', '7', '8', '9', '10', '12', '13'],
            flags=util.HTML
        )

    def test_placeholder_shown_number_line_break(self):
        """Test that line breaks are not removed from a number, so they make it invalid, as in browsers."""

        markup = """
        <!-- A line break makes a number invalid, so it is removed. -->
        <input id="0" type="number" placeholder="This is some text" value="7&#10;">
        <input id="1" type="number" placeholder="This is some text" value="&#10;7">
        <input id="2" type="number" placeholder="This is some text" value="7&#13;">
        <input id="3" type="number" placeholder="This is some text" value="&#13;&#10;7">
        <input id="4" type="number" placeholder="This is some text" value="1&#10;2">
        <input id="5" type="number" placeholder="This is some text" value="&#10;">

        <!-- A valid number is kept. -->
        <input id="6" type="number" placeholder="This is some text" value="7">
        <input id="7" type="number" placeholder="This is some text" value="12">

        <!-- Line breaks are still removed from text-like inputs. -->
        <input id="8" type="text" placeholder="This is some text" value="7&#10;">
        <input id="9" type="tel" placeholder="This is some text" value="&#13;&#10;">
        """

        self.assert_selector(
            markup,
            ":placeholder-shown",
            ['0', '1', '2', '3', '4', '5', '9'],
            flags=util.HTML
        )

    def test_placeholder_shown_deeply_nested(self):
        """Test that the text of elements that can't show a placeholder is not checked in a deeply nested document."""

        from bs4 import BeautifulSoup
        from unittest import mock

        n = 32
        soup = BeautifulSoup(
            '<form><ul>' + '<li>' * n + '<input placeholder="a"><textarea placeholder="a"></textarea>',
            'html.parser'
        )
        get_own_text = sv.css_match.CSSMatch.get_own_text
        for selector, matches, checks in (
            (':placeholder-shown', 2, 1),
            (':not(:placeholder-shown)', n + 2, 1),
            # Stops at the `input`, which is found before the `textarea`.
            ('form:has(:placeholder-shown)', 1, 0)
        ):
            with mock.patch.object(
                sv.css_match.CSSMatch, "get_own_text", autospec=True, side_effect=get_own_text
            ) as patched:
                self.assertEqual(len(sv.select(selector, soup)), matches)
            self.assertEqual(patched.call_count, checks)

    def test_placeholder_shown_child_elements(self):
        """Test that only the text directly under a `textarea` is its value."""

        markup = """
        <html xmlns="http://www.w3.org/1999/xhtml"><body>
        <textarea id="0" placeholder="This is some text"><b>text</b></textarea>
        <textarea id="1" placeholder="This is some text"><b>text</b>text</textarea>
        <textarea id="2" placeholder="This is some text">&#10;<b>text</b></textarea>
        <textarea id="3" placeholder="This is some text">&#10;<b>text</b>&#10;</textarea>
        <textarea id="4" placeholder="This is some text"><textarea id="5" placeholder="a">text</textarea></textarea>
        </body></html>
        """

        self.assert_selector(
            markup,
            ":placeholder-shown",
            ['0', '4'],
            flags=util.XHTML
        )

    def test_placeholder_shown_xhtml_newline(self):
        """Test that a new line is content in XHTML, as only an HTML parser drops it."""

        markup = """
        <html xmlns="http://www.w3.org/1999/xhtml"><body>
        <textarea id="0" placeholder="This is some text"></textarea>
        <textarea id="1" placeholder="This is some text">&#10;</textarea>
        <textarea id="2" placeholder="This is some text">&#10;&#10;</textarea>
        <textarea id="3" placeholder="This is some text"> </textarea>
        <textarea id="4" placeholder="This is some text"><!-- comment --></textarea>
        </body></html>
        """

        self.assert_selector(
            markup,
            ":placeholder-shown",
            ['0', '4'],
            flags=util.XHTML
        )

    @util.requires_lxml
    def test_placeholder_shown_nested_textarea(self):
        """Test that the text of nested `textarea` elements is not checked again for each ancestor."""

        from bs4 import BeautifulSoup
        from unittest import mock

        n = 32
        is_content_string = sv.css_match.CSSMatch.is_content_string
        for text, matches in (('', n), ('a', 0)):
            soup = BeautifulSoup(
                '<html xmlns="http://www.w3.org/1999/xhtml"><body>' +
                f'<textarea placeholder="a">{text}' * n + '</textarea>' * n +
                '</body></html>',
                'lxml-xml'
            )
            with mock.patch.object(
                sv.css_match.CSSMatch, "is_content_string", side_effect=is_content_string
            ) as patched:
                self.assertEqual(len(sv.select(':placeholder-shown', soup)), matches)
            # Each `textarea` only checks its own children: at most a text node and another `textarea`.
            self.assertLessEqual(patched.call_count, 2 * n)
