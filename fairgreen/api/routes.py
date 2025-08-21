"""API routes for RESTful endpoints."""

from flask import jsonify
from . import bp


@bp.route('/status')
def status():
    """API status endpoint."""
    return jsonify({
        'status': 'ok',
        'message': 'Fairgreen Service Management API v1.0'
    })
