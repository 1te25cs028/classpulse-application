from flask import jsonify, request
from marshmallow import ValidationError

from .errors import AppError


def success(data, status=200):
    return jsonify({"data": data}), status


def paginated(query, page, per_page, serializer):
    total = query.order_by(None).count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    pages = (total + per_page - 1) // per_page
    return jsonify({
        "data": [serializer(item) for item in items],
        "meta": {"page": page, "per_page": per_page, "total": total, "pages": pages},
    })


def parse_page_args():
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 10))
    except ValueError as error:
        raise AppError(400, "BAD_REQUEST", "page and per_page must be integers") from error
    if page < 1 or not 1 <= per_page <= 50:
        raise AppError(400, "BAD_REQUEST", "page must be positive and per_page must be 1-50")
    return page, per_page


def load_json(schema):
    if not request.is_json:
        raise AppError(400, "BAD_REQUEST", "Request body must be JSON")
    try:
        payload = request.get_json(silent=True)
        if payload is None:
            raise AppError(400, "BAD_REQUEST", "Request body must contain valid JSON")
        return schema.load(payload)
    except ValidationError:
        raise


def details_error(message, details):
    raise AppError(422, "VALIDATION_ERROR", message, details)
