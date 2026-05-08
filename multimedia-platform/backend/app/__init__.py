from flask import Flask, jsonify
from flask_cors import CORS

from .config import Config
from .routes import assets_bp, health_bp
from .services import build_metadata_repository, build_blob_storage


def create_app(config_class: type[Config] = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)
    CORS(app, origins=app.config["API_CORS_ORIGINS"])

    app.extensions["metadata_repository"] = build_metadata_repository(app.config)
    app.extensions["blob_storage"] = build_blob_storage(app.config)

    app.register_blueprint(health_bp)
    app.register_blueprint(assets_bp, url_prefix="/api/assets")

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"data": None, "error": {"code": "NOT_FOUND", "message": "Route not found."}}), 404

    return app
