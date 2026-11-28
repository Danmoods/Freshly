from flask import Flask, jsonify
from flask_migrate import Migrate
from flask_cors import CORS

from config import get_config
from models import db

from routes.product_routes import product_bp
from routes.customer_routes import customer_bp
from routes.auth_routes import auth_bp
from routes.order_routes import order_bp
from routes.admin_routes import admin_bp
from routes.feedback_routes import feedback_bp



migrate = Migrate()


def create_app(config_class=None):

    if config_class is None:

        config_class = get_config()

    app = Flask(__name__)

    app.config.from_object(config_class)

    db.init_app(app)

    migrate.init_app(app, db)

    # Allow communication with our React frontend
    CORS(
        app,
        origins=app.config["CORS_ORIGINS"],
        allow_headers=[
            "Content-Type",
            "Authorization"
        ]
    )

    # Register Blueprints

    app.register_blueprint(
        product_bp,
        url_prefix="/products"
    )

    app.register_blueprint(
        customer_bp,
        url_prefix="/customers"
    )

    app.register_blueprint(
        auth_bp,
        url_prefix="/auth"
    )

    app.register_blueprint(
        order_bp,
        url_prefix="/orders"
    )

    app.register_blueprint(
        admin_bp,
        url_prefix="/admin"
    )

    app.register_blueprint(
        feedback_bp,
        url_prefix="/feedback"
    )

    @app.route("/", methods=["GET"])
    def home():

        return jsonify({
            "message": "Welcome to Juice Merchant API",
            "status": "success"
        }), 200

    return app


app = create_app()


if __name__ == "__main__":

    app.run(host="127.0.0.1")