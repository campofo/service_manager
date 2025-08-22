"""API blueprint for RESTful endpoints."""

from flask import Blueprint

bp = Blueprint('api', __name__)

from . import auth, requests, inventory, errors, docs
