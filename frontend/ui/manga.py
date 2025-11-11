#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Manga UI routes.
Handles manga-related pages and views.
"""

from flask import Blueprint, render_template, abort, redirect, url_for
from backend.base.logging import LOGGER
from backend.internals.db import execute_query
from frontend.middleware import setup_required

# Create routes blueprint
manga_routes = Blueprint('manga_routes', __name__)


def get_manga_collections():
    """Get manga collections."""
    try:
        collections = execute_query("""
            SELECT c.*, COUNT(sc.series_id) as manga_count
            FROM collections c
            LEFT JOIN series_collections sc ON c.id = sc.collection_id
            LEFT JOIN series s ON sc.series_id = s.id AND UPPER(s.content_type) IN ('MANGA', 'MANHWA', 'MANHUA', 'COMIC')
            WHERE UPPER(c.content_type) IN ('MANGA', 'MANHWA', 'MANHUA', 'COMIC')
            GROUP BY c.id
            ORDER BY c.name
        """)
        return collections
    except Exception as e:
        LOGGER.error(f"Error getting manga collections: {e}")
        return []


def get_recent_series(limit=10):
    """Get recent manga series."""
    try:
        series = execute_query("""
            SELECT s.*
            FROM series s
            WHERE UPPER(s.content_type) IN ('MANGA', 'MANHWA', 'MANHUA', 'COMIC')
            ORDER BY s.created_at DESC
            LIMIT ?
        """, (limit,))
        return series
    except Exception as e:
        LOGGER.error(f"Error getting recent series: {e}")
        return []


@manga_routes.route('/manga')
@setup_required
def manga_home():
    """Manga home page."""
    manga_collections = get_manga_collections()
    recent_series = get_recent_series(10)
    
    return render_template(
        'manga/home.html',
        manga_collections=manga_collections,
        recent_series=recent_series
    )


@manga_routes.route('/manga/search')
@setup_required
def manga_search():
    """Manga search page."""
    return render_template('manga/search.html')


@manga_routes.route('/manga/series/<int:series_id>')
@setup_required
def series_view(series_id):
    """Series detail page."""
    series = execute_query(
        "SELECT * FROM series WHERE id = ? AND content_type IN ('MANGA', 'MANHWA', 'MANHUA', 'COMIC')",
        (series_id,)
    )
    
    if not series:
        abort(404)
    
    series = series[0]
    
    # Get volumes
    volumes = execute_query("""
        SELECT v.*, COUNT(c.id) as chapter_count
        FROM volumes v
        LEFT JOIN chapters c ON v.id = c.volume_id
        WHERE v.series_id = ?
        GROUP BY v.id
        ORDER BY CAST(v.volume_number AS INTEGER)
    """, (series_id,))
    
    # Get collection
    collection = execute_query("""
        SELECT c.* FROM collections c
        JOIN series_collections sc ON c.id = sc.collection_id
        WHERE sc.series_id = ?
    """, (series_id,))
    
    collection = collection[0] if collection else None
    
    # Get e-book files
    from backend.features.ebook_files import get_ebook_files_for_series
    ebook_files = get_ebook_files_for_series(series_id)
    
    return render_template(
        'manga/series.html',
        series=series,
        volumes=volumes,
        collection=collection,
        ebook_files=ebook_files
    )


@manga_routes.route('/series/<int:series_id>')
@setup_required
def series_detail(series_id: int):
    """Series detail page (backward compatibility).
    
    Redirects to the appropriate book or manga detail page based on the series type.
    """
    series = execute_query("SELECT content_type FROM series WHERE id = ?", (series_id,))
    
    if not series:
        abort(404)
    
    content_type = series[0]['content_type']
    
    if content_type == 'BOOK':
        return redirect(url_for('ui.book_view', book_id=series_id))
    else:
        return redirect(url_for('ui.series_view', series_id=series_id))
