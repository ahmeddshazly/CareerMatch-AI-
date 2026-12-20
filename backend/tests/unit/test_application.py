import pytest
from httpx import AsyncClient


@pytest.mark.anyio
async def test_openapi_is_available_without_database(client: AsyncClient) -> None:
	response = await client.get("/openapi.json")
	assert response.status_code == 200
	assert response.json()["info"]["title"] == "CareerMatch AI"
