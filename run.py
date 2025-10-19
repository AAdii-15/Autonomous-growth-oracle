#!/usr/bin/env python3
"""
Autonomous Growth Oracle - Main Pipeline
Run: python run.py
"""
import sys
import os
import time
from datetime import datetime

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_collection.reddit_miner import RedditLeadMiner
from ai_analysis.lead_analyzer import AILeadAnalyzer
import pandas as pd

def main():
    print("🚀 Starting Autonomous Growth Oracle Pipeline...")
    start_time = time.time()
    
    # Create data directory if not exists
    os.makedirs('data', exist_ok=True)
    
    # Step 1: Mine leads
    print("\n🔍 Phase 1: Mining leads from Reddit...")
    miner = RedditLeadMiner()
    leads = miner.mine_leads()
    print(f"✅ Found {len(leads)} potential leads")
    
    if leads:
        # Save raw leads
        raw_df = pd.DataFrame(leads)
        raw_df.to_csv('data/raw_leads.csv', index=False)
        print("💾 Saved raw leads to data/raw_leads.csv")
        
        # Step 2: Analyze with AI
        print("\n🧠 Phase 2: AI Analysis & Prioritization...")
        analyzer = AILeadAnalyzer()
        analyzed_leads = analyzer.analyze(leads)
        
        # Save analyzed leads
        analyzed_df = pd.DataFrame(analyzed_leads)
        analyzed_df.to_csv('data/analyzed_leads.csv', index=False)
        print("💾 Saved analyzed leads to data/analyzed_leads.csv")
        
        # Performance metrics
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Show results
        high_priority = len([lead for lead in analyzed_leads if lead['priority'] == 'HIGH'])
        medium_priority = len([lead for lead in analyzed_leads if lead['priority'] == 'MEDIUM'])
        low_priority = len([lead for lead in analyzed_leads if lead['priority'] == 'LOW'])
        
        print(f"\n🎯 PIPELINE COMPLETE!")
        print(f"⏱️  Processing Time: {processing_time:.2f}s")
        print(f"📊 PRIORITY BREAKDOWN:")
        print(f"   🚨 HIGH: {high_priority} leads")
        print(f"   ⚠️  MEDIUM: {medium_priority} leads") 
        print(f"   💚 LOW: {low_priority} leads")
        print(f"   📈 TOTAL: {len(analyzed_leads)} leads")
        
        if high_priority > 0:
            print(f"\n🎯 ACTION REQUIRED: {high_priority} high-priority leads need immediate attention!")
        
        print("\n🎪 NEXT STEPS:")
        print("   📊 Run: streamlit run src/visualization/dashboard.py")
        print("   📧 Run: python src/ai_analysis/auto_responder.py")
        
    else:
        print("❌ No leads found. Check internet connection or try different search terms.")

if __name__ == "__main__":
    main()