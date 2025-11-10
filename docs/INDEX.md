# Readloom Documentation Index

This document provides an overview of all available documentation for Readloom.

## Getting Started

- [Installation Guide](INSTALLATION.md) - Detailed setup instructions
- [Installation Requirements](INSTALLATION_REQUIREMENTS.md) - All dependencies and AI provider setup
- [Docker Guide](DOCKER.md) - Running Readloom with Docker
- [Docker Hub Guide](DOCKER_HUB.md) - Publishing Readloom to Docker Hub
- [Upgrade Notes](../UPGRADE_NOTES.md) - Important information for upgrading to v0.0.7
- [Changelog](CHANGELOG.md) - Version history and changes
- [Recent Updates Summary](RECENT_UPDATES_SUMMARY.md) - Latest session updates and improvements

## Core Features

- [Collections](COLLECTIONS.md) - Collection-based organization system (v0.0.7+)
- [Collection Maintenance](COLLECTION_MAINTENANCE.md) - Troubleshooting and fixing collection issues
- [E-book Management](EBOOKS.md) - E-book organization and scanning
- [Folder Structure](FOLDER_STRUCTURE.md) - Series folder organization and naming
- [API Documentation](API.md) - Complete API reference

## Technical Documentation

- [Database Schema](DATABASE.md) - Database structure information
- [Smart Caching System](SMART_CACHING_SYSTEM.md) - Volume detection caching architecture
- [Codebase Structure](CODEBASE_STRUCTURE.md) - Overview of the modular architecture
- [UI Structure](UI_STRUCTURE.md) - Overview of the user interface organization
- [Direct Execution Mode](DIRECT_EXECUTION.md) - Running Readloom in direct execution mode
- [Implementation Notes](IMPLEMENTATION_NOTES.md) - Technical details about implementations
- [Performance Tips](PERFORMANCE_TIPS.md) - Optimize for large collections
- [Notification System Migration](NOTIFICATION_SYSTEM_MIGRATION.md) - In-app notification system implementation
- [Dashboard UI Changes](DASHBOARD_UI_CHANGES.md) - Dashboard customization and stat card management

## Integrations & AI

- [AniList Provider](ANILIST_PROVIDER.md) - AniList integration details
- [Book Providers](BOOK_PROVIDERS.md) - Google Books, Open Library, and ISBNdb integration details
- [Author Search](AUTHOR_SEARCH.md) - Comprehensive author search and details features
- [Metadata Providers](METADATA_PROVIDERS.md) - Details on metadata provider implementation
- [Image Proxy](IMAGE_PROXY.md) - Image proxy functionality
- [API Key Storage](API_KEY_STORAGE.md) - How API keys are stored and managed
- [AI Provider Configuration](AI_PROVIDER_NO_RESTART.md) - Setting up and testing AI providers
- [Author Biography Setup](AUTHOR_BIOGRAPHY_SETUP.md) - Automatic biography fetching from Groq AI
- [Author Data Sources](AUTHOR_DATA_SOURCES.md) - Comparison of AI vs fixed sources
- [Author Enrichment Hybrid](AUTHOR_ENRICHMENT_HYBRID.md) - Hybrid approach with OpenLibrary, Groq, and manual edits

## Development

- [Contributing Guide](CONTRIBUTING.md) - Guidelines for contributing to Readloom
- [Code of Conduct](CODE_OF_CONDUCT.md) - Community guidelines
- [Refactoring Guide](REFACTORING_GUIDE.md) - Guidelines for code refactoring

## Version-Specific Features

### v0.1.7 (Current)

- **Book Details Page Redesign**: Completely redesigned to match manga layout with full-width display
- **UI Consistency Improvements**: Consistent button styling and positioning across book and manga pages
- **Round Icon Buttons**: Modern icon-only button design matching manga tabs
- **E-book Management**: Collapsible sections with Quick Actions for both book and manga pages
- **Manga Series Header**: Moved buttons to card header for consistency
- **Authors Tab**: Hidden due to page hang issue (needs debugging)
- **Database Schema**: Added ebook tracking columns to collection_items

**See:** [Latest Updates v0.1.7](LATEST_UPDATES_v0.1.6.md) - Comprehensive guide to all v0.1.7 changes

### v0.1.6

- **Manga Volume Detection Fix**: Fixed automatic volume identification with three-tier detection system
- **Enhanced Ebook File Recognition**: Automatic permission fixing for restricted files
- **Redesigned Volumes UI**: Modern volumes table with format management and file operations
- **Automatic Format Detection**: Formats automatically detected from uploaded files
- **Database Schema Updates**: Added ebook tracking columns to collection_items
- **Improved File Scanning**: Enhanced ebook scanner with permission handling
- **Migration System Improvements**: Fixed migration ordering and execution
- **Author Biography Fetching**:
  - Enhanced logging for biography fetching process
  - Added detailed error messages when Groq API key is not configured
  - Biography fetching is automatic when authors are created
  - Uses Groq AI (Llama 3.3 70B) to generate author biographies
  - Requires GROQ_API_KEY environment variable or database setting
