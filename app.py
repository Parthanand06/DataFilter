import io
import config
import pandas as pd
from db import get_connection
from flask import request, Response, Flask, render_template


app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/download", methods=["GET"])
def download_csv():
    """
    Browser-safe CSV download using pandas with chunksize
    """

    sql = f"SELECT * FROM {config.TABLE_NAME} order by customer_id"
    con = get_connection()

    def generate_csv():
        try:
            first_chunk = True
            # pandas reads data in chunks instead of loading all rows
            for chunk_df in pd.read_sql(sql, con, chunksize=10000):
                csv_buffer = io.StringIO()
                chunk_df.to_csv(
                    csv_buffer,
                    index=False,
                    header=first_chunk
                )

                first_chunk = False
                yield csv_buffer.getvalue()

        finally:
            con.close()

    return Response(
        generate_csv(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=data.csv"
        }
    )

from flask import jsonify

@app.route("/data", methods=["GET"])
def get_table_data():

    sql = f"""
        SELECT *
        FROM {config.TABLE_NAME} ORDER BY CUSTOMER_ID
        FETCH FIRST 100 ROWS ONLY
    """

    con = get_connection()
    cur = con.cursor()
    cur.execute(sql)

    # column names
    columns = [col[0] for col in cur.description]

    # rows
    rows = cur.fetchall()

    cur.close()
    con.close()

    # convert to list of dicts
    data = [dict(zip(columns, row)) for row in rows]
    return jsonify(data)




if __name__ == "__main__":
    app.run(debug=True)