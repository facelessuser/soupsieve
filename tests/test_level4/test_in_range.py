"""Test in range selectors."""
import sys
from soupsieve.css_match import Inputs
from .. import util


class TestInRange(util.TestCase):
    """Test in range selectors."""

    BARRED_TYPES = (
        ('number', 'min="0" max="10"', '50', '5'),
        ('date', 'min="2000-01-01" max="2010-01-01"', '2020-01-01', '2005-01-01'),
        ('month', 'min="2000-01" max="2010-01"', '2020-01', '2005-01'),
        ('week', 'min="2000-W01" max="2010-W01"', '2020-W01', '2005-W01'),
        ('time', 'min="01:00" max="02:00"', '03:00', '01:30'),
        ('datetime-local', 'min="2000-01-01T00:00" max="2010-01-01T00:00"', '2020-01-01T00:00', '2005-01-01T00:00'),
    )

    def barred_markup(self):
        """
        Inputs of every type that are barred from constraint validation, which match neither selector.

        Ids are `<type>-<in|out>-<case>`: `plain` and `legend` (the first `legend` of a disabled
        `fieldset` is not disabled) are evaluated as usual; the rest are barred.
        """

        markup = []
        for itype, bounds, out_value, in_value in self.BARRED_TYPES:
            for kind, value in (('out', out_value), ('in', in_value)):
                attrs = f'type="{itype}" {bounds} value="{value}"'
                prefix = f'{itype}-{kind}'
                markup.extend((
                    f'<input id="{prefix}-plain" {attrs}>',
                    f'<input id="{prefix}-disabled" {attrs} disabled>',
                    f'<input id="{prefix}-readonly" {attrs} readonly>',
                    f'<fieldset disabled><input id="{prefix}-fieldset" {attrs}></fieldset>',
                    f'<fieldset disabled><legend><input id="{prefix}-legend" {attrs}></legend></fieldset>',
                    f'<datalist><input id="{prefix}-datalist" {attrs}></datalist>',
                ))
        return '\n'.join(markup)

    def test_in_range_numeric_exponents(self):
        """Match numeric values and bounds written in scientific notation."""

        markup = """
        <input id="0" type="number" min="1e1" max="2E1" value="15">
        <input id="1" type="number" min="1E-1" value="0.05">
        <input id="2" type="number" max="2e+1" value="25">
        <input id="3" type="number" min="0" max="10" value="1e2">
        <input id="4" type="number" min="-20" max="-10" value="-1.5e1">
        <input id="5" type="number" min="0" max="1" value=".5E+0">
        <input id="6" type="number" min="0" max="10" value="1e">
        <input id="7" type="number" min="0" max="10" value="1e9999">
        <input id="8" type="number" min="1e+" max="2e-" value="5">
        <input id="9" type="number" min="1e9999" max="10" value="5">
        <input id="10" type="number" min="0" max="10" value="1E-1">
        """

        # A range input clamps its value to its minimum and maximum, so it is in range when its maximum is not
        # less than its minimum, as in all of these
        for itype, expected in (
            ('number', ['0', '4', '5', '6', '7', '9', '10']),
            ('range', [str(i) for i in range(11)])
        ):
            self.assert_selector(
                markup.replace('type="number"', f'type="{itype}"'),
                ':in-range',
                expected,
                flags=util.HTML
            )

    def test_in_range_number(self):
        """Test in range number."""

        markup = """
        <!-- These should all match -->
        <input id="0" type="number" min="0" max="10" value="5">
        <input id="1" type="number" min="-1" max="10" value="5">
        <input id="2" type="number" min="2.2" max="8.8" value="5.2">
        <input id="3" type="number" min="2.2" value="5.2">
        <input id="4" type="number" max="8.8" value="5.2">
        <input id="5" type="number" min="2.2" value="2.2">
        <input id="6" type="number" max="8.8" value="8.8">
        <input id="7" type="number" max="8.8">
        <input id="8" type="number" max="8.8" value="invalid">

        <!-- These should not match -->
        <input id="9" type="number" min="0" max="10" value="-1">
        <input id="10" type="number" min="0" max="10" value="10.1">
        <input id="11" type="number" max="0" min="10" value="11">

        <!-- These cannot match -->
        <input id="12" type="number" value="10">
        <input id="13" type="number" min="invalid" value="10">
        """

        self.assert_selector(
            markup,
            ":in-range",
            ['0', '1', '2', '3', '4', '5', '6', '7', '8'],
            flags=util.HTML
        )

    def test_in_range_range(self):
        """Test in range range."""

        markup = """
        <!-- These should all match -->
        <input id="0" type="range" min="0" max="10" value="5">
        <input id="1" type="range" min="-1" max="10" value="5">
        <input id="2" type="range" min="2.2" max="8.8" value="5.2">
        <input id="3" type="range" min="2.2" value="5.2">
        <input id="4" type="range" max="8.8" value="5.2">
        <input id="5" type="range" min="2.2" value="2.2">
        <input id="6" type="range" max="8.8" value="8.8">
        <input id="7" type="range" max="8.8">
        <input id="8" type="range" max="8.8" value="invalid">

        <!-- These match too: the value is clamped to the minimum and maximum, 0 and 100 by default -->
        <input id="9" type="range" min="0" max="10" value="-1">
        <input id="10" type="range" min="0" max="10" value="10.1">
        <input id="11" type="range" value="10">
        <input id="12" type="range" min="invalid" value="10">
        <input id="13" type="range" value="150">
        <input id="15" type="RANGE" min="0" max="10" value="20">

        <!-- The maximum is less than the minimum: out of range -->
        <input id="14" type="range" min="10" max="0" value="3">
        <!-- The maximum is less than the minimum, which default to 100 and 0: out of range -->
        <input id="16" type="range" min="200">
        <input id="17" type="range" max="-5">
        <input id="18" type="range" min="invalid" max="-5">
        <input id="19" type="range" min="10" max="0" value="">

        <!-- Barred from constraint validation: neither in range nor out of range -->
        <input id="20" type="range" disabled>
        <input id="21" type="range" min="0" max="10" value="50" disabled>
        <input id="22" type="range" min="0" max="10" value="50" readonly>
        <fieldset disabled><input id="23" type="range" min="0" max="10" value="50"></fieldset>
        <datalist><input id="24" type="range" min="0" max="10" value="50"></datalist>
        <fieldset disabled><legend></legend><legend><input id="25" type="range" value="5"></legend></fieldset>

        <!-- In the first legend of a disabled fieldset: not disabled, so evaluated as usual -->
        <fieldset disabled><legend><input id="26" type="range" min="0" max="10" value="50"></legend></fieldset>
        <fieldset disabled><legend><input id="27" type="range" min="10" max="0"></legend></fieldset>
        """

        self.assert_selector(
            markup,
            ":in-range",
            [str(i) for i in range(16) if i != 14] + ['26'],
            flags=util.HTML
        )

    def test_in_range_month(self):
        """Test in range month."""

        markup = """
        <!-- These should all match -->
        <input id="0" type="month" min="1980-02" max="2004-08" value="1999-05">
        <input id="1" type="month" min="1980-02" max="2004-08" value="1980-02">
        <input id="2" type="month" min="1980-02" max="2004-08" value="2004-08">
        <input id="3" type="month" min="1980-02" value="1999-05">
        <input id="4" type="month" max="2004-08" value="1999-05">
        <input id="5" type="month" min="1980-02" max="2004-08" value="1999-13">
        <input id="6" type="month" min="1980-02" max="2004-08">

        <!-- These should not match -->
        <input id="7" type="month" min="1980-02" max="2004-08" value="1979-02">
        <input id="8" type="month" min="1980-02" max="2004-08" value="1980-01">
        <input id="9" type="month" min="1980-02" max="2004-08" value="2005-08">
        <input id="10" type="month" min="1980-02" max="2004-08" value="2004-09">

        <!-- These cannot match -->
        <input id="11" type="month" value="1999-05">
        <input id="12" type="month" min="invalid" value="1999-05">
        """

        self.assert_selector(
            markup,
            ":in-range",
            ['0', '1', '2', '3', '4', '5', '6'],
            flags=util.HTML
        )

    def test_in_range_week(self):
        """Test in range week."""

        markup = """
        <!-- These should all match -->
        <input id="0" type="week" min="1980-W53" max="2004-W20" value="1999-W05">
        <input id="1" type="week" min="1980-W53" max="2004-W20" value="1980-W53">
        <input id="2" type="week" min="1980-W53" max="2004-W20" value="2004-W20">
        <input id="4" type="week" max="2004-W20" value="1999-W05">
        <input id="5" type="week" min="1980-W53" max="2004-W20" value="2005-W53">
        <input id="6" type="week" min="1980-W53" max="2004-W20" value="2005-w52">
        <input id="7" type="week" min="1980-W53" max="2004-W20">
        <input id="8" type="week" min="1980-W53" max="2004-W20" value="1979-W53">
        <input id="9" type="week" min="1980-W53" max="2004-W20" value="1980-W52">
        <input id="14" type="week" min="10000-W01" max="10000-W52" value="10000-W53">

        <!-- These should not match -->
        <input id="3" type="week" min="1980-W53" value="1999-W05">
        <input id="10" type="week" min="1980-W53" max="2004-W20" value="2005-W20">
        <input id="11" type="week" min="1980-W53" max="2004-W20" value="2004-W21">
        <input id="15" type="week" min="10004-W01" max="10004-W52" value="10004-W53">

        <!-- These cannot match -->
        <input id="12" type="week" value="1999-W05">
        <input id="13" type="week" min="invalid" value="1999-W05">
        """

        self.assert_selector(
            markup,
            ":in-range",
            ['0', '1', '2', '4', '5', '6', '7', '8', '9', '14'],
            flags=util.HTML
        )

    def test_in_range_date(self):
        """Test in range date."""

        markup = """
        <!-- These should all match -->
        <input id="0" type="date" min="1980-02-20" max="2004-08-14" value="1999-05-16">
        <input id="1" type="date" min="1980-02-20" max="2004-08-14" value="1980-02-20">
        <input id="2" type="date" min="1980-02-20" max="2004-08-14" value="2004-08-14">
        <input id="3" type="date" min="1980-02-20" value="1999-05-16">
        <input id="4" type="date" max="2004-08-14" value="1999-05-16">
        <input id="5" type="date" min="1980-02-20" max="2004-08-14" value="1999-13-16">
        <input id="6" type="date" min="1980-02-20" max="2004-08-14">

        <!-- These should not match -->
        <input id="7" type="date" min="1980-02-20" max="2004-08-14" value="1979-02-20">
        <input id="8" type="date" min="1980-02-20" max="2004-08-14" value="1980-01-20">
        <input id="9" type="date" min="1980-02-20" max="2004-08-14" value="1980-02-19">
        <input id="10" type="date" min="1980-02-20" max="2004-08-14" value="2005-08-14">
        <input id="11" type="date" min="1980-02-20" max="2004-08-14" value="2004-09-14">
        <input id="12" type="date" min="1980-02-20" max="2004-08-14" value="2004-09-15">

        <!-- These cannot match -->
        <input id="13" type="date" value="1999-05-16">
        <input id="14" type="date" min="invalid" value="1999-05-16">
        """

        self.assert_selector(
            markup,
            ":in-range",
            ['0', '1', '2', '3', '4', '5', '6'],
            flags=util.HTML
        )

    def test_in_range_date_time(self):
        """Test in range date_time."""

        markup = """
        <!-- These should all match -->
        <input id="0" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="1999-05-16T20:20">
        <input id="1" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="1980-02-20T01:30">
        <input id="2" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="2004-08-14T18:45">
        <input id="3" type="datetime-local" min="1980-02-20T01:30" value="1999-05-16T20:20">
        <input id="4" type="datetime-local" max="2004-08-14T18:45" value="1999-05-16T20:20">
        <input id="5" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="1999-05-16T24:20">
        <input id="6" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45">
        <input id="19" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="2004-08-14T18:45:00">
        <input id="20" type="datetime-local" max="2004-08-14T18:45:30.5" value="2004-08-14T18:45:30.25">
        <input id="21" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="2004-08-14T18:45:60">

        <!-- These should not match -->
        <input id="7" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="1979-02-20T01:30">
        <input id="8" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="1980-01-20T01:30">
        <input id="9" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="1980-02-19T01:30">
        <input id="10" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="1980-02-19T00:30">
        <input id="11" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="1980-02-19T01:29">
        <input id="12" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="2005-08-14T18:45">
        <input id="13" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="2004-09-14T18:45">
        <input id="14" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="2004-08-15T18:45">
        <input id="15" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="2004-08-14T19:45">
        <input id="16" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="2004-08-14T18:46">
        <input id="22" type="datetime-local" min="1980-02-20T01:30" max="2004-08-14T18:45" value="2004-08-14T18:45:01">
        <input id="23" type="datetime-local" min="1980-02-20T01:30:30" value="1980-02-20T01:30:29">
        <input id="24" type="datetime-local" max="2004-08-14T18:45:30.5" value="2004-08-14T18:45:30.75">

        <!-- These cannot match -->
        <input id="17" type="datetime-local" value="1999-05-16T20:20">
        <input id="18" type="datetime-local" min="invalid" value="1999-05-16T20:20">
        """

        self.assert_selector(
            markup,
            ":in-range",
            ['0', '1', '2', '3', '4', '5', '6', '19', '20', '21'],
            flags=util.HTML
        )

    def test_in_range_time(self):
        """Test in range time."""

        markup = """
        <!-- These should all match -->
        <input id="0" type="time" min="01:30" max="18:45" value="10:20">
        <input id="1" type="time" max="01:30" min="18:45" value="20:20">
        <input id="2" type="time" min="01:30" max="18:45" value="01:30">
        <input id="3" type="time" min="01:30" max="18:45" value="18:45">
        <input id="4" type="time" min="01:30" value="10:20">
        <input id="5" type="time" max="18:45" value="10:20">
        <input id="6" type="time" min="01:30" max="18:45" value="24:20">
        <input id="7" type="time" min="01:30" max="18:45">
        <input id="17" type="time" min="01:30" max="18:45" value="18:45:00">
        <input id="18" type="time" min="01:30:30" max="18:45:30.5" value="18:45:30.25">
        <input id="19" type="time" min="01:30" max="18:45" value="18:45:60">

        <!-- These should not match -->
        <input id="8" type="time" min="01:30" max="18:45" value="00:30">
        <input id="9" type="time" min="01:30" max="18:45" value="01:29">
        <input id="10" type="time" min="01:30" max="18:45" value="19:45">
        <input id="11" type="time" min="01:30" max="18:45" value="18:46">
        <input id="12" type="time" max="01:30" min="18:45" value="02:30">
        <input id="13" type="time" max="01:30" min="18:45" value="17:45">
        <input id="14" type="time" max="01:30" min="18:45" value="18:44">
        <input id="20" type="time" min="01:30" max="18:45" value="18:45:01">
        <input id="21" type="time" min="01:30" max="18:45" value="01:29:59">
        <input id="22" type="time" min="01:30:30" max="18:45:30.5" value="01:30:29.999">
        <input id="23" type="time" max="01:30" min="18:45" value="18:44:59">
        <input id="24" type="time" min="01:30:30" max="18:45:30.5" value="18:45:30.75">

        <!-- These cannot match -->
        <input id="15" type="time" value="10:20">
        <input id="16" type="time" min="invalid" value="10:20">
        """

        self.assert_selector(
            markup,
            ":in-range",
            ['0', '1', '2', '3', '4', '5', '6', '7', '17', '18', '19'],
            flags=util.HTML
        )

    def test_in_range_untyped_input(self):
        """Inputs without a `type` attribute are text inputs, which are never in range."""

        markup = """
        <input id="0" min="0" max="10" value="50">
        <input id="1" type="number" min="0" max="10" value="5">
        <input id="2" type="number" min="0" max="10" value="50">
        <input id="3" name="q">
        """

        self.assert_selector(
            markup,
            ":in-range",
            ['1'],
            flags=util.HTML
        )

    def test_in_range_type_case_xhtml(self):
        """Test that the `type` of an `input` is not case sensitive in XHTML, as it is an enumerated attribute."""

        markup = self.wrap_xhtml("""
        <input id="0" type="Number" min="0" max="10" value="5"/>
        <input id="1" type="Number" min="0" max="10" value="50"/>
        <input id="2" type="Range" min="0" max="10" value="50"/>
        <input id="3" type="Date" min="2020-01-01" max="2020-12-31" value="2020-06-01"/>
        <input id="4" type="Month" min="2020-01" max="2020-12" value="2020-06"/>
        <input id="5" type="Week" min="2020-W01" max="2020-W52" value="2020-W20"/>
        <input id="6" type="Time" min="01:00" max="23:00" value="12:00"/>
        <input id="7" type="DateTime-Local" min="2020-01-01T00:00" max="2020-12-31T00:00" value="2020-06-01T12:00"/>
        """)

        self.assert_selector(
            markup,
            ":in-range",
            ['0', '2', '3', '4', '5', '6', '7'],
            flags=util.XHTML
        )

    def test_in_range_long_year(self):
        """A year with more digits than `int()` will convert is invalid, so it is neither in nor out of range."""

        year = '1' * (sys.get_int_max_str_digits() + 1)
        markup = f"""
        <input id="0" type="date" min="2000-01-01" max="2100-01-01" value="{year}-01-01">
        <input id="1" type="date" min="{year}-01-01" value="2000-01-01">
        <input id="2" type="month" min="2000-01" max="2100-01" value="{year}-01">
        <input id="3" type="week" min="2000-W01" max="2100-W01" value="{year}-W01">
        <input id="4" type="datetime-local" min="2000-01-01T00:00" max="2100-01-01T00:00" value="{year}-01-01T00:00">
        <input id="5" type="date" min="2000-01-01" max="2100-01-01" value="2050-01-01">
        <input id="6" type="date" min="2000-01-01" max="2100-01-01" value="2200-01-01">
        """

        self.assert_selector(
            markup,
            ":in-range",
            ['0', '2', '3', '4', '5'],
            flags=util.HTML
        )

    def test_in_range_leading_zero_year(self):
        """Leading zeros do not make a year invalid."""

        zeros = '0' * (sys.get_int_max_str_digits() + 1)
        markup = f"""
        <input id="0" type="date" min="2000-01-01" max="2100-01-01" value="{zeros}2050-01-01">
        <input id="1" type="date" min="2000-01-01" max="2100-01-01" value="{zeros}2200-01-01">
        """
        self.assert_selector(markup, ":in-range", ['0'], flags=util.HTML)
        self.assert_selector(markup, ":out-of-range", ['1'], flags=util.HTML)

    def test_in_range_year_digits(self):
        """A year with too many significant digits to be accepted is rejected without converting it."""

        for year, expected in (
            ('0000', 0),
            ('0001', 1),
            ('2050', 2050),
            ('275760', 275760),
            ('999999', 999999),
            ('000999999', 999999),
            ('1000000', 0),
            ('0001000000', 0),
            ('9' * 10000, 0)
        ):
            with self.subTest(year=year[:12]):
                self.assertEqual(Inputs.parse_year(year), expected)

    def test_in_range_last_year(self):
        """The latest year that is accepted is the same with and without leading zeros."""

        for itype, rest, last in (
            ('date', '-09-13', (9, 13)),
            ('month', '-09', (9,)),
            ('week', '-W37', (37,)),
            ('datetime-local', '-09-13T00:00', (9, 13, 0, 0, 0))
        ):
            for zeros in ('', '000'):
                with self.subTest(itype=itype, zeros=zeros):
                    self.assertEqual(Inputs.parse_value(itype, f'{zeros}275760{rest}'), (275760, *last))
                    for year in ('275761', '999999', '1000000'):
                        self.assertIsNone(Inputs.parse_value(itype, f'{zeros}{year}{rest}'))

    def test_range_trailing_newline(self):
        """A value or boundary with a trailing newline is not valid; an invalid value is treated like a missing one."""

        markup = """
        <input id="0" type="number" min="0" max="10" value="50&#10;">
        <input id="1" type="number" min="100&#10;" max="200" value="50">
        <input id="2" type="date" min="2000-01-01" max="2100-01-01" value="2200-01-01&#10;">
        <input id="3" type="month" min="2000-01" max="2100-01" value="2200-01&#10;">
        <input id="4" type="week" min="2000-W01" max="2100-W01" value="2200-W01&#10;">
        <input id="5" type="time" min="00:00" max="12:00" value="23:30&#10;">
        <input id="6" type="number" min="0" max="10" value="50">
        """

        # An invalid value is treated like a missing value, which browsers
        # evaluate as in range, and an invalid bound is treated as absent.
        self.assert_selector(
            markup,
            ":in-range",
            ['0', '1', '2', '3', '4', '5'],
            flags=util.HTML
        )

        # None of the trailing-newline values may be evaluated out of range.
        self.assert_selector(
            markup,
            ":out-of-range",
            ['6'],
            flags=util.HTML
        )

    def test_range_datetime_local_separator(self):
        """A local date and time may separate the date and time with a single `T` or a single space."""

        markup = """
        <input id="0" type="datetime-local" min="2026-01-01T12:00" max="2026-12-31T12:00" value="2026-06-01 12:00">
        <input id="1" type="datetime-local" min="2026-01-01T12:00" value="2025-12-31 12:00">
        <input id="2" type="datetime-local" max="2026-01-01T12:00" value="2026-12-31 12:00">
        <input id="3" type="datetime-local" min="2026-01-01 12:00" value="2025-12-31T12:00">
        <input id="4" type="datetime-local" max="2026-01-01 12:00" value="2026-12-31T12:00">
        <input id="5" type="datetime-local" min="2026-06-01 12:00:30" value="2026-06-01 12:00:30.5">
        <input id="6" type="datetime-local" min="2026-01-01 12:00" value="2026-01-01T12:00">
        <input id="7" type="datetime-local" min="2026-01-01T12:00" value="2025-12-31  12:00">
        <input id="8" type="datetime-local" min="2026-01-01T12:00" value="2025-12-31&#9;12:00">
        <input id="9" type="datetime-local" min="2026-01-01T12:00" value="2025-12-31&#10;12:00">
        <input id="10" type="datetime-local" min="2026-01-01T12:00" value="2025-12-31t12:00">
        <input id="11" type="datetime-local" min="2026-01-01T12:00" value="2025-12-31&#160;12:00">
        <input id="12" type="datetime-local" min="2026-01-01  12:00" value="2025-12-31T12:00">
        """

        # Any other separator is invalid: an invalid value is treated like a
        # missing value, and with only an invalid bound there is no range.
        self.assert_selector(
            markup,
            ":in-range",
            ['0', '5', '6', '7', '8', '9', '10', '11'],
            flags=util.HTML
        )

        self.assert_selector(
            markup,
            ":out-of-range",
            ['1', '2', '3', '4'],
            flags=util.HTML
        )

    def test_in_range_barred(self):
        """An input that is disabled, `readonly` or in a `datalist` is barred from constraint validation."""

        self.assert_selector(
            self.barred_markup(),
            ":in-range",
            [f'{t[0]}-in-{case}' for t in self.BARRED_TYPES for case in ('plain', 'legend')],
            flags=util.HTML
        )

    def test_in_range_max_year(self):
        """
        Browsers reject a date or time after 275760-09-13T00:00:00Z, the end of a JavaScript time.

        The spec has no upper limit on the year, but all browsers agree. An invalid value is in range,
        and an invalid bound is ignored.
        """

        markup = """
        <input id="0" type="date" max="2000-01-01" value="275760-09-13">
        <input id="1" type="date" max="2000-01-01" value="275760-09-14">
        <input id="2" type="date" min="275760-09-14" max="275760-09-20" value="2000-01-01">
        <input id="3" type="month" max="2000-01" value="275760-09">
        <input id="4" type="month" max="2000-01" value="275760-10">
        <input id="5" type="week" max="2000-W01" value="275760-W37">
        <input id="6" type="week" max="2000-W01" value="275760-W38">
        <input id="7" type="datetime-local" max="2000-01-01T00:00" value="275760-09-13T00:00">
        <input id="8" type="datetime-local" max="2000-01-01T00:00" value="275760-09-13T00:00:00.001">
        <input id="9" type="date" max="2000-01-01" value="300000-01-01">
        """

        self.assert_selector(
            markup,
            ":in-range",
            ['1', '4', '6', '8', '9'],
            flags=util.HTML
        )

    def test_in_range_strict_bounds(self):
        """
        A `min` or `max` must use the same strict syntax as a value, as in browsers.

        The spec parses a `number` or `range` bound leniently, skipping leading whitespace and a `+`
        and ignoring trailing characters, and accepts any number of fractional second digits in a
        `time` or `datetime-local` bound. All browsers reject these, so the bound is ignored.
        """

        markup = """
        <input id="0" type="number" min=" 20" max="30" value="10">
        <input id="1" type="number" min="+20" max="30" value="10">
        <input id="2" type="number" min="20abc" max="30" value="10">
        <input id="3" type="number" min="20." max="30" value="10">
        <input id="4" type="number" min="2e+" max="30" value="10">
        <input id="5" type="range" min="+20" max="5">
        <input id="6" type="range" min="20 " max="5">
        <input id="7" type="time" min="12:00:00.0001" max="13:00" value="12:00">
        <input id="8" type="datetime-local" min="2000-01-01T12:00:00.0001" max="2000-01-02T00:00"
            value="2000-01-01T12:00">
        <input id="9" type="number" min="20" max="30" value="10">
        """

        self.assert_selector(
            markup,
            ":in-range",
            [str(i) for i in range(9)],
            flags=util.HTML
        )
