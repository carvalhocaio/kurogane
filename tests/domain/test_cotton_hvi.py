from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from kurogane.domain.cotton_hvi import (
    CottonBaleHVI,
    calculate_bale_net_price,
    classify_micronaire,
)


def _make_bale(
    *,
    bale_id: str = "BALE-001",
    micronaire: Decimal = Decimal("4.5"),
    uhml_inches: Decimal = Decimal("1.10"),
    strength_gpt: Decimal = Decimal("28.0"),
    trash_grade: int = 3,
    base_price_per_lb: Decimal = Decimal("0.7500"),
) -> CottonBaleHVI:
    return CottonBaleHVI(
        bale_id=bale_id,
        micronaire=micronaire,
        uhml_inches=uhml_inches,
        strength_gpt=strength_gpt,
        trash_grade=trash_grade,
        base_price_per_lb=base_price_per_lb,
    )


@pytest.mark.parametrize(
    ("trash_grade", "base_price_per_lb"),
    [
        (1, Decimal("0.75")),
        (7, Decimal("0.75")),
        (3, Decimal("0.01")),
    ],
)
def test_cotton_bale_hvi_accepts_valid_boundaries(
    trash_grade: int, base_price_per_lb: Decimal
) -> None:
    bale_id = "BALE-VALID"

    bale = _make_bale(
        bale_id=bale_id,
        trash_grade=trash_grade,
        base_price_per_lb=base_price_per_lb,
    )

    assert bale.trash_grade == trash_grade
    assert bale.base_price_per_lb == base_price_per_lb


@pytest.mark.parametrize(
    ("trash_grade", "base_price_per_lb", "expected_pattern"),
    [
        (0, Decimal("0.75"), r"(?s)^1 validation error for CottonBaleHVI\ntrash_grade\n.*$"),
        (8, Decimal("0.75"), r"(?s)^1 validation error for CottonBaleHVI\ntrash_grade\n.*$"),
        (3, Decimal(0), r"(?s)^1 validation error for CottonBaleHVI\nbase_price_per_lb\n.*$"),
        (3, Decimal("-0.01"), r"(?s)^1 validation error for CottonBaleHVI\nbase_price_per_lb\n.*$"),
    ],
)
def test_cotton_bale_hvi_rejects_invalid_boundaries(
    trash_grade: int, base_price_per_lb: Decimal, expected_pattern: str
) -> None:
    bale_id = "BALE-INVALID"

    with pytest.raises(ValidationError, match=expected_pattern):
        _make_bale(
            bale_id=bale_id,
            trash_grade=trash_grade,
            base_price_per_lb=base_price_per_lb,
        )


@pytest.mark.parametrize(
    ("micronaire", "expected"),
    [
        (Decimal("0.1"), ("immature_discount", Decimal("-0.045"))),
        (Decimal("3.4"), ("immature_discount", Decimal("-0.045"))),
        (Decimal("3.5"), ("low_discount", Decimal("-0.015"))),
        (Decimal("3.6"), ("low_discount", Decimal("-0.015"))),
        (Decimal("3.65"), ("low_discount", Decimal("-0.015"))),
        (Decimal("3.7"), ("premium_base", Decimal("0.020"))),
        (Decimal("4.1"), ("premium_base", Decimal("0.020"))),
        (Decimal("4.2"), ("premium_base", Decimal("0.020"))),
        (Decimal("4.25"), ("premium_base", Decimal("0.020"))),
        (Decimal("4.3"), ("acceptable_base", Decimal("0.000"))),
        (Decimal("4.8"), ("acceptable_base", Decimal("0.000"))),
        (Decimal("4.9"), ("acceptable_base", Decimal("0.000"))),
        (Decimal("5.0"), ("coarse_discount", Decimal("-0.035"))),
    ],
)
def test_classify_micronaire_returns_expected_category_and_adjustment(
    micronaire: Decimal, expected: tuple[str, Decimal]
) -> None:
    value = micronaire

    result = classify_micronaire(value)

    assert result == expected


