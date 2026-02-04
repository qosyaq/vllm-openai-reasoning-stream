#!/bin/bash

echo "🚀 Нагрузочное тестирование с hey"
echo "=================================="
echo ""

# Проверяем, что сервер запущен
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "❌ Сервер не запущен!"
    echo "Запустите: uv run python main.py"
    exit 1
fi

echo "✓ Сервер работает"
echo ""

# Создаем временный файл с payload
PAYLOAD='{"user_input":"What is 2+2?","reasoning_effort":"low"}'

echo "📊 Тест 1: Легкая нагрузка (10 запросов, 5 параллельно)"
echo "------------------------------------------------------"
hey -n 10 -c 5 -m POST -H "Content-Type: application/json" -d "$PAYLOAD" http://localhost:8000/inference

echo ""
echo ""
echo "📊 Тест 2: Средняя нагрузка (20 запросов, 10 параллельно)"
echo "--------------------------------------------------------"
hey -n 20 -c 10 -m POST -H "Content-Type: application/json" -d "$PAYLOAD" http://localhost:8000/inference

echo ""
echo ""
echo "📊 Тест 3: Высокая нагрузка (50 запросов, 20 параллельно)"
echo "--------------------------------------------------------"
hey -n 50 -c 20 -m POST -H "Content-Type: application/json" -d "$PAYLOAD" http://localhost:8000/inference

echo ""
echo "✅ Тестирование завершено!"
echo ""
echo "Ключевые метрики для анализа:"
echo "  - Requests/sec: количество запросов в секунду (чем выше, тем лучше)"
echo "  - Average time: среднее время ответа"
echo "  - Status code distribution: все должны быть [200]"
echo ""
