# Telegram-бот с ChatGPT, Claude и DeepSeek на Python (`aiogram 3`)

Готовый асинхронный шаблон Telegram-бота на **Python 3.11+**, **aiogram 3**, **AsyncOpenAI** и **AsyncAnthropic** с переключением моделей командой `/model`, скользящим окном контекста, защитой от флуда и корректной обработкой ошибок `402` / `429`.

Полное пошаговое руководство по архитектуре, защите бюджета и расчёту стоимости в рублях:
👉 [Telegram-бот ChatGPT, Claude и DeepSeek на Python (aiogram 3)](https://modelseed.dev/docs/telegram-bot-chatgpt-claude-deepseek-api/)

## Возможности

- **Неблокирующий asyncio**: используется `AsyncOpenAI` и `AsyncAnthropic` — бот отвечает десяткам пользователей одновременно без зависаний.
- **Переключение моделей на лету**: `/model deepseek`, `/model gpt`, `/model claude`, `/model glm`, `/model deepseek-pro`, `/model gpt-astra`.
- **Защита бюджета**: обрезка истории (`deque(maxlen=6)`), лимит входящего сообщения, явный `max_tokens` и per-user rate limit.
- **Один API-ключ для всех моделей**: работает с любым OpenAI/Anthropic-совместимым шлюзом, по умолчанию настроен на [Modelseed API](https://modelseed.dev/).

## Ориентировочная стоимость 5 000 диалогов в месяц

Расчёт для ~1 000 входных + 300 выходных токенов на диалог (актуальные тарифы в рублях: [modelseed.dev/pricing](https://modelseed.dev/pricing/)):

| Команда в боте | ID модели | Вход / Выход (1M токенов) | Оценка за 5 000 диалогов |
| :--- | :--- | :--- | :--- |
| `/model gpt` | `gpt-6.2-sol` | 5,29 ₽ / 26,47 ₽ | ~66 ₽ |
| `/model deepseek` | `deepseek-v4-1-flash` | 6,78 ₽ / 27,13 ₽ (вне пика) | ~75 ₽ |
| `/model glm` | `glm-5.3-flash` | 8,28 ₽ / 28,97 ₽ | ~85 ₽ |
| `/model claude` | `claude-opus-5-5-kiro` | 24,37 ₽ / 121,85 ₽ | ~305 ₽ |
| `/model deepseek-pro` | `deepseek-v4-pro` | 33,85 ₽ / 101,56 ₽ | ~322 ₽ |

## Быстрый старт

```bash
git clone https://github.com/uniteonline/telegram-ai-bot-aiogram3-ru.git
cd telegram-ai-bot-aiogram3-ru
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Впишите BOT_TOKEN (от @BotFather) и MODELSEED_API_KEY
python bot.py
```

## Запуск в Docker

```bash
docker build -t telegram-ai-bot .
docker run --rm --env-file .env telegram-ai-bot
```

## Полезные ссылки

- [Каталог DeepSeek API в России](https://modelseed.dev/models/deepseek/)
- [Каталог Claude API (Opus 5.5 / Fable 5.2)](https://modelseed.dev/models/claude/)
- [Каталог OpenAI / GPT-6.2 API](https://modelseed.dev/models/gpt/)
- [Сравнение API-шлюзов для РФ](https://modelseed.dev/docs/proxyapi-vsegpt-analog-sravnenie/)

## Лицензия

MIT