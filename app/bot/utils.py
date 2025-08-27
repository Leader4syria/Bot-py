from functools import wraps
from config import ADMIN_ID
from .main import bot

def admin_required(func):
    """
    Decorator to check if the user is the admin.
    """
    @wraps(func)
    def wrapper(message):
        if message.from_user.id != ADMIN_ID:
            bot.reply_to(message, "🚫 وصول مرفوض. هذه المنطقة خاصة بالمسؤول فقط.")
            return
        return func(message)
    return wrapper
