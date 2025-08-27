import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import DATABASE_NAME

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='web.log',
    filemode='a'
)

# Initialize Flask app
app = Flask(__name__, template_folder=os.path.abspath('templates'))

# Configure secret key for session management
app.config['SECRET_KEY'] = 'a-very-secret-key-that-you-should-change'

# Configure SQLAlchemy
# Use an absolute path for the database file
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', DATABASE_NAME)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy with the Flask app
db = SQLAlchemy(app)

# Import routes after app and db initialization to avoid circular imports
from . import routes
from app.api.routes import api_bp

# Register the API blueprint
app.register_blueprint(api_bp)

print("Flask app instance created and API blueprint registered.")
