import whois
import dns.resolver
import httpx
from bs4 import BeautifulSoup
from datetime import datetime
from typing import Dict, List
from pathlib import Path
from ..utils.logger import logger
from ..config import USER_AGENT

class DomainIntel:
    async def analyze(self, domain: str) -> Dict:
        """WHOIS age, DNS, crt.sh, Archive.org."""
        result = {}
        
        # WHOIS
        try:
            w = whois.whois(domain)
            creation = w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date
            age_days = (datetime.utcnow() - creation).days if creation else None
            result["whois"] = {"age_days": age_days, "registrar": w.registrar}
        except Exception as e:
            logger.warning("WHOIS failed", domain=domain, error=str(e))
            result["whois"] = {"age_days": None, "registrar": None}

        # DNS
        try:
            answers = dns.resolver.resolve(domain, "A")
            result["dns"] = {"A": [str(r) for r in answers]}
        except Exception:
            result["dns"] = {"A": []}

        # crt.sh
        try:
            async with httpx.AsyncClient(headers={"User-Agent": USER_AGENT}, timeout=10) as client:
                resp = await client.get(f"https://crt.sh/?q=%.{domain}")
                soup = BeautifulSoup(resp.text, "html.parser")
                rows = soup.find_all("tr")
                result["crt_sh_subdomains"] = len(rows) - 2 if len(rows) > 2 else 0
        except Exception:
            result["crt_sh_subdomains"] = 0

        # Archive.org
        try:
            async with httpx.AsyncClient(headers={"User-Agent": USER_AGENT}, timeout=10) as client:
                resp = await client.get(f"https://web.archive.org/cdx/search/cdx?url={domain}&output=json&limit=1")
                snapshots = len(resp.json()) if resp.status_code == 200 else 0
                result["archive_snapshots"] = max(0, snapshots - 1)
        except Exception:
            result["archive_snapshots"] = 0

        logger.info("Domain intel complete", domain=domain)
        return result