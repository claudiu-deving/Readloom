#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Authors API routes.
Defines all author endpoints.
"""

from flask import Blueprint, jsonify, request
from backend.base.logging import LOGGER

from .crud import create_author, read_author, update_author, delete_author, get_all_authors
from .search import search_authors, get_authors_by_book_count, get_popular_authors
from .metadata import get_author_metadata, update_author_metadata
from .enrichment import enrich_author_bio, enrich_author_photo, enrich_author_complete
from .import_service import import_author_from_openlibrary, import_authors_batch

# Create routes blueprint
authors_routes = Blueprint('authors_routes', __name__)


@authors_routes.route('/api/authors', methods=['GET'])
def list_authors():
    """Get all authors."""
    try:
        limit = request.args.get('limit', type=int)
        offset = request.args.get('offset', 0, type=int)
        
        authors = get_all_authors(limit, offset)
        return jsonify({"authors": authors}), 200
    except Exception as e:
        LOGGER.error(f"Error listing authors: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors', methods=['POST'])
def create_new_author():
    """Create a new author."""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        author, status = create_author(data)
        return jsonify({"author": author}), status
    except Exception as e:
        LOGGER.error(f"Error creating author: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors/<int:author_id>', methods=['GET'])
def get_author(author_id):
    """Get author details."""
    try:
        author, status = read_author(author_id)
        return jsonify(author), status
    except Exception as e:
        LOGGER.error(f"Error getting author: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors/<int:author_id>', methods=['PUT'])
def update_author_endpoint(author_id):
    """Update an author."""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        author, status = update_author(author_id, data)
        return jsonify(author), status
    except Exception as e:
        LOGGER.error(f"Error updating author: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors/<int:author_id>', methods=['DELETE'])
def delete_author_endpoint(author_id):
    """Delete an author."""
    try:
        result, status = delete_author(author_id)
        return jsonify(result), status
    except Exception as e:
        LOGGER.error(f"Error deleting author: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors/search', methods=['GET'])
def search_authors_endpoint():
    """Search authors."""
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({"error": "Search query required"}), 400
        
        authors = search_authors(query)
        return jsonify({"authors": authors}), 200
    except Exception as e:
        LOGGER.error(f"Error searching authors: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors/popular', methods=['GET'])
def get_popular_authors_endpoint():
    """Get popular authors."""
    try:
        limit = request.args.get('limit', 5, type=int)
        authors = get_popular_authors(limit)
        return jsonify({"authors": authors}), 200
    except Exception as e:
        LOGGER.error(f"Error getting popular authors: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors/<int:author_id>/metadata', methods=['GET'])
def get_author_metadata_endpoint(author_id):
    """Get author metadata."""
    try:
        metadata, status = get_author_metadata(author_id)
        return jsonify(metadata), status
    except Exception as e:
        LOGGER.error(f"Error getting author metadata: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors/<int:author_id>/enrich', methods=['POST'])
def enrich_author_endpoint(author_id):
    """Enrich author data."""
    try:
        author, status = enrich_author_complete(author_id)
        return jsonify({"author": author}), status
    except Exception as e:
        LOGGER.error(f"Error enriching author: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors/import', methods=['POST'])
def import_author_endpoint():
    """Import author from external source."""
    try:
        data = request.json
        if not data or "name" not in data:
            return jsonify({"error": "Author name required"}), 400
        
        author, status = import_author_from_openlibrary(data["name"])
        return jsonify({"author": author}), status
    except Exception as e:
        LOGGER.error(f"Error importing author: {e}")
        return jsonify({"error": str(e)}), 500


@authors_routes.route('/api/authors/import/batch', methods=['POST'])
def import_authors_batch_endpoint():
    """Import multiple authors."""
    try:
        data = request.json
        if not data or "names" not in data:
            return jsonify({"error": "Author names required"}), 400
        
        results, status = import_authors_batch(data["names"])
        return jsonify(results), status
    except Exception as e:
        LOGGER.error(f"Error importing authors batch: {e}")
        return jsonify({"error": str(e)}), 500
