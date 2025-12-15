# Frontend Changelog

All notable frontend changes to Readloom will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.8] - 2025-12-15

### Added
- **Smart Navigation After Deletion**:
  - **Books**: Redirects back to referrer page (where user came from)
    - Stores referrer in sessionStorage on book detail page load
    - Validates referrer is from same domain for security
    - Falls back to `/books` if no valid referrer
    - Files: `frontend/templates/books/book.html`
  
  - **Manga Series**: Always redirects to `/manga` library after deletion
    - Consistent experience for manga collection management
    - Files: `frontend/templates/manga/series.html`
  
  - **Authors**: Always redirects to `/authors` page after deletion
    - Improved UX with toast notifications instead of browser alerts
    - Shows loading state on delete button during operation
    - Files: `frontend/templates/authors/author_detail.html`

- **Auto-Refresh After Data Import**:
  - Page automatically refreshes 1.5 seconds after successful e-book scan
  - Allows success toast message to display before refresh
  - User sees confirmation that import completed before page updates
  - Applies to both book and manga series detail pages
  - Files: `frontend/templates/books/book.html`, `frontend/templates/manga/series.html`

### Fixed
- **Delete Series Modal Content Not Displaying**:
  - Modal now shows proper confirmation message with series name
  - Added checkbox for "Also delete e-book files from disk"
  - Matches design pattern from book deletion modal
  - Files: `frontend/templates/manga/series.html`

- **Delete Button Not Connected for Manga Series**:
  - Added complete delete functionality with event handlers
  - Delete button now properly triggers modal and deletion flow
  - Shows loading state and success feedback
  - Files: `frontend/templates/manga/series.html`

- **Delete Book Modal Not Closing After Deletion**:
  - Modal now properly closes before redirect
  - Uses `bootstrap.Modal.getInstance()` to get and hide modal
  - Adds 1-second delay before redirect to allow modal animation
  - Files: `frontend/templates/books/book.html`

## [0.2.7] - 2025-12-14

