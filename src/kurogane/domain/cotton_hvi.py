from decimal import ROUND_HALF_UP, Decimal

from pydantic import BaseModel, Field


class CottonBaleHVI(BaseModel):
    bale_id: str
    micronaire: Decimal
    uhml_inches: Decimal
    strength_gpt: Decimal
    trash_grade: int = Field(ge=1, le=7)
    base_price_per_lb: Decimal = Field(gt=Decimal(0))


def classify_micronaire(micronaire: Decimal) -> tuple[str, Decimal]:
    if micronaire <= Decimal(0):
        raise ValueError(f"invalid micronaire value: {micronaire}")
    if micronaire < Decimal("3.5"):
        return ("immature_discount", Decimal("-0.045"))
    if micronaire <= Decimal("3.6"):
        return ("low_discount", Decimal("-0.015"))
    if micronaire <= Decimal("4.2"):
        return ("premium_base", Decimal("0.020"))
    if micronaire <= Decimal("4.9"):
        return ("acceptable_base", Decimal("0.000"))
    return ("coarse_discount", Decimal("-0.035"))


def calculate_bale_net_price(bale: CottonBaleHVI) -> Decimal:
    _, micronaire_adjustment = classify_micronaire(bale.micronaire)
    price = bale.base_price_per_lb + micronaire_adjustment

    if bale.uhml_inches >= Decimal("1.14") and bale.strength_gpt >= Decimal("29.0"):
        price += Decimal("0.015")

    if bale.trash_grade >= 5:
        price -= Decimal("0.025")

    final_price = price.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
    if final_price < Decimal(0):
        raise ValueError("final bale price cannot be negative")

    return final_price
