#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Author README.md synchronization module.

Handles creation and synchronization of README.md files in author folders.
Similar to the book README system, each author has a README.md file containing
all metadata from the database.
"""

from pathlib import Path
from datetime import datetime
from backend.base.logging import LOGGER
from backend.internals.db import execute_query


def ensure_author_readme_file(
    author_dir: Path,
    author_id: int,
    name: str,
    description: str = None,
    biography: str = None,
    birth_date: str = None,
    death_date: str = None,
    photo_url: str = None,
    provider: str = None,
    provider_id: str = None,
    notable_works: list = None,
    source_url: str = None,
    openlibrary_url: str = None
) -> bool:
    """Ensure a README.md file exists in the author directory.

    Args:
        author_dir (Path): The author directory.
        author_id (int): The author ID.
        name (str): The author name.
        description (str, optional): Author description. Defaults to None.
        biography (str, optional): Author biography. Defaults to None.
        birth_date (str, optional): Author birth date. Defaults to None.
        death_date (str, optional): Author death date. Defaults to None.
        photo_url (str, optional): Author photo URL. Defaults to None.
        provider (str, optional): Metadata provider. Defaults to None.
        provider_id (str, optional): Provider ID. Defaults to None.
        notable_works (list, optional): List of notable works. Defaults to None.
        source_url (str, optional): Source URL for the author. Defaults to None.
        openlibrary_url (str, optional): OpenLibrary URL. Defaults to None.

    Returns:
        bool: True if the README file exists or was created, False otherwise.
    """
    readme_path = author_dir / "README.md"
    
    try:
        # Make sure the directory exists
        if not author_dir.exists():
            LOGGER.info(f"Creating author directory: {author_dir}")
            author_dir.mkdir(parents=True, exist_ok=True)
            LOGGER.info(f"Author directory created successfully")
        else:
            LOGGER.info(f"Author directory already exists: {author_dir}")
        
        # Create the README file with standardized format (matching book README.txt format)
        LOGGER.info(f"Creating README.md file for author: {name} in {author_dir}")
        with open(readme_path, 'w', encoding='utf-8') as f:
            # Core metadata fields (matching book format)
            f.write(f"ID: {author_id}\n")
            f.write(f"Type: AUTHOR\n")
            
            if provider:
                f.write(f"Provider: {provider}\n")
            if provider_id:
                f.write(f"MetadataID: {provider_id}\n")
            
            f.write(f"Author: {name}\n")
            
            if photo_url:
                f.write(f"CoverURL: {photo_url}\n")
            
            if birth_date:
                f.write(f"BirthDate: {birth_date}\n")
            
            # Description
            if description:
                f.write(f"Description: {description}\n")
            
            # Biography
            if biography:
                f.write(f"Biography: {biography}\n")
            
            # Timestamp
            f.write(f"Created: {datetime.now().strftime('%d.%m.%Y')}\n")
            
            # Source URL
            if source_url:
                f.write(f"Source: {source_url}\n")
            
            # Notable Works
            if notable_works and len(notable_works) > 0:
                f.write("NotableWorks:\n")
                for work in notable_works[:5]:  # Top 5 works
                    f.write(f"    {work}\n")
            
            # OpenLibrary URL
            if openlibrary_url:
                f.write(f"OpenLibraryURL: {openlibrary_url}\n")
            
            f.write("\n")
            f.write("This folder is managed by Readloom. Place your e-book files here.\n")
        
        # Verify the file was created
        if readme_path.exists():
            LOGGER.info(f"README.md file created successfully for author: {name}")
            return True
        else:
            LOGGER.error(f"Failed to create README.md file for author: {name}")
            return False
    
    except Exception as e:
        LOGGER.error(f"Error creating author README.md file: {e}")
        import traceback
        LOGGER.error(traceback.format_exc())
        return False


def read_metadata_from_author_readme(author_dir: Path) -> dict:
    """Read metadata from README.md file in the author directory.

    Args:
        author_dir (Path): The author directory.

    Returns:
        dict: Metadata dictionary with author fields.
    """
    metadata = {
        'id': None,
        'name': None,
        'description': None,
        'biography': None,
        'birth_date': None,
        'death_date': None,
        'photo_url': None,
        'provider': None,
        'provider_id': None,
        'notable_works': [],
        'source_url': None,
        'openlibrary_url': None,
        'created_at': None,
        'updated_at': None
    }
    
    readme_path = author_dir / "README.md"
    
    if not readme_path.exists():
        return metadata
    
    try:
        with open(readme_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
            in_notable_works = False
            
            for line in lines:
                line_stripped = line.strip()
                
                # Skip empty lines
                if not line_stripped:
                    in_notable_works = False
                    continue
                
                # Check for NotableWorks section
                if line_stripped.startswith('NotableWorks:'):
                    in_notable_works = True
                    continue
                
                # Parse notable works (indented lines under NotableWorks)
                if in_notable_works and line.startswith('    '):
                    work = line_stripped
                    if work:
                        metadata['notable_works'].append(work)
                    continue
                
                # Parse key-value pairs (format: Key: Value)
                if ':' in line_stripped and not line_stripped.startswith('This folder'):
                    parts = line_stripped.split(':', 1)
                    if len(parts) == 2:
                        key = parts[0].strip()
                        value = parts[1].strip()
                        
                        if key == 'ID':
                            try:
                                metadata['id'] = int(value)
                            except ValueError:
                                pass
                        elif key == 'Type':
                            pass  # Skip type field
                        elif key == 'Provider':
                            metadata['provider'] = value
                        elif key == 'MetadataID':
                            metadata['provider_id'] = value
                        elif key == 'Author':
                            metadata['name'] = value
                        elif key == 'CoverURL':
                            metadata['photo_url'] = value
                        elif key == 'BirthDate':
                            metadata['birth_date'] = value
                        elif key == 'Description':
                            metadata['description'] = value
                        elif key == 'Biography':
                            metadata['biography'] = value
                        elif key == 'Created':
                            metadata['created_at'] = value
                        elif key == 'Source':
                            metadata['source_url'] = value
                        elif key == 'OpenLibraryURL':
                            metadata['openlibrary_url'] = value
        
        LOGGER.info(f"Read author metadata from README: {metadata}")
        return metadata
    
    except Exception as e:
        LOGGER.warning(f"Error reading author metadata from README: {e}")
        return metadata


def sync_author_readme(author_id: int, author_folder_path: str = None) -> bool:
    """Sync author README.md file with database.

    Args:
        author_id (int): The author ID.
        author_folder_path (str, optional): Specific author folder path. If None, uses default.

    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        # Get author data from database
        author = execute_query(
            """SELECT * FROM authors WHERE id = ?""",
            (author_id,)
        )
        
        if not author:
            LOGGER.warning(f"Author {author_id} not found in database")
            return False
        
        author_data = author[0]
        author_name = author_data.get('name')
        
        if not author_name:
            LOGGER.warning(f"Author {author_id} has no name")
            return False
        
        # Determine author folder path
        if author_folder_path:
            author_dir = Path(author_folder_path) if not isinstance(author_folder_path, Path) else author_folder_path
            LOGGER.info(f"Using provided author folder path: {author_dir}")
        else:
            # Get or create author folder in default location
            from backend.base.helpers import get_ebook_storage_dir, get_safe_folder_name
            
            ebook_dir = get_ebook_storage_dir()
            authors_dir = ebook_dir / "Authors"
            
            # Create Authors directory if it doesn't exist
            if not authors_dir.exists():
                authors_dir.mkdir(parents=True, exist_ok=True)
            
            # Create author-specific directory
            safe_author_name = get_safe_folder_name(author_name)
            author_dir = authors_dir / safe_author_name
        
        # Fetch notable works from the author's books
        notable_works = []
        try:
            books = execute_query(
                """SELECT s.title FROM series s
                   INNER JOIN author_books ab ON s.id = ab.series_id
                   WHERE ab.author_id = ?
                   ORDER BY s.created_at DESC
                   LIMIT 5""",
                (author_id,)
            )
            notable_works = [book['title'] for book in books]
            LOGGER.info(f"Fetched {len(notable_works)} notable works for author {author_name}")
        except Exception as e:
            LOGGER.warning(f"Could not fetch notable works for author {author_name}: {e}")
        
        # Build OpenLibrary URL if provider_id is available
        openlibrary_url = None
        if author_data.get('provider_id'):
            openlibrary_url = f"https://openlibrary.org/authors/{author_data.get('provider_id')}"
        
        # Create README.md file
        success = ensure_author_readme_file(
            author_dir,
            author_id,
            author_name,
            description=author_data.get('description'),
            biography=author_data.get('biography'),
            birth_date=author_data.get('birth_date'),
            death_date=author_data.get('death_date'),
            photo_url=author_data.get('photo_url'),
            provider=author_data.get('provider'),
            provider_id=author_data.get('provider_id'),
            notable_works=notable_works,
            source_url=None,  # Can be added if available
            openlibrary_url=openlibrary_url
        )
        
        if success:
            # Update author folder_path in database (but don't write to README)
            execute_query(
                """UPDATE authors SET folder_path = ? WHERE id = ?""",
                (str(author_dir), author_id),
                commit=True
            )
            LOGGER.info(f"Synced README.md for author {author_name} (ID: {author_id})")
        
        return success
    
    except Exception as e:
        LOGGER.error(f"Error syncing author README: {e}")
        import traceback
        LOGGER.error(traceback.format_exc())
        return False


def sync_all_author_readmes() -> dict:
    """Sync README.md files for all authors in the database.

    Returns:
        dict: Statistics about the sync operation.
    """
    try:
        authors = execute_query("SELECT id FROM authors")
        
        stats = {
            'total': len(authors),
            'synced': 0,
            'failed': 0,
            'errors': []
        }
        
        for author in authors:
            author_id = author['id']
            try:
                if sync_author_readme(author_id):
                    stats['synced'] += 1
                else:
                    stats['failed'] += 1
            except Exception as e:
                stats['failed'] += 1
                stats['errors'].append(f"Author {author_id}: {str(e)}")
        
        LOGGER.info(f"Author README sync complete: {stats['synced']}/{stats['total']} synced")
        return stats
    
    except Exception as e:
        LOGGER.error(f"Error syncing all author READMEs: {e}")
        return {
            'total': 0,
            'synced': 0,
            'failed': 0,
            'errors': [str(e)]
        }
