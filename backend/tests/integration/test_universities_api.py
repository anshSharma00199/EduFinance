import pytest
from httpx import AsyncClient


class TestUniversitiesAPI:
    @pytest.mark.asyncio
    async def test_list_universities(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/universities")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "pagination" in data
        assert isinstance(data["items"], list)
        assert len(data["items"]) > 0

    @pytest.mark.asyncio
    async def test_list_universities_pagination(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/universities?page=1&page_size=5")
        assert response.status_code == 200
        data = response.json()
        assert data["pagination"]["page"] == 1
        assert data["pagination"]["page_size"] == 5
        assert len(data["items"]) <= 5

    @pytest.mark.asyncio
    async def test_search_universities(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/universities?search=Massachusetts")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) > 0
        assert any("Massachusetts" in u["name"] for u in data["items"])

    @pytest.mark.asyncio
    async def test_filter_by_city(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/universities?city=Cambridge")
        assert response.status_code == 200
        data = response.json()
        assert all(u["city"] == "Cambridge" for u in data["items"])

    @pytest.mark.asyncio
    async def test_get_university_detail(self, async_client: AsyncClient):
        list_resp = await async_client.get("/api/v1/universities")
        university = list_resp.json()["items"][0]

        response = await async_client.get(f"/api/v1/universities/{university['id']}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == university["id"]
        assert "courses" in data

    @pytest.mark.asyncio
    async def test_get_nonexistent_university(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/universities/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404
