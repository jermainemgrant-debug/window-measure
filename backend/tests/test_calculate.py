"""
Tests for the materials calculator: pure-function coverage in
measurement/materials.py plus the POST /api/calculate route via TestClient.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient

from api.main import app
from measurement import materials

client = TestClient(app)


# ---------- pure functions ----------

def test_area_rectangle_exact():
    dims = {"width_mm": 900.0, "height_mm": 1200.0}
    assert materials.area_sqm_from_measurement("rectangle", dims) == pytest.approx(1.08)


def test_area_arch_includes_jamb_and_segment():
    dims = {
        "springline_width_mm": {"from_direct_points": 1000.0, "from_circle_fit": 1005.0},
        "rise_mm": {"from_direct_points": 400.0, "from_circle_fit": 390.0},
        "jamb_height_mm": 800.0,
    }
    area = materials.area_sqm_from_measurement("arch", dims)
    # jamb rectangle alone is 0.8 sqm; a semicircle-ish segment on top adds more
    assert area > 0.8
    assert area < 1.4


def test_area_arch_degenerate_rise_falls_back_to_rectangle():
    dims = {
        "springline_width_mm": {"from_direct_points": 1000.0},
        "rise_mm": {"from_direct_points": 600.0},  # rise > radius -> r <= h guard
        "jamb_height_mm": 800.0,
    }
    # r = 300 + 1e6/4800 = 508.3 > h=600? no: r=508 < 600 -> segment=0
    assert materials.area_sqm_from_measurement("arch", dims) == pytest.approx(0.8)


def test_area_rejects_bad_input():
    with pytest.raises(materials.MaterialCalcError):
        materials.area_sqm_from_measurement("rectangle", {"width_mm": 0, "height_mm": 100})
    with pytest.raises(materials.MaterialCalcError):
        materials.area_sqm_from_measurement("circle", {})
    with pytest.raises(materials.MaterialCalcError):
        materials.area_sqm_from_measurement("arch", {"jamb_height_mm": 100})


def test_tiles_qty_rounds_up_with_waste():
    # 2.0 sqm = 2,000,000 mm2; 300x300mm tiles = 90,000 mm2 each -> 22.22
    # net pieces; +10% waste -> ceil(24.44) = 25
    r = materials.calculate_materials(
        area_sqm=2.0, material_type="tiles",
        unit_length_mm=300, unit_width_mm=300, waste_pct=10,
    )
    assert r["quantity"] == 25
    assert r["unit"] == "pieces"
    assert r["breakdown"]["net_pieces"] == pytest.approx(22.22, abs=0.01)


def test_tiles_exact_fit_no_waste():
    # 1 sqm of 500x500 tiles = exactly 4 pieces
    r = materials.calculate_materials(
        area_sqm=1.0, material_type="tiles",
        unit_length_mm=500, unit_width_mm=500, waste_pct=0,
    )
    assert r["quantity"] == 4


def test_flooring_qty():
    r = materials.calculate_materials(
        area_sqm=3.0, material_type="flooring",
        unit_length_mm=1200, unit_width_mm=150, waste_pct=10,
    )
    # plank area 0.18 sqm; 3.3 sqm needed -> ceil(18.33) = 19
    assert r["quantity"] == 19


def test_paint_litres_half_litre_rounding():
    # 10 sqm, 10 m2/L coverage, 2 coats, 10% waste -> 2.2 L -> 2.5 L
    r = materials.calculate_materials(
        area_sqm=10.0, material_type="paint",
        coverage_sqm_per_litre=10, coats=2, waste_pct=10,
    )
    assert r["quantity"] == 2.5
    assert r["unit"] == "litres"
    assert r["breakdown"]["litres_exact"] == pytest.approx(2.2)


def test_default_waste_is_10pct():
    r = materials.calculate_materials(
        area_sqm=1.0, material_type="tiles",
        unit_length_mm=500, unit_width_mm=500,
    )
    assert r["waste_pct"] == 10.0
    assert r["quantity"] == 5  # ceil(4 * 1.1)


def test_zero_and_negative_inputs_rejected():
    for kwargs in [
        dict(area_sqm=0, material_type="tiles", unit_length_mm=1, unit_width_mm=1),
        dict(area_sqm=-2, material_type="tiles", unit_length_mm=1, unit_width_mm=1),
        dict(area_sqm=1, material_type="tiles", unit_length_mm=0, unit_width_mm=1),
        dict(area_sqm=1, material_type="paint", coverage_sqm_per_litre=-5, coats=1),
        dict(area_sqm=1, material_type="tiles", unit_length_mm=1, unit_width_mm=1, waste_pct=150),
        dict(area_sqm=1, material_type="carpet", unit_length_mm=1, unit_width_mm=1),
    ]:
        with pytest.raises(materials.MaterialCalcError):
            materials.calculate_materials(**kwargs)


# ---------- API route ----------

def test_calculate_endpoint_area_sqm_tiles():
    r = client.post("/api/calculate", json={
        "area_sqm": 2.0,
        "material_type": "tiles",
        "unit_length_mm": 300,
        "unit_width_mm": 300,
        "waste_pct": 10,
    })
    assert r.status_code == 200
    body = r.json()
    assert body["quantity"] == 25
    assert body["unit"] == "pieces"


def test_calculate_endpoint_from_measurement_dims():
    r = client.post("/api/calculate", json={
        "opening_type": "rectangle",
        "dimensions_mm": {"width_mm": 900, "height_mm": 1200},
        "material_type": "paint",
        "coverage_sqm_per_litre": 12,
        "coats": 2,
        "waste_pct": 10,
    })
    assert r.status_code == 200
    body = r.json()
    assert body["area_sqm"] == pytest.approx(1.08)
    # 1.08 * 2 * 1.1 / 12 = 0.198 L -> rounds up to 0.5
    assert body["quantity"] == 0.5


def test_calculate_endpoint_rejects_missing_area_source():
    r = client.post("/api/calculate", json={"material_type": "tiles"})
    assert r.status_code == 422


def test_calculate_endpoint_rejects_both_area_sources():
    r = client.post("/api/calculate", json={
        "area_sqm": 1.0,
        "opening_type": "rectangle",
        "dimensions_mm": {"width_mm": 1, "height_mm": 1},
        "material_type": "tiles",
    })
    assert r.status_code == 422


def test_calculate_endpoint_rejects_bad_material_params():
    r = client.post("/api/calculate", json={
        "area_sqm": 1.0,
        "material_type": "tiles",
        # missing unit_length_mm / unit_width_mm
    })
    assert r.status_code == 422


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v", "-s"]))
