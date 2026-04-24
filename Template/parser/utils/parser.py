import os
import sys
import argparse
from pathlib import Path
from typing import Optional
from markitdown import MarkItDown
from pptx2md import convert
from pptx2md.types import ConversionConfig


class DocumentParser:
    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = Path(output_dir) if output_dir else Path.cwd()
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.markitdown = MarkItDown()

    def parse_file(self, file_path: str) -> str:
        path = Path(file_path)
        suffix = path.suffix.lower()

        if suffix == '.pdf':
            return self.parse_pdf(file_path)
        elif suffix == '.pptx':
            return self.parse_pptx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

    def parse_pdf(self, file_path: str) -> str:
        result = self.markitdown.convert(file_path)
        content = result.text_content

        output_path = self._get_output_path(file_path, '.md')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return str(output_path)

    def parse_pptx(self, file_path: str) -> str:
        output_path = self._get_output_path(file_path, '.md')

        config = ConversionConfig(
            pptx_path=Path(file_path),
            output_path=output_path,
            image_dir=None,
            disable_image=True
        )
        convert(config)

        return str(output_path)

    def _get_output_path(self, input_path: str, suffix: str = '.md') -> Path:
        base_name = Path(input_path).stem
        output_path = self.output_dir / f"{base_name}{suffix}"
        return output_path


def parse_document(file_path: str, output_dir: Optional[str] = None) -> str:
    parser = DocumentParser(output_dir)
    return parser.parse_file(file_path)


def parse_directory(directory: str, output_dir: Optional[str] = None) -> list[str]:
    parser = DocumentParser(output_dir)
    results = []

    for root, _, files in os.walk(directory):
        for file in files:
            if file.lower().endswith(('.pdf', '.pptx')):
                file_path = os.path.join(root, file)
                try:
                    output_path = parser.parse_file(file_path)
                    results.append(output_path)
                    print(f"✓ Parsed: {file} -> {output_path}")
                except Exception as e:
                    print(f"✗ Failed to parse {file}: {e}")

    return results


def main():
    parser = argparse.ArgumentParser(description='PDF/PPTX to Markdown Parser')
    parser.add_argument('input', help='Input file or directory path')
    parser.add_argument('-o', '--output', help='Output directory path', default=None)
    args = parser.parse_args()

    input_path = args.input
    output_dir = args.output

    if os.path.isfile(input_path):
        output = parse_document(input_path, output_dir)
        print(f"✓ Parsed: {input_path} -> {output}")
    elif os.path.isdir(input_path):
        results = parse_directory(input_path, output_dir)
        print(f"\nTotal files parsed: {len(results)}")
    else:
        print(f"Error: {input_path} not found")
        sys.exit(1)


if __name__ == '__main__':
    main()
