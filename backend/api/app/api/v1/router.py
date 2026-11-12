"""
API v1 Router Aggregator
"""
from fastapi import APIRouter
from app.api.v1.endpoints import health, locations, services, artists, bookings

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(locations.router)
api_router.include_router(services.router)
api_router.include_router(artists.router)
api_router.include_router(bookings.router)
