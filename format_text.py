import re

def format_document(raw_text):
    lines = raw_text.split('\n')

    # Step 1: Find the start of the actual content.
    # The regex now specifically looks for "I" or "1" followed by a non-numeral character,
    # to avoid accidentally matching the "I" in "II".
    start_index = 0
    for i, line in enumerate(lines):
        if re.match(r"^\s*TITRE\s+(I|1)[\s-]", line, re.IGNORECASE):
            start_index = i
            break

    if start_index > 0:
        lines = lines[start_index:]

    formatted_lines = []

    # Regex to find title patterns. Now handles "1" as a valid numeral.
    title_pattern = re.compile(r"^\s*(T(I|ITRE)\s+(1|[IVXLC]+).*)", re.IGNORECASE)
    article_pattern = re.compile(r"^\s*(Article\s+\d+[\.,]\d+.*)", re.IGNORECASE)
    sub_article_pattern = re.compile(r"^\s*(\d+[\.,]\d+[\.,]\d+.*)", re.IGNORECASE)

    # Regex for cleaning junk
    footer_pattern = re.compile(r"^\s*Statuts FFB-06-2023\s+\d+\s*$", re.IGNORECASE)
    # Regex for lists starting with 'e '
    list_pattern = re.compile(r"^\s*e\s+(.*)")

    for line in lines:
        line = line.strip()
        if not line or footer_pattern.match(line):
            continue

        # Function to clean trailing OCR junk from titles
        def clean_trailing_junk(title_line):
            return re.sub(r'\s+([\.nes]{2,}|[a-z]{3,}).*$', '', title_line).strip()

        # Apply Markdown formatting
        match = title_pattern.match(line)
        if match:
            clean_title = clean_trailing_junk(match.group(1))
            clean_title = re.sub(r'^TITRE\s+1', 'TITRE I', clean_title, flags=re.IGNORECASE)
            formatted_lines.append(f"\n# {clean_title}\n")
            continue

        match = article_pattern.match(line)
        if match:
            clean_title = clean_trailing_junk(match.group(1))
            formatted_lines.append(f"\n## {clean_title}\n")
            continue

        match = sub_article_pattern.match(line)
        if match:
            clean_title = clean_trailing_junk(match.group(1))
            formatted_lines.append(f"\n### {clean_title}\n")
            continue

        # Handle bullet points
        match = list_pattern.match(line)
        if match:
            formatted_lines.append(f"* {match.group(1).strip()}")
            continue

        formatted_lines.append(line)

    # Join lines and clean up excessive blank lines
    full_text = '\n'.join(formatted_lines)
    cleaned_text = re.sub(r'\n{3,}', '\n\n', full_text)

    return cleaned_text.strip()

if __name__ == "__main__":
    with open("raw_text.txt", "r", encoding="utf-8") as f:
        raw_content = f.read()

    formatted_content = format_document(raw_content)

    with open("document.md", "w", encoding="utf-8") as f:
        f.write(formatted_content)

    print("Formatting complete (v6). Output saved to document.md")
