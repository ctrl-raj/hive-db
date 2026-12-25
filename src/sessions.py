import json
import os
from pathlib import Path

import keyring


SESSION_FILE = Path.home() / '.hive-db' / 'session.json'
SERVICE_NAME = 'hive-db'


def get_session():
    try:
        with SESSION_FILE.open() as session_file:
            user = json.load(session_file)['user']
    
    except (FileNotFoundError, ValueError, KeyError, TypeError) as error:
        raise ValueError('Please log in first using hive login <user> <password>') from error
    
    password = keyring.get_password(SERVICE_NAME, user)
    
    if password is None:
        raise ValueError('Saved password not found. Please log in again')
    
    return {'user': user, 'password': password}


def create_session(user, password):
    from .database import check_login

    check_login(user, password)
    SESSION_FILE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    keyring.set_password(SERVICE_NAME, user, password)
    descriptor = os.open(SESSION_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, 'w') as session_file:
        json.dump({'user': user}, session_file)


def delete_session():
    session = get_session()
    keyring.delete_password(SERVICE_NAME, session['user'])
    SESSION_FILE.unlink()
