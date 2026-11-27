"""
Materials estimation: turn a measured opening's area into a material
quantity (tiles, paint, flooring) with a waste factor.

Pure math, no I/O — kept out of the FastAPI route so it unit-tests without
the app (same pattern as measurement/pipeline.py).

Honesty notes (per project direction — no false precision):
  - Rectangle area is exact from width_mm x height_mm.
  - Arch area is an approximation: jamb rectangle plus a circular segment
    fitted from the tapped rise/radius/springline points. Non-circular
    arches will be somewhat off; the result is still useful for ordering.
  - Piece counts (tiles, flooring) round UP to whole pieces; paint rounds
    up to the nearest half litre. Waste % is user-supplied, default 10.
"""

from __future__ import annotations

import math

MATERIAL_TYPES = ("tiles", "paint", "flooring")

# Sensible defaults per material; waste_pct can override any of them.
DEFAULT_WASTE_PCT = {"tiles": 10.0, "flooring": 10.0, "paint": 10.0}


class MaterialCalcError(ValueError):
    """Raised for malformed inputs the route should surface as a 422."""


def _positive(value: float, name: str) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError) as e:
        raise MaterialCalcError(f"{name} must be a number") from e
    if not math.isfinite(v) or v <= 0:
        raise MaterialCalcError(f"{name} must be a positive finite number")
    return v


def area_sqm_from_measurement(opening_type: str, dimensions_mm: dict) -> float:
    """Derive opening area in square metres from a MeasureResponse dimensions_mm dict."""
    if not isinstance(dimensions_mm, dict):
        raise MaterialCalcError("dimensions_mm must be an object")

    if opening_type == "rectangle":
        width_mm = _positive(dimensions_mm.get("width_mm"), "dimensions_mm.width_mm")
        height_mm = _positive(dimensions_mm.get("height_mm"), "dimensions_mm.height_mm")
        return (width_mm * height_mm) / 1_000_000.0

    if opening_type == "arch":
        width_mm = _positive(
            (dimensions_mm.get("springline_width_mm") or {}).get("from_direct_points"),
            "dimensions_mm.springline_width_mm.from_direct_points",
        )
        rise_mm = _positive(
            (dimensions_mm.get("rise_mm") or {}).get("from_direct_points"),
            "dimensions_mm.rise_mm.from_direct_points",
        )
        jamb_mm = _positive(dimensions_mm.get("jamb_height_mm"), "dimensions_mm.jamb_height_mm")

        # Arch top approximated as a circular segment: sagitta rise h, chord
        # width w. r = h/2 + w^2/(8h); segment area = r^2 acos((r-h)/r) -
        # (r-h) sqrt(2rh - h^2). Falls back to the plain rectangle when the
        # rise is degenerate rather than erroring — the jamb area alone is
        # still a usable lower bound for ordering material.
        rect_area_mm2 = jamb_mm * width_mm
        r = rise_mm / 2.0 + (width_mm ** 2) / (8.0 * rise_mm)
        h = rise_mm
        if r <= h:  # rise >= diameter — taps don't describe a sane arch
            segment_area_mm2 = 0.0
        else:
            segment_area_mm2 = (
                r * r * math.acos((r - h) / r)
                - (r - h) * math.sqrt(max(2 * r * h - h * h, 0.0))
            )
        return (rect_area_mm2 + segment_area_mm2) / 1_000_000.0

    raise MaterialCalcError(f"unsupported opening_type '{opening_type}'")


def _waste_factor(waste_pct) -> float:
    if waste_pct is None:
        return 1.0
    try:
        w = float(waste_pct)
    except (TypeError, ValueError) as e:
        raise MaterialCalcError("waste_pct must be a number") from e
    if not math.isfinite(w) or w < 0 or w > 100:
        raise MaterialCalcError("waste_pct must be between 0 and 100")
    return 1.0 + w / 100.0


def calculate_materials(
    *,
    area_sqm: float,
    material_type: str,
    waste_pct=None,
    unit_length_mm=None,
    unit_width_mm=None,
    coverage_sqm_per_litre=None,
    coats=None,
) -> dict:
    """
    Returns a result dict: material_type, area_sqm, waste_pct, quantity,
    unit, and a breakdown of the intermediate numbers.

    Pieces-based materials (tiles, flooring) need unit_length_mm and
    unit_width_mm. Paint needs coverage_sqm_per_litre and coats.
    """
    if material_type not in MATERIAL_TYPES:
        raise MaterialCalcError(f"material_type must be one of {MATERIAL_TYPES}")

    area = _positive(area_sqm, "area_sqm")
    if waste_pct is None:
        waste_pct = DEFAULT_WASTE_PCT[material_type]
    factor = _waste_factor(waste_pct)
    effective_waste = (factor - 1.0) * 100.0

    if material_type in ("tiles", "flooring"):
        length_mm = _positive(unit_length_mm, "unit_length_mm")
        width_mm = _positive(unit_width_mm, "unit_width_mm")
        unit_area_mm2 = length_mm * width_mm
        needed_area_mm2 = area * 1_000_000.0 * factor
        pieces = math.ceil(needed_area_mm2 / unit_area_mm2 - 1e-9)
        return {
            "material_type": material_type,
            "area_sqm": round(area, 4),
            "waste_pct": round(effective_waste, 2),
            "quantity": pieces,
            "unit": "pieces",
            "breakdown": {
                "unit_length_mm": length_mm,
                "unit_width_mm": width_mm,
                "unit_area_mm2": round(unit_area_mm2, 1),
                "area_with_waste_sqm": round(area * factor, 4),
                "net_pieces": round(area * 1_000_000.0 / unit_area_mm2, 2),
            },
        }

    # paint
    coverage = _positive(coverage_sqm_per_litre, "coverage_sqm_per_litre")
    n_coats = _positive(coats if coats is not None else 2.0, "coats")
    litres = area * n_coats * factor / coverage
    # Round up to the nearest half litre — paint is sold per litre and a
    # whole-litre roundup can over-buy nearly a litre on small jobs.
    quantity_litres = math.ceil(litres * 2.0 - 1e-9) / 2.0
    return {
        "material_type": material_type,
        "area_sqm": round(area, 4),
        "waste_pct": round(effective_waste, 2),
        "quantity": quantity_litres,
        "unit": "litres",
        "breakdown": {
            "coverage_sqm_per_litre": coverage,
            "coats": n_coats,
            "area_with_waste_sqm": round(area * factor, 4),
            "litres_exact": round(litres, 3),
        },
    }
