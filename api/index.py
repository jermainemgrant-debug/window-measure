"""
Vercel serverless function wrapper for window-measure FastAPI app.

This adapter allows the FastAPI backend to run as a serverless function
on Vercel's free tier, making the app accessible via a free .vercel.app URL.
"""

import sys
from pathlib import Path

# Add backend directory to Python path so we can import from it
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from mangum import Mangum
from api.main import app

# Mangum is an adapter that makes FastAPI work with AWS Lambda/Vercel serverless
handler = Mangum(app, lifespan="off")
