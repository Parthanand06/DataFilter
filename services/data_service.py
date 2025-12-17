import config
from db.oracle import get_connection
from services.filter_builder import build_where_clause

def fetch_table_data(limit):

    sql = f"""
        SELECT *
        FROM {config.TABLE_NAME} ORDER BY CUSTOMER_ID
        FETCH FIRST {limit} ROWS ONLY
    """

    con = get_connection()
    cur = con.cursor()
    cur.execute(sql)

    columns = [col[0] for col in cur.description]
    rows = cur.fetchall()

    cur.close()
    con.close()

    return [dict(zip(columns, row)) for row in rows]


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
