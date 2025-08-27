import telebot
import logging
from config import BOT_TOKEN

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='bot.log',
    filemode='a'
)
logger = logging.getLogger(__name__)

bot = telebot.TeleBot(BOT_TOKEN)

# Import handlers to register them with the bot
from . import handlers

logger.info("Bot instance created and handlers registered.")
print("Bot instance created.")
