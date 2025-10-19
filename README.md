# 🚀 Autonomous Growth Oracle

An AI-powered system that autonomously finds, analyzes, and prioritizes potential customers using advanced NLP and machine learning.

## 🌟 Features

- **Smart Lead Mining**: Discovers people discussing problems on Reddit
- **AI-Powered Analysis**: Uses transformer models for sentiment and intent analysis  
- **Priority Scoring**: Classifies leads by urgency and conversion potential
- **Live Dashboard**: Real-time business intelligence with interactive visuals
- **Auto-Responder**: Generates personalized outreach messages
- **Export Tools**: Download filtered leads for sales teams

## 🛠️ Tech Stack

- **Python** + **Transformers** (Hugging Face)
- **Streamlit** Dashboard + **Plotly** Visualizations
- **Pandas** + **Requests** for data processing
- **Custom AI Algorithms** for lead scoring

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full pipeline
python run.py

# 3. Launch dashboard (new terminal)
streamlit run src/visualization/dashboard.py

# 4. Generate messages (optional)
python src/ai_analysis/auto_responder.py