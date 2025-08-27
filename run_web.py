# This script runs the Flask web application.

from app.web.app import app

if __name__ == '__main__':
    # Running in debug mode is convenient for development,
    # but should be disabled in a production environment.
    app.run(debug=True, host='0.0.0.0', port=5001)
