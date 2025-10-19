import requests
import pandas as pd
import json
import time
from datetime import datetime

class RedditLeadMiner:
    def __init__(self):
        self.base_url = "https://www.reddit.com/r/"
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'GrowthOracleAI/2.0'})
        
    def search_subreddit(self, subreddit, search_term, limit=25):
        """Search a specific subreddit for problem discussions"""
        try:
            url = f"{self.base_url}{subreddit}/search.json"
            params = {
                'q': search_term,
                'restrict_sr': 'on',
                'sort': 'relevance',
                't': 'month',
                'limit': limit
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            leads = []
            for post in data.get('data', {}).get('children', []):
                post_data = post['data']
                
                # Skip stickied posts and ads
                if post_data.get('stickied') or post_data.get('promoted'):
                    continue
                
                lead = {
                    'title': post_data['title'],
                    'author': post_data['author'],
                    'content': post_data['selftext'],
                    'url': f"https://reddit.com{post_data['permalink']}",
                    'created_utc': post_data['created_utc'],
                    'subreddit': subreddit,
                    'problem_keyword': search_term,
                    'upvotes': post_data['ups'],
                    'comments': post_data['num_comments'],
                    'score': post_data['score'],
                    'mined_at': datetime.now().isoformat()
                }
                leads.append(lead)
                
            return leads
            
        except Exception as e:
            print(f"❌ Error searching r/{subreddit}: {e}")
            return []

    def mine_leads(self):
        """Main method to mine leads from multiple sources"""
        print("🎯 Starting lead mining operation...")
        
        # Expanded search configuration
        subreddits = ['fitness', 'loseit', 'gainit', 'yoga', 'nutrition']
        search_terms = ['workout plan', 'diet help', 'fitness coach', 'weight loss']
        
        all_leads = []
        total_searches = len(subreddits) * len(search_terms)
        current_search = 0
        
        for subreddit in subreddits:
            for term in search_terms:
                current_search += 1
                print(f"🔍 [{current_search}/{total_searches}] Searching r/{subreddit} for '{term}'...")
                
                leads = self.search_subreddit(subreddit, term)
                all_leads.extend(leads)
                print(f"   ✅ Found {len(leads)} leads")
                
                # Be polite to Reddit API
                time.sleep(1)
                
        # Remove duplicates based on URL
        unique_leads = []
        seen_urls = set()
        for lead in all_leads:
            if lead['url'] not in seen_urls:
                unique_leads.append(lead)
                seen_urls.add(lead['url'])
        
        print(f"\n🎯 MISSION COMPLETE: Found {len(unique_leads)} unique leads from {len(subreddits)} subreddits")
        return unique_leads

if __name__ == "__main__":
    miner = RedditLeadMiner()
    results = miner.mine_leads()