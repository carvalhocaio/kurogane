from decimal import ROUND_HALF_UP, Decimal

from pydantic import BaseModel, Field


class SoybeanLot(BaseModel):
    lot_id: str
    gross_weight_kg: Decimal = Field(gt=Decimal(0))
    moisture_pct: Decimal = Field(ge=Decimal(0), le=Decimal(100))
    impurity_pct: Decimal = Field(ge=Decimal(0), le=Decimal(100))
    damaged_pct: Decimal = Field(ge=Decimal(0), le=Decimal(100))


def calculate_net_payable_weight(lot: SoybeanLot) -> Decimal:
    weight = lot.gross_weight_kg

    if lot.impurity_pct > Decimal("1.0"):
        impurity_discount = (
            lot.gross_weight_kg * (lot.impurity_pct - Decimal("1.0")) / Decimal(100)
        )
        weight -= impurity_discount

    if lot.moisture_pct > Decimal("14.0"):
        moisture_discount_pct = (lot.moisture_pct - Decimal("14.0")) * Decimal("1.5")
        weight *= Decimal(1) - moisture_discount_pct / Decimal(100)

    if lot.damaged_pct > Decimal("8.0"):
        damaged_discount_pct = lot.damaged_pct - Decimal("8.0")
        weight *= Decimal(1) - damaged_discount_pct / Decimal(100)

    clamped_weight = max(Decimal(0), weight)
    return clamped_weight.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
