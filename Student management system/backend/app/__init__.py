import logging

from flask import Flask, jsonify
from flask_cors import CORS
from marshmallow import ValidationError
from sqlalchemy import event
from sqlalchemy.engine import Engine

from .config import Config
from .errors import AppError, error_response
from .extensions import db, jwt


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(connection, _):
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    if not app.config.get("SECRET_KEY") or not app.config.get("JWT_SECRET_KEY"):
        raise RuntimeError("Set SECRET_KEY and JWT_SECRET_KEY in the backend environment")
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, origins=[app.config["CORS_ORIGIN"]])

    from . import models
    from .routes.academic_routes import academic_bp
    from .routes.auth_routes import auth_bp
    from .routes.course_routes import course_bp
    from .routes.portal_routes import portal_bp
    from .routes.student_routes import student_bp

    app.register_blueprint(auth_bp, url_prefix="/api/v1")
    app.register_blueprint(student_bp, url_prefix="/api/v1")
    app.register_blueprint(course_bp, url_prefix="/api/v1")
    app.register_blueprint(academic_bp, url_prefix="/api/v1")
    app.register_blueprint(portal_bp, url_prefix="/api/v1")

    @app.get("/api/v1/health")
    def health():
        return jsonify({"data": {"status": "ok"}})

    @app.errorhandler(AppError)
    def handle_app_error(error):
        return error_response(error)

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return error_response(AppError(
            422, "VALIDATION_ERROR", "Please fix the highlighted fields", error.messages
        ))

    @app.errorhandler(404)
    def handle_not_found(_):
        return error_response(AppError(404, "NOT_FOUND", "Resource not found"))

    @app.errorhandler(405)
    def handle_method_not_allowed(_):
        return error_response(AppError(405, "BAD_REQUEST", "Method not allowed"))

    @app.errorhandler(Exception)
    def handle_unexpected(error):
        app.logger.exception("Unhandled API exception: %s", error)
        return error_response(AppError(500, "SERVER_ERROR", "An unexpected error occurred"))

    @jwt.unauthorized_loader
    def missing_token(_):
        return error_response(AppError(401, "UNAUTHENTICATED", "Authentication required"))

    @jwt.invalid_token_loader
    def invalid_token(_):
        return error_response(AppError(401, "UNAUTHENTICATED", "Invalid or expired token"))

    @jwt.expired_token_loader
    def expired_token(_, __):
        return error_response(AppError(401, "UNAUTHENTICATED", "Session expired"))

    with app.app_context():
        db.create_all()
    app.logger.setLevel(logging.INFO)
    app.logger.info("Student Management System API initialized")
    return app
