import asyncio

from httpx import ASGITransport, AsyncClient


def request_api(app, method, path, **kwargs):
    async def send_request():
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://testserver",
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send_request())
