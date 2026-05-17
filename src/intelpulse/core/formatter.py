"""
IntelPulse Output Formatter
IntelPulse 输出格式化器

Supports table, JSON, and CSV output formats with rich terminal colors.
"""

import json
import csv
import io
import sys


class OutputFormatter:
    """Format query results for terminal output."""

    # ANSI color codes
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "dim": "\033[2m",
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "bg_blue": "\033[44m",
        "bg_gray": "\033[100m",
    }

    def __init__(self, format_type="table"):
        self.format_type = format_type
        self._color_enabled = self._detect_color_support()

    def _detect_color_support(self):
        """Detect if the terminal supports ANSI colors."""
        if sys.platform == "win32":
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                return kernel32.GetConsoleMode(kernel32.GetStdHandle(-11)) & 0x0004
            except Exception:
                return False
        return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

    def color(self, text, color_name):
        """Apply color to text if terminal supports it."""
        if not self._color_enabled:
            return text
        code = self.COLORS.get(color_name, "")
        return f"{code}{text}{self.COLORS['reset']}"

    def format(self, result):
        """Format result based on configured output type."""
        if self.format_type == "json":
            return self._format_json(result)
        elif self.format_type == "csv":
            return self._format_csv(result)
        else:
            return self._format_table(result)

    def _format_json(self, result):
        """Format as pretty-printed JSON."""
        return json.dumps(result, indent=2, ensure_ascii=False, default=str)

    def _format_csv(self, result):
        """Format as CSV."""
        output = io.StringIO()
        writer = csv.writer(output)

        # Handle different result structures
        if isinstance(result, dict):
            if "columns" in result and "rows" in result:
                # Table format - check this first
                writer.writerow(result["columns"])
                for row in result["rows"]:
                    writer.writerow(row)
            elif "title" in result and "sources" in result:
                # Sources list format
                for source in result.get("sources", []):
                    if writer.line_num == 0:
                        writer.writerow(source.keys())
                    writer.writerow(source.values())
            else:
                # Flat dict
                for key, value in result.items():
                    writer.writerow([key, value])
        elif isinstance(result, list):
            if result and isinstance(result[0], dict):
                writer.writerow(result[0].keys())
                for item in result:
                    writer.writerow(item.values())
            else:
                for item in result:
                    writer.writerow([item])

        return output.getvalue().strip()

    def _format_table(self, result):
        """Format as a rich terminal table."""
        if isinstance(result, dict):
            if "title" in result and "sources" in result:
                return self._format_sources(result)
            elif "columns" in result and "rows" in result:
                return self._format_tabular(result)
            elif "items" in result:
                return self._format_tabular({
                    "title": result.get("title", ""),
                    "columns": result.get("columns", []),
                    "rows": result.get("items", [])
                })
            else:
                return self._format_key_value(result)
        elif isinstance(result, list):
            return self._format_list(result)
        return str(result)

    def _format_sources(self, result):
        """Format data sources list."""
        lines = []
        title = result.get("title", "Available Sources")
        lines.append(self.color(f"\n{'=' * 70}", "cyan"))
        lines.append(self.color(f"  {title}", "bold"))
        lines.append(self.color(f"{'=' * 70}", "cyan"))

        for source in result.get("sources", []):
            lines.append("")
            lines.append(self.color(f"  {source.get('category', '')} {source.get('source', '')}", "bold"))
            lines.append(f"    API:    {source.get('api', 'N/A')}")
            lines.append(f"    Data:   {source.get('data', 'N/A')}")
            lines.append(f"    Auth:   {source.get('auth', 'N/A')}")

        lines.append(self.color(f"{'=' * 70}\n", "cyan"))
        return "\n".join(lines)

    def _format_tabular(self, result):
        """Format tabular data with aligned columns."""
        lines = []

        if "title" in result and result["title"]:
            lines.append(self.color(f"\n  {result['title']}", "bold"))
            lines.append("")

        columns = result.get("columns", [])
        rows = result.get("rows", [])

        if not columns or not rows:
            lines.append(self.color("  No data available.", "dim"))
            return "\n".join(lines)

        # Calculate column widths
        col_widths = [len(str(c)) for c in columns]
        for row in rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)))

        # Cap column widths for readability
        max_width = 40
        col_widths = [min(w, max_width) for w in col_widths]

        # Header row
        header_parts = []
        for i, col in enumerate(columns):
            header_parts.append(f" {str(col):<{col_widths[i]}} ")
        header_line = self.color("│".join(header_parts), "bold")
        lines.append(self.color(header_line, "bg_blue"))

        # Separator
        sep_parts = []
        for w in col_widths:
            sep_parts.append("─" * (w + 2))
        lines.append(self.color("┼".join(sep_parts), "cyan"))

        # Data rows
        for row in rows:
            row_parts = []
            for i, cell in enumerate(row):
                cell_str = str(cell)[:max_width]
                row_parts.append(f" {cell_str:<{col_widths[i]}} ")
            lines.append("│".join(row_parts))

        # Footer
        lines.append(self.color(f"\n  Total: {len(rows)} record(s)", "dim"))
        return "\n".join(lines)

    def _format_key_value(self, data):
        """Format key-value pairs."""
        lines = []
        max_key_len = max(len(str(k)) for k in data.keys()) if data else 0

        for key, value in data.items():
            if isinstance(value, (dict, list)):
                value_str = json.dumps(value, ensure_ascii=False, indent=2)
            else:
                value_str = str(value)
            lines.append(f"  {self.color(str(key) + ':', 'cyan'):<{max_key_len + 2}} {value_str}")

        return "\n".join(lines)

    def _format_list(self, items):
        """Format a list of items."""
        lines = []
        for i, item in enumerate(items, 1):
            if isinstance(item, dict):
                lines.append(f"  {self.color(f'[{i}]', 'dim')} {json.dumps(item, ensure_ascii=False)}")
            else:
                lines.append(f"  {self.color(f'[{i}]', 'dim')} {item}")
        return "\n".join(lines)
