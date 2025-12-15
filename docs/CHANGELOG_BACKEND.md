# Backend Changelog

All notable backend changes to Readloom will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.8] - 2025-12-15

### Added
- **User Data Persistence in README Files (#196)** - Task 4.1:
  - Star ratings (0-5) now stored in README files as `StarRating: {value}`
  - Reading progress (0-100%) stored as `ReadingProgress: {value}`
  - User notes/comments stored as `UserNotes: {text}`
  - User data automatically syncs to README files when book status is updated
  - User data is restored from README files during series import
  - `read_metadata_from_readme()` parses user data fields with proper type conversion
  - `sync_series_to_readme()` includes user data in README updates
  - Book status endpoint triggers automatic README sync after updates
  - Files: `backend/base/helpers.py`, `backend/features/readme_sync.py`, `frontend/api/series/routes.py`, `backend/features/ebook_files.py`

### Fixed
- **Series Import Status Bug (#197)** - Task 4.2:
  - Fixed imported series defaulting to "Unknown status" (NULL value)
  - Status field now included in INSERT statement during series import
  - Status read from README metadata if available, defaults to 'ONGOING'
  - All imported series now display proper status values (ONGOING, COMPLETED, HIATUS, CANCELLED)
  - Files: `backend/features/ebook_files.py`

- **Digital Format Column Error on Volume Update**:
  - Added automatic column creation with fallback handling
  - Attempts to update column first, creates if missing
  - Handles race conditions where another process might add column
  - Retries update after column creation
  - Files: `frontend/api/volumes/formats.py`

- **Database Schema Issues**:
  - Added missing columns to series table: `user_description`, `star_rating`, `reading_progress`
  - Added missing tables: `recommendation_cache`, `manga_volume_cache`, `trending_manga`
  - Improved migration system error handling and reliability
  - Ensures both new and existing databases get all required schema elements
  - Files modified: `backend/internals/db.py`, `backend/internals/migrations.py`

### Changed
- **Database Initialization**:
  - `setup_db()` now creates all required tables directly
  - `run_migrations()` handles only schema changes not covered in setup_db()
  - More robust error handling for database operations

## [0.2.7] - 2025-12-14

### Added
- **Book Status Page (#187)** - Task 1.1 (Backend):
  - Created database migration to add columns: `user_description`, `star_rating`, `reading_progress`
  - Created API endpoints: `PUT /api/books/<id>/status` and `GET /api/books/<id>/status`
  - Files: `backend/migrations/0021_add_book_status_tracking.py`, `frontend/api.py` (moved later to `frontend/api/series/routes.py`)

- **Book Recommendations System (#186)** - Task 2.1 & 2.2 (Backend):
  - **Task 2.1 (Category-only)**: Implemented category-based recommendations
    - Created API endpoint: `GET /api/books/<id>/recommendations/category`
    - Finds books with matching genres/subjects
    - Returns up to 10 unique recommendations (excluding current book)
  
  - **Task 2.2 (AI-powered)**: Implemented AI-powered recommendations with fallback
    - Created API endpoint: `GET /api/books/<id>/recommendations/ai`
    - Uses AI provider to generate book recommendations based on:
      - Book title, author, genres/subjects
      - User's star rating of the book
    - AI generates list of recommended book titles and authors
    - Searches metadata providers for those books
    - Tries original book's metadata provider first, then falls back to others
    - Returns up to 10 recommendations from metadata providers
    - Falls back to category-only recommendations if AI fails
    - Supports all AI providers (Groq, Gemini, DeepSeek, Ollama)

### Fixed
- **Book Status API Endpoints**:
  - Moved book status endpoints from old monolithic `api.py` to modular `frontend/api/series/routes.py`
  - Endpoints now properly registered in the series API blueprint
  - Fixed 404 errors when saving/retrieving book status
  - Endpoints: `PUT /api/books/<id>/status`, `GET /api/books/<id>/status`

- **Book Status Database Columns**:
  - Created migration `0021_add_book_status_tracking.py` to add columns to series table
  - Migration adds `user_description` (TEXT), `star_rating` (REAL), `reading_progress` (INTEGER) columns
  - Migration runs automatically at app startup via the migration system
  - Follows the same pattern as all other database migrations
  - Fixed database errors when trying to save book status

- **Book Status API - Removed is_book Constraint**:
  - Removed `is_book = 1` constraint from book status endpoints
  - Endpoints now work with any series record, not just those marked as books
  - Ensures compatibility with databases that may not have the `is_book` column yet
  - Allows book status tracking to work independently of content_type classification

- **Book Recommendations - Fixed Genre/Subject Column**:
  - Fixed API endpoint to use `subjects` column instead of non-existent `genres` column
  - Genres are stored in the `subjects` column as comma-separated strings
  - Updated recommendation queries to search the correct column
  - Recommendations now properly match books by shared subjects/genres

- **AI Recommendations - Fixed Provider API Calls**:
  - Updated AI recommendation generation to use correct provider APIs
  - Groq: Uses `client.chat.completions.create()`
  - Gemini: Uses `client.generate_content()`
  - DeepSeek: Uses `client.chat.completions.create()`
  - Ollama: Uses `client.generate()`
  - Added proper error handling for each provider type
  - AI recommendations now work correctly with all supported providers

- **Recommendations Caching System**:
  - Implemented recommendation caching to prevent redundant AI calls
  - Recommendations are cached with a hash of book details (subjects, rating, notes, progress)
  - Cache is automatically invalidated when book details change
  - AI is only called when book details are modified (rating, notes, progress, etc.)
  - Reduces API calls and provides consistent results across page refreshes
  - Created `recommendation_cache` table to store cached results
  - Returns `cached: true/false` flag in API response to indicate cache status

- **Recommendation Modal - Metadata API Integration (Backend)**:
  - Recommendation modal now fetches full book details from metadata API
  - Uses same `/api/metadata/manga/{provider}/{id}` endpoint as search results
  - Handles both `genres` (array) and `subjects` (string) formats
  - Fallback to cached data if metadata API call fails

