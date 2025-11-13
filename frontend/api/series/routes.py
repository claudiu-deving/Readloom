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
