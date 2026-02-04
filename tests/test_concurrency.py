"""
Тест параллельности - проверяет, что сервер обрабатывает запросы параллельно
"""
import asyncio
import httpx
import time
from datetime import datetime


async def make_request(client: httpx.AsyncClient, request_id: int):
    """Отправляет один запрос и измеряет время"""
    start = time.time()

    try:
        request_data = {
            "user_input": f"Count from 1 to 3. Request #{request_id}",
            "reasoning_effort": "low",
        }

        print(f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] Request #{request_id}: Started")

        async with client.stream("POST", "http://localhost:8000/inference", json=request_data, timeout=60.0) as response:
            chunks_received = 0
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    chunks_received += 1
                    if chunks_received == 1:
                        print(f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] Request #{request_id}: First chunk received ({time.time() - start:.2f}s)")

        elapsed = time.time() - start
        print(f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] Request #{request_id}: Completed in {elapsed:.2f}s (chunks: {chunks_received})")
        return {"id": request_id, "elapsed": elapsed, "chunks": chunks_received}

    except Exception as e:
        elapsed = time.time() - start
        print(f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] Request #{request_id}: Failed after {elapsed:.2f}s - {e}")
        return {"id": request_id, "elapsed": elapsed, "error": str(e)}


async def test_sequential():
    """Последовательное выполнение запросов"""
    print("\n" + "="*70)
    print("ТЕСТ 1: Последовательное выполнение (baseline)")
    print("="*70)

    async with httpx.AsyncClient() as client:
        start = time.time()
        results = []

        for i in range(3):
            result = await make_request(client, i + 1)
            results.append(result)

        total = time.time() - start
        print(f"\n✓ Последовательное выполнение: {total:.2f}s")
        return total


async def test_parallel():
    """Параллельное выполнение запросов"""
    print("\n" + "="*70)
    print("ТЕСТ 2: Параллельное выполнение")
    print("="*70)

    async with httpx.AsyncClient() as client:
        start = time.time()

        # Запускаем все запросы параллельно
        tasks = [make_request(client, i + 1) for i in range(3)]
        results = await asyncio.gather(*tasks)

        total = time.time() - start
        print(f"\n✓ Параллельное выполнение: {total:.2f}s")
        return total


async def main():
    print("\n🚀 Тест параллельности FastAPI сервера")
    print("Проверяем здоровье сервера...")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health", timeout=5.0)
            if response.status_code != 200:
                print("❌ Сервер не отвечает. Запустите: uv run python main.py")
                return
            print("✓ Сервер работает\n")
    except Exception as e:
        print(f"❌ Не удалось подключиться к серверу: {e}")
        print("Запустите сервер: uv run python main.py")
        return

    # Выполняем тесты
    sequential_time = await test_sequential()
    await asyncio.sleep(1)  # Небольшая пауза между тестами
    parallel_time = await test_parallel()

    # Анализ результатов
    print("\n" + "="*70)
    print("РЕЗУЛЬТАТЫ")
    print("="*70)
    print(f"Последовательное выполнение: {sequential_time:.2f}s")
    print(f"Параллельное выполнение:     {parallel_time:.2f}s")
    print(f"Ускорение:                   {sequential_time / parallel_time:.2f}x")

    if parallel_time < sequential_time * 0.6:
        print("\n✅ ОТЛИЧНО! Сервер обрабатывает запросы параллельно!")
        print("   Параллельное выполнение значительно быстрее.")
    elif parallel_time < sequential_time * 0.8:
        print("\n✓ ХОРОШО! Сервер частично обрабатывает запросы параллельно.")
    else:
        print("\n⚠️  ВНИМАНИЕ! Запросы выполняются последовательно или с блокировкой.")
        print("   Проверьте, что используется async/await везде.")

    print("\n" + "="*70)


if __name__ == "__main__":
    asyncio.run(main())
