"""Aggregate API v1 router."""

from fastapi import APIRouter

from app.api.v1 import admin, analysis, auth, feedback, food, meals, nutrition, recipes, statistics

api_v1_router = APIRouter()
api_v1_router.include_router(admin.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(food.router)
api_v1_router.include_router(analysis.router)
api_v1_router.include_router(meals.router)
api_v1_router.include_router(nutrition.router)
api_v1_router.include_router(recipes.router)
api_v1_router.include_router(statistics.router)
api_v1_router.include_router(feedback.router)
