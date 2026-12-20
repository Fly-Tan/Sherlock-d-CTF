"""Baker Street Casebook -- entry point."""
from flask import Flask
from routes import bp
from config.debug import DEBUG

def create_app():
    app = Flask(__name__)
    app.register_blueprint(bp)
    app.config["DEBUG"] = DEBUG
    return app

if __name__ == "__main__":
    create_app().run(port=2210)
