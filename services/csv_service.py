import pandas as pd
import io
import config
from db.oracle import get_connection
from services.filter_builder import build_where_clause

def generate_csv():

    sql = f"SELECT * FROM {config.TABLE_NAME} ORDER BY CUSTOMER_ID"
    con = get_connection()

    def generator():
        try:
            first = True
            for chunk in pd.read_sql(sql, con, chunksize=config.CSV_CHUNK_SIZE):
                buffer = io.StringIO()
                chunk.to_csv(buffer, index=False, header=first)
                first = False
                yield buffer.getvalue()
        finally:
            con.close()

    return generator()


def fetch_filtered_data(filters, limit=100):

    where_sql, binds = build_where_clause(filters)

    sql = f"SELECT * FROM {config.TABLE_NAME}"
    if where_sql:
        sql += " WHERE " + where_sql
    sql += f" ORDER BY CUSTOMER_ID FETCH FIRST {limit} ROWS ONLY"

    con = get_connection()
    cur = con.cursor()
    cur.execute(sql, binds)

    columns = [c[0] for c in cur.description]
    rows = cur.fetchall()

    cur.close()
    con.close()

    return [dict(zip(columns, r)) for r in rows]



def generate_filtered_csv(filters):
    """
    Returns a generator that streams CSV data
    """

    # Build WHERE clause from filters
    where_sql, bind_vars = build_where_clause(filters)

    # Build SQL
    sql = f"SELECT * FROM {config.TABLE_NAME} ORDER BY CUSTOMER_ID"
    if where_sql:
        sql += " WHERE " + where_sql

    # Open DB connection
    con = get_connection()

    def csv_generator():
        cur = con.cursor()
        try:
            cur.execute(sql, bind_vars)

            # Write header
            columns = [col[0] for col in cur.description]
            yield ",".join(columns) + "\n"

            # Stream data in chunks
            while True:
                rows = cur.fetchmany(10000)
                if not rows:
                    break

                for row in rows:
                    yield ",".join(
                        "" if v is None else str(v) for v in row
                    ) + "\n"

        finally:
            cur.close()
            con.close()

    return csv_generator()
