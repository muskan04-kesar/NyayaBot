import pypdf

pdf_path = r"c:\Users\H P\OneDrive\Desktop\nyayabot\bnsfornyayabot.pdf"
txt_path = r"c:\Users\H P\OneDrive\Desktop\nyayabot\bns_raw.txt"

try:
    reader = pypdf.PdfReader(pdf_path)
    full_text = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            full_text.append(text)
    
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(full_text))
        
    print(f"Successfully extracted {len(reader.pages)} pages to {txt_path}")
except Exception as e:
    print(f"Error: {e}")
