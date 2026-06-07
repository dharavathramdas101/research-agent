import re
from datetime import datetime

from src.config import REPORTS_DIR


def sanitize_filename(value: str, max_length: int = 50) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", value.strip())
    cleaned = cleaned.strip("._-")
    return (cleaned or "research_report")[:max_length]


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def save_markdown(report: str, topic: str) -> str:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    filename = REPORTS_DIR / f"{sanitize_filename(topic)}_{_timestamp()}.md"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(f"# Research Report: {topic}\n")
        file.write(f"Generated: {datetime.now().isoformat(timespec='seconds')}\n\n")
        file.write(report)
    return str(filename)


def _pdf_safe(text: str) -> str:
    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def _break_long_tokens(text: str, max_len: int = 60) -> str:
    words = text.split(" ")
    broken = []
    for word in words:
        while len(word) > max_len:
            broken.append(word[:max_len])
            word = word[max_len:]
        broken.append(word)
    return " ".join(broken)


def save_pdf(report: str, topic: str) -> str:
    from fpdf import FPDF

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    filename = REPORTS_DIR / f"{sanitize_filename(topic)}_{_timestamp()}.pdf"

    pdf = FPDF()
    pdf.set_margins(15, 15, 15)
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    cell_w = pdf.w - pdf.l_margin - pdf.r_margin

    pdf.set_font("Arial", "B", 16)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(cell_w, 10, _pdf_safe(f"Research Report: {topic}"), align="C")
    pdf.ln(4)

    pdf.set_font("Arial", size=11)
    clean = report.replace("#", "").replace("**", "").replace("*", "")
    for line in _pdf_safe(clean).splitlines():
        stripped = line.strip()
        if stripped:
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(cell_w, 8, _break_long_tokens(stripped))
        else:
            pdf.ln(4)

    pdf.output(str(filename))
    return str(filename)
