import re
import json
import os

txt_path = r"c:\Users\H P\OneDrive\Desktop\nyayabot\bns_raw.txt"
json_out_dir = r"c:\Users\H P\OneDrive\Desktop\nyayabot\data"
json_out_path = os.path.join(json_out_dir, "bns_sections.json")

# Ensure output directory exists
os.makedirs(json_out_dir, exist_ok=True)

with open(txt_path, "r", encoding="utf-8") as f:
    content = f.read()

# Find all section start indices sequentially
sections = []
current_pos = 0

for sec_num in range(1, 359):
    # Pattern to find the section header (e.g., '1.', '2.', '358.')
    pattern = re.compile(rf'\b{sec_num}\.(?=[A-Za-z\(\s])')
    match = pattern.search(content, current_pos)
    
    if match:
        sections.append({
            "section": sec_num,
            "start": match.start()
        })
        current_pos = match.start() + len(str(sec_num)) + 1
    else:
        print(f"Warning: Failed to find section {sec_num} sequentially!")

# Extract text slices
parsed_sections = []
for i in range(len(sections)):
    sec_num = sections[i]["section"]
    start_idx = sections[i]["start"]
    end_idx = sections[i+1]["start"] if i+1 < len(sections) else len(content)
    
    sec_text = content[start_idx:end_idx]
    
    # --- CLEANING LOGIC ---
    # 1. Remove Gazette headers/footers
    # Example: "20 THE GAZETTE OF INDIA EXTRAORDINARY [Part II..."
    sec_text = re.sub(r'\d+\s+THE\s+GAZETTE\s+OF\s+INDIA\s+EXTRAORDINARY\s+\[Part\s+II[^\n]*', '', sec_text)
    # Example: "[PART II—SEC. 1] THE GAZETTE OF INDIA EXTRAORDINARY..."
    sec_text = re.sub(r'\[PART\s+II—SEC\.\s+\d+\]\s+THE\s+GAZETTE\s+OF\s+INDIA\s+EXTRAORDINARY[^\n]*', '', sec_text)
    sec_text = re.sub(r'SEC\.\s+\d+\]\s+THE\s+GAZETTE\s+OF\s+INDIA\s+EXTRAORDINARY[^\n]*', '', sec_text)
    
    # 2. Remove long lines of underscores
    sec_text = re.sub(r'_{5,}', '', sec_text)
    
    # 3. Clean up multiple spaces and strip leading/trailing whitespace
    # Replace multiple spaces within a line with a single space
    lines = [line.strip() for line in sec_text.split('\n')]
    # Filter out empty lines or line numbering artifacts at start/end
    clean_lines = []
    for line in lines:
        if not line:
            continue
        # Remove multiple whitespaces inside the line
        line = re.sub(r'\s+', ' ', line)
        clean_lines.append(line)
        
    cleaned_text = "\n".join(clean_lines)
    
    # Extract the header/title from the first line (heuristic)
    # Usually sections start with "Number. Title - body" or "Number. (Sub-section) body"
    # Let's clean the section text slightly to extract a title if possible
    title = f"Section {sec_num}"
    body = cleaned_text
    
    parsed_sections.append({
        "section": sec_num,
        "title": title,
        "content": body
    })

# Save parsed sections to JSON
with open(json_out_path, "w", encoding="utf-8") as f:
    json.dump(parsed_sections, f, indent=4, ensure_ascii=False)

print(f"Successfully parsed {len(parsed_sections)} sections.")
print(f"Saved database to {json_out_path}")
