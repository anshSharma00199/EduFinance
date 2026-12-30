import pytest
from httpx import AsyncClient


class TestCoursesAPI:
    @pytest.mark.asyncio
    async def test_get_course_detail(self, async_client: AsyncClient):
        # First get a university to find its courses
        uni_resp = await async_client.get("/api/v1/universities")
        university = uni_resp.json()["items"][0]

        # Get course list from university detail
        detail_resp = await async_client.get(f"/api/v1/universities/{university['id']}")
        courses = detail_resp.json()["courses"]
        assert len(courses) > 0

        course = courses[0]
        response = await async_client.get(f"/api/v1/courses/{course['id']}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == course["id"]
        assert "tuition_records" in data

    @pytest.mark.asyncio
    async def test_get_nonexistent_course(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/courses/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404
