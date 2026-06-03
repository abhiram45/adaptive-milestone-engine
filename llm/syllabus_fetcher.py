import requests
from typing import List

class SyllabusFetcher:
    """Fetches authoritative syllabus structures from external sources like Wikipedia."""

    @staticmethod
    def fetch_wikipedia_toc(topic: str) -> List[str]:
        """
        Fetches the top-level Table of Contents from Wikipedia for a given topic.
        """
        formatted_topic = topic.strip().replace(" ", "_")
        url = f"https://en.wikipedia.org/w/api.php?action=parse&page={formatted_topic}&prop=sections&redirects=1&format=json"
        
        try:
            headers = {"User-Agent": "AdaptiveCourseBot/1.0 (contact@example.com)"}
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if "error" in data:
                print(f"Warning: Wikipedia API error for topic '{topic}': {data['error'].get('info')}")
                return []
                
            sections = data.get("parse", {}).get("sections", [])
            
            # Extract only top-level sections (toclevel == 1)
            # Exclude standard boilerplate sections
            excluded_sections = {"See also", "References", "Further reading", "External links", "History", "Notes"}
            
            toc = []
            for sec in sections:
                if sec.get("toclevel") == 1:
                    line = sec.get("line", "")
                    if line not in excluded_sections:
                        toc.append(line)
                        
            return toc
            
        except Exception as e:
            print(f"Warning: Failed to fetch Wikipedia TOC for '{topic}': {e}")
            return []
