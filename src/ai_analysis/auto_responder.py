import pandas as pd
import time
import streamlit as st
from datetime import datetime

class AutoResponder:
    def __init__(self):
        self.message_templates = {
            'resume': """Hi {author},

I saw your post about "{title}" and wanted to reach out because I've been working on AI tools that could help with resume optimization.

Based on what you mentioned, here are a few resources that might be useful:
- ATS-friendly resume template
- Industry-specific keyword optimizer  
- Free resume review service

Would you be open to a quick chat about this? No pressure at all - just thought I could help.

Best,
Growth AI Assistant""",

            'job_search': """Hi {author},

Noticed you're exploring job opportunities and thought I'd share some resources that helped others in similar situations:

- Hidden job market strategies
- Interview preparation toolkit
- Company research templates

If any of this sounds helpful, happy to share more details!

Best,
Growth AI Assistant""",

            'career_advice': """Hi {author},

Career decisions can be challenging! I saw your post about career guidance and have some frameworks that might provide clarity:

- Career path assessment tools
- Skill gap analysis templates
- Industry transition guides

Let me know if you'd like me to share any of these resources.

Best,
Growth AI Assistant"""
        }
    
    def generate_personalized_message(self, lead):
        """Generate personalized message based on lead content"""
        content_lower = lead['content'].lower()
        
        # Determine message type based on content
        if any(word in content_lower for word in ['resume', 'cv', 'curriculum vitae']):
            template_type = 'resume'
        elif any(word in content_lower for word in ['job', 'interview', 'hire', 'employment']):
            template_type = 'job_search'
        else:
            template_type = 'career_advice'
        
        template = self.message_templates[template_type]
        
        # Personalize message
        message = template.format(
            author=lead['author'],
            title=lead['title'][:100]
        )
        
        # Add urgency note for high-priority leads
        if lead['priority'] == 'HIGH':
            message += "\n\nPS: This seems time-sensitive - I can prioritize assistance if needed!"
        
        return message, template_type
    
    def send_messages(self, analyzed_leads_file='data/analyzed_leads.csv', max_messages=5):
        """Generate messages for high-priority leads"""
        try:
            df = pd.read_csv(analyzed_leads_file)
            high_priority = df[df['priority'] == 'HIGH']
            medium_priority = df[df['priority'] == 'MEDIUM']
            
            print(f"🎯 Found {len(high_priority)} high-priority leads")
            print(f"⚠️  Found {len(medium_priority)} medium-priority leads")
            
            # Process high priority first, then medium
            leads_to_message = pd.concat([high_priority, medium_priority]).head(max_messages)
            
            print(f"\n📤 Generating messages for {len(leads_to_message)} leads...")
            
            messages = []
            for idx, lead in leads_to_message.iterrows():
                message, template_type = self.generate_personalized_message(lead)
                
                message_data = {
                    'author': lead['author'],
                    'title': lead['title'],
                    'priority': lead['priority'],
                    'lead_score': lead['lead_score'],
                    'message': message,
                    'template_type': template_type,
                    'generated_at': datetime.now().isoformat(),
                    'url': lead['url']
                }
                messages.append(message_data)
                
                print(f"\n✅ Message {idx + 1}/{len(leads_to_message)}:")
                print(f"   👤 To: {lead['author']}")
                print(f"   🎯 Priority: {lead['priority']} (Score: {lead['lead_score']})")
                print(f"   📝 Type: {template_type}")
                print(f"   🔗 Post: {lead['url']}")
                print("   ---")
                
                # Simulate rate limiting
                time.sleep(0.5)
            
            # Save messages to file
            messages_df = pd.DataFrame(messages)
            messages_df.to_csv('data/generated_messages.csv', index=False)
            print(f"\n💾 Saved {len(messages)} messages to data/generated_messages.csv")
            
            return messages
            
        except FileNotFoundError:
            print("❌ No analyzed leads found. Run 'python run.py' first!")
            return []
        except Exception as e:
            print(f"❌ Error: {e}")
            return []

def main():
    print("🚀 Starting Auto-Responder...")
    responder = AutoResponder()
    messages = responder.send_messages()
    
    if messages:
        print(f"\n🎉 SUCCESS! Generated {len(messages)} personalized messages")
        print("💡 Next: Review messages in data/generated_messages.csv")
    else:
        print("❌ No messages generated. Check if you have high/medium priority leads.")

if __name__ == "__main__":
    main()