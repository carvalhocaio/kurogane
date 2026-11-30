from decimal import Decimal

import pytest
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
    ("gross_weight_kg", "moisture_pct", "impurity_pct", "damaged_pct"),
    [
        (Decimal(0), Decimal("14.0"), Decimal("1.0"), Decimal("8.0")),
        (Decimal("-0.01"), Decimal("14.0"), Decimal("1.0"), Decimal("8.0")),
        (Decimal("1000.00"), Decimal("-0.1"), Decimal("1.0"), Decimal("8.0")),
        (Decimal("1000.00"), Decimal("100.1"), Decimal("1.0"), Decimal("8.0")),
        (Decimal("1000.00"), Decimal("14.0"), Decimal("-0.1"), Decimal("8.0")),
        (Decimal("1000.00"), Decimal("14.0"), Decimal("100.1"), Decimal("8.0")),
        (Decimal("1000.00"), Decimal("14.0"), Decimal("1.0"), Decimal("-0.1")),
        (Decimal("1000.00"), Decimal("14.0"), Decimal("1.0"), Decimal("100.1")),
    ],
)
def test_soybean_lot_rejects_invalid_boundaries(
    gross_weight_kg: Decimal,
    moisture_pct: Decimal,
    impurity_pct: Decimal,
    damaged_pct: Decimal,
) -> None:
    lot_id = "LOT-INVALID"

    with pytest.raises(ValidationError):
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
        (Decimal("1.0"), Decimal("85.0"), Decimal("8.0"), Decimal("-65.00")),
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
