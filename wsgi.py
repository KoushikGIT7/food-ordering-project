import sys
import os

# Add the project directory to the Python path
path = '/home/yourusername/my-flask-website'
if path not in sys.path:
    sys.path.append(path)

# Import the Flask app
from app import app as application

# For debugging
if __name__ == "__main__":
    application.run() 