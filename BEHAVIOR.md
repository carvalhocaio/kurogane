# Behavior Specification

Generated via `extract-behavior` from AST boundary extraction and module inspection.

---

## `src/kurogane/domain/cotton_hvi.py`

### `CottonBaleHVI` (Pydantic Model Validation)

| Case ID | Scenario / Boundary | Inputs | Expected Output / Exception | Status |
| :--- | :--- | :--- | :--- | :--- |
| CH-M01 | `trash_grade` below min (`1 - 1`) | `trash_grade=0`, `base_price_per_lb=Decimal("0.75")` | `ValidationError` | READY |
| CH-M02 | `trash_grade` at min (`1`) | `trash_grade=1`, `base_price_per_lb=Decimal("0.75")` | Valid `CottonBaleHVI` instance | READY |
| CH-M03 | `trash_grade` at max (`7`) | `trash_grade=7`, `base_price_per_lb=Decimal("0.75")` | Valid `CottonBaleHVI` instance | READY |
| CH-M04 | `trash_grade` above max (`7 + 1`) | `trash_grade=8`, `base_price_per_lb=Decimal("0.75")` | `ValidationError` | READY |
| CH-M05 | `base_price_per_lb` at zero (`0`) | `base_price_per_lb=Decimal("0")`, `trash_grade=3` | `ValidationError` | READY |
| CH-M06 | `base_price_per_lb` negative (`0 - 0.01`) | `base_price_per_lb=Decimal("-0.01")`, `trash_grade=3` | `ValidationError` | READY |
| CH-M07 | `base_price_per_lb` positive (`0 + 0.01`) | `base_price_per_lb=Decimal("0.01")`, `trash_grade=3` | Valid `CottonBaleHVI` instance | READY |

### `classify_micronaire(micronaire: Decimal) -> tuple[str, Decimal]`

| Case ID | Scenario / Boundary | Inputs | Expected Output / Exception | Status |
| :--- | :--- | :--- | :--- | :--- |
| CH-CM01 | Threshold `0` (`N - 0.1`) | `micronaire=Decimal("-0.1")` | `ValueError("invalid micronaire value: -0.1")` | READY |
| CH-CM02 | Threshold `0` (`N`) | `micronaire=Decimal("0")` | `ValueError("invalid micronaire value: 0")` | READY |
| CH-CM03 | Threshold `0` (`N + 0.1`) | `micronaire=Decimal("0.1")` | `("immature_discount", Decimal("-0.045"))` | READY |
| CH-CM04 | Threshold `3.5` (`N - 0.1`) | `micronaire=Decimal("3.4")` | `("immature_discount", Decimal("-0.045"))` | READY |
| CH-CM05 | Threshold `3.5` (`N`) | `micronaire=Decimal("3.5")` | `("low_discount", Decimal("-0.015"))` | READY |
| CH-CM06 | Threshold `3.5` (`N + 0.1`) | `micronaire=Decimal("3.6")` | `("low_discount", Decimal("-0.015"))` | READY |
| CH-CM07 | Continuous interval `[3.5, 3.7)` (`3.7 - 0.05`) | `micronaire=Decimal("3.65")` | `("low_discount", Decimal("-0.015"))` | READY |
| CH-CM08 | Threshold `3.7` (`N`) | `micronaire=Decimal("3.7")` | `("premium_base", Decimal("0.020"))` | READY |
| CH-CM09 | Threshold `4.3` (`N - 0.2`) | `micronaire=Decimal("4.1")` | `("premium_base", Decimal("0.020"))` | READY |
| CH-CM10 | Threshold `4.3` (`N - 0.1`) | `micronaire=Decimal("4.2")` | `("premium_base", Decimal("0.020"))` | READY |
| CH-CM11 | Continuous interval `[3.7, 4.3)` (`4.3 - 0.05`) | `micronaire=Decimal("4.25")` | `("premium_base", Decimal("0.020"))` | READY |
| CH-CM12 | Threshold `4.3` (`N`) | `micronaire=Decimal("4.3")` | `("acceptable_base", Decimal("0.000"))` | READY |
| CH-CM13 | Threshold `4.9` (`N - 0.1`) | `micronaire=Decimal("4.8")` | `("acceptable_base", Decimal("0.000"))` | READY |
| CH-CM14 | Threshold `4.9` (`N`) | `micronaire=Decimal("4.9")` | `("acceptable_base", Decimal("0.000"))` | READY |
| CH-CM15 | Threshold `4.9` (`N + 0.1`) | `micronaire=Decimal("5.0")` | `("coarse_discount", Decimal("-0.035"))` | READY |

