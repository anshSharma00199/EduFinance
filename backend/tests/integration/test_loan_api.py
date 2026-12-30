import pytest
from httpx import AsyncClient


class TestLoansAPI:
    @pytest.mark.asyncio
    async def test_list_loan_products(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/loans/products")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "pagination" in data
        assert len(data["items"]) > 0

    @pytest.mark.asyncio
    async def test_list_loan_products_with_filters(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/loans/products?amount=1000000&currency=INR")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data

    @pytest.mark.asyncio
    async def test_get_loan_product_detail(self, async_client: AsyncClient):
        list_resp = await async_client.get("/api/v1/loans/products")
        product = list_resp.json()["items"][0]

        response = await async_client.get(f"/api/v1/loans/products/{product['id']}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == product["id"]
        assert "latest_term" in data

    @pytest.mark.asyncio
    async def test_get_nonexistent_loan_product(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/loans/products/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404
