from flask import Flask
from src.routes.route import router

def create_app() -> Flask:
    app = Flask(__name__)

    app.register_blueprint(router)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(
        host="0.0.0.0",
        port=5001,
        debug=True,
    )
    