### `calculate_bale_net_price(bale: CottonBaleHVI) -> Decimal`

Base defaults unless varied: `base_price_per_lb=Decimal("0.7500")`, `micronaire=Decimal("4.5")`, `uhml_inches=Decimal("1.10")`, `strength_gpt=Decimal("28.0")`, `trash_grade=3`.

| Case ID | Scenario / Boundary | Inputs | Expected Output / Exception | Status |
| :--- | :--- | :--- | :--- | :--- |
| CH-NP01 | `uhml_inches` `1.14` (`N - 0.01`, `strength=29.0`) | `uhml_inches=Decimal("1.13")`, `strength_gpt=Decimal("29.0")` | `Decimal("0.7500")` | READY |
| CH-NP02 | `uhml_inches` `1.14` (`N`, `strength=29.0`) | `uhml_inches=Decimal("1.14")`, `strength_gpt=Decimal("29.0")` | `Decimal("0.7650")` | READY |
| CH-NP03 | `uhml_inches` `1.14` (`N + 0.01`, `strength=29.0`) | `uhml_inches=Decimal("1.15")`, `strength_gpt=Decimal("29.0")` | `Decimal("0.7650")` | READY |
| CH-NP04 | `strength_gpt` `29.0` (`N - 0.1`, `uhml=1.14`) | `uhml_inches=Decimal("1.14")`, `strength_gpt=Decimal("28.9")` | `Decimal("0.7500")` | READY |
| CH-NP05 | `strength_gpt` `29.0` (`N`, `uhml=1.14`) | `uhml_inches=Decimal("1.14")`, `strength_gpt=Decimal("29.0")` | `Decimal("0.7650")` | READY |
| CH-NP06 | `strength_gpt` `29.0` (`N + 0.1`, `uhml=1.14`) | `uhml_inches=Decimal("1.14")`, `strength_gpt=Decimal("29.1")` | `Decimal("0.7650")` | READY |
| CH-NP07 | `trash_grade` `5` (`N - 1`) | `trash_grade=4` | `Decimal("0.7500")` | READY |
| CH-NP08 | `trash_grade` `5` (`N`) | `trash_grade=5` | `Decimal("0.7250")` | READY |
| CH-NP09 | `trash_grade` `5` (`N + 1`) | `trash_grade=6` | `Decimal("0.7250")` | READY |
| CH-NP10 | `final_price < 0` (`N - 0.0001`) | `base_price_per_lb=Decimal("0.0699")`, `micronaire=Decimal("3.4")`, `trash_grade=5` | `ValueError("final bale price cannot be negative")` | READY |
| CH-NP11 | `final_price < 0` (`N = 0`) | `base_price_per_lb=Decimal("0.0700")`, `micronaire=Decimal("3.4")`, `trash_grade=5` | `Decimal("0.0000")` | READY |
| CH-NP12 | `final_price < 0` (`N + 0.0001`) | `base_price_per_lb=Decimal("0.0701")`, `micronaire=Decimal("3.4")`, `trash_grade=5` | `Decimal("0.0001")` | READY |
| CH-NP13 | Half-up rounding to 4 decimal places | `base_price_per_lb=Decimal("0.75005")` | `Decimal("0.7501")` | READY |

---

## `src/kurogane/domain/soybean_grading.py`

### `SoybeanLot` (Pydantic Model Validation)

