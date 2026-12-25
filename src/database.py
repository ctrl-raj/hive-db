import mysql.connector

from .sessions import get_session


def get_connection(project_name=None):
    session = get_session()
    return mysql.connector.connect(
        user=session['user'],
        password=session['password'],
        host='localhost',
        database=project_name,
    )


def check_login(user, password):
    connection = mysql.connector.connect(host='localhost', user=user, password=password)
    connection.close()
