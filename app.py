import os
from flask import Flask, redirect, url_for
from config import Config
from database.db import init_db
from routes.auth import auth
from routes.dashboard import dashboard
from routes.customers import customers
from routes.prediction import prediction
from routes.reports import reports


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, "models"), exist_ok=True)
    init_db(app)

    app.register_blueprint(auth)
    app.register_blueprint(dashboard)
    app.register_blueprint(customers)
    app.register_blueprint(prediction)
    app.register_blueprint(reports)

    @app.route("/")
    def root():
        return redirect(url_for("dashboard.index"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
