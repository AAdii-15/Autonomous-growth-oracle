import pandas as pd
from transformers import pipeline
import re
from datetime import datetime

class AILeadAnalyzer:
    def __init__(self):
        print("⚡ Initializing AI Analysis Engine...")
        self.sentiment_analyzer = pipeline("sentiment-analysis")
        print("✅ AI models loaded successfully")
        
    def analyze_sentiment(self, text):
        """Analyze text sentiment using transformer model"""
        try:
            if not text or len(text.strip()) < 10:
                return 'NEUTRAL', 0.5
                
            result = self.sentiment_analyzer(text[:512])[0]  # Limit text length
            return result['label'], result['score']
        except Exception as e:
            print(f"⚠️  Sentiment analysis error: {e}")
            return 'NEUTRAL', 0.5
    
    def calculate_urgency_score(self, text):
        """Calculate urgency score based on keyword analysis"""
        text_lower = str(text).lower()
        
        # Enhanced urgency detection
        urgency_keywords = {
            'struggling': 4, 'desperate': 4, 'urgent': 4, 'frustrated': 4, 
            'stuck': 4, 'help needed': 4, 'emergency': 4, 'crisis': 4, 'panic': 4,
            'help': 3, 'need': 3, 'problem': 3, 'issue': 3, 'trouble': 3, 'worried': 3,
            'advice': 2, 'suggest': 2, 'recommend': 2, 'looking for': 2, 'guidance': 2
        }
        
        problem_keywords = {
            'resume': 3, 'job': 3, 'career': 3, 'interview': 3, 'hire': 3, 'employment': 3,
            'work': 2, 'application': 2, 'cv': 2, 'laid off': 3, 'fired': 3, 'unemployed': 3
        }
        
        urgency_score = 0
        for word, score in urgency_keywords.items():
            if word in text_lower:
                urgency_score += score
        
        problem_score = 0
        for word, score in problem_keywords.items():
            if word in text_lower:
                problem_score += score
                
        return min(urgency_score, 20), problem_score
    
    def calculate_lead_score(self, text, sentiment_label, sentiment_confidence, urgency_score, problem_score, upvotes=0, comments=0):
        """Calculate overall lead score (0-100)"""
        # Base scores
        base_score = urgency_score * 2 + problem_score * 2
        
        # Sentiment boost (negative = more urgent)
        sentiment_boost = 20 if sentiment_label == 'NEGATIVE' else 8 if sentiment_label == 'POSITIVE' else 5
        
        # Content quality
        length_boost = min(len(text) / 15, 10)
        question_boost = 8 if '?' in text else 0
        explicit_help_boost = 10 if any(word in text.lower() for word in ['help', 'need', 'looking for', 'advice']) else 0
        
        # Engagement boost
        engagement_boost = min(upvotes * 0.5 + comments * 0.3, 15)
        
        total_score = (base_score + sentiment_boost + length_boost + 
                      question_boost + explicit_help_boost + engagement_boost)
        
        # Determine priority
        if total_score > 40:
            priority = 'HIGH'
        elif total_score > 20:
            priority = 'MEDIUM'
        else:
            priority = 'LOW'
            
        return min(total_score, 100), priority
    
    def analyze(self, leads):
        """Main analysis method - processes all leads"""
        print(f"🧠 Analyzing {len(leads)} leads with AI...")
        
        analyzed_leads = []
        for i, lead in enumerate(leads, 1):
            content = f"{lead['title']} {lead.get('content', '')}"
            
            if i % 5 == 0:
                print(f"   📊 Processed {i}/{len(leads)} leads...")
            
            # Run all analyses
            sentiment_label, sentiment_confidence = self.analyze_sentiment(content)
            urgency_score, problem_score = self.calculate_urgency_score(content)
            lead_score, priority = self.calculate_lead_score(
                content, sentiment_label, sentiment_confidence, 
                urgency_score, problem_score, 
                lead.get('upvotes', 0), lead.get('comments', 0)
            )
            
            # Create analyzed lead
            analyzed_lead = {
                'title': lead['title'],
                'author': lead['author'],
                'content': content[:300] + "..." if len(content) > 300 else content,
                'content_preview': content[:150] + "..." if len(content) > 150 else content,
                'url': lead.get('url', ''),
                'upvotes': lead.get('upvotes', 0),
                'comments': lead.get('comments', 0),
                'subreddit': lead.get('subreddit', ''),
                'problem_keyword': lead.get('problem_keyword', ''),
                'sentiment': sentiment_label,
                'sentiment_confidence': round(sentiment_confidence, 3),
                'urgency_score': urgency_score,
                'problem_score': problem_score,
                'lead_score': int(lead_score),
                'priority': priority,
                'analyzed_at': datetime.now().isoformat(),
                'mined_at': lead.get('mined_at', '')
            }
            
            analyzed_leads.append(analyzed_lead)
        
        print(f"✅ AI analysis complete! Processed {len(analyzed_leads)} leads")
        
        # Show summary
        priorities = pd.Series([lead['priority'] for lead in analyzed_leads])
        print(f"🎯 Priority Distribution: {priorities.value_counts().to_dict()}")
        
        return analyzed_leads

if __name__ == "__main__":
    # Test the analyzer
    analyzer = AILeadAnalyzer()
    
    test_leads = [
        {
            'title': 'Struggling with resume, need urgent help',
            'author': 'test_user',
            'content': 'I really need help with my resume, I am desperate and frustrated',
            'url': 'https://reddit.com/test',
            'upvotes': 15,
            'comments': 8,
            'subreddit': 'careeradvice',
            'problem_keyword': 'resume help'
        }
    ]
    
    results = analyzer.analyze(test_leads)
    print(f"\n🎯 Analysis complete! Sample result:")
    print(f"   Score: {results[0]['lead_score']} | Priority: {results[0]['priority']}")