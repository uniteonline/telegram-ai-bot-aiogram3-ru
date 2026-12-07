"""
Асинхронный Telegram-бот на aiogram 3 с поддержкой DeepSeek V4.1, GPT-6.2 и Claude Opus 5.5
через единый OpenAI/Anthropic-совместимый API-шлюз.
"""

import asyncio
import logging
import os
import time
from collections import defaultdict, deque

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from openai import APIStatusError, AsyncOpenAI, RateLimitError

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

BOT_TOKEN = os.environ["BOT_TOKEN"]
API_KEY = os.environ["MODELSEED_API_KEY"]
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.modelseed.dev/v1")
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL", "https://api.modelseed.dev")
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "6"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1024"))
RATE_LIMIT_SECONDS = float(os.getenv("RATE_LIMIT_SECONDS", "3.0"))

MODELS = {
    "deepseek": ("openai", "deepseek-v4-1-flash"),
    "deepseek-pro": ("openai", "deepseek-v4-pro"),
    "gpt": ("openai", "gpt-6.2-sol"),
    "gpt-astra": ("openai", "gpt-6.2-astra"),
    "glm": ("openai", "glm-5.3-flash"),
    "claude": ("anthropic", "claude-opus-5-5-kiro"),
}

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

openai_client = AsyncOpenAI(base_url=OPENAI_BASE_URL, api_key=API_KEY, timeout=45.0)
anthropic_client = AsyncAnthropic(base_url=ANTHROPIC_BASE_URL, api_key=API_KEY, timeout=45.0)

user_model: dict[int, str] = defaultdict(lambda: "deepseek")
history: dict[int, deque[dict[str, str]]] = defaultdict(lambda: deque(maxlen=MAX_HISTORY))
last_request_ts: dict[int, float] = {}


@dp.message(Command("start", "help"))
async def cmd_start(msg: Message) -> None:
    models_list = "\n".join(f"• `/model {k}` → `{v[1]}`" for k, v in MODELS.items())
    await msg.answer(
        "Привет! Я асинхронный AI-бот с переключением моделей.\n\n"
        f"Доступные модели:\n{models_list}\n\n"
        "Команды:\n• /model <имя> — сменить модель\n• /clear — очистить контекст",
        parse_mode="Markdown",
    )


@dp.message(Command("clear"))
async def cmd_clear(msg: Message) -> None:
    history[msg.from_user.id].clear()
    await msg.answer("История диалога очищена.")


@dp.message(Command("model"))
async def cmd_model(msg: Message) -> None:
    parts = (msg.text or "").split()
    if len(parts) < 2 or parts[1] not in MODELS:
        opts = " | ".join(MODELS.keys())
        await msg.answer(f"Укажите модель: /model <{opts}>")
        return
    uid = msg.from_user.id
    user_model[uid] = parts[1]
    history[uid].clear()
    await msg.answer(f"Активная модель: {MODELS[parts[1]][1]} (контекст сброшен)")


async def query_llm(uid: int, text: str) -> str:
    provider, model_id = MODELS[user_model[uid]]
    history[uid].append({"role": "user", "content": text[:4000]})
    msgs = list(history[uid])
    system_prompt = "Ты полезный технический ассистент. Отвечай чётко, кратко и по делу на русском языке."

    if provider == "anthropic":
        res = await anthropic_client.messages.create(
            model=model_id,
            max_tokens=MAX_TOKENS,
            system=system_prompt,
            messages=msgs,
        )
        reply = "".join(block.text for block in res.content if getattr(block, "type", "") == "text").strip()
    else:
        res = await openai_client.chat.completions.create(
            model=model_id,
            max_tokens=MAX_TOKENS,
            messages=[{"role": "system", "content": system_prompt}, *msgs],
        )
        reply = (res.choices[0].message.content or "").strip()

    reply = reply or "Модель вернула пустой ответ."
    history[uid].append({"role": "assistant", "content": reply[:4000]})
    return reply


@dp.message(F.text)
async def handle_text(msg: Message) -> None:
    uid = msg.from_user.id
    now = time.monotonic()
    if now - last_request_ts.get(uid, 0.0) < RATE_LIMIT_SECONDS:
        await msg.answer("Слишком частые запросы — подождите пару секунд.")
        return
    last_request_ts[uid] = now

    try:
        reply = await query_llm(uid, msg.text or "")
        await msg.answer(reply[:4096])
    except RateLimitError:
        await msg.answer("Превышен лимит параллельных запросов (429). Попробуйте через пару секунд.")
    except APIStatusError as exc:
        if exc.status_code == 402:
            await msg.answer("Исчерпан лимит баланса API (402).")
        else:
            logging.exception("API error %s", exc.status_code)
            await msg.answer(f"Ошибка API ({exc.status_code}). Попробуйте позже.")
    except Exception:
        logging.exception("Unexpected error")
        await msg.answer("Внутренняя ошибка при обработке запроса.")


async def main() -> None:
    logging.info("Starting Telegram AI Bot (default model: deepseek-v4-1-flash)")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())