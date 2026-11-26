from flask import Flask, jsonify
from flask_migrate import Migrate
from flask_cors import CORS

from config import Config
from models import db

from routes.product_routes import product_bp
from routes.customer_routes import customer_bp
from routes.auth_routes import auth_bp
from routes.order_routes import order_bp
from routes.admin_routes import admin_bp
from routes.feedback_routes import feedback_bp


migrate = Migrate()


def create_app(config_class=Config):

    app = Flask(__name__)

    app.config.from_object(config_class)

    db.init_app(app)

    migrate.init_app(app, db)

    # Allow communication with our React frontend
    CORS(
        app,
        origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173"
        ],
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

    app.run(debug=True)