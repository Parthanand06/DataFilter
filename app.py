from flask import Flask
from routes.data_routes import data_bp
from routes.download_routes import download_bp
from flask import render_template

app = Flask(__name__)

app.register_blueprint(data_bp)
app.register_blueprint(download_bp)


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
