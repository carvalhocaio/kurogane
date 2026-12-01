from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from kurogane.domain.soybean_grading import SoybeanLot, calculate_net_payable_weight


def _make_lot(
    *,
    lot_id: str = "LOT-001",
    gross_weight_kg: Decimal = Decimal("1000.00"),
    moisture_pct: Decimal = Decimal("14.0"),
    impurity_pct: Decimal = Decimal("1.0"),
    damaged_pct: Decimal = Decimal("8.0"),
) -> SoybeanLot:
    return SoybeanLot(
        lot_id=lot_id,
        gross_weight_kg=gross_weight_kg,
        moisture_pct=moisture_pct,
        impurity_pct=impurity_pct,
        damaged_pct=damaged_pct,
    )


@pytest.mark.parametrize(
    ("gross_weight_kg", "moisture_pct", "impurity_pct", "damaged_pct"),
    [
        (Decimal("0.01"), Decimal(0), Decimal(0), Decimal(0)),
        (Decimal("1000.00"), Decimal(100), Decimal(100), Decimal(100)),
    ],
)
def test_soybean_lot_accepts_valid_boundaries(
    gross_weight_kg: Decimal,
    moisture_pct: Decimal,
    impurity_pct: Decimal,
    damaged_pct: Decimal,
) -> None:
    lot_id = "LOT-VALID"

    lot = _make_lot(
        lot_id=lot_id,
        gross_weight_kg=gross_weight_kg,
        moisture_pct=moisture_pct,
        impurity_pct=impurity_pct,
        damaged_pct=damaged_pct,
    )

    assert lot.gross_weight_kg == gross_weight_kg
    assert lot.moisture_pct == moisture_pct
    assert lot.impurity_pct == impurity_pct
    assert lot.damaged_pct == damaged_pct


@pytest.mark.parametrize(
    (
        "gross_weight_kg",
        "moisture_pct",
        "impurity_pct",
        "damaged_pct",
        "expected_pattern",
    ),
    [
        (
            Decimal(0),
            Decimal("14.0"),
            Decimal("1.0"),
            Decimal("8.0"),
            r"(?s)^1 validation error for SoybeanLot\ngross_weight_kg\n.*$",
        ),
        (
            Decimal("-0.01"),
            Decimal("14.0"),
            Decimal("1.0"),
            Decimal("8.0"),
            r"(?s)^1 validation error for SoybeanLot\ngross_weight_kg\n.*$",
        ),
        (
            Decimal("1000.00"),
            Decimal("-0.1"),
            Decimal("1.0"),
            Decimal("8.0"),
            r"(?s)^1 validation error for SoybeanLot\nmoisture_pct\n.*$",
        ),
        (
            Decimal("1000.00"),
            Decimal("100.1"),
            Decimal("1.0"),
            Decimal("8.0"),
            r"(?s)^1 validation error for SoybeanLot\nmoisture_pct\n.*$",
        ),
        (
            Decimal("1000.00"),
            Decimal("14.0"),
            Decimal("-0.1"),
            Decimal("8.0"),
            r"(?s)^1 validation error for SoybeanLot\nimpurity_pct\n.*$",
        ),
        (
            Decimal("1000.00"),
            Decimal("14.0"),
            Decimal("100.1"),
            Decimal("8.0"),
            r"(?s)^1 validation error for SoybeanLot\nimpurity_pct\n.*$",
        ),
        (
            Decimal("1000.00"),
            Decimal("14.0"),
            Decimal("1.0"),
            Decimal("-0.1"),
            r"(?s)^1 validation error for SoybeanLot\ndamaged_pct\n.*$",
        ),
        (
            Decimal("1000.00"),
            Decimal("14.0"),
            Decimal("1.0"),
            Decimal("100.1"),
            r"(?s)^1 validation error for SoybeanLot\ndamaged_pct\n.*$",
        ),
    ],
)
def test_soybean_lot_rejects_invalid_boundaries(
    gross_weight_kg: Decimal,
    moisture_pct: Decimal,
    impurity_pct: Decimal,
    damaged_pct: Decimal,
    expected_pattern: str,
) -> None:
    lot_id = "LOT-INVALID"

    with pytest.raises(ValidationError, match=expected_pattern):
        _make_lot(
            lot_id=lot_id,
            gross_weight_kg=gross_weight_kg,
            moisture_pct=moisture_pct,
            impurity_pct=impurity_pct,
            damaged_pct=damaged_pct,
        )


