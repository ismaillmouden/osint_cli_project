from typing import Optional
import dateparser
from datetime import datetime

def parse_date(date_str: str) -> Optional[datetime]:
    """Robust date parsing for various formats."""
    if not date_str:
        return None
    return dateparser.parse(date_str)

def sanitize_filename(name: str) -> str:
    """Safe filename for exports."""
    return "".join(c if c.isalnum() else "_" for c in name)[:100]