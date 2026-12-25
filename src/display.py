import sys

from tabulate import tabulate


def show_message(message):
    print(message, flush=True)


def show_error(error):
    print(f'Error: {error}', file=sys.stderr, flush=True)


def show_table(table):
    print(tabulate(table, tablefmt='simple'))


def show_help():
    print('''Usage:
  hive login <username> <password>
  hive -n <project_name>
  hive <project_name> "<query>"
  hive logout''')
