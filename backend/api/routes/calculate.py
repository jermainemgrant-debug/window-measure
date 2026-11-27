"""
POST /api/calculate — pure-math materials estimator. Takes either a direct
area_sqm or an opening_type + dimensions_mm echo from a prior /api/measure
response, plus material params, and returns a quantity with a breakdown.

No uploads, no storage, no rate limit needed — the whole endpoint is a few
arithmetic operations on numbers the caller already has.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from api.schemas import CalculateRequest, CalculateResponse
from measurement import materials

router = APIRouter(prefix="/api", tags=["calculate"])


@router.post("/calculate", response_model=CalculateResponse)
async def calculate(req: CalculateRequest):
    try:
        if req.area_sqm is not None:
            if req.opening_type is not None or req.dimensions_mm is not None:
                raise HTTPException(
                    status_code=422,
                    detail="send either area_sqm or opening_type+dimensions_mm, not both",
                )
            area_sqm = float(req.area_sqm)
        else:
            if req.opening_type is None or req.dimensions_mm is None:
                raise HTTPException(
                    status_code=422,
                    detail="send area_sqm, or opening_type + dimensions_mm from a measurement",
                )
            area_sqm = materials.area_sqm_from_measurement(req.opening_type, req.dimensions_mm)

        result = materials.calculate_materials(
            area_sqm=area_sqm,
            material_type=req.material_type,
            waste_pct=req.waste_pct,
            unit_length_mm=req.unit_length_mm,
            unit_width_mm=req.unit_width_mm,
            coverage_sqm_per_litre=req.coverage_sqm_per_litre,
            coats=req.coats,
        )
    except materials.MaterialCalcError as e:
        raise HTTPException(status_code=422, detail=str(e))

    return CalculateResponse(**result)
