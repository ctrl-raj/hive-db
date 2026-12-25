from .tokenizer import tokenize

class ParseError(ValueError):
    pass

def read_path(tokens, index):
    if index + 2 >= len(tokens) or tokens[index + 1][0] != "/":
        raise ParseError("Expected folder/table")

    folder = tokens[index][0]
    table = tokens[index + 2][0]
    if not folder.isidentifier() or not table.isidentifier():
        raise ParseError("Use plain names for folders and tables")
    if index + 3 < len(tokens) and tokens[index + 3][0] == "/":
        raise ParseError("Nested folders are not supported yet")

    return folder, table


def parse_query(sql, resolve_table, allocate_table=None):
    """Rewrite paths using the caller's table lookup and allocation functions."""
    try:
        tokens = tokenize(sql)
    except ValueError as error:
        raise ParseError(str(error)) from error

    if tokens and tokens[-1][0] == ";":
        tokens.pop()
    if not tokens:
        raise ParseError("Empty query")

    words = [token[0].upper() for token in tokens]
    if ";" in words:
        raise ParseError("Use one statement at a time")
    if "SELECT" in words[1:] or "UNION" in words:
        raise ParseError("Subqueries and UNION are not supported yet")

    command = words[0]
    paths = []
    target = None

    if command == "SELECT":
        if words.count("FROM") != 1:
            raise ParseError("SELECT needs one FROM")
        start = words.index("FROM") + 1
        paths.append(start)

        remaining = words[start + 3:]
        if remaining and remaining[0] not in {"WHERE", "GROUP", "HAVING", "ORDER", "LIMIT"}:
            raise ParseError("Only one table without an alias is supported")

    elif command == "INSERT" and words[1:2] == ["INTO"]:
        paths.append(2)
    elif command == "UPDATE":
        paths.append(1)
    elif command == "DELETE" and words[1:2] == ["FROM"]:
        paths.append(2)
    elif command in {"CREATE", "DROP"} and words[1:2] == ["TABLE"]:
        paths.append(2)
        if command == "CREATE":
            paths.extend(i + 1 for i, word in enumerate(words) if word == "REFERENCES")
    else:
        raise ParseError(f"Unsupported statement: {command}")

    replacements = []
    physical_name = None
    for index in paths:
        folder, table = read_path(tokens, index)

        if command == "CREATE" and index == 2:
            if allocate_table is None:
                raise ParseError("CREATE needs an allocate_table callback")
            name = allocate_table(folder, table)
        else:
            try:
                name = resolve_table(folder, table)
            except KeyError as error:
                raise ParseError(f"Table not found: {folder}/{table}") from error

        if not isinstance(name, str) or not name or len(name) > 64 or "\0" in name:
            raise ParseError("Invalid physical table name")
        if command in {"CREATE", "DROP"} and index == 2:
            target = (folder, table)
            physical_name = name

        quoted = "\x60" + name.replace("\x60", "\x60\x60") + "\x60"
        start = tokens[index][1]
        end = tokens[index + 2][2]
        replacements.append((start, end, quoted))

    for start, end, quoted in sorted(replacements, reverse=True):
        sql = sql[:start] + quoted + sql[end:]

    return {
        "command": command,
        "sql": sql,
        "target": target,
        "physical_name": physical_name,
    }
