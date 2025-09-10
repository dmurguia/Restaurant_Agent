# 9/3

Updates


# 🍽️ Restaurant Agent AI

An intelligent restaurant management system that helps users find reservations, view menus, and get restaurant information through an AI-powered chat interface.

## 🚀 Features

- **AI Chat Interface**: Natural language conversation with restaurant recommendations
- **Reservation Search**: Search across multiple booking platforms (OpenTable, Resy, Yelp)
- **Menu Management**: View and compare restaurant menus in standardized format
- **Restaurant Information**: Enriched data from multiple sources (Eater, Yelp, Google)
- **Call Integration**: AI-assisted restaurant calling capabilities
- **Modern Web Interface**: Beautiful Streamlit-based frontend

## 🏗️ Architecture

```
Restaurant_Agent/
├── app/
│   ├── frontend/          # Streamlit web interface
│   ├── integrations/      # Third-party API integrations
│   ├── models/           # Database models
│   ├── services/         # Business logic services
│   └── main.py          # FastAPI backend server
├── config.env.example    # Environment configuration template
├── requirements.txt      # Python dependencies
└── README.md           # This file
```

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- pip package manager

### Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd Restaurant_Agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp config.env.example config.env
   # Edit config.env with your API keys
   ```

4. **Set up environment variables**
   ```bash
   # Required for OpenAI integration (optional)
   OPENAI_API_KEY=your_openai_api_key_here
   
   # Database configuration
   DATABASE_URL=sqlite:///restaurant_agent.db
   ```

## 🚀 Running the Application

### Option 1: Quick Start (Recommended)

Use the provided startup scripts:

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
./start.sh
```

### Option 2: Manual Start

1. **Start the backend server**
   ```bash
   python run.py
   ```
   Backend will be available at: http://localhost:8000

2. **Start the frontend (in a new terminal)**
   ```bash
   python start_frontend.py
   ```
   Frontend will be available at: http://localhost:8501

## 📖 Usage

### Web Interface

1. Open your browser to `http://localhost:8501`
2. Use the sidebar for quick actions:
   - **Quick Reservation Search**: Find available tables
   - **Quick Menu Lookup**: View restaurant menus
   - **Restaurant Information**: Get detailed restaurant info

3. Chat with the AI agent in the main area:
   - Ask for restaurant recommendations
   - Request menu comparisons
   - Book reservations
   - Get restaurant information

### Available Restaurants (Demo Data)

- **Bella Italia**: Italian cuisine, Downtown
- **Caesars**: American cuisine, Midtown  
- **Trattoria Roma**: Italian cuisine, Midtown
- **Pasta Palace**: Upscale Italian, Uptown
- **Steak House**: American steakhouse, Downtown
- **Sushi Bar**: Japanese cuisine, Midtown

### API Endpoints

The backend provides RESTful APIs:

- `GET /health` - Health check
- `POST /chat` - Chat with AI agent
- `GET /reservations/search` - Search reservations
- `POST /reservations/book` - Book reservation
- `GET /menus/{restaurant}` - Get restaurant menu
- `GET /menus/compare` - Compare menus
- `POST /enrich` - Enrich restaurant data
- `POST /call` - Make restaurant call

## 🔧 Configuration

### Environment Variables

Create a `config.env` file based on `config.env.example`:

```env
# OpenAI Configuration (Optional)
OPENAI_API_KEY=your_openai_api_key_here

# Database Configuration
DATABASE_URL=sqlite:///restaurant_agent.db

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# Integration API Keys (for production)
OPENTABLE_API_KEY=your_opentable_key
RESY_API_KEY=your_resy_key
YELP_API_KEY=your_yelp_key
```

### Adding New Restaurants

To add new restaurants to the demo data, edit `app/services/menu_service.py`:

```python
self.mock_menus = {
    "Your Restaurant": {
        "appetizers": [
            {"name": "Dish Name", "description": "Description", "price": "$12"}
        ],
        "main_courses": [...],
        "desserts": [...]
    }
}
```

## 🧪 Testing

### Backend Testing

```bash
# Test API endpoints
curl http://localhost:8000/health

# Test chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "test"}'
```

### Frontend Testing

1. Start both backend and frontend
2. Navigate to http://localhost:8501
3. Test the chat interface and sidebar features

## 🐛 Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   # Kill processes on ports 8000 and 8501
   lsof -ti:8000 | xargs kill -9
   lsof -ti:8501 | xargs kill -9
   ```

2. **Module not found errors**
   ```bash
   # Reinstall dependencies
   pip install -r requirements.txt
   ```

3. **Database errors**
   ```bash
   # Remove and recreate database
   rm restaurant_agent.db
   python run.py
   ```

### Debug Mode

Enable debug mode in `config.env`:
```env
DEBUG=True
```

## 📁 Project Structure

```
app/
├── frontend/
│   └── streamlit_app.py      # Main web interface
├── integrations/
│   ├── opentable.py          # OpenTable API integration
│   ├── resy.py              # Resy API integration
│   └── yelp.py              # Yelp API integration
├── models/
│   └── database.py          # Database models and setup
├── services/
│   ├── agent_service.py     # AI agent logic
│   ├── call_service.py      # Phone call integration
│   ├── enrichment_service.py # Restaurant data enrichment
│   ├── menu_service.py      # Menu management
│   └── reservation_service.py # Reservation handling
└── main.py                  # FastAPI application
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 Recent Changes

### v1.0.0 (Current)
- ✅ Fixed infinite loop issue in frontend
- ✅ Added "Caesars" restaurant to demo data
- ✅ Improved menu display functionality
- ✅ Enhanced error handling and user feedback
- ✅ Added comprehensive documentation

### Known Issues Fixed
- **Infinite Loop**: Resolved Streamlit app looping issue with improved state management
- **Menu Display**: Fixed menu not showing when retrieved from sidebar
- **Error Handling**: Added better error messages for unknown restaurants

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the GitHub repository
- Check the troubleshooting section above
- Review the API documentation at http://localhost:8000/docs (when running)

## 🔮 Roadmap

- [ ] Real restaurant API integrations
- [ ] User authentication and profiles
- [ ] Mobile app version
- [ ] Advanced AI features
- [ ] Payment processing
- [ ] Restaurant owner dashboard
