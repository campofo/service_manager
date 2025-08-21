"""Inventory routes for equipment tracking."""

from flask import render_template, request
from flask_login import login_required
from ..auth.utils import staff_required
from . import bp


@bp.route('/')
@staff_required
def index():
    """Inventory list."""
    return render_template('inventory/index.html', title='Inventory Management')
