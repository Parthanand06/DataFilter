ALLOWED_COLUMNS = {
    "status": "STATUS",
    "city": "CITY",
    "created_dt": "CREATED_DT",
    "amount": "AMOUNT"
}

def build_where_clause(filters):
    where_clauses = []
    bind_vars = {}

    for i, f in enumerate(filters):
        col = f["column"]
        op = f["operator"].upper()
        val = f["value"]

        if col not in ALLOWED_COLUMNS:
            raise ValueError(f"Invalid column: {col}")

        col_name = ALLOWED_COLUMNS[col]

        if op == "=":
            where_clauses.append(f"{col_name} = :v{i}")
            bind_vars[f"v{i}"] = val

        elif op == "LIKE":
            where_clauses.append(f"{col_name} LIKE :v{i}")
            bind_vars[f"v{i}"] = f"%{val}%"

        elif op == "IN":
            placeholders = []
            for j, item in enumerate(val):
                key = f"v{i}_{j}"
                placeholders.append(f":{key}")
                bind_vars[key] = item
            where_clauses.append(f"{col_name} IN ({','.join(placeholders)})")

        elif op == "BETWEEN":
            where_clauses.append(
                f"{col_name} BETWEEN :v{i}_1 AND :v{i}_2"
            )
            bind_vars[f"v{i}_1"] = val[0]
            bind_vars[f"v{i}_2"] = val[1]

        else:
            raise ValueError(f"Unsupported operator: {op}")

    return " AND ".join(where_clauses), bind_vars