### Added
- **Collection Form Validation (#185)** - Task 3.1, 3.2, 3.3:
  - **Task 3.1 (Add required indicators)**:
    - Added red asterisk (*) to "Name" and "Content Type" labels in Add/Edit Collection modals
    - Clearly indicates which fields are required
    - Files: `frontend/templates/settings.html`
  
  - **Task 3.2 (Inline required error messages)**:
    - Replaced toast notifications with inline error messages beneath form fields
    - Error messages display directly under the input field with red text
    - Form fields get Bootstrap `is-invalid` styling when errors occur
    - Client-side validation prevents form submission with empty required fields
    - Errors are cleared when modals are opened (fresh start)
    - Files: `frontend/templates/settings.html`, `frontend/static/js/collections_manager.js`
  
  - **Task 3.3 (Inline duplicate name/type errors)**:
    - API errors for duplicate collection name/type combinations now display inline
    - Duplicate errors show under the Name field instead of as toast notifications
    - Other API errors still use toast notifications for visibility
    - Improved error detection with keyword matching ("already exists", "duplicate")
    - Files: `frontend/static/js/collections_manager.js`
  
  - **Implementation details**:
    - Added `showCollectionError()` function to display inline errors
    - Added `clearCollectionErrors()` function to clear errors
    - Enhanced `saveCollection()` and `updateCollection()` functions with validation
    - Added error message containers in form HTML
    - Modal open events clear errors for fresh start

- **Collection Default Status Info Message**:
  - Added informative message under "Set as default collection" checkbox in Add Collection modal
  - Added same message to Edit Collection modal
  - Message informs users that setting a new default collection will remove default status from previous default
  - Improves UX by clarifying that only one collection can be default at a time
  - Files: `frontend/templates/settings.html`

- **Book Status Page (#187)** - Task 1.1 (Frontend):
  - Created dedicated "Reading Status" card on book detail pages
  - Added interactive 5-star rating system with visual feedback
  - Added reading progress tracking with 5 preset levels (0%, 25%, 50%, 75%, 100%)
  - Added "Your Notes" textarea for custom user descriptions
  - Implemented Save and Reset buttons for status management
  - Created JavaScript module for interactive star rating and form handling
  - Files: `frontend/templates/books/book.html`, `frontend/static/js/book-status.js`

- **Star Rating System Enhancements (#187)** - Task 1.2:
  - Added star rating display on book library cards (shows current rating or "Not rated yet")
  - Implemented rating filter dropdown in books library (All Ratings, 5 Stars, 4+ Stars, 3+ Stars, 2+ Stars, 1+ Stars, Unrated)
  - Added "Sort by Rating" option to library sorting dropdown
  - Created JavaScript module for dynamic filtering and sorting by rating
  - Books can be filtered by minimum rating threshold
  - Highest-rated books appear first when sorting by rating
  - Empty state message displays when no books match filter criteria
  - Files: `frontend/templates/books/home.html`, `frontend/static/js/book-library-filters.js`, `frontend/templates/books_layout.html`

- **Reading Status Tracking Enhancements (#187)** - Task 1.3:
  - Added reading progress bar overlay on book cover images (visual progress indicator at bottom of cover)
  - Progress bar appears as a thin colored bar at the bottom of each book cover
  - Implemented reading progress filter dropdown (All Progress, Completed 100%, In Progress 75%+, Half-way 50%+, Started 25%+, Not Started)
  - Added "Sort by Progress" option to library sorting dropdown
  - Books can be filtered by minimum progress threshold
  - Books with highest reading progress appear first when sorting by progress
  - Progress bar uses cyan/info color (#0dcaf0) with semi-transparent background
  - Files: `frontend/templates/books/home.html`, `frontend/static/js/book-library-filters.js`

- **UI Enhancement - Progress Bar Positioning**:
  - Moved reading progress bar from card body to book cover overlay
  - Progress bar now displays as a thin bar at the bottom of the book cover image
  - Cleaner card layout with progress indicator integrated into cover design
  - Better visual hierarchy - progress is immediately visible without scrolling card content

- **UI Enhancement - Progress Bar Floating Island Style**:
  - Redesigned progress bar as a floating island element with rounded corners
  - Progress bar now displays as a 28px tall rounded container at the bottom of book covers
  - Added gradient background (cyan to bright blue) for better visibility
  - Displays percentage text inside the progress bar with text shadow for readability
  - Added semi-transparent dark background (75% opacity) with blur effect for depth
  - Added box shadow for floating effect and visual separation from cover
  - Much more visible and prominent than the previous thin bar design
  - Updated JavaScript filters to work with new progress bar structure

- **Book Recommendations System (#186) - UI & Display**:
  - Added "Recommended for You" card on book detail pages
  - Displays recommendation cards with cover image, title, author, and rating
  - Each recommendation links to the book detail page
  - Shows different empty state messages based on recommendation method
  - Created JavaScript module for loading and displaying recommendations
  - Files: `frontend/templates/books/book.html`, `frontend/static/js/book-recommendations.js`

### Fixed
- **Dropdown Arrow Display Issue**:
  - Fixed duplicate dropdown arrows appearing in all select elements (browser native + Bootstrap custom)
  - Modified CSS `appearance` property from `auto` to `none` for `select.form-select` elements
  - All dropdowns now display only the larger Bootstrap arrow for consistent styling
  - Files: `frontend/templates/base.html`

- **Recommendations UI - Modal Display for Book Details**:
  - Changed "View Details" button to "Book Details"
  - Clicking "Book Details" now opens a modal instead of navigating away
  - Modal displays comprehensive book information matching search results:
    - Cover image with fallback placeholder
    - Author name
    - Star rating with visual stars
    - Publisher information
    - Publication date
    - ISBN number
    - Subjects/genres as badges
    - Full book description
    - Metadata source
  - Consistent with search results modal behavior
  - Prevents 404 errors from trying to navigate to metadata provider IDs
  - Fixed button click handlers using proper event delegation
  - Enhanced metadata extraction to handle various provider formats

- **Recommendation Modal - Metadata API Integration (Frontend)**:
  - Recommendation modal now fetches full book details from metadata API
  - Uses same `/api/metadata/manga/{provider}/{id}` endpoint as search results
  - Displays complete book information: publisher, date, ISBN, genres, description
  - Handles both `genres` (array) and `subjects` (string) formats
  - Fallback to cached data if metadata API call fails
  - Consistent user experience between search and recommendations

- **Recommendation Cards - Layout Improvements**:
  - Recommendations now display as proper cards matching the Books tab layout
  - Fixed cover image display: uses 2:3 aspect ratio (proper book proportions, not square)
  - Cover images use `object-fit: cover` for proper scaling without stretching
  - Book titles truncated with "..." if they exceed 30 characters
  - Responsive grid layout: 1 col (mobile), 2 cols (tablet), 3 cols (desktop), 5 cols (large), 6 cols (extra-large)
  - Compact card design: minimal padding and spacing to reduce wasted space
  - Description in modal now has scrollable container with max-height of 200px
  - Consistent card styling with Books library for better UX
  - Smaller button text ("Details" instead of "Book Details") to fit compact design
