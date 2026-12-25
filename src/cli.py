def parse_args(args):
    if not args or args == ["--help"] or args == ["-h"]:
        return {"command": "help"}

    if args[0] == "login":
        if len(args) != 3:
            raise ValueError("Usage: hive login <user> <password>")

        return {
            "command": "login",
            "user": args[1],
            "password": args[2]
        }

    if args[0] == "logout":
        if len(args) != 1:
            raise ValueError("Usage: hive logout")

        return {
            "command": "logout"
        }

    if args[0] == "-n" or args[0] == "--new":
        if len(args) != 2:
            raise ValueError("Usage: hive -n <project_name>")

        return {
            "command": "new",
            "project_name": args[1]
        }

    if len(args) != 2:
        raise ValueError("Usage: hive <project_name> <query>")

    return {
        "command": "query",
        "project_name": args[0],
        "query": args[1]
    }