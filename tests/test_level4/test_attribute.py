"""Test attribute selectors."""
import bs4
import pytest
import soupsieve
from .. import util
from soupsieve import SelectorSyntaxError


class TestAttribute(util.TestCase):
    """Test attribute selectors."""

    MARKUP = """
    <div>
    <p type="TEST" id="0" class="somewordshere">Some text <span id="1"> in a paragraph</span>.</p>
    <a type="test" id="2" href="http://google.com">Link</a>
    <span id="3" class="herewords">Direct child</span>
    <pre id="pre" class="wordshere">
    <span id="4">Child 1</span>
    <span id="5">Child 2</span>
    <span id="6">Child 3</span>
    </pre>
    </div>
    """

    def test_attribute_forced_case_insensitive(self):
        """Test attribute value case insensitivity."""

        self.assert_selector(
            self.MARKUP,
            "[class*=WORDS]",
            [],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            "[class*=WORDS i]",
            ["0", "3", "pre"],
            flags=util.HTML
        )

    def test_attribute_case_insensitive_flag_spacing(self):
        """Test attribute value case insensitivity spacing."""

        self.assert_selector(
            self.MARKUP,
            "[class*=WORDSi]",
            [],
            flags=util.HTML
        )

        self.assert_selector(
            self.MARKUP,
            "[class*='WORDS'i]",
            ["0", "3", "pre"],
            flags=util.HTML
        )

    def test_attribute_forced_case_insensitive_xml(self):
        """Test that attribute value case insensitivity can be forced in XML."""

        self.assert_selector(
            self.MARKUP,
            '[type="test" i]',
            ['0', '2'],
            flags=util.XML
        )

    def test_attribute_forced_case_insensitive_xhtml(self):
        """Test that attribute value case insensitivity can be forced in XHTML."""

        self.assert_selector(
            self.wrap_xhtml(self.MARKUP),
            '[type="test" i]',
            ['0', '2'],
            flags=util.XML
        )

    def test_attribute_forced_case_needs_value(self):
        """Test attribute value case insensitivity requires a value."""

        self.assert_raises('[id i]', SelectorSyntaxError)

    def test_attribute_type_case_sensitive(self):
        """Type is treated as case insensitive in HTML, so test that we can force the opposite."""

        self.assert_selector(
            self.MARKUP,
            '[type="test" s]',
            ['2'],
            flags=util.HTML
        )

    def test_attribute_escaped_flag(self):
        """Test that the case flag is an identifier, so it can be written with escapes."""

        markup = '<p id="1" title="A"></p><p id="2" title="a"></p>'
        for selector, expected in (
            (r'[title=a \69]', ['1', '2']),
            (r'[title=a \49 ]', ['1', '2']),
            (r'[title="a"\i]', ['1', '2']),
            (r'[title=a \73]', ['2']),
            (r'[title=a \000053]', ['2'])
        ):
            with self.subTest(selector=selector):
                self.assert_selector(markup, selector, expected, flags=util.HTML)

        for selector in (r'[title=a \6a]', r'[title=a \69 i]', r'[title=a i\69]', r'[title=a \0000069]'):
            with self.subTest(selector=selector):
                self.assert_raises(selector, SelectorSyntaxError)

    @util.requires_html5lib
    def test_attribute_prefix_type_case(self):
        """Test that the values of attributes such as `type` only ignore case by default without a prefix."""

        import soupsieve as sv
        from bs4.element import NamespacedAttribute

        xhtml = 'http://www.w3.org/1999/xhtml'
        soup = self.soup('<p id="1" type="A"></p><p id="2"></p>', 'html5lib')
        soup.find(id='2')[NamespacedAttribute('h', 'type', xhtml)] = 'A'
        for selector, expected in (
            ('[type=a]', ['1']),
            ('h|*[type=a]', ['1']),
            ('[|type=a]', ['1']),
            ('[*|type=a]', []),
            ('[h|type=a]', []),
            ('[*|type=A]', ['1', '2']),
            ('[h|type=A]', ['2']),
            ('[*|type=a i]', ['1', '2']),
            ('p[*|type!=a]', ['1', '2'])
        ):
            with self.subTest(selector=selector):
                self.assertEqual([el['id'] for el in sv.select(selector, soup, namespaces={'h': xhtml})], expected)


