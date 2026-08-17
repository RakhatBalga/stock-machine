import re

def extract_mda_and_commentary(text: str) -> str:
    """
    Extracts Management's Discussion and Analysis (MD&A) and earnings commentary
    from a full SEC filing or earnings transcript text to save LLM tokens.
    """
    text_lower = text.lower()
    
    # Simple heuristics to find MD&A section
    # MD&A is typically Item 7 in 10-K and Item 2 in 10-Q
    
    mda_start = text_lower.find("item 7. management")
    if mda_start == -1:
        mda_start = text_lower.find("item 2. management")
    if mda_start == -1:
        mda_start = text_lower.find("management's discussion and analysis")
        
    if mda_start != -1:
        # Extract roughly up to 20,000 characters from MD&A start
        mda_text = text[mda_start:mda_start + 20000]
    else:
        # Fallback: just return the first 15,000 characters which often contains
        # the earnings release summary or executive overview
        mda_text = text[:15000]
        
    # Clean up whitespace
    mda_text = re.sub(r'\s+', ' ', mda_text).strip()
    return mda_text
