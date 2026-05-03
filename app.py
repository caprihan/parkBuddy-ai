from flask import Flask
from flask_caching import Cache
from flasgger import Swagger
from flask_cors import CORS
from config import config, LOG_LEVEL
from utils.logging import configure_logging, get_logger
from db.session import Base, engine
from routes.auth import auth_bp
from routes.parking import parking_bp
from routes.signs import signs_bp

app = Flask(__name__)
CORS(app)
Swagger(app)

# Configure logging
configure_logging(LOG_LEVEL)
logger = get_logger(__name__)
logger.info(f"Application starting with LOG_LEVEL={LOG_LEVEL}")

# Configure cachingto use simple in-memory cache
cache = Cache(app, config={"CACHE_TYPE": "simple"})

app.register_blueprint(auth_bp)
app.register_blueprint(parking_bp)
app.register_blueprint(signs_bp)

# Base.metadata.create_all(bind=engine)
# Comment added to trigger action on 04-JAN-2026

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
