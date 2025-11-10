#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Author fetcher from OpenLibrary API.

Fetches author information including biography, birth date, and photos.
"""

import requests
import json
from typing import Optional, Dict, Any
from backend.base.logging import LOGGER
from backend.internals.db import execute_query


def fetch_author_from_openlibrary(author_name: str) -> Optional[Dict[str, Any]]:
    """
    Fetch author information from OpenLibrary.
    
    Args:
        author_name: Author name to search for
    
    Returns:
        dict: Author data (biography, birth_date, photo_url, etc.) or None
    """
    try:
        # Search for author on OpenLibrary
        search_url = "https://openlibrary.org/search/authors.json"
        params = {
            "q": author_name,
            "limit": 1
        }
        
        response = requests.get(search_url, params=params, timeout=5)
        response.raise_for_status()
        
        data = response.json()
        
        if not data.get("docs") or len(data["docs"]) == 0:
            LOGGER.debug(f"No author found on OpenLibrary for: {author_name}")
            return None
        
        author = data["docs"][0]
        
        # Extract author information
        author_data = {
            "name": author.get("name"),
            "biography": author.get("bio"),
            "birth_date": author.get("birth_date"),
            "death_date": author.get("death_date"),
            "photo_url": None,
            "openlibrary_key": author.get("key"),
            "work_count": author.get("work_count", 0)
        }
        
        # Try to get author photo
        if author.get("has_photos") and author.get("photos"):
            photo_id = author["photos"][0]
            author_data["photo_url"] = f"https://covers.openlibrary.org/a/id/{photo_id}-M.jpg"
        
        # Try to get book cover as fallback
        if not author_data["photo_url"] and author.get("top_work"):
            top_work = author.get("top_work")
            if top_work:
                work_key = top_work.replace("/works/", "")
                author_data["photo_url"] = f"https://covers.openlibrary.org/w/id/{work_key}-M.jpg"
        
        LOGGER.info(f"Found author on OpenLibrary: {author_name}")
        return author_data
    
    except requests.Timeout:
        LOGGER.debug(f"Timeout fetching author from OpenLibrary: {author_name}")
        return None
    except Exception as e:
        LOGGER.debug(f"Error fetching author from OpenLibrary: {e}")
        return None


def update_author_from_openlibrary(author_id: int, author_name: str) -> bool:
    """
    Fetch and update author from OpenLibrary.
    
    Args:
        author_id: Author ID
        author_name: Author name
    
    Returns:
        bool: True if author was updated
    """
    try:
        LOGGER.info(f"Fetching author data from OpenLibrary: {author_name}")
        
        # Fetch author data
        author_data = fetch_author_from_openlibrary(author_name)
        
        if not author_data:
            LOGGER.debug(f"Could not fetch author data from OpenLibrary: {author_name}")
            return False
        
        # Build update query
        updates = []
        params = []
        
        if author_data.get("biography"):
            updates.append("biography = ?")
            params.append(author_data["biography"])
        
        if author_data.get("birth_date"):
            updates.append("birth_date = ?")
            params.append(author_data["birth_date"])
        
        # Try to update photo_url if column exists
        if author_data.get("photo_url"):
            try:
                updates.append("photo_url = ?")
                params.append(author_data["photo_url"])
            except Exception as e:
                LOGGER.debug(f"Could not add photo_url to update: {e}")
        
        if not updates:
            LOGGER.debug(f"No data to update for author: {author_name}")
            return False
        
        # Add updated_at
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(author_id)
        
        # Execute update
        query = f"""
            UPDATE authors 
            SET {', '.join(updates)}
            WHERE id = ?
        """
        
        try:
            execute_query(query, params, commit=True)
        except Exception as e:
            # If photo_url column doesn't exist, try without it
            if "photo_url" in str(e):
                LOGGER.debug(f"photo_url column doesn't exist, updating without it: {e}")
                # Rebuild query without photo_url
                updates = []
                params = []
                
                if author_data.get("biography"):
                    updates.append("biography = ?")
                    params.append(author_data["biography"])
                
                if author_data.get("birth_date"):
                    updates.append("birth_date = ?")
                    params.append(author_data["birth_date"])
                
                if updates:
                    updates.append("updated_at = CURRENT_TIMESTAMP")
                    params.append(author_id)
                    
                    query = f"""
                        UPDATE authors 
                        SET {', '.join(updates)}
                        WHERE id = ?
                    """
                    execute_query(query, params, commit=True)
            else:
                raise
        
        LOGGER.info(f"Updated author {author_name} from OpenLibrary")
        return True
    
    except Exception as e:
        LOGGER.error(f"Error updating author from OpenLibrary: {e}")
        return False


def fetch_and_update_all_authors_from_openlibrary() -> dict:
    """
    Fetch and update all authors from OpenLibrary.
    
    Returns:
        dict: Statistics about the operation
    """
    try:
        stats = {
            "authors_checked": 0,
            "authors_updated": 0,
            "errors": 0
        }
        
        # Get all authors
        authors = execute_query("SELECT id, name FROM authors")
        
        if not authors:
            LOGGER.info("No authors to update")
            return stats
        
        stats["authors_checked"] = len(authors)
        
        for author in authors:
            try:
                if update_author_from_openlibrary(author['id'], author['name']):
                    stats["authors_updated"] += 1
            except Exception as e:
                LOGGER.error(f"Error updating author {author['name']}: {e}")
                stats["errors"] += 1
        
        LOGGER.info(f"OpenLibrary author update complete: {stats}")
        return stats
    
    except Exception as e:
        LOGGER.error(f"Error in fetch_and_update_all_authors_from_openlibrary: {e}")
        return {
            "authors_checked": 0,
            "authors_updated": 0,
            "errors": 1
        }
