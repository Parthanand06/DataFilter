from flask import Blueprint, jsonify, request
import config
from services.data_service import fetch_table_data, fetch_filtered_data


data_bp = Blueprint("data", __name__)

@data_bp.route("/data", methods=["GET"])
def get_data():
    data = fetch_table_data(config.UI_ROW_LIMIT)
    return jsonify(data)


@data_bp.route("/data", methods=["POST"])
def get_filtered_data():
    data = request.get_json()
    filters = data.get("filters", [])
    return jsonify(fetch_filtered_data(filters))