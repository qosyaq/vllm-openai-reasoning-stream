# vLLM OpenAI Reasoning Stream API

Простое FastAPI приложение для стриминга ответов от модели с reasoning в реальном времени.

## Установка

```bash
uv sync
```

## Запуск сервера

```bash
uv run python main.py
```

Сервер запустится на `http://0.0.0.0:8000`

Или через uvicorn напрямую:

```bash
uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## 🎨 Веб-интерфейс

После запуска сервера откройте в браузере:

**http://localhost:8000**

Веб-интерфейс позволяет:
- ✅ Вводить вопросы и получать ответы в реальном времени
- ✅ Настраивать уровень reasoning (low/medium/high)
- ✅ Видеть процесс reasoning отдельно от финального ответа
- ✅ Удобный и современный UI

<kbd>Ctrl</kbd> + <kbd>Enter</kbd> для быстрой отправки запроса

## API Endpoints

### POST /inference

Стримит ответ модели в реальном времени через Server-Sent Events (SSE).

**Request Body:**
```json
{
  "user_input": "your question here",
  "reasoning_effort": "medium",
  "openai_api_key": "EMPTY",
  "openai_api_base": "http://10.242.102.2:8001/v1"
}
```

**Response:** Server-Sent Events stream

Каждое событие содержит JSON с полями:
- `type`: "reasoning" или "content"
- `content`: текст чанка

### GET /health

Проверка здоровья сервера.

**Response:**
```json
{
  "status": "ok"
}
```

## Тестирование

### С помощью Python клиента

```bash
uv run python client_example.py
```

### С помощью curl

```bash
curl -N -X POST http://localhost:8000/inference \
  -H "Content-Type: application/json" \
  -d '{
    "user_input": "Explain quantum computing",
    "reasoning_effort": "medium"
  }'
```

### С помощью httpie

```bash
http --stream POST localhost:8000/inference \
  user_input="Explain quantum computing" \
  reasoning_effort="medium"
```

## Формат стрима

Сервер отправляет данные в формате Server-Sent Events (SSE):

```
data: {"type": "reasoning", "content": "Let me think..."}

data: {"type": "reasoning", "content": " about this"}

data: {"type": "content", "content": "Quantum computing"}

data: {"type": "content", "content": " is..."}
```

## Параметры

- `user_input` (обязательный): вопрос или промпт для модели
- `reasoning_effort` (по умолчанию: "medium"): уровень reasoning ("low", "medium", "high")
- `openai_api_key` (по умолчанию: "EMPTY"): API ключ
- `openai_api_base` (по умолчанию: "http://10.242.102.2:8001/v1"): базовый URL API

## 🔥 Тестирование производительности

### Тест на параллельность

```bash
uv run python test_concurrency.py
```

Проверяет, что сервер корректно обрабатывает параллельные запросы без блокировки.

### Нагрузочное тестирование (hey)

```bash
./test_load.sh
```

Требуется установленный [hey](https://github.com/rakyll/hey):
```bash
# macOS
brew install hey

# Linux
go install github.com/rakyll/hey@latest
```

### Результаты

- ✅ **16 запросов/сек** при высокой нагрузке (20 параллельных соединений)
- ✅ **100% успешных запросов** при нормальной нагрузке
- ✅ **Среднее время ответа**: 0.7-1.2s в зависимости от нагрузки
- ✅ Полностью **асинхронная обработка** без блокировок

Подробные результаты и анализ: [BENCHMARK_RESULTS.md](BENCHMARK_RESULTS.md)

## 🏗️ Архитектура

Приложение использует полностью асинхронный стек:
- **FastAPI** с async endpoints
- **AsyncOpenAI** клиент
- **Server-Sent Events** для real-time стриминга
- **async for** для обработки потоков

Это обеспечивает отличную производительность и масштабируемость.
