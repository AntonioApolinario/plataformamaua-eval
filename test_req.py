import httpx
import uuid
import sys
import asyncio

async def test_error():
    print("Enviando requisição teste...")
    async with httpx.AsyncClient() as client:
        try:
            req = await client.post(
                "http://localhost:8080/predictions/84e5f541-0f7c-4d0f-a737-54f0dfb5f222",
                json={"message": "Oi", "streaming": False},
                headers={"x-api-key": "test-api-key"}
            )
            print("Status:", req.status_code)
            print("Resposta:", req.text)
        except Exception as e:
            print("Erro:", e)

if __name__ == "__main__":
    asyncio.run(test_error())