| Case ID | Scenario / Boundary | Inputs | Expected Output / Exception | Status |
| :--- | :--- | :--- | :--- | :--- |
| SB-M01 | `gross_weight_kg` at `0` | `gross_weight_kg=Decimal("0")` | `ValidationError` | READY |
| SB-M02 | `gross_weight_kg` negative (`0 - 0.01`) | `gross_weight_kg=Decimal("-0.01")` | `ValidationError` | READY |
| SB-M03 | `gross_weight_kg` positive (`0 + 0.01`) | `gross_weight_kg=Decimal("0.01")` | Valid `SoybeanLot` instance | READY |
| SB-M04 | `moisture_pct` below min (`0 - 0.1`) | `moisture_pct=Decimal("-0.1")` | `ValidationError` | READY |
| SB-M05 | `moisture_pct` at min (`0`) | `moisture_pct=Decimal("0")` | Valid `SoybeanLot` instance | READY |
| SB-M06 | `moisture_pct` at max (`100`) | `moisture_pct=Decimal("100")` | Valid `SoybeanLot` instance | READY |
| SB-M07 | `moisture_pct` above max (`100 + 0.1`) | `moisture_pct=Decimal("100.1")` | `ValidationError` | READY |
| SB-M08 | `impurity_pct` out of `[0, 100]` | `impurity_pct=Decimal("-0.1")` / `Decimal("100.1")` | `ValidationError` | READY |
| SB-M09 | `damaged_pct` out of `[0, 100]` | `damaged_pct=Decimal("-0.1")` / `Decimal("100.1")` | `ValidationError` | READY |

### `calculate_net_payable_weight(lot: SoybeanLot) -> Decimal`

Base defaults unless varied: `gross_weight_kg=Decimal("1000.00")`, `impurity_pct=Decimal("1.0")`, `moisture_pct=Decimal("14.0")`, `damaged_pct=Decimal("8.0")`.

| Case ID | Scenario / Boundary | Inputs | Expected Output / Exception | Status |
| :--- | :--- | :--- | :--- | :--- |
| SB-NW01 | `impurity_pct` `1.0` (`N - 0.1`) | `impurity_pct=Decimal("0.9")` | `Decimal("1000.00")` | READY |
| SB-NW02 | `impurity_pct` `1.0` (`N`) | `impurity_pct=Decimal("1.0")` | `Decimal("1000.00")` | READY |
| SB-NW03 | `impurity_pct` `1.0` (`N + 0.1`) | `impurity_pct=Decimal("1.1")` | `Decimal("999.00")` | READY |
| SB-NW04 | `moisture_pct` `14.0` (`N - 0.1`) | `moisture_pct=Decimal("13.9")` | `Decimal("1000.00")` | READY |
| SB-NW05 | `moisture_pct` `14.0` (`N`) | `moisture_pct=Decimal("14.0")` | `Decimal("1000.00")` | READY |
| SB-NW06 | `moisture_pct` `14.0` (`N + 0.1`) | `moisture_pct=Decimal("14.1")` | `Decimal("998.50")` | READY |
| SB-NW07 | `damaged_pct` `8.0` (`N - 0.1`) | `damaged_pct=Decimal("7.9")` | `Decimal("1000.00")` | READY |
| SB-NW08 | `damaged_pct` `8.0` (`N`) | `damaged_pct=Decimal("8.0")` | `Decimal("1000.00")` | READY |
| SB-NW09 | `damaged_pct` `8.0` (`N + 0.1`) | `damaged_pct=Decimal("8.1")` | `Decimal("999.00")` | READY |
| SB-NW10 | Cascading impurity, moisture, and damage + rounding | `impurity_pct=Decimal("2.0")`, `moisture_pct=Decimal("16.0")`, `damaged_pct=Decimal("10.0")` | `Decimal("941.09")` | READY |
| SB-NW11 | Extreme moisture > 80.7% clamped to zero | `moisture_pct=Decimal("85.0")` | `Decimal("0.00")` | READY |
| SB-NW12 | Half-up rounding tie-break (`99.985` -> `99.99`) | `gross_weight_kg=Decimal("100.00")`, `impurity_pct=Decimal("1.015")` | `Decimal("99.99")` | READY |
