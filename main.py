import sys

from src.cli import parse_args
from src.commands import login, logout, process_query, new_project
from src.display import show_error, show_help
from src.parser import ParseError
import mysql.connector
import keyring.errors


def main():
    try:
        command = parse_args(sys.argv[1:])
        if command['command'] == 'login':
            login(command['user'], command['password'])
        elif command['command'] == 'logout':
            logout()
        elif command['command'] == 'query':
            process_query(command['project_name'], command['query'])
        elif command['command'] == 'new':
            new_project(command['project_name'])
        else:
            show_help()
    except (ValueError, ParseError, mysql.connector.Error, keyring.errors.KeyringError, OSError) as error:
        show_error(error)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
