from functools import wraps

from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required

from .errors import AppError
from .extensions import db
from .models import User


def role_required(role):
    def decorator(function):
        @wraps(function)
        @jwt_required()
        def wrapped(*args, **kwargs):
            if get_jwt().get("role") != role:
                raise AppError(403, "FORBIDDEN", "You do not have permission to access this resource")
            return function(*args, **kwargs)
        return wrapped
    return decorator


def current_user():
    user = db.session.get(User, int(get_jwt_identity()))
    if user is None or not user.is_active:
        raise AppError(401, "UNAUTHENTICATED", "Invalid or expired token")
    return user
