import xml.etree.ElementTree as ET

import pytest

from mentoria_api.math_formula_typesetting import typeset_spoken_formula


def tree(value):
    return ET.fromstring(
        typeset_spoken_formula(value).replace(
            ' xmlns="http://www.w3.org/1998/Math/MathML"', ""
        )
    )


def test_nested_fraction_and_root_keep_their_operands():
    math = tree(
        "дробь: числитель: 2, знаменатель: корень из: начало аргумента: x в квадрате плюс 1 конец аргумента конец дроби"
    )
    fraction = math.find(".//mfrac")
    assert "".join(fraction[0].itertext()) == "2"
    assert fraction[1].find("msqrt") is not None
    assert "".join(fraction[1].itertext()) == "x2+1"


def test_grouped_exponent_does_not_take_following_terms():
    math = tree("4 в степени левая круглая скобка x минус 4 правая круглая скобка = 64")
    power = math.find(".//msup")
    assert "".join(power[1].itertext()) == "x−4"
    assert "".join(math.itertext()).endswith("=64")


def test_vectors_primes_and_geometry_labels():
    math = tree("S_ABC = f' левая круглая скобка x правая круглая скобка плюс \\veca")
    assert "".join(math.find(".//msub")[1].itertext()) == "ABC"
    assert math.find(".//msup")[1].text == "′"
    assert math.find(".//mover")[0].text == "a"


@pytest.mark.parametrize(
    "value",
    [
        "\\dfrackx",
        "дробь: числитель: 1, знаменатель: 2",
        "x в степени",
        "система выражений x=1",
    ],
)
def test_ambiguous_or_incomplete_descriptions_require_review(value):
    with pytest.raises(ValueError):
        typeset_spoken_formula(value)


def test_accessibility_label_is_escaped_and_no_source_image_is_used():
    markup = typeset_spoken_formula("x меньше 2")
    assert "<img" not in markup and "<path" not in markup and "sdamgia" not in markup
    assert ET.fromstring(markup).attrib["aria-label"] == "x меньше 2"


def test_scalar_product_uses_a_dot_not_a_vector_cross_product():
    math = tree("\\veca умножить на \\vecb")
    assert "".join(math.itertext()) == "a→·b→"


def test_logarithm_power_is_on_the_function_not_on_its_base():
    math = tree("логарифм по основанию 4 в квадрате x")
    power = math.find(".//msup")
    assert power[0].tag == "msub"
    assert "".join(power[0][1].itertext()) == "4"
    assert "".join(power[1].itertext()) == "2"


def test_nested_systems_keep_the_opening_bracket_semantics():
    math = tree(
        "система выражений x больше 0, совокупность выражений x=1, x=2 конец системы конец совокупности"
    )
    tables = math.findall(".//mtable")
    assert len(tables) == 2 and len(tables[0]) == 2 and len(tables[1]) == 2
    brackets = [e.text for e in math.findall(".//mo") if e.text in {"{", "["}]
    assert brackets == ["{", "["]


def test_logarithm_followed_by_fraction_is_not_a_mixed_base():
    math = tree(
        "логарифм по основанию целая часть: 7, дробная часть: числитель: 7, знаменатель: 4"
    )
    assert "".join(math.find(".//msub")[1].itertext()) == "7"
    fraction = math.find(".//mfrac")
    assert "".join(fraction[0].itertext()) == "7"
    assert "".join(fraction[1].itertext()) == "4"


def test_piecewise_expression_and_its_condition_stay_on_the_same_row():
    math = tree(
        "система выражений x, если x больше 0, минус x, если x меньше 0 конец системы"
    )
    rows = math.find(".//mtable")
    assert len(rows) == 2
    assert "если" in "".join(rows[0].itertext())
    assert "если" in "".join(rows[1].itertext())
