"""
🐒 Gandu Stdlib — Telegram Module
Telegram bot banane ke liye.
"""

from ..builtins import GanduCallable

try:
    import telegram
    from telegram import Update, Bot
    from telegram.ext import Application, CommandHandler, MessageHandler, filters
    HAS_TELEGRAM = True
except ImportError:
    HAS_TELEGRAM = False


def _check_telegram():
    if not HAS_TELEGRAM:
        raise RuntimeError(
            "Telegram module ke liye 'python-telegram-bot' chahiye! "
            "Install kar: pip install python-telegram-bot"
        )


class GanduBot:
    """Wrapper around python-telegram-bot."""
    def __init__(self, token):
        _check_telegram()
        self.token = token
        self.bot = Bot(token=token)
        self.app = None
        self._handlers = {}

    def __repr__(self):
        return f"<GanduBot>"


def _bot_bana(*args):
    """Create a bot — bot_bana(token)"""
    if len(args) < 1:
        raise ValueError("bot_bana() mein bot token daal!")
    return GanduBot(str(args[0]))


def _msg_bhej(*args):
    """Send message — msg_bhej(bot, chat_id, text)"""
    _check_telegram()
    if len(args) < 3:
        raise ValueError("msg_bhej() mein bot, chat_id, aur message daal!")

    bot_obj = args[0]
    chat_id = args[1]
    text = str(args[2])

    import asyncio

    async def _send():
        if isinstance(bot_obj, GanduBot):
            await bot_obj.bot.send_message(chat_id=chat_id, text=text)
        else:
            bot = Bot(token=str(bot_obj))
            await bot.send_message(chat_id=chat_id, text=text)

    asyncio.run(_send())
    return True


def _photo_bhej(*args):
    """Send photo — photo_bhej(bot, chat_id, photo_path)"""
    _check_telegram()
    if len(args) < 3:
        raise ValueError("photo_bhej() mein bot, chat_id, aur photo path daal!")

    bot_obj = args[0]
    chat_id = args[1]
    photo = str(args[2])

    import asyncio

    async def _send():
        if isinstance(bot_obj, GanduBot):
            with open(photo, 'rb') as f:
                await bot_obj.bot.send_photo(chat_id=chat_id, photo=f)
        else:
            bot = Bot(token=str(bot_obj))
            with open(photo, 'rb') as f:
                await bot.send_photo(chat_id=chat_id, photo=f)

    asyncio.run(_send())
    return True


def _bot_info(*args):
    """Get bot info — bot_info(bot)"""
    _check_telegram()
    if len(args) < 1:
        raise ValueError("bot_info() mein bot daal!")

    import asyncio

    async def _get_info():
        if isinstance(args[0], GanduBot):
            me = await args[0].bot.get_me()
        else:
            bot = Bot(token=str(args[0]))
            me = await bot.get_me()
        return {
            'id': me.id,
            'name': me.first_name,
            'username': me.username,
            'is_bot': me.is_bot
        }

    return asyncio.run(_get_info())


def get_exports():
    return {
        'bot_bana': GanduCallable('bot_bana', _bot_bana, 1),
        'msg_bhej': GanduCallable('msg_bhej', _msg_bhej, 3),
        'photo_bhej': GanduCallable('photo_bhej', _photo_bhej, 3),
        'bot_info': GanduCallable('bot_info', _bot_info, 1),
    }
