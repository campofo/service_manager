"""Auth blueprint for user authentication and role management."""

from flask import Blueprint

bp = Blueprint('auth', __name__)

from . import routes
