"""Service routes for intake and collection workflows."""

from flask import render_template, redirect, url_for, flash
from flask_login import login_required
from ..auth.utils import staff_required
from . import bp


@bp.route('/intake')
@staff_required
def intake():
    """Service intake form."""
    return render_template('service/intake.html', title='Device Intake')


@bp.route('/collection')
@staff_required
def collection():
    """Device collection form."""
    return render_template('service/collection.html', title='Device Collection')
