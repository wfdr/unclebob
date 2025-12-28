"""API endpoint tests"""

import pytest
from httpx import AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_health_check():
    """Test health check endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_root():
    """Test root endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        assert "AI Comparison Aggregator API" in response.json()["name"]


@pytest.mark.asyncio
async def test_list_industries():
    """Test industries listing"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/v1/industries/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