@pytest.mark.parametrize(
    ("impurity_pct", "moisture_pct", "damaged_pct", "expected"),
    [
        (Decimal("0.9"), Decimal("14.0"), Decimal("8.0"), Decimal("1000.00")),
        (Decimal("1.0"), Decimal("14.0"), Decimal("8.0"), Decimal("1000.00")),
        (Decimal("1.1"), Decimal("14.0"), Decimal("8.0"), Decimal("999.00")),
        (Decimal("1.0"), Decimal("13.9"), Decimal("8.0"), Decimal("1000.00")),
        (Decimal("1.0"), Decimal("14.1"), Decimal("8.0"), Decimal("998.50")),
        (Decimal("1.0"), Decimal("14.0"), Decimal("7.9"), Decimal("1000.00")),
        (Decimal("1.0"), Decimal("14.0"), Decimal("8.1"), Decimal("999.00")),
        (Decimal("2.0"), Decimal("16.0"), Decimal("10.0"), Decimal("941.09")),
        (Decimal("1.0"), Decimal("85.0"), Decimal("8.0"), Decimal("0.00")),
    ],
)
def test_calculate_net_payable_weight_returns_expected_weight(
    impurity_pct: Decimal,
    moisture_pct: Decimal,
    damaged_pct: Decimal,
    expected: Decimal,
) -> None:
    lot = _make_lot(
        impurity_pct=impurity_pct,
        moisture_pct=moisture_pct,
        damaged_pct=damaged_pct,
    )

    net_weight = calculate_net_payable_weight(lot)

    assert net_weight == expected


def test_calculate_net_payable_weight_rounds_half_up_on_even_tie() -> None:
    lot = _make_lot(
        gross_weight_kg=Decimal("100.00"),
        impurity_pct=Decimal("1.015"),
        moisture_pct=Decimal("14.0"),
        damaged_pct=Decimal("8.0"),
    )

    net_weight = calculate_net_payable_weight(lot)

    assert net_weight == Decimal("99.99")


@given(
    gross_weight_kg=st.decimals(
        min_value=Decimal("0.01"), max_value=Decimal("100000.00"), places=2
    ),
    moisture_pct=st.decimals(
        min_value=Decimal("0.0"), max_value=Decimal("100.0"), places=1
    ),
    impurity_pct=st.decimals(
        min_value=Decimal("0.0"), max_value=Decimal("100.0"), places=1
    ),
    damaged_pct=st.decimals(
        min_value=Decimal("0.0"), max_value=Decimal("100.0"), places=1
    ),
)
def test_calculate_net_payable_weight_bounded_between_zero_and_gross(
    gross_weight_kg: Decimal,
    moisture_pct: Decimal,
    impurity_pct: Decimal,
    damaged_pct: Decimal,
) -> None:
    lot = _make_lot(
        gross_weight_kg=gross_weight_kg,
        moisture_pct=moisture_pct,
        impurity_pct=impurity_pct,
        damaged_pct=damaged_pct,
    )

    net_weight = calculate_net_payable_weight(lot)

    assert Decimal(0) <= net_weight <= lot.gross_weight_kg


@given(
    gross_weight_kg=st.decimals(
        min_value=Decimal("0.01"), max_value=Decimal("100000.00"), places=2
    ),
    moisture_a=st.decimals(
        min_value=Decimal("0.0"), max_value=Decimal("100.0"), places=1
    ),
    moisture_delta=st.decimals(
        min_value=Decimal("0.0"), max_value=Decimal("100.0"), places=1
    ),
    impurity_a=st.decimals(
        min_value=Decimal("0.0"), max_value=Decimal("100.0"), places=1
    ),
    impurity_delta=st.decimals(
        min_value=Decimal("0.0"), max_value=Decimal("100.0"), places=1
    ),
    damaged_a=st.decimals(
        min_value=Decimal("0.0"), max_value=Decimal("100.0"), places=1
    ),
    damaged_delta=st.decimals(
        min_value=Decimal("0.0"), max_value=Decimal("100.0"), places=1
    ),
)
def test_calculate_net_payable_weight_is_monotonically_non_increasing(
    gross_weight_kg: Decimal,
    moisture_a: Decimal,
    moisture_delta: Decimal,
    impurity_a: Decimal,
    impurity_delta: Decimal,
    damaged_a: Decimal,
    damaged_delta: Decimal,
) -> None:
    moisture_b = min(Decimal("100.0"), moisture_a + moisture_delta)
    impurity_b = min(Decimal("100.0"), impurity_a + impurity_delta)
    damaged_b = min(Decimal("100.0"), damaged_a + damaged_delta)
    lot_low = _make_lot(
        gross_weight_kg=gross_weight_kg,
        moisture_pct=moisture_a,
        impurity_pct=impurity_a,
        damaged_pct=damaged_a,
    )
    lot_high = _make_lot(
        gross_weight_kg=gross_weight_kg,
        moisture_pct=moisture_b,
        impurity_pct=impurity_b,
        damaged_pct=damaged_b,
    )

    net_low = calculate_net_payable_weight(lot_low)
    net_high = calculate_net_payable_weight(lot_high)

    assert net_high <= net_low
