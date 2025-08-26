import argparse
import glob
import os
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer


def find_code_files(directory, extensions):
    """Find all code files with specified extensions in directory"""
    code_files = []
    for ext in extensions:
        pattern = os.path.join(directory, "**", f"*.{ext}")
        code_files.extend(glob.glob(pattern, recursive=True))
    return code_files


def read_file_content(file_path, max_lines=None):
    """Read file content, optionally limit max lines"""
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        return f"Error reading file: {e}"

    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines.append(f"\n... (File truncated to first {max_lines} lines)\n")

    return "".join(lines)


def preserve_indentation(text):
    """Preserve code indentation by converting spaces and tabs to HTML entities"""
    text = text.replace(" ", "&nbsp;")
    text = text.replace("\t", "&nbsp;" * 4)
    return text


def add_line_numbers(content, start_line=1):
    """Add line numbers to code content"""
    lines = content.split("\n")
    numbered_lines = []

    for i, line in enumerate(lines):
        line_num = start_line + i
        line_num_str = str(line_num)
        leading_spaces = 5 - len(line_num_str)
        numbered_line = f"<font color='gray'>{'&nbsp;' * leading_spaces}{line_num_str}</font> {line}"
        numbered_lines.append(numbered_line)

    return "\n".join(numbered_lines)


def create_pdf(output_path, files_data, max_lines_per_page=50, max_pages=None):
    """Create PDF document with optional page limit"""
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )

    styles = getSampleStyleSheet()

    if "Code" not in styles:
        styles.add(
            ParagraphStyle(
                name="Code",
                fontName="Courier",
                fontSize=9,
                leading=11,
                alignment=TA_LEFT,
                allowWidows=1,
                allowOrphans=1,
            )
        )

    if "FileName" not in styles:
        styles.add(
            ParagraphStyle(
                name="FileName",
                fontName="Helvetica-Bold",
                fontSize=6,
                leading=12,
                spaceAfter=12,
                spaceBefore=12,
                textColor=colors.darkblue,
            )
        )

    story = []
    current_page_lines = 0
    page_number = 1
    total_pages = 0

    for file_index, (file_path, relative_path, content) in enumerate(files_data):
        # Check if we've reached the maximum page limit
        if max_pages and total_pages >= max_pages:
            break

        # Add space before file header if it's not the first file
        if file_index > 0 and current_page_lines > 0:
            story.append(Spacer(1, 12))  # Add space between files

        # Check if we need a new page
        if current_page_lines > 0 and current_page_lines + 10 > max_lines_per_page:
            story.append(PageBreak())
            current_page_lines = 0
            page_number += 1
            total_pages += 1

            # Check page limit after adding a new page
            if max_pages and total_pages >= max_pages:
                break

        # Add file header
        header_text = f"file: {escape(relative_path)}"
        story.append(Paragraph(header_text, styles["FileName"]))
        current_page_lines += 1  # Count header as one line

        # Process code content, preserve indentation
        formatted_content = preserve_indentation(escape(content))

        # Add line numbers
        numbered_content = add_line_numbers(formatted_content)
        lines = numbered_content.split("\n")

        # Track the current file's page number
        file_page_number = 1

        for line in lines:
            # Check if we've reached the maximum page limit
            if max_pages and total_pages >= max_pages:
                break

            if current_page_lines >= max_lines_per_page:
                story.append(PageBreak())
                current_page_lines = 0
                page_number += 1
                total_pages += 1

                # Check page limit after adding a new page
                if max_pages and total_pages >= max_pages:
                    break

                file_page_number += 1
                story.append(
                    Paragraph(
                        f"file: {escape(relative_path)} (page {file_page_number})",
                        styles["FileName"],
                    )
                )
                current_page_lines += 1

            story.append(Paragraph(line, styles["Code"]))
            current_page_lines += 1

    # Build document
    doc.build(story)

    # Return the actual number of pages generated
    return total_pages


def main():
    parser = argparse.ArgumentParser(description="Convert code files to PDF")
    parser.add_argument("directory", help="Directory path to scan")
    parser.add_argument(
        "-o", "--output", default="code_files.pdf", help="Output PDF filename"
    )
    parser.add_argument(
        "-e",
        "--extensions",
        nargs="+",
        default=["py", "js", "java", "c", "cpp", "h", "html", "css", "rb"],
        help="File extensions to include",
    )
    parser.add_argument(
        "-m", "--max-lines", type=int, default=50, help="Max code lines per PDF page"
    )
    parser.add_argument(
        "-p",
        "--max-pages",
        type=int,
        default=None,
        help="Maximum number of pages to include in the PDF (truncates excess pages)",
    )

    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        print(f"Error: Directory '{args.directory}' does not exist")
        return

    # Find code files
    code_files = find_code_files(args.directory, args.extensions)

    if not code_files:
        print(
            f"No files with extensions {args.extensions} found in directory '{args.directory}'"
        )
        return

    print(f"Found {len(code_files)} code files")

    # Read file contents
    files_data = []
    for file_path in code_files:
        relative_path = os.path.relpath(file_path, args.directory)
        content = read_file_content(file_path)
        files_data.append((file_path, relative_path, content))
        print(f"Processing: {relative_path}")

    # Create PDF with optional page limit
    actual_pages = create_pdf(
        args.output, files_data, args.max_lines + 1, args.max_pages
    )

    if args.max_pages and actual_pages < args.max_pages:
        print(
            f"PDF generated with {actual_pages} pages (less than the requested {args.max_pages} pages)"
        )
    elif args.max_pages:
        print(f"PDF generated with first {args.max_pages} pages")
    else:
        print(f"PDF generated with {actual_pages} pages")


if __name__ == "__main__":
    main()
