"""Inventory blueprint for equipment tracking."""

from flask import Blueprint

bp = Blueprint('inventory', __name__)

from . import routes
