#!/usr/bin/env python3
"""
GitHub Public Repository Search Tool
Search public repositories on GitHub using the GitHub API
"""

import requests
import json
import sys
from typing import Dict, List, Optional
from datetime import datetime

class GitHubSearcher:
    def __init__(self):
        self.base_url = "https://api.github.com"
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "GitHub-Repo-Search-Tool"
        }
    
    def search_repositories(
        self, 
        query: str, 
        sort: str = "stars", 
        order: str = "desc",
        per_page: int = 10,
        language: Optional[str] = None,
        min_stars: Optional[int] = None
    ) -> Dict:
        """
        Search for repositories on GitHub
        
        Args:
            query: Search query string
            sort: Sort by 'stars', 'forks', 'updated', or 'help-wanted-issues'
            order: 'asc' or 'desc'
            per_page: Number of results per page (max 100)
            language: Filter by programming language
            min_stars: Minimum number of stars
        
        Returns:
            Dictionary containing search results
        """
        # Build search query
        search_query = query
        
        if language:
            search_query += f" language:{language}"
        
        if min_stars:
            search_query += f" stars:>={min_stars}"
        
        # API endpoint
        url = f"{self.base_url}/search/repositories"
        
        # Parameters
        params = {
            "q": search_query,
            "sort": sort,
            "order": order,
            "per_page": min(per_page, 100)
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "items": []}
    
    def format_repository(self, repo: Dict) -> str:
        """Format a single repository for display"""
        name = repo.get("full_name", "N/A")
        description = repo.get("description", "No description")
        stars = repo.get("stargazers_count", 0)
        forks = repo.get("forks_count", 0)
        language = repo.get("language", "N/A")
        url = repo.get("html_url", "")
        updated = repo.get("updated_at", "")
        
        # Format updated date
        if updated:
            try:
                dt = datetime.strptime(updated, "%Y-%m-%dT%H:%M:%SZ")
                updated = dt.strftime("%Y-%m-%d")
            except:
                pass
        
        output = f"""
{'='*80}
Repository: {name}
URL: {url}
Description: {description}
Language: {language}
Stars: ⭐ {stars:,} | Forks: 🍴 {forks:,}
Last Updated: {updated}
{'='*80}
"""
        return output
    
    def display_results(self, results: Dict):
        """Display search results in a formatted way"""
        if "error" in results:
            print(f"❌ Error: {results['error']}")
            return
        
        total_count = results.get("total_count", 0)
        items = results.get("items", [])
        
        print(f"\n🔍 Found {total_count:,} repositories")
        print(f"📊 Showing top {len(items)} results\n")
        
        for idx, repo in enumerate(items, 1):
            print(f"\n#{idx}")
            print(self.format_repository(repo))
    
    def search_by_topic(self, topic: str, per_page: int = 10) -> Dict:
        """Search repositories by topic"""
        return self.search_repositories(f"topic:{topic}", per_page=per_page)
    
    def search_trending(self, language: Optional[str] = None, per_page: int = 10) -> Dict:
        """Search trending repositories (created in last 7 days with most stars)"""
        query = "created:>2024-11-14"  # Last 7 days
        return self.search_repositories(
            query, 
            sort="stars", 
            order="desc",
            language=language,
            per_page=per_page
        )


def main():
    """Main function to run the search tool"""
    searcher = GitHubSearcher()
    
    if len(sys.argv) < 2:
        print("""
GitHub Repository Search Tool
=============================

Usage:
  python github_search.py <search_query> [options]

Examples:
  python github_search.py "machine learning"
  python github_search.py "web framework" --language python
  python github_search.py "react" --min-stars 1000
  python github_search.py "topic:ai" --sort stars
  python github_search.py "trending" --language javascript

Options:
  --language <lang>     Filter by programming language
  --min-stars <num>     Minimum number of stars
  --sort <field>        Sort by: stars, forks, updated (default: stars)
  --order <asc|desc>    Order: asc or desc (default: desc)
  --limit <num>         Number of results (default: 10, max: 100)
""")
        return
    
    # Parse arguments
    query = sys.argv[1]
    language = None
    min_stars = None
    sort = "stars"
    order = "desc"
    per_page = 10
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--language" and i + 1 < len(sys.argv):
            language = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--min-stars" and i + 1 < len(sys.argv):
            min_stars = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == "--sort" and i + 1 < len(sys.argv):
            sort = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--order" and i + 1 < len(sys.argv):
            order = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--limit" and i + 1 < len(sys.argv):
            per_page = int(sys.argv[i + 1])
            i += 2
        else:
            i += 1
    
    # Handle special queries
    if query.lower() == "trending":
        print("🔥 Searching for trending repositories...")
        results = searcher.search_trending(language=language, per_page=per_page)
    elif query.startswith("topic:"):
        topic = query.split(":", 1)[1]
        print(f"🏷️  Searching for repositories with topic: {topic}")
        results = searcher.search_by_topic(topic, per_page=per_page)
    else:
        print(f"🔍 Searching for: {query}")
        results = searcher.search_repositories(
            query=query,
            sort=sort,
            order=order,
            per_page=per_page,
            language=language,
            min_stars=min_stars
        )
    
    searcher.display_results(results)


if __name__ == "__main__":
    main()
