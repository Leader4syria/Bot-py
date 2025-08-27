import os
import sys
from app.bot.main import bot
from app.database.models import create_db
from config import DATABASE_NAME

def main():
    """
    Main function to run the bot.
    """
    # Add the project root to the Python path
    # This allows us to import modules from the 'app' package
    sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

    print("Starting Telegram Bot...")

    # Check if the database exists, if not, create it.
    if not os.path.exists(DATABASE_NAME):
        print(f"Database not found. Creating '{DATABASE_NAME}'...")
        create_db(DATABASE_NAME)
    else:
        print("Database found.")

    # Start the bot
    print("Bot is polling for messages...")
    bot.polling(none_stop=True)

if __name__ == "__main__":
    main()
