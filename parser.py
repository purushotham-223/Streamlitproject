import re

def clean_markdown_ticks(code_str):
    """
    Cleans up any stray markdown backticks if the code block was parsed with some header lines.
    """
    code_str = code_str.strip()
    if code_str.startswith("```"):
        lines = code_str.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        code_str = "\n".join(lines).strip()
    return code_str

def extract_code(text):
    """
    Robustly extracts HTML, CSS, and JavaScript from the model output text.
    First tries the custom delimiters (---HTML---, ---CSS---, ---JS--- / ---JAVASCRIPT---).
    If any are missing, falls back to markdown code blocks (```html, ```css, ```js/javascript).
    """
    html = ""
    css = ""
    js = ""

    # 1. Custom Tags Extraction (e.g. ---HTML---, ---CSS---, ---JS---)
    # Search for ---[optional whitespace][SECTION NAME][optional whitespace]---
    pattern = r"---(?:\s*)(HTML|CSS|JS|JAVASCRIPT)(?:\s*)---"
    matches = list(re.finditer(pattern, text, re.IGNORECASE))

    sections = {}
    for i, match in enumerate(matches):
        sec_name = match.group(1).upper()
        if sec_name == "JAVASCRIPT":
            sec_name = "JS"
        
        start_idx = match.end()
        # End index is the start of the next tag or end of string
        end_idx = matches[i+1].start() if i + 1 < len(matches) else len(text)
        sections[sec_name] = text[start_idx:end_idx].strip()

    html = sections.get("HTML", "")
    css = sections.get("CSS", "")
    js = sections.get("JS", "")

    # 2. Markdown Code Block Fallbacks (if any sections are missing)
    if not html:
        html_match = re.search(r"```html\s*(.*?)\s*```", text, re.DOTALL | re.IGNORECASE)
        if html_match:
            html = html_match.group(1).strip()
        else:
            # Try to grab anything inside an <html> element if present
            html_tag_match = re.search(r"(<html.*?>.*?</html>)", text, re.DOTALL | re.IGNORECASE)
            if html_tag_match:
                html = html_tag_match.group(1).strip()

    if not css:
        css_match = re.search(r"```css\s*(.*?)\s*```", text, re.DOTALL | re.IGNORECASE)
        if css_match:
            css = css_match.group(1).strip()

    if not js:
        js_match = re.search(r"```(?:javascript|js)\s*(.*?)\s*```", text, re.DOTALL | re.IGNORECASE)
        if js_match:
            js = js_match.group(1).strip()

    # 3. Clean up stray markdown ticks
    html = clean_markdown_ticks(html)
    css = clean_markdown_ticks(css)
    js = clean_markdown_ticks(js)

    return html, css, js
