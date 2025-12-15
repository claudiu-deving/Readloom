#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from typing import Optional, Union

from flask import Flask
from waitress import serve

from backend.base.definitions import Constants, StartType
from backend.base.logging import LOGGER


class Server:
    """Server class for Readloom."""
    
    def __init__(self):
        """Initialize the server."""
        self.app: Optional[Flask] = None
        self.start_type: Optional[StartType] = None
        self.url_base: str = Constants.DEFAULT_URL_BASE
    
    def create_app(self) -> Flask:
        """Create the Flask application.

        Returns:
            Flask: The Flask application.
        """
        if self.app is not None:
            return self.app
        
        self.app = Flask(__name__, static_folder='frontend/static', static_url_path='/static')
        
        # Configure the application
        self.app.config["SECRET_KEY"] = os.urandom(24)
        self.app.config["JSON_SORT_KEYS"] = False
        
        # Ensure photo_url column exists in authors table
        try:
            from backend.internals.db import execute_query
            # Check if column exists
            columns = execute_query("PRAGMA table_info(authors)")
            column_names = [col['name'] for col in columns] if columns else []
            
            if 'photo_url' not in column_names:
                # Add photo_url column
                execute_query("""
                    ALTER TABLE authors 
                    ADD COLUMN photo_url TEXT
                """, commit=True)
                import logging
                logging.info("Added photo_url column to authors table")
        except Exception as e:
            import logging
            logging.warning(f"Could not add photo_url column: {e}")
        
        # Run migrations
        try:
            from backend.internals.migrations import run_migrations
            run_migrations()
        except Exception as e:
            import logging
            logging.warning(f"Error running migrations (non-critical): {e}")
        
        # Register blueprints
        # Try new modular API structure first (Phase 2 refactoring)
        try:
            from frontend.api import api_modules_bp
            LOGGER.info("Loaded new modular API structure")
            api_bp = None  # Don't use old api_bp
        except ImportError:
            LOGGER.debug("Modular API structure not available, trying legacy API")
            try:
                from frontend.api import api_bp
                api_modules_bp = None
            except ImportError:
                LOGGER.error("Could not load either modular or legacy API")
                api_bp = None
                api_modules_bp = None
        
        # Load other API modules
        from frontend.api_metadata_fixed import metadata_api_bp
        from frontend.api_author_metadata import author_metadata_api_bp
        from frontend.api_author_search import author_search_api_bp
        from frontend.api_authors_complete import authors_api_bp
        from frontend.api_ebooks import ebooks_api_bp
        from frontend.api_collections import collections_api
        from frontend.api_folders import folders_api
        from frontend.api_rootfolders import rootfolders_api_bp
        try:
            from frontend.api_folder_browser import folder_browser_api_bp
            LOGGER.info("Successfully imported folder_browser_api_bp")
        except ImportError as e:
            LOGGER.error(f"Failed to import folder_browser_api_bp: {e}")
            raise
        from frontend.api_ai_providers import ai_providers_api_bp
        from frontend.api_author_enrichment import author_enrichment_api_bp
        from frontend.api_series import api_series_bp
        from frontend.ui import ui_bp
        from frontend.image_proxy import image_proxy_bp
        
        # Register API blueprints
        if api_bp is not None:
            self.app.register_blueprint(api_bp)
            LOGGER.info("Registered legacy API blueprint")
        
        if api_modules_bp is not None:
            self.app.register_blueprint(api_modules_bp)
            LOGGER.info("Registered new modular API structure")
        
        self.app.register_blueprint(metadata_api_bp, url_prefix='/api/metadata')
        self.app.register_blueprint(author_metadata_api_bp)
        self.app.register_blueprint(author_search_api_bp)  # Use the blueprint's own URL prefix
        self.app.register_blueprint(authors_api_bp)
        self.app.register_blueprint(ebooks_api_bp)
        self.app.register_blueprint(collections_api)
        self.app.register_blueprint(folders_api)
        self.app.register_blueprint(rootfolders_api_bp)
        self.app.register_blueprint(folder_browser_api_bp)
        LOGGER.info("Registered folder browser API blueprint")
        self.app.register_blueprint(ai_providers_api_bp, url_prefix='/api')
        self.app.register_blueprint(author_enrichment_api_bp)
        self.app.register_blueprint(api_series_bp)
        self.app.register_blueprint(ui_bp)
        self.app.register_blueprint(image_proxy_bp)
        
        return self.app
    
    def set_url_base(self, url_base: str) -> None:
        """Set the URL base for the server.

        Args:
            url_base (str): The URL base.
        """
        self.url_base = url_base
    
    def run(self, host: str, port: int) -> None:
        """Run the server.

        Args:
            host (str): The host to bind to.
            port (int): The port to bind to.
        """
        if self.app is None:
            self.create_app()
        
        LOGGER.info(f"Starting server on {host}:{port} with URL base '{self.url_base}'")
        
        try:
            serve(
                self.app,
                host=host,
                port=port,
                url_scheme="http",
                threads=8
            )
        except Exception as e:
            LOGGER.error(f"Server error: {e}")
            raise


# Create a global server instance
SERVER = Server()


def handle_start_type(start_type: StartType) -> None:
    """Handle the start type.

    Args:
        start_type (StartType): The start type.
    """
    SERVER.start_type = None
    
    if start_type == StartType.STARTUP:
        LOGGER.info("Starting up Readloom")
    elif start_type == StartType.RESTART:
        LOGGER.info("Restarting Readloom")
    elif start_type == StartType.UPDATE:
        LOGGER.info("Updating Readloom")
