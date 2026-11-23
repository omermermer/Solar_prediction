import argparse
import re
from pathlib import Path


class OutputMarkuper:
    def __init__(self, input_name="output.txt", output_name="output.md"):
        self.base_dir = Path(__file__).resolve().parent
        self.input_path = self.base_dir / input_name
        self.output_path = self.base_dir / output_name

    def _looks_like_caption(self, line: str) -> bool:
        text = line.strip()
        if not text:
            return False

        if re.search(r"^(caption|figure|fig\.?|plot|image)\b", text, re.I):
            return True
        if re.search(r"\b(saved as|saved to)\b", text, re.I):
            return True
        return bool(re.search(r"\.(png|jpg|jpeg|svg|gif)\b", text, re.I))

    def _style_caption(self, line: str) -> str:
        text = line.strip()
        image_match = re.search(r"([A-Za-z0-9_.-]+\.(?:png|jpg|jpeg|svg|gif))", text, re.I)
        if image_match:
            filename = image_match.group(1)
            text = text.replace(filename, f"[{filename}]({filename})")
        return f"> **Caption:** {text}"

    def _format_line(self, line: str) -> str:
        text = line.rstrip()
        if not text.strip():
            return "\n"
        if self._looks_like_caption(text):
            return self._style_caption(text) + "\n"
        if re.fullmatch(r"=+", text.strip()):
            return "\n---\n"
        return f"{text}\n"

    def convert(self) -> Path:
        if not self.input_path.exists():
            raise FileNotFoundError(f"Input file not found: {self.input_path}")

        content = self.input_path.read_text(encoding="utf-8")
        lines = content.splitlines()

        markdown_lines = [
            "# Workflow Output\n",
            "\n",
            "## Console Output\n",
            "\n",
        ]

        for line in lines:
            markdown_lines.append(self._format_line(line))

        self.output_path.write_text("".join(markdown_lines), encoding="utf-8")
        return self.output_path


def export_markdown(input_name="output.txt", output_name="output.md") -> Path:
    return OutputMarkuper(input_name=input_name, output_name=output_name).convert()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert output.txt into a markdown report")
    parser.add_argument("input_name", nargs="?", default="output.txt", help="Source log file")
    parser.add_argument("output_name", nargs="?", default="output.md", help="Destination markdown file")
    args = parser.parse_args()

    output_path = export_markdown(args.input_name, args.output_name)
    print(f"Markdown output saved to: {output_path}")
