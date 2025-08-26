# Code to PDF Converter

A powerful Python script that converts source code files into well-formatted PDF documents with syntax-preserving layout, line numbers, and pagination.

## Features

- **Multi-language Support**: Convert code files from various programming languages (Python, JavaScript, Java, C/C++, HTML, CSS, Ruby, and more)
- **Line Numbering**: Automatically adds fixed-width line numbers for easy reference
- **Preserved Formatting**: Maintains original code indentation and structure
- **Smart Pagination**: Controls page breaks with configurable maximum lines per page
- **Page Limitation**: Optional page count restriction to limit output size
- **File Organization**: Clearly displays file paths and maintains separation between files

## Installation

### Prerequisites

- Python 3.6 or higher
- pip (Python package manager)

### Dependencies

Install the required dependencies:

```bash
pip install reportlab
```

## Usage

### Basic Command

```bash
python convert.py /path/to/code/directory
```

### Advanced Options

```bash
python convert.py /path/to/code/directory [options]
```

### Available Options

| Option | Description | Default |
|--------|-------------|---------|
| `-o, --output` | Output PDF filename | `code_files.pdf` |
| `-e, --extensions` | File extensions to include (space-separated) | `py js java c cpp h html css rb` |
| `-m, --max-lines` | Maximum code lines per PDF page | `50` |
| `-p, --max-pages` | Maximum number of pages in output PDF (truncates excess) | `None` (no limit) |

## Examples

### Convert Python and JavaScript files only

```bash
python convert.py /path/to/project -e py js -o project_code.pdf
```

### Create a PDF with 40 lines per page and limit to 30 pages

```bash
python convert.py /path/to/project -m 40 -p 30 -o compact_docs.pdf
```

### Convert all supported file types with default settings

```bash
python convert.py /path/to/project
```

## Output Format

The generated PDF includes:

1. **File Header**: Displays the relative path of each source file
2. **Line Numbers**: Fixed-width (5 characters) gray line numbers
3. **Code Content**: Preserved indentation using non-breaking spaces
4. **Pagination**: Page numbers for multi-page files
5. **Visual Separation**: Adequate spacing between different files

## Sample Output

```
file: src/utils/helpers.js (page 1)

    1 function formatDate(date) {
    2     const options = { 
    3         year: 'numeric', 
    4         month: 'long', 
    5         day: 'numeric' 
    6     };
    7     return new Date(date).toLocaleDateString('en-US', options);
    8 }
    9 
   10 module.exports = {
   11     formatDate
   12 };
```

## Limitations

- Maximum line length is constrained by PDF page width
- Complex Unicode characters may not render correctly in all cases
- Very large codebases may require the page limitation feature

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

If you encounter any issues or have questions, please open an issue on the GitHub repository.

## Acknowledgments

- Built with [ReportLab](https://www.reportlab.com/), the open-source PDF toolkit for Python
- Inspired by the need for printable, well-formatted code documentation

---

**Note**: This tool is designed for generating readable code printouts, not for syntax highlighting. It preserves the structural integrity of code but does not perform language-specific syntax coloring.