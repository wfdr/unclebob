# AI Comparison Aggregator Platform

A comprehensive, AI-driven platform that consolidates information from various comparison websites and independent providers across multiple industries.

## Features

### Multi-Industry Coverage
- Insurance (auto, home, health, life)
- Utilities (electricity, gas, water)
- Telecommunications
- Travel
- Financial Services
- Automotive
- Healthcare
- Property
- Education
- Shopping
- Events
- Job Search
- Digital Streaming Services
- Grocery Shopping
- Pet Supplies

### AI/ML Capabilities

#### 1. Data Collection & Processing
- **Web Scraping**: Automated data collection from comparison websites
- **API Integration**: Direct integration with provider APIs
- **Data Cleaning**: Automated data normalization and validation
- **Real-time Updates**: Continuous data refresh mechanisms

#### 2. Natural Language Processing (NLP)
- **Text Analysis**: spaCy and Transformers-based processing
- **Entity Extraction**: Identify products, brands, features
- **Sentiment Analysis**: Analyze product reviews and feedback
- **Categorization**: Zero-shot classification for dynamic categorization
- **Semantic Search**: Vector embeddings for intelligent search

#### 3. Recommender System
- **Collaborative Filtering**: User-based recommendations
- **Content-Based Filtering**: Product similarity matching
- **Hybrid Approach**: Combined recommendation strategy
- **Cold Start Handling**: Solutions for new users and products

#### 4. Price Prediction & Analytics
- **Time Series Forecasting**: Prophet-based price predictions
- **Trend Analysis**: Historical pattern recognition
- **Anomaly Detection**: Unusual price change identification
- **Market Insights**: Statistical analysis of pricing trends

#### 5. AI Chatbot
- **Conversational AI**: OpenAI GPT-powered assistance
- **Context-Aware**: Understands user preferences and history
- **Product Recommendations**: Intelligent product suggestions
- **Natural Language Queries**: Ask questions in plain English

#### 6. Reinforcement Learning
- **Online Learning**: Continuous model improvement
- **User Feedback Integration**: Learning from interactions
- **Q-Learning**: Action-value optimization
- **Experience Replay**: Efficient learning from past interactions

## Quick Start

### Railway Deployment (Recommended)

1. **Fork this repository**
2. **Go to Railway** (https://railway.app)
3. **Create new project from GitHub**
4. **Add PostgreSQL and Redis** services
5. **Set environment variables**:
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `SECRET_KEY`: Random secret (generate with: `python -c "import secrets; print(secrets.token_urlsafe(32))"`)
6. **Deploy** - Railway handles everything automatically!

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions.

### Local Development

```bash
# Clone repository
git clone <repository-url>
cd unclebob

# Start with Docker Compose
docker-compose up -d

# Or run individually:

# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm start
```

## Technology Stack

### Backend
- FastAPI, PostgreSQL, Redis, Celery
- spaCy, Transformers, Sentence-Transformers
- scikit-learn, TensorFlow, Prophet
- OpenAI GPT API
- BeautifulSoup, Scrapy, Selenium

### Frontend
- React 18 + TypeScript
- Tailwind CSS, React Query
- Recharts, Axios

### Infrastructure
- Railway (deployment)
- Docker (containerization)
- PostgreSQL (database)
- Redis (caching)

## API Documentation

Access interactive API docs at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Testing

```bash
# Backend tests
cd backend
pytest --cov=app tests/

# Frontend tests
cd frontend
npm test
```

## Project Structure

```
unclebob/
├── backend/              # Python FastAPI backend
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   ├── ml/          # AI/ML components
│   │   ├── models/      # Database models
│   │   ├── scrapers/    # Web scrapers
│   │   └── main.py      # Application entry
│   ├── tests/           # Test suite
│   └── requirements.txt
├── frontend/            # React TypeScript frontend
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
│   └── package.json
├── docker-compose.yml   # Local development
├── Dockerfile          # Production deployment
└── README.md

```

## Environment Variables

Required:
- `DATABASE_URL` - PostgreSQL connection
- `REDIS_URL` - Redis connection
- `OPENAI_API_KEY` - OpenAI API key
- `SECRET_KEY` - JWT secret

See `.env.example` for all options.

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

MIT License - see LICENSE file for details

## Support

- GitHub Issues: Bug reports and feature requests
- Documentation: See `/DEPLOYMENT.md`

---

Built with AI and modern web technologies
