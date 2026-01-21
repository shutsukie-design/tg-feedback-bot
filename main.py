import os
from aiogram import Bot, Dispatcher, types
from aiogram.webhook.aiohttp_server import SimpleRequestHandler
from aiohttp import web

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Пользователь пишет боту
@dp.message()
async def user_message(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        # Ответ администратора
        if message.reply_to_message:
            user_id = int(message.reply_to_message.text.split("\n")[0])
            await bot.send_message(user_id, message.text)
        return

    # Сообщение от пользователя → админу
    text = (
        f"{message.from_user.id}\n"
        f"@{message.from_user.username or 'без_username'}\n"
        f"{message.text}"
    )

    await bot.send_message(ADMIN_ID, text)
    await message.answer("Ваше сообщение отправлено. Вам ответят.")

async def on_startup(app):
    await bot.set_webhook(WEBHOOK_URL)

async def on_shutdown(app):
    await bot.delete_webhook()

app = web.Application()
app.on_startup.append(on_startup)
app.on_shutdown.append(on_shutdown)

SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path="/webhook")

web.run_app(app, port=int(os.getenv("PORT", 8080)))