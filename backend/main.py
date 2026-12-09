"""FastAPI Backend for Vedic Astrology Monthly Report Application."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from engine.dasha_strength import (
    compute_marakesha,
    compute_shadbala_bhavabala,
    compute_vimshottari_dasha,
)
from engine.ephemeris import compute_natal_chart, resolve_location
from engine.explanations import build_explanation_steps
from engine.panchang_life_areas import compute_life_areas, compute_panchang
from engine.sanghatika import compute_sanghatika
from engine.special_modules import evaluate_special_modules
from engine.transits_navatara import compute_daily_navatara, compute_monthly_transits
from services.ai_synthesizer import synthesize_hindi_report
from services.drive_sync import get_cached_rulebook, sync_from_drive

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

app = FastAPI(title="Vedic Astrology Monthly Report API", version="1.0.0")

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in cors_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DEVA_KERALAM_PATH = Path(__file__).resolve().parents[1] / "data" / "deva_keralam_150.json"


class ReportRequest(BaseModel):
    full_name: str = Field(..., min_length=1, description="जातक का पूरा नाम")
    birth_date: str = Field(..., description="YYYY-MM-DD")
    birth_time: str = Field(..., description="HH:MM or HH:MM:SS")
    time_reliability: Literal["Exact", "Approximate", "Uncertain"] = "Exact"
    birth_place: str = Field(..., min_length=1)
    report_month: int = Field(..., ge=1, le=12)
    report_year: int = Field(..., ge=1900, le=2100)
    report_place: str | None = None


def _run_all_calculations(req: ReportRequest) -> dict:
    try:
        time_fmt = "%Y-%m-%d %H:%M:%S" if len(req.birth_time.split(":")) == 3 else "%Y-%m-%d %H:%M"
        dt_naive = datetime.strptime(f"{req.birth_date} {req.birth_time}", time_fmt)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid birth_date or birth_time: {exc}")

    birth_loc = resolve_location(req.birth_place, dt_naive)
    report_place_name = req.report_place.strip() if req.report_place and req.report_place.strip() else req.birth_place
    report_dt_naive = datetime(req.report_year, req.report_month, 1, 12, 0, 0)
    report_loc = resolve_location(report_place_name, report_dt_naive)

    natal = compute_natal_chart(
        birth_loc["dt_utc"],
        birth_loc["latitude"],
        birth_loc["longitude"],
    )
    special_modules = evaluate_special_modules(natal["bodies"])

    moon_lon = natal["bodies"]["Moon"]["longitude"]
    birth_nak_27 = natal["bodies"]["Moon"]["nakshatra"]["index"]

    sanghatika = compute_sanghatika(
        moon_lon=moon_lon,
        report_year=req.report_year,
        report_month=req.report_month,
        tz_name=report_loc["timezone"],
    )
    dasha = compute_vimshottari_dasha(
        moon_lon=moon_lon,
        birth_dt_utc=birth_loc["dt_utc"],
        report_year=req.report_year,
        report_month=req.report_month,
        tz_name=report_loc["timezone"],
    )
    strength = compute_shadbala_bhavabala(natal["bodies"])
    marakesha = compute_marakesha(natal["bodies"])
    transits = compute_monthly_transits(
        natal_bodies=natal["bodies"],
        report_year=req.report_year,
        report_month=req.report_month,
        tz_name=report_loc["timezone"],
    )
    daily_navatara = compute_daily_navatara(
        birth_nak_idx_27=birth_nak_27,
        report_year=req.report_year,
        report_month=req.report_month,
        tz_name=report_loc["timezone"],
    )

    # Remove non-serializable datetime objects from location dicts
    birth_loc_clean = {k: v for k, v in birth_loc.items() if k != "dt_utc"}
    report_loc_clean = {k: v for k, v in report_loc.items() if k != "dt_utc"}

    meta = {
        "full_name": req.full_name,
        "birth_date": req.birth_date,
        "birth_time": req.birth_time,
        "time_reliability": req.time_reliability,
        "lagna_reliability_warning": req.time_reliability != "Exact",
        "birth_place": req.birth_place,
        "report_place": report_place_name,
        "report_month": req.report_month,
        "report_year": req.report_year,
        "birth_location": birth_loc_clean,
        "report_location": report_loc_clean,
    }

    explanation_steps = build_explanation_steps(
        meta=meta,
        natal=natal,
        special_modules=special_modules,
        sanghatika=sanghatika,
        dasha=dasha,
        strength=strength,
        marakesha=marakesha,
        daily_navatara=daily_navatara,
    )

    panchang = compute_panchang(
        sun_lon=natal["bodies"]["Sun"]["longitude"],
        moon_lon=moon_lon,
        dt_local_iso=birth_loc["dt_local_iso"],
    )
    life_areas = compute_life_areas(natal=natal, dasha=dasha, transits=transits)

    return {
        "meta": meta,
        "panchang": panchang,
        "natal": natal,
        "special_modules": special_modules,
        "sanghatika": sanghatika,
        "dasha": dasha,
        "strength": strength,
        "marakesha": marakesha,
        "transits": transits,
        "daily_navatara": daily_navatara,
        "life_areas": life_areas,
        "explanation_steps": explanation_steps,
    }


@app.get("/")
@app.head("/")
@app.get("/health")
def health():
    return {"status": "ok", "service": "jyotish-backend"}


@app.get("/api/rulebook")
def get_rulebook():
    rulebook = get_cached_rulebook()
    with open(DEVA_KERALAM_PATH, "r", encoding="utf-8") as f:
        deva_keralam_150 = json.load(f)
    return {
        "rulebook": rulebook,
        "deva_keralam_150": deva_keralam_150,
    }


@app.post("/api/admin/sync-drive")
def admin_sync_drive():
    try:
        return sync_from_drive()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/calculate")
def calculate_only(req: ReportRequest):
    return _run_all_calculations(req)


@app.post("/api/report")
async def generate_report(req: ReportRequest):
    calc_data = _run_all_calculations(req)
    ai_result = await synthesize_hindi_report(calc_data)
    return {
        "calculations": calc_data,
        "ai_report": ai_result,
    }
