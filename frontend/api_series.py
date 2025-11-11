#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
API endpoints for series.
"""

from flask import Blueprint, jsonify, request

from backend.base.logging import LOGGER
from backend.internals.db import execute_query
from frontend.middleware import setup_required


# Create Blueprint for series API
api_series_bp = Blueprint('api_series', __name__)


@api_series_bp.route('/api/series', methods=['GET'])
@setup_required
def get_all_series():
    """Get all series.
    
    Returns:
        Response: All series.
    """
    try:
        # Get content type filter
        content_type = request.args.get('content_type', None)
        
        # Use content_type for filtering
        if content_type == 'book':
            series = execute_query("""
                SELECT * FROM series 
                WHERE UPPER(content_type) IN ('BOOK', 'NOVEL')
                ORDER BY title
            """)
        elif content_type == 'manga':
            series = execute_query("""
                SELECT * FROM series 
                WHERE UPPER(content_type) IN ('MANGA', 'MANHWA', 'MANHUA', 'COMIC')
                ORDER BY title
            """)
        else:
            series = execute_query("""
                SELECT * FROM series ORDER BY title
            """)
        
        return jsonify({"series": series})
    except Exception as e:
        LOGGER.error(f"Error getting series: {e}")
        return jsonify({"error": str(e)}), 500


@api_series_bp.route('/api/series/<int:series_id>', methods=['GET'])
@setup_required
def get_series(series_id: int):
    """Get a series by ID.
    
    Args:
        series_id: The series ID.
        
    Returns:
        Response: The series.
    """
    try:
        series = execute_query("""
            SELECT * FROM series WHERE id = ?
        """, (series_id,))
        
        if not series:
            return jsonify({"error": "Series not found"}), 404
        
        return jsonify({"series": series[0]})
    except Exception as e:
        LOGGER.error(f"Error getting series: {e}")
        return jsonify({"error": str(e)}), 500


@api_series_bp.route('/api/series/recent', methods=['GET'])
@setup_required
def get_recent_series():
    """Get recent series.
    
    Returns:
        Response: The recent series.
    """
    try:
        # Get query parameters
        content_type = request.args.get('content_type', 'all')
        limit = request.args.get('limit', 10, type=int)
        
        LOGGER.debug(f"get_recent_series called with content_type={content_type}, limit={limit}")
        
        # Ensure limit is reasonable
        if limit <= 0 or limit > 100:
            limit = 10
        
        # Build the query - simple and efficient
        if content_type == 'book':
            query = "SELECT * FROM series WHERE UPPER(content_type) IN ('BOOK', 'NOVEL') ORDER BY id DESC LIMIT ?"
        elif content_type == 'manga':
            query = "SELECT * FROM series WHERE UPPER(content_type) IN ('MANGA', 'MANHWA', 'MANHUA', 'COMIC') ORDER BY id DESC LIMIT ?"
        else:
            query = "SELECT * FROM series ORDER BY id DESC LIMIT ?"
        
        LOGGER.debug(f"Executing query: {query} with limit={limit}")
        
        # Execute the query
        series = execute_query(query, (limit,))
        
        LOGGER.debug(f"Query returned {len(series) if series else 0} series")
        
        return jsonify({
            "success": True,
            "series": series if series else []
        })
    except Exception as e:
        LOGGER.error(f"Error getting recent series: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "message": f"Error getting recent series: {str(e)}",
            "series": []
        }), 500
