import re

from .display import show_table, show_message
from .database import get_connection
from .sessions import create_session, delete_session
from .parser import parse_query, ParseError


def login(user, password):
    create_session(user, password)
    show_message('Logged in successfully.')


def logout():
    delete_session()
    show_message('Logged out successfully.')


def process_query(project_name, query):
    conn = get_connection(project_name)
    cur = conn.cursor()
    allocated = None
    created = False
    try:
        cur.execute("SELECT 1 FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = %s", ('hive_metadata',))
        if cur.fetchone() is None:
            raise ValueError('This is not a Hive project')

        def resolve_table(folder, table):
            cur.execute(
                'SELECT physical_name FROM hive_metadata WHERE folder_path = %s AND table_name = %s',
                (folder, table),
            )
            row = cur.fetchone()
            if row is None:
                raise KeyError((folder, table))
            return row[0]

        def allocate_table(folder, table):
            nonlocal allocated
            cur.execute(
                'INSERT INTO hive_metadata (folder_path, table_name) VALUES (%s, %s)',
                (folder, table),
            )
            allocated = (folder, table)
            physical_name = f'hive_t_{cur.lastrowid}'
            cur.execute(
                'UPDATE hive_metadata SET physical_name = %s WHERE folder_path = %s AND table_name = %s',
                (physical_name, folder, table),
            )
            return physical_name

        result = parse_query(query, resolve_table, allocate_table)
        cur.execute(result['sql'])
        created = result['command'] == 'CREATE'
        if result['command'] == 'DROP':
            cur.execute('DELETE FROM hive_metadata WHERE folder_path = %s AND table_name = %s', result['target'])
        if cur.with_rows:
            show_table(cur.fetchall())
        else:
            conn.commit()
            show_message('Query executed successfully.')
    except Exception:
        conn.rollback()
        if allocated and not created:
            cur.execute('DELETE FROM hive_metadata WHERE folder_path = %s AND table_name = %s', allocated)
            conn.commit()
        raise
    finally:
        cur.close()
        conn.close()


def new_project(project_name):
    if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]{0,63}', project_name):
        raise ValueError('Project names must contain only letters, numbers and underscores, and start with a letter or underscore')
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(f'CREATE DATABASE `{project_name}`')
        cur.execute(f'USE `{project_name}`')
        cur.execute('''CREATE TABLE hive_metadata (
            id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
            folder_path VARCHAR(255) NOT NULL,
            table_name VARCHAR(255) NOT NULL,
            physical_name VARCHAR(50) DEFAULT NULL UNIQUE,
            UNIQUE KEY folder_table (folder_path, table_name)
        )''')
        conn.commit()
    finally:
        cur.close()
        conn.close()
    show_message(f'New project created. Access it using hive {project_name} "<query>"')
