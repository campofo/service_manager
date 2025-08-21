"""Service blueprint for intake and collection workflows."""

from flask import Blueprint

bp = Blueprint('service', __name__)

from . import routes
