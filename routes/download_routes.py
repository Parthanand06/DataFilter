from flask import Blueprint, request, Response
from services.csv_service import generate_filtered_csv
from services.csv_service import generate_csv

download_bp = Blueprint("download", __name__)

@download_bp.route("/download", methods=["POST"])
def download_filtered_csv():
    data = request.get_json()
    filters = data.get("filters", []) if data else []

    return Response(
        generate_filtered_csv(filters),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=data.csv"
        }
    )