@pytest.mark.parametrize(
    ("micronaire", "expected_msg"),
    [
        (Decimal("-0.1"), r"^invalid micronaire value: -0\.1$"),
        (Decimal(0), r"^invalid micronaire value: 0$"),
    ],
)
def test_classify_micronaire_raises_for_non_positive_values(
    micronaire: Decimal, expected_msg: str
) -> None:
    value = micronaire

    with pytest.raises(ValueError, match=expected_msg):
        classify_micronaire(value)


@pytest.mark.parametrize(
    (
        "base_price_per_lb",
        "micronaire",
        "uhml_inches",
        "strength_gpt",
        "trash_grade",
        "expected",
    ),
    [
        (
            Decimal("0.7500"),
            Decimal("4.5"),
            Decimal("1.13"),
            Decimal("29.0"),
            3,
            Decimal("0.7500"),
        ),
        (
            Decimal("0.7500"),
            Decimal("4.5"),
            Decimal("1.14"),
            Decimal("29.0"),
            3,
            Decimal("0.7650"),
        ),
        (
            Decimal("0.7500"),
            Decimal("4.5"),
            Decimal("1.15"),
            Decimal("29.0"),
            3,
            Decimal("0.7650"),
        ),
        (
            Decimal("0.7500"),
            Decimal("4.5"),
            Decimal("1.14"),
            Decimal("28.9"),
            3,
            Decimal("0.7500"),
        ),
        (
            Decimal("0.7500"),
            Decimal("4.5"),
            Decimal("1.14"),
            Decimal("29.1"),
            3,
            Decimal("0.7650"),
        ),
        (
            Decimal("0.7500"),
            Decimal("4.5"),
            Decimal("1.10"),
            Decimal("28.0"),
            4,
            Decimal("0.7500"),
        ),
        (
            Decimal("0.7500"),
            Decimal("4.5"),
            Decimal("1.10"),
            Decimal("28.0"),
            5,
            Decimal("0.7250"),
        ),
        (
            Decimal("0.7500"),
            Decimal("4.5"),
            Decimal("1.10"),
            Decimal("28.0"),
            6,
            Decimal("0.7250"),
        ),
        (
            Decimal("0.0700"),
            Decimal("3.4"),
            Decimal("1.10"),
            Decimal("28.0"),
            5,
            Decimal("0.0000"),
        ),
        (
            Decimal("0.0701"),
            Decimal("3.4"),
            Decimal("1.10"),
            Decimal("28.0"),
            5,
            Decimal("0.0001"),
        ),
        (
            Decimal("0.75005"),
            Decimal("4.5"),
            Decimal("1.10"),
            Decimal("28.0"),
            3,
            Decimal("0.7501"),
        ),
    ],
)
def test_calculate_bale_net_price_returns_expected_price(
    base_price_per_lb: Decimal,
    micronaire: Decimal,
    uhml_inches: Decimal,
    strength_gpt: Decimal,
    trash_grade: int,
    expected: Decimal,
) -> None:
    bale = _make_bale(
        base_price_per_lb=base_price_per_lb,
        micronaire=micronaire,
        uhml_inches=uhml_inches,
        strength_gpt=strength_gpt,
        trash_grade=trash_grade,
    )

    net_price = calculate_bale_net_price(bale)

    assert net_price == expected


def test_calculate_bale_net_price_raises_when_final_price_is_negative() -> None:
    bale = _make_bale(
        base_price_per_lb=Decimal("0.0699"),
        micronaire=Decimal("3.4"),
        trash_grade=5,
    )

    with pytest.raises(ValueError, match=r"^final bale price cannot be negative$"):
        calculate_bale_net_price(bale)


@given(
    micronaire=st.decimals(
        min_value=Decimal("0.01"), max_value=Decimal("10.00"), places=2
    )
)
def test_classify_micronaire_never_falls_through_for_positive_values(
    micronaire: Decimal,
) -> None:
    expected_outcomes = {
        ("immature_discount", Decimal("-0.045")),
        ("low_discount", Decimal("-0.015")),
        ("premium_base", Decimal("0.020")),
        ("acceptable_base", Decimal("0.000")),
        ("coarse_discount", Decimal("-0.035")),
    }

    result = classify_micronaire(micronaire)

    assert result in expected_outcomes
