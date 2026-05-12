# 🏔️ Nepal Tourism RAG Guide

An intelligent AI-powered travel guide for Nepal using Retrieval-Augmented Generation (RAG). Get personalized travel recommendations, itineraries, and expert advice for exploring Nepal.

![Status](https://img.shields.io/badge/status-active-success)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## ✨ Features

- 🤖 **AI-Powered Chat** - Natural language conversations about Nepal travel
- 🗺️ **Smart Itinerary Generation** - Personalized day-by-day travel plans
- 🎯 **Preference-Based Recommendations** - Tailored suggestions based on your interests
- 📊 **Multi-Stage RAG Pipeline** - Advanced retrieval and generation system
- 🔍 **Semantic Search** - Find relevant information from comprehensive knowledge base
- 💬 **Conversational Interface** - User-friendly Streamlit frontend
- 📱 **Responsive Design** - Works on desktop and mobile browsers

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Virtual environment (recommended)
- Groq API key (for LLM functionality)

### One-Command Setup & Start

```bash
./start.sh
```

That's it! The script will:

1. ✅ Check Python version
2. ✅ Install dependencies (if needed)
3. ✅ Run data pipeline (if needed)
4. ✅ Start API server (http://localhost:8000)
5. ✅ Start frontend (http://localhost:8501)

### Access the Application

- **Frontend**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/api/v1/health

## 📋 Manual Setup (Alternative)

If you prefer to set up manually:

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd nepal-tourism-rag-guide
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```env
# API Keys
OPENAI_API_KEY=your_groq_api_key_here

# Database Configuration
CHROMA_PERSIST_DIR=./data/chroma_db
DATABASE_URL=sqlite:///data/tourism.db

# Application Settings
LOG_LEVEL=INFO
DEBUG=False
HOST=0.0.0.0
PORT=8000
```

### 5. Run Data Pipeline (First Time Only)

```bash
python src/data_pipeline/scraper.py
```

### 6. Start the Application

**Option A: Using the startup script**

```bash
./start.sh
```

**Option B: Manual start (two terminals)**

Terminal 1 - Backend:

```bash
source venv/bin/activate
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

Terminal 2 - Frontend:

```bash
source venv/bin/activate
cd src/frontend
streamlit run app.py
```

## 🎯 Usage Guide

### Using the Chat Interface

1. Open http://localhost:8501 in your browser
2. (Optional) Set your preferences in the sidebar:
   - Trip Duration
   - Interests (Trekking, Cultural, Adventure, etc.)
   - Budget Range
   - Travel Season
   - Fitness Level
   - Group Type
3. Start chatting! Try questions like:
   - "Plan a 10-day trek in Annapurna"
   - "What's the best time to visit Nepal?"
   - "Recommend budget-friendly cultural tours in Kathmandu"
   - "I want to see Mount Everest, what are my options?"

### Generating Itineraries

1. Click the **"🗺️ Itinerary Builder"** tab
2. Select:
   - Start date
   - Trip duration
   - Trip focus (Trekking, Cultural, Mixed, etc.)
3. Click **"✨ Generate Smart Itinerary"**
4. Review your personalized day-by-day plan

### Using the API Directly

```bash
# Health Check
curl http://localhost:8000/api/v1/health

# Chat
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to trek in Nepal for 10 days",
    "preferences": {
      "budget": "mid-range",
      "fitness": "moderate"
    }
  }'

# Generate Itinerary
curl -X POST http://localhost:8000/api/v1/generate-itinerary \
  -H "Content-Type: application/json" \
  -d '{
    "start_date": "2026-03-15",
    "duration": "10 days",
    "focus": "trekking",
    "preferences": {
      "budget": "mid-range"
    }
  }'
```

## 📁 Project Structure

```
nepal-tourism-rag-guide/
├── src/
│   ├── api/
│   │   ├── main.py              # FastAPI application
│   │   ├── routes.py            # API endpoints
│   │   └── models.py            # Pydantic models
│   ├── rag_core/
│   │   ├── retriever.py         # Multi-stage retriever
│   │   ├── generator.py         # LLM response generator
│   │   └── query_analyzer.py    # Query analysis
│   ├── data_pipeline/
│   │   └── scraper.py           # Web scraper
│   ├── vector_db/
│   │   └── database_manager.py  # Vector DB management
│   ├── utils/
│   │   ├── config.py            # Configuration
│   │   └── logger.py            # Logging utility
│   └── frontend/
│       ├── app.py               # Streamlit frontend
│       └── .streamlit/
│           └── secrets.toml     # Streamlit secrets
├── data/
│   ├── chroma_db/               # Vector database
│   └── nepal_tourism_scraped.json
├── .env                         # Environment variables
├── requirements.txt             # Python dependencies
├── start.sh                     # Startup script
└── README.md                    # This file
```

## 🛠️ Technology Stack

### Backend

- **FastAPI** - Modern web framework for building APIs
- **Groq** - LLM API (Mixtral-8x7b model)
- **ChromaDB** - Vector database for semantic search
- **Sentence Transformers** - Embedding generation
- **Uvicorn** - ASGI server

### Frontend

- **Streamlit** - Interactive web application framework
- **Plotly** - Interactive visualizations
- **Pandas** - Data manipulation

### Data Pipeline

- **BeautifulSoup4** - Web scraping
- **Requests** - HTTP library

## 🔧 Configuration

### API Keys

You need a Groq API key to use the LLM functionality:

1. Get your API key from https://console.groq.com
2. Add it to `.env`:
   ```
   OPENAI_API_KEY=your_groq_api_key_here
   ```
3. Also add it to `src/frontend/.streamlit/secrets.toml`:
   ```toml
   OPENAI_API_KEY="your_groq_api_key_here"
   ```

### Customization

#### Change LLM Model

Edit `src/rag_core/generator.py`:

```python
def __init__(self, api_key: Optional[str] = None, model: str = "mixtral-8x7b-32768"):
    # Change model here
    self.model = "llama2-70b-4096"  # or other Groq models
```

#### Adjust Retrieval Settings

Edit `src/rag_core/retriever.py`:

```python
# Change number of results
results = retriever.multi_stage_retrieval(
    query=query,
    preferences=preferences,
    n_results=10  # Adjust this
)
```

#### Modify Frontend Theme

Edit `src/frontend/app.py` CSS section (lines 23-64)

## 🧪 Testing

### Test API Health

```bash
curl http://localhost:8000/api/v1/health
```

Expected response:

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "components": {
    "vector_database": "healthy",
    "embedding_model": "healthy",
    "llm_service": "healthy"
  }
}
```

### Test Chat Endpoint

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, I want to visit Nepal"}'
```

### Run Unit Tests (if available)

```bash
pytest tests/
```

## 🐛 Troubleshooting

### Port Already in Use

If you get "Address already in use" errors:

```bash
# Kill processes on port 8000
lsof -ti:8000 | xargs kill -9

# Kill processes on port 8501
lsof -ti:8501 | xargs kill -9
```

### Module Not Found Errors

Make sure virtual environment is activated:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### ChromaDB Errors

Delete and recreate the database:

```bash
rm -rf data/chroma_db
python src/data_pipeline/scraper.py
```

### API Key Issues

Verify your Groq API key is set:

```bash
grep OPENAI_API_KEY .env
```

For more detailed troubleshooting, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

## 📚 API Documentation

Once the server is running, visit:

- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Available Endpoints

| Endpoint                     | Method | Description         |
| ---------------------------- | ------ | ------------------- |
| `/api/v1/health`             | GET    | Health check        |
| `/api/v1/chat`               | POST   | Chat with AI guide  |
| `/api/v1/generate-itinerary` | POST   | Generate itinerary  |
| `/api/v1/search`             | POST   | Search tourism info |
| `/api/v1/destinations`       | GET    | Get destinations    |
| `/api/v1/treks/{region}`     | GET    | Get treks by region |

## 🚦 Development

### Running in Development Mode

The startup script automatically runs in development mode with hot-reload enabled.

### Adding New Features

1. **New API Endpoint**: Add to `src/api/routes.py`
2. **New Frontend Component**: Edit `src/frontend/app.py`
3. **New Data Source**: Update `src/data_pipeline/scraper.py`
4. **New Preference**: Update `src/rag_core/query_analyzer.py`

### Code Style

This project follows PEP 8 style guidelines:

```bash
# Format code
black src/

# Check style
flake8 src/
```

## 📊 Performance

- **Average Response Time**: < 2 seconds
- **Concurrent Users**: Supports multiple simultaneous users
- **Vector DB Size**: ~100MB for 30+ pages
- **Memory Usage**: ~500MB (with embeddings loaded)

## 🔐 Security

- API keys stored in environment variables
- CORS configured for localhost (update for production)
- No sensitive data logged
- Rate limiting recommended for production

## 🚀 Deployment

### Docker (Recommended for Production)

```dockerfile
# Coming soon
```

### Cloud Deployment

The application can be deployed to:

- **Heroku** - Web dyno + worker dyno
- **AWS** - EC2 or ECS
- **Google Cloud** - Cloud Run
- **DigitalOcean** - App Platform

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Nepal Tourism Board** - For tourism information
- **Groq** - For LLM API access
- **Streamlit** - For the amazing frontend framework
- **ChromaDB** - For vector database capabilities

## 📞 Support

For issues, questions, or suggestions:

- **GitHub Issues**: [Create an issue](https://github.com/your-repo/issues)
- **Email**: support@nepaltourismguide.dev
- **Documentation**: See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) and [SUCCESS_REPORT.md](SUCCESS_REPORT.md)

## 🗺️ Roadmap

- [ ] Multi-language support (Nepali, Hindi, Chinese)
- [ ] Real-time weather integration
- [ ] Flight and hotel booking integration
- [ ] User authentication and saved itineraries
- [ ] Mobile app (React Native)
- [ ] Offline mode
- [ ] Voice interface
- [ ] AR features for landmarks

## 📈 Changelog

### Version 1.0.0 (2026-02-05)

- ✅ Initial release
- ✅ Chat functionality with Groq LLM
- ✅ Itinerary generation
- ✅ Multi-stage RAG pipeline
- ✅ Streamlit frontend
- ✅ Vector database integration

---

**Made with ❤️ for travelers exploring the beautiful country of Nepal** 🏔️🇳🇵

**Start your Nepal adventure today!** → `./start.sh`