- **AI Provider Configuration - No Restart Required**:
  - Test endpoint now reinitializes AI providers without server restart
  - API keys can be configured and tested without downtime
  - Automatic configuration reload from database and environment variables
  - Enhanced logging for AI provider initialization and testing
  - Better error messages for API key configuration issues
- **API Key Storage**:
  - Persistent file-based storage in `data/ai_providers_config.json`
  - Environment variable support for all providers
  - Database settings table for backward compatibility
  - Secure key masking in logs and UI
  - Multiple configuration methods (UI, env vars, Docker)

### v0.2.0 (Latest)

- **Enhanced Author Search and Details**:
  - Added author metadata API endpoint for detailed author information
  - Implemented specialized author cards in search results
  - Added comprehensive author details modal with biography, works, and metadata
  - Added subject categorization for authors
  - Added notable works listing with direct links
  - Added external resource links (Goodreads, Wikipedia, etc.)
  - Implemented proper image display in both search results and author details
  - Added loading indicators for improved user experience
  - Added support for OpenLibrary author photos and metadata
- **Improved Search Functionality**:
  - Fixed provider/indexer dropdown in search forms
  - Implemented proper filtering of providers based on content type (books vs. manga)
  - Fixed search type selection to properly handle title and author searches
  - Corrected content type selector links in search templates
  - Enhanced author search to display proper author information instead of book covers
  - Improved search results presentation with better visual distinction between books and authors

### v0.0.9

- **UI Improvements**: 
  - Root Folders management integrated into Collections Manager
  - Integrations moved to Settings page for better organization
  - Collapsible E-book Management section with quick actions
  - Streamlined Series Detail page with improved layout
  - Icon-only Edit button in top-right corner
  - Custom Path import functionality moved to Edit Series modal
- **Metadata Provider Enhancements**:
  - Added new book providers: Google Books, Open Library, ISBNdb, and WorldCat
  - AniList (for manga) and Google Books (for books) enabled by default
  - Google Books selected as the recommended book provider for its accurate metadata
  - Other providers can be enabled as needed
  - Updated UI to clearly show which providers need configuration
- **Critical Fixes**:
  - Fixed Readloom_direct.py to properly initialize services
  - Corrected static file serving in direct execution mode
  - Fixed Setup Wizard functionality in direct mode
  - Added proper blueprint registration
- **Docker Improvements**:
  - Fixed container startup issues by adding required packages
  - Updated docker-compose.yml to use modern format
  - Added comprehensive Docker documentation
  - Added Docker Hub publishing guide and templates
  - Created optimized .dockerignore file for smaller image sizes

### v0.0.8

- **Folder Validation**: Validate and create folders directly from the UI
- **Custom Paths**: Set custom paths for series with validation
- **Improved Error Handling**: Better feedback for file system operations

### v0.0.7

- **Collection System**: Organize e-books into collections linked to root folders
- **Collections Manager**: Create and manage multiple collections and their relationships
- **Library Tab**: Renamed from "Collection" tab for clarity
- **Collection Maintenance Tools**: Scripts to fix collection database issues
- **Setup Wizard**: Guide for first-time users to create collections and root folders
- **Improved E-book Scanning**: Better detection of files in existing folders
- **Automatic Import Scanning**: Scan existing folders when importing series

### v0.0.6

- **Enhanced Folder Naming**: Preserves spaces and most special characters
- **Improved README Files**: Better series information in README files
- **Fixed Folder Creation**: More robust folder creation logic

### v0.0.5

- **E-book Management System**: Organize and track digital books and comics
- **Advanced Volume Detection**: Better volume number extraction from filenames
- **Multiple E-book Format Support**: PDF, EPUB, CBZ, CBR, MOBI, AZW

## Troubleshooting

If you encounter issues:

1. Check the relevant documentation section for your specific feature
2. Look for troubleshooting sections within each document
3. Check the logs for error messages
4. Refer to the [Implementation Notes](IMPLEMENTATION_NOTES.md) for technical details
5. Check [Known Issues](KNOWN_ISSUES.md) for reported problems and workarounds
6. If all else fails, open an issue on the GitHub repository

## Known Issues

- **Authors Tab Broken** - The Authors tab is currently disabled due to a page hang issue. See [KNOWN_ISSUES.md](KNOWN_ISSUES.md) for details and workarounds.