@pytest.fixture(params=['html.parser', 'html5lib', 'lxml', 'xml'])
def parser(request):
    """Exercise HTML parsers and the XML parser when available."""
    if request.param == 'html5lib':
        pytest.importorskip('html5lib')
    elif request.param in ('lxml', 'xml'):
        pytest.importorskip('lxml')
    return request.param


@pytest.mark.parametrize(
    ('operator', 'ascii_value', 'unicode_value'),
    [
        ('=', 'S', '\u017f'),
        ('^=', 'Start', '\u017ftart'),
        ('$=', 'endS', 'end\u017f'),
        ('*=', 'aSb', 'a\u017fb'),
        ('~=', 'a S b', 'a \u017f b'),
        ('|=', 'S-end', '\u017f-end'),
    ],
)
def test_explicit_i_folds_ascii_only(parser, operator, ascii_value, unicode_value):
    """Match ASCII case but not Unicode lookalikes for each operator."""
    markup = f'<root><a id="ascii" data-x="{ascii_value}"></a><a id="unicode" data-x="{unicode_value}"></a></root>'
    soup = bs4.BeautifulSoup(markup, parser)
    assert [node['id'] for node in soupsieve.select(f'[data-x{operator}"s" i]', soup)] == ['ascii']


@pytest.mark.parametrize(
    ('selector_value', 'other_value'),
    [('s', '\u017f'), ('k', '\u212a'), ('i', 'İ'), ('i', '\u0131'), ('é', 'É')],
)
def test_explicit_i_preserves_unicode_case(parser, selector_value, other_value):
    """Match identical non-ASCII values without Unicode case folding."""
    markup = f'<root><a id="same" data-x="{selector_value}"></a><a id="different" data-x="{other_value}"></a></root>'
    soup = bs4.BeautifulSoup(markup, parser)
    assert [node['id'] for node in soupsieve.select(f'[data-x="{selector_value}" i]', soup)] == ['same']


def test_explicit_i_not_equal_extension(parser):
    """Apply ASCII-only matching to Soup Sieve's not-equal extension."""
    markup = '<root><a id="ascii" data-x="S"></a><a id="unicode" data-x="\u017f"></a></root>'
    soup = bs4.BeautifulSoup(markup, parser)
    assert [node['id'] for node in soupsieve.select('a[data-x!="s" i]', soup)] == ['unicode']


@pytest.mark.parametrize('operator', ['*=', '$=', '~='])
def test_explicit_i_handles_newlines(parser, operator):
    """Keep matching across and around newlines."""
    soup = bs4.BeautifulSoup('<root><a id="match" data-x="prefix&#10;S"></a></root>', parser)
    assert [node['id'] for node in soupsieve.select(f'[data-x{operator}"s" i]', soup)] == ['match']


@pytest.mark.parametrize('flag', ['i', 'I', 's', 'S'])
def test_case_flag_is_ascii_case_insensitive(flag):
    """Accept the case flag in either ASCII case."""
    soup = bs4.BeautifulSoup('<root><a id="upper" data-x="B"></a><a id="lower" data-x="b"></a></root>', 'html.parser')
    expected = ['upper', 'lower'] if flag in 'iI' else ['lower']
    assert [node['id'] for node in soupsieve.select(f'[data-x="b" {flag}]', soup)] == expected


@pytest.mark.parametrize('flag', ['\u017f', '\u0130', '\u0131'])
def test_case_flag_rejects_unicode_lookalikes(flag):
    """Reject non-ASCII characters that Unicode case folding equates with `s` or `i`."""
    with pytest.raises(soupsieve.SelectorSyntaxError):
        soupsieve.compile(f'[data-x="b" {flag}]')
