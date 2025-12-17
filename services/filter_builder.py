from services.filter_config import ALLOWED_COLUMNS

def build_where_clause(filters):
    where_clauses = []
    bind_vars = {}

    for idx, f in enumerate(filters):
        col = f["column"]
        op = f["operator"].upper()
        val = f["value"]

        if col not in ALLOWED_COLUMNS:
            raise ValueError("Invalid column")

        db_col = ALLOWED_COLUMNS[col]

        if op == "=":
            where_clauses.append(f"{db_col} = :v{idx}")
            bind_vars[f"v{idx}"] = val

        elif op == "LIKE":
            where_clauses.append(f"{db_col} LIKE :v{idx}")
            bind_vars[f"v{idx}"] = f"%{val}%"

        elif op == "BETWEEN":
            where_clauses.append(
                f"{db_col} BETWEEN :v{idx}_1 AND :v{idx}_2"
            )
            bind_vars[f"v{idx}_1"] = val[0]
            bind_vars[f"v{idx}_2"] = val[1]

        elif op == "IN":
            placeholders = []
            for j, item in enumerate(val):
                key = f"v{idx}_{j}"
                placeholders.append(f":{key}")
                bind_vars[key] = item
            where_clauses.append(f"{db_col} IN ({','.join(placeholders)})")

    where_sql = " AND ".join(where_clauses)
    return where_sql, bind_vars
