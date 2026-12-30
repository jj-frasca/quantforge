import pytest
from guard import words
from pick import verdict

HEADER = """CONFORMED SUBMISSION TYPE:\t{form}
CONFORMED PERIOD OF REPORT:\t{period}
CENTRAL INDEX KEY:\t\t\t0000000{cik}
STANDARD INDUSTRIAL CLASSIFICATION:\tMADE UP [{sic}]
"""


def header(form="10-K", period="20151231", cik=123, sic=3500):
    return HEADER.format(form=form, period=period, cik=cik, sic=sic)


@pytest.mark.parametrize(
    ("changed", "expected"),
    [
        ({}, "kept"),
        ({"period": "20160102"}, "kept"),
        ({"form": "10-K/A"}, "not an original 10-K"),
        ({"cik": 456}, "another filer in the header"),
        ({"period": "20150930"}, "year does not end with 2015"),
        ({"sic": 6021}, "financial company"),
    ],
)
def test_headers_alone_decide(changed, expected):
    assert verdict(header(**changed), 123) == expected


def test_a_second_filer_in_the_header_is_refused():
    assert verdict(header() + header(cik=456), 123) == "another filer in the header"


def test_spelling_state_and_company_form_do_not_hide_a_name():
    assert words("Acme Holdings, Inc. /DE/") == words("ACME CORP") == ("ACME",)
    assert words("O'Neil & Sons Co") == ("ONEIL", "SONS")
