#!/usr/bin/env python3
"""
Document Processor Script
Processes PNG and PDF documents from a folder and generates HTML pages.

Usage: python3 process_documents.py <folder_path>
"""

import os
import sys
import re
from pathlib import Path
from collections import defaultdict
import html

def parse_filename(filename):
    """
    Parse filename using regex
    Returns: (page, caption, extension)
    """
    pattern = r"([^_.]+)[_]?(.*)?\.(.*)$"
    match = re.match(pattern, filename)

    if match:
        page = match.group(1).strip()
        caption = (match.group(2).strip() if match.group(2) else "").replace("_", " ")
        extension = match.group(3).strip()
        return page, caption, extension

    return None, None, None

def generate_html(page_name, files_data):
    """
    Generate HTML content for a page with given files.
    files_data: list of tuples (filepath, caption, extension)
    """
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(page_name)}</title>
    <link rel="stylesheet" href="site.css">
</head>
<body>
    <header>
        <h1>{html.escape(page_name)}</h1>
    </header>

    <main>
"""

    for filepath, caption, extension in files_data:
        # Create relative path from current directory to the file
        rel_path = os.path.relpath(filepath, os.getcwd())
        escaped_path = html.escape(rel_path)
        escaped_caption = html.escape(caption) if caption else ""

        # Create section for each file
        html_content += "        <section>\n"

        if extension.lower() in ['png', 'jpg', 'jpeg', 'gif', 'webp']:
            # Image file - use img tag
            if caption:
                html_content += f'            <figure>\n'
                html_content += f'                <img src="{escaped_path}" alt="{escaped_caption}">\n'
                html_content += f'                <figcaption>{escaped_caption}</figcaption>\n'
                html_content += f'            </figure>\n'
            else:
                html_content += f'            <img src="{escaped_path}" alt="{html.escape(page_name)} document">\n'

        elif extension.lower() == 'pdf':
            # PDF file - use link
            link_text = escaped_caption if caption else f"{html.escape(page_name)} (PDF)"
            html_content += f'            <p>\n'
            html_content += f'                <a href="{escaped_path}" target="_blank">{link_text}</a>\n'
            html_content += f'            </p>\n'

        html_content += "        </section>\n\n"

    html_content += """    </main>

    <script src="site.js"></script>
</body>
</html>"""

    return html_content

def process_documents(folder_path):
    """
    Process all documents in the folder and generate HTML pages.
    """
    # Validate folder exists
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' does not exist.")
        return False

    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a directory.")
        return False

    # Group files by page
    pages = defaultdict(list)

    # Process all files in the directory
    for filename in sorted(os.listdir(folder_path)):
        filepath = os.path.join(folder_path, filename)

        # Skip directories
        if os.path.isdir(filepath):
            continue

        # Parse the filename
        page, caption, extension = parse_filename(filename)

        if page is None:
            print(f"Warning: Could not parse filename '{filename}', skipping...")
            continue

        # Only process PNG and PDF files
        if extension.lower() not in ['png', 'jpg', 'jpeg', 'gif', 'webp', 'pdf']:
            print(f"Info: Skipping '{filename}' (not a supported document type)")
            continue

        # Add to page group
        pages[page].append((filepath, caption, extension))
        print(f"Processed: {filename} -> Page: '{page}', Caption: '{caption}', Extension: '{extension}'")

    # Generate HTML for each page
    if not pages:
        print("No valid documents found to process.")
        return False

    print(f"\nGenerating HTML files...")
    for page_name, files_data in pages.items():
        # Sort files within each page alphabetically by filepath
        files_data.sort(key=lambda x: x[0])

        # Generate HTML content
        html_content = generate_html(page_name, files_data)

        # Write HTML file in current directory
        output_filename = f"{page_name}.html"
        output_path = os.path.join(os.getcwd(), output_filename)

        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"Created: {output_filename}")
        except Exception as e:
            print(f"Error writing '{output_filename}': {e}")
            return False

    print(f"\nSuccessfully generated {len(pages)} HTML file(s).")
    return True

def main():
    """
    Main entry point for the script.
    """
    if len(sys.argv) != 2:
        print("Usage: python3 process_documents.py <folder_path>")
        print("\nThis script processes PNG and PDF documents from a folder,")
        print("extracts page/caption information from filenames, and generates")
        print("HTML pages for each unique page.")
        print("\nFilename format: [page][-caption].[extension]")
        print("Example: home.png, about-team.pdf, contact-form.png")
        sys.exit(1)

    folder_path = sys.argv[1]

    # Process the documents
    success = process_documents(folder_path)

    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()