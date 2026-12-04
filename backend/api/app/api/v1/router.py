"""
API v1 Router Aggregator
"""
from fastapi import APIRouter
from app.api.v1.endpoints import (
    health,
    locations,
    services,
    artists,
    bookings,
    admin,
    consents,
    categories
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(locations.router)
api_router.include_router(services.router)
api_router.include_router(artists.router)
api_router.include_router(bookings.router)
api_router.include_router(admin.router)
api_router.include_router(consents.router)
api_router.include_router(categories.router)

