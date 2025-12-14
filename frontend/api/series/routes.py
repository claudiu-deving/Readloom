#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Series API routes.
Defines all series endpoints.
"""

from flask import Blueprint, jsonify, request
from backend.base.logging import LOGGER
from frontend.middleware import root_folders_required

from .crud import create_series, read_series, update_series, delete_series
from .search import get_series_list, search_series_by_title, filter_by_content_type
from .paths import get_series_folder_path, set_custom_path
from .move import plan_series_move_operation, execute_series_move, validate_move_request
from .scan import scan_series_for_ebooks, validate_scan_request

# Create routes blueprint
series_routes = Blueprint('series_routes', __name__)


@series_routes.route('/api/series/folder-path', methods=['POST'])
def get_folder_path():
    """Get folder path for a series."""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        required = ["series_id", "title", "content_type"]
        for field in required:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        path = get_series_folder_path(
            data["series_id"],
            data["title"],
            data["content_type"],
            data.get("collection_id"),
            data.get("root_folder_id")
        )
        
        return jsonify({"folder_path": path})
    except Exception as e:
        LOGGER.error(f"Error getting folder path: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series', methods=['GET'])
def list_series():
    """Get series list."""
    try:
        content_type = request.args.get('content_type')
        limit = request.args.get('limit', type=int)
        sort_by = request.args.get('sort_by', 'title')
        sort_order = request.args.get('sort_order', 'asc')
        
        series = get_series_list(content_type, limit, sort_by, sort_order)
        return jsonify({"series": series})
    except Exception as e:
        LOGGER.error(f"Error listing series: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/<int:series_id>', methods=['GET'])
def get_series_detail(series_id):
    """Get series details."""
    try:
        series, status = read_series(series_id)
        return jsonify(series), status
    except Exception as e:
        LOGGER.error(f"Error getting series: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series', methods=['POST'])
@root_folders_required
def create_new_series():
    """Create a new series."""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        series, status = create_series(data)
        return jsonify({"series": series}), status
    except Exception as e:
        LOGGER.error(f"Error creating series: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/<int:series_id>', methods=['PUT'])
def update_series_detail(series_id):
    """Update a series."""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        series, status = update_series(series_id, data)
        return jsonify(series), status
    except Exception as e:
        LOGGER.error(f"Error updating series: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/<int:series_id>', methods=['DELETE'])
def delete_series_detail(series_id):
    """Delete a series."""
    try:
        result, status = delete_series(series_id)
        return jsonify(result), status
    except Exception as e:
        LOGGER.error(f"Error deleting series: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/<int:series_id>/move', methods=['POST'])
def move_series(series_id):
    """Move a series."""
    try:
        data = request.json or {}
        
        # Validate request
        is_valid, error = validate_move_request(
            series_id,
            data.get("collection_id"),
            data.get("root_folder_id")
        )
        if not is_valid:
            return jsonify({"error": error}), 400
        
        result, status = execute_series_move(
            series_id,
            data.get("collection_id"),
            data.get("root_folder_id")
        )
        return jsonify(result), status
    except Exception as e:
        LOGGER.error(f"Error moving series: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/<int:series_id>/custom-path', methods=['PUT'])
def set_series_custom_path(series_id):
    """Set custom path for a series."""
    try:
        data = request.json
        if not data or "custom_path" not in data:
            return jsonify({"error": "Custom path is required"}), 400
        
        result, status = set_custom_path(series_id, data["custom_path"])
        return jsonify(result), status
    except Exception as e:
        LOGGER.error(f"Error setting custom path: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/<int:series_id>/scan', methods=['POST'])
def scan_series(series_id):
    """Scan a series for e-books."""
    try:
        # Validate request
        is_valid, error = validate_scan_request(series_id)
        if not is_valid:
            return jsonify({"error": error}), 400
        
        result, status = scan_series_for_ebooks(series_id)
        return jsonify(result), status
    except Exception as e:
        LOGGER.error(f"Error scanning series: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/sync-readme', methods=['POST'])
def sync_series_readme():
    """Sync all book series README files with database.
    
    Query parameters:
        merge (bool): If true, merge with existing README data instead of overwriting.
    """
    try:
        from backend.features.readme_sync import sync_all_series_readmes
        
        merge_with_existing = request.args.get('merge', 'false').lower() == 'true'
        
        stats = sync_all_series_readmes(content_type='BOOK', merge_with_existing=merge_with_existing)
        
        return jsonify({
            "success": True,
            "message": f"Synced {stats['synced']} book README files",
            "stats": stats
        }), 200
    except Exception as e:
        LOGGER.error(f"Error syncing book READMEs: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/sync-readme-manga', methods=['POST'])
def sync_manga_readme():
    """Sync all manga series README files with database.
    
    Query parameters:
        merge (bool): If true, merge with existing README data instead of overwriting.
    """
    try:
        from backend.features.readme_sync import sync_all_series_readmes
        
        merge_with_existing = request.args.get('merge', 'false').lower() == 'true'
        
        stats = sync_all_series_readmes(content_type='MANGA', merge_with_existing=merge_with_existing)
        
        return jsonify({
            "success": True,
            "message": f"Synced {stats['synced']} manga README files",
            "stats": stats
        }), 200
    except Exception as e:
        LOGGER.error(f"Error syncing manga READMEs: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/manga/filtered', methods=['GET'])
def get_filtered_manga():
    """Get filtered and sorted manga series.
    
    Query parameters:
        sort_by: 'name' (default) or 'release_date'
        filter_name: Filter by manga name (partial match)
    """
    try:
        from backend.internals.db import execute_query
        
        sort_by = request.args.get('sort_by', 'name').lower()
        filter_name = request.args.get('filter_name', '').strip()
        
        # Build query
        query = """
            SELECT id, title, author, publisher, cover_url, status, published_date, created_at
            FROM series
            WHERE UPPER(content_type) IN ('MANGA', 'MANHWA', 'MANHUA', 'COMIC')
        """
        params = []
        
        # Add name filter if provided
        if filter_name:
            query += " AND LOWER(title) LIKE LOWER(?)"
            params.append(f"%{filter_name}%")
        
        # Add sorting
        if sort_by == 'release_date':
            query += " ORDER BY published_date DESC, title ASC"
        else:  # default to name
            query += " ORDER BY title ASC"
        
        manga = execute_query(query, tuple(params))
        
        return jsonify({
            "success": True,
            "manga": manga if manga else [],
            "count": len(manga) if manga else 0
        }), 200
    except Exception as e:
        LOGGER.error(f"Error getting filtered manga: {e}")
        return jsonify({"error": str(e)}), 500


@series_routes.route('/api/series/books/filtered', methods=['GET'])
def get_filtered_books():
    """Get filtered and sorted books.
    
    Query parameters:
        sort_by: 'author' (default), 'title', or 'release_date'
        filter_author: Filter by author name (partial match)
        filter_name: Filter by book title (partial match)
        filter_year: Filter by release year (YYYY)
    """
    try:
        from backend.internals.db import execute_query
        
        sort_by = request.args.get('sort_by', 'author').lower()
        filter_author = request.args.get('filter_author', '').strip()
        filter_name = request.args.get('filter_name', '').strip()
        filter_year = request.args.get('filter_year', '').strip()
        
        # Build query
        query = """
            SELECT DISTINCT s.id, s.title, s.author, s.publisher, s.cover_url, s.status, s.published_date, s.created_at
            FROM series s
            WHERE UPPER(s.content_type) IN ('BOOK', 'NOVEL')
        """
        params = []
        
        # Add filters
        if filter_author:
            query += " AND LOWER(s.author) LIKE LOWER(?)"
            params.append(f"%{filter_author}%")
        
        if filter_name:
            query += " AND LOWER(s.title) LIKE LOWER(?)"
            params.append(f"%{filter_name}%")
        
        if filter_year:
            query += " AND strftime('%Y', s.published_date) = ?"
            params.append(filter_year)
        
        # Add sorting
        if sort_by == 'title':
            query += " ORDER BY s.title ASC"
        elif sort_by == 'release_date':
            query += " ORDER BY s.published_date DESC, s.title ASC"
        else:  # default to author
            query += " ORDER BY s.author ASC, s.title ASC"
        
        books = execute_query(query, tuple(params))
        
        return jsonify({
            "success": True,
            "books": books if books else [],
            "count": len(books) if books else 0
        }), 200
    except Exception as e:
        LOGGER.error(f"Error getting filtered books: {e}")
        return jsonify({"error": str(e)}), 500


# Book Status Endpoints
@series_routes.route('/api/books/<int:book_id>/status', methods=['PUT'])
def update_book_status(book_id):
    """Update book status (star rating, reading progress, user description).
    
    Args:
        book_id (int): The book ID (series ID with is_book=1)
    
    Returns:
        Response: Success or error response
    """
    try:
        from backend.internals.db import execute_query
        
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Extract fields
        star_rating = data.get('star_rating', 0)
        reading_progress = data.get('reading_progress', 0)
        user_description = data.get('user_description', '')
        
        # Validate star rating (0-5)
        if not isinstance(star_rating, (int, float)) or star_rating < 0 or star_rating > 5:
            return jsonify({"error": "Star rating must be between 0 and 5"}), 400
        
        # Validate reading progress (0, 25, 50, 75, 100)
        valid_progress = [0, 25, 50, 75, 100]
        if reading_progress not in valid_progress:
            return jsonify({"error": f"Reading progress must be one of {valid_progress}"}), 400
        
        # Update the series record
        execute_query("""
            UPDATE series 
            SET star_rating = ?, reading_progress = ?, user_description = ?
            WHERE id = ?
        """, (star_rating, reading_progress, user_description, book_id), commit=True)
        
        LOGGER.info(f"Updated book status for book {book_id}: rating={star_rating}, progress={reading_progress}%")
        
        return jsonify({
            "success": True,
            "message": "Book status updated successfully",
            "data": {
                "book_id": book_id,
                "star_rating": star_rating,
                "reading_progress": reading_progress,
                "user_description": user_description
            }
        }), 200
    
    except Exception as e:
        LOGGER.error(f"Error updating book status: {e}")
        import traceback
        LOGGER.error(traceback.format_exc())
        return jsonify({"error": f"Failed to update book status: {str(e)}"}), 500


@series_routes.route('/api/books/<int:book_id>/status', methods=['GET'])
def get_book_status(book_id):
    """Get book status (star rating, reading progress, user description).
    
    Args:
        book_id (int): The book ID (series ID with is_book=1)
    
    Returns:
        Response: Book status data or error response
    """
    try:
        from backend.internals.db import execute_query
        
        result = execute_query("""
            SELECT id, star_rating, reading_progress, user_description
            FROM series 
            WHERE id = ?
        """, (book_id,))
        
        if not result:
            return jsonify({"error": "Book not found"}), 404
        
        book = result[0]
        
        return jsonify({
            "success": True,
            "data": {
                "book_id": book['id'],
                "star_rating": book['star_rating'] or 0,
                "reading_progress": book['reading_progress'] or 0,
                "user_description": book['user_description'] or ''
            }
        }), 200
    
    except Exception as e:
        LOGGER.error(f"Error getting book status: {e}")
        import traceback
        LOGGER.error(traceback.format_exc())
        return jsonify({"error": f"Failed to get book status: {str(e)}"}), 500
