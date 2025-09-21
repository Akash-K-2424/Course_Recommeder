# 🎓 AI-Powered Personalized Learning Path Recommender

An intelligent system that recommends personalized step-by-step course paths based on learner skills and career goals. Built with Python, Streamlit, and scikit-learn.

## 🚀 Features

- **Personalized Recommendations**: Content-based and collaborative filtering
- **Learning Path Generation**: Step-by-step progression from beginner to advanced
- **Skill Gap Analysis**: Identifies missing skills for target roles
- **Multiple Data Sources**: CSV, Kaggle datasets, and web scraping
- **Interactive Frontend**: Beautiful Streamlit interface
- **Graph-based Skills**: Prerequisite-aware skill relationships
- **Multiple Run Modes**: Demo, interactive, and Streamlit web app

## 📁 Project Structure

```
Recommeder/
├── data/
│   ├── processed/          # Processed datasets
│   └── raw/               # Raw data files
│       └── sample_courses.csv  # Sample course data
├── frontend/
│   ├── app.py             # Full Streamlit app (with auth)
│   └── simple_app.py      # Simplified app (no auth)
├── src/
│   ├── models/            # Data models
│   │   ├── course.py      # Course entity
│   │   ├── user.py        # User profile
│   │   ├── recommendation.py  # Recommendation models
│   │   └── skill.py       # Skill graph models
│   ├── services/          # Core services
│   │   ├── recommendation_engine.py  # Main recommendation engine
│   │   ├── content_based_filtering.py  # TF-IDF based recommendations
│   │   ├── collaborative_filtering.py  # User-based recommendations
│   │   ├── skill_graph_service.py     # Skill relationship management
│   │   ├── csv_loader.py  # CSV data loader
│   │   └── kaggle_loader.py  # Kaggle dataset loader
│   ├── scrapers/          # Web scrapers
│   └── utils/             # Utility functions
├── tests/                 # Test files
├── main.py               # Main entry point with multiple modes
├── setup.py              # Automated setup script
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Automated Setup (Recommended)

1. **Navigate to the project directory:**
   ```bash
   cd /Users/akashkotha/Desktop/projects/Recommeder
   ```

2. **Run the automated setup:**
   ```bash
   python setup.py
   ```

   This will:
   - Check Python version compatibility
   - Install all required packages
   - Verify data files
   - Run basic tests
   - Create sample environment file

### Manual Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run tests to verify installation:**
   ```bash
   python test_core.py
   python test_end_to_end.py
   ```

### Virtual Environment (Optional)

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run setup
python setup.py
```

## ⚡ Quick Start

Want to see it in action immediately? Run this:

```bash
# 1. Setup (one-time)
python setup.py

# 2. Run demo
python main.py --mode demo

# 3. Launch web app
streamlit run frontend/simple_app.py
```

## 🧪 Testing

### Run Core Functionality Tests
```bash
python test_core.py
```

### Run End-to-End Tests
```bash
python test_end_to_end.py
```

### Expected Output
```
✅ All core functionality tests passed!
✅ All end-to-end tests passed!
🚀 The Learning Path Recommender is ready to use!
```

## 🎯 How to Use

### Option 1: Demo Mode (Quick Start)
```bash
python main.py --mode demo
```
This runs a pre-configured demo with sample data and shows the full functionality.

### Option 2: Interactive Mode (Command Line)
```bash
python main.py --mode interactive
```
This prompts you to enter your profile information interactively and generates recommendations.

### Option 3: Streamlit Web App (Recommended)
```bash
streamlit run frontend/simple_app.py
```
This launches a beautiful web interface where you can:
- Fill in your profile information
- Search for courses
- Get personalized recommendations
- View your learning path
- Analyze skill gaps

### Option 4: Full App with Authentication
```bash
streamlit run frontend/app.py
```
This runs the complete app with user authentication and database features.

### Profile Information
- **User ID**: Auto-generated or custom
- **Career Goal**: Choose from data_scientist, ml_engineer, backend_developer, data_analyst
- **Current Skills**: Comma-separated list (e.g., "python, statistics")
- **Experience Level**: beginner, intermediate, or advanced
- **Learning Goals**: What you want to learn (e.g., "machine learning, deep learning")
- **Preferred Platforms**: Choose from Coursera, Udemy, NPTEL, edX

### Getting Recommendations
1. Enter a search query (e.g., "machine learning")
2. Click "🚀 Generate Recommendations"
3. View personalized course recommendations
4. See your learning path with step-by-step progression
5. Analyze skill gaps for your target role

## 🔧 Configuration

### Environment Variables (Optional)
Create a `.env` file for database configuration:
```bash
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=recommender
AUTH_JWT_SECRET=your-secret-key
```

### Data Sources
The system supports multiple data sources in order of preference:
1. **Kaggle Datasets** (if configured)
2. **CSV Files** (sample data included)
3. **MongoDB Database** (if configured)
4. **Web Scraping** (Class Central)

## 📊 Sample Data

The system includes sample course data in `data/raw/sample_courses.csv` with:
- 10 sample courses from various platforms
- Course metadata (title, description, rating, price, etc.)
- Skills extraction from course content
- Platform and difficulty classification

## 🧠 Recommendation Engine

### Content-Based Filtering
- Uses TF-IDF vectorization on course descriptions
- Matches user skills and goals with course content
- Provides similarity scores and explanations

### Collaborative Filtering
- Analyzes course co-occurrence patterns
- Recommends courses based on similar learners
- Uses item-based collaborative filtering

### Graph-Based Skills
- Models skill prerequisites and relationships
- Generates learning paths respecting dependencies
- Identifies skill gaps for target roles

## 🚀 Deployment

### Local Development
```bash
streamlit run frontend/simple_app.py --server.port 8501
```

### Docker (Optional)
```bash
# Build image
docker build -t learning-path-recommender .

# Run container
docker run -p 8501:8501 learning-path-recommender
```

## 🔍 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure you're in the project root directory
2. **No Courses Found**: Check if `data/raw/sample_courses.csv` exists
3. **Streamlit Session State Errors**: Use `simple_app.py` instead of `app.py`
4. **Kaggle API Errors**: The system falls back to CSV data automatically

### Debug Mode
```bash
# Run with debug output
python -c "
import sys
sys.path.insert(0, '.')
exec(open('frontend/simple_app.py').read())
"
```

## 📈 Performance

- **Recommendation Generation**: < 0.001 seconds for 10 courses
- **Learning Path Generation**: < 0.001 seconds
- **Memory Usage**: ~50MB for typical usage
- **Scalability**: Tested with 100+ courses

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Machine learning powered by [scikit-learn](https://scikit-learn.org/)
- Graph algorithms using [NetworkX](https://networkx.org/)
- Data processing with [pandas](https://pandas.pydata.org/)

---

**🎉 Ready to start your personalized learning journey!**
