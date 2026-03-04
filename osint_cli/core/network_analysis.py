import snscrape.modules.twitter as sntwitter
import networkx as nx
from typing import Dict
from ..utils.logger import logger
from datetime import datetime

class NetworkAnalysis:
    def analyze(self, keyword: str, limit: int = 20) -> Dict:
        """Basic X propagation using snscrape (with fallback)."""
        G = nx.DiGraph()
        earliest = None
        mentions = 0
        try:
            for i, tweet in enumerate(sntwitter.TwitterSearchScraper(keyword).get_items()):
                if i >= limit:
                    break
                username = tweet.user.username
                G.add_node(username)
                if tweet.retweetedTweet:
                    G.add_edge(tweet.retweetedTweet.user.username, username)
                else:
                    G.add_edge("origin", username)
                mentions += 1
                if earliest is None or tweet.date < earliest:
                    earliest = tweet.date
        except Exception as e:
            logger.warning("snscrape failed (common post-2023 limitation)", error=str(e))
            return {"earliest_poster": "N/A", "total_mentions": 0, "graph_centrality": 0.0, "note": "snscrape unavailable - X ToS & rate limits apply"}

        if G.number_of_nodes() > 1:
            centrality = max(nx.degree_centrality(G).values())
        else:
            centrality = 0.0

        logger.info("Propagation graph built", nodes=G.number_of_nodes())
        return {
            "earliest_poster": earliest.strftime("%Y-%m-%d") if earliest else "Unknown",
            "total_mentions": mentions,
            "graph_centrality": round(centrality, 3),
            "note": "Basic graph - highest centrality user most influential"
        }