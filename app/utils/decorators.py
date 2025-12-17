from functools import wraps
from flask import session, redirect, url_for, request, make_response
from flask_login import current_user


def no_cache(func):
    @wraps(func)
    def decorated_function(*args, **kwargs):
        response = make_response(func(*args, **kwargs))
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, private, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    return decorated_function


def admin_required(func):
    @wraps(func)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if not current_user.role or current_user.role.name != 'admin':
            return redirect(url_for('auth.login'))
        return func(*args, **kwargs)
    return decorated_function


def petugas_required(func):
    @wraps(func)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if not current_user.role or current_user.role.name != 'petugas':
            return redirect(url_for('auth.login'))
        return func(*args, **kwargs)
    return decorated_function