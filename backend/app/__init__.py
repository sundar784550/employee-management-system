import mysql.connector
from flask import Flask
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from app.config import FRONTEND_URL
from app.routes.auth_routes import auth_bp
from app.routes.employee_routes import employee_bp
from app.utils.responses import error_response

CORS_OPTIONS = {
     "origins": [
                    FRONTEND_URL,
                    "https://agent-6b19375be15872a--stupendous-tulumba-cad02c.netlify.app"
                ], 
                "expose_headers": ["Content-Disposition"]}

def create_app():
    app = Flask(__name__)
    CORS(app, resources={r"/*": CORS_OPTIONS})

    app.register_blueprint(auth_bp)
    app.register_blueprint(employee_bp)

    register_error_handlers(app)
    return app


def register_error_handlers(app):
    @app.errorhandler(mysql.connector.IntegrityError)
    def handle_integrity_error(error):
        if error.errno == 1062:
            return error_response("Email already exists", 409)
        return error_response("Database error", 500)

    @app.errorhandler(mysql.connector.Error)
    def handle_database_error(error):
        app.logger.error("Database error: %s", error)
        return error_response("Database error. Please try again later", 500)

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        # 404 (wrong URL), 405 (wrong method) and similar errors
        return error_response(error.description, error.code)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Unexpected error: %s", error)
        return error_response("Internal server error", 500)
