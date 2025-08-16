# 📱 ScreenSage

**Your intelligent screenshot companion** - A powerful AI-driven application for searching through screenshot collections using natural language queries.

## Overview

ScreenSage combines OCR text extraction with AI-powered visual description generation to create a comprehensive screenshot search experience. Users can upload screenshots, automatically process them to extract both textual and visual content, then search through their collection using semantic and keyword-based queries.

## Features

- **Natural Language Search**: Query screenshots using everyday language like "error message about auth" or "screenshot with blue button"
- **AI Visual Analysis**: Leverages OpenAI GPT-4 Vision or Anthropic Claude Vision for intelligent image understanding
- **OCR Text Extraction**: Extracts all readable text from screenshots using Tesseract OCR
- **Hybrid Search**: Combines semantic embeddings with TF-IDF for comprehensive search results
- **Modern UI**: Glass-morphism design with seamless transitions and responsive layout
- **Confidence Scoring**: Color-coded confidence badges for search result reliability
- **Smart Thumbnails**: 6-column grid layout with click-to-expand functionality

## Tech Stack

### Backend
- **Python 3.11+**
- **Streamlit** - Web application framework
- **OpenAI GPT-4o / Anthropic Claude** - AI vision analysis
- **Tesseract OCR** - Text extraction from images
- **Sentence Transformers** - Semantic search embeddings
- **scikit-learn** - TF-IDF vectorization and similarity scoring

### Frontend
- **Streamlit Components** - Interactive web interface
- **Custom CSS** - Glass-morphism styling and animations
- **Responsive Design** - Mobile-friendly layout

## Installation

### Prerequisites
```bash
# System dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-eng

# macOS
brew install tesseract
```

### Python Setup
```bash
# Clone the repository
git clone <repository-url>
cd screensage

# Install dependencies
pip install -r pyproject.toml

# Or using uv (recommended)
uv pip install -r pyproject.toml
```

### Environment Configuration
Create a `.env` file with your API keys:
```bash
# Required: At least one AI provider
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

## Usage

### Running the Application
```bash
streamlit run final_app.py --server.port 5000
```

### Development Mode
```bash
# Install development dependencies
pip install streamlit

# Run with hot reload
streamlit run final_app.py --server.port 5000
```

## Architecture

### Core Components

#### 1. ImageProcessor (`complete_image_processor.py`)
Handles screenshot analysis and content extraction:
- OCR text extraction using pytesseract
- AI-powered visual description generation
- Image preprocessing and optimization
- Error handling and retry logic

#### 2. SearchEngine (`complete_search_engine.py`)
Manages search functionality:
- TF-IDF vectorization for keyword matching
- Semantic embedding generation using Sentence Transformers
- Hybrid scoring combining multiple search approaches
- Result ranking and confidence scoring

#### 3. Frontend Application (`final_app.py`)
Streamlit-based user interface:
- File upload and processing workflow
- Real-time search with dynamic results
- Responsive thumbnail grid with modal expansion
- Progress tracking and status updates

### Data Flow

1. **Upload**: Users drag-and-drop screenshot files
2. **Processing**: 
   - Extract text via OCR
   - Generate AI visual descriptions
   - Create search embeddings
   - Store processed data in JSON
3. **Search**:
   - Parse natural language query
   - Generate query embeddings
   - Calculate similarity scores
   - Rank and return top 5 results

## Configuration

### Streamlit Settings (`.streamlit/config.toml`)
```toml
[server]
headless = true
address = "0.0.0.0"
port = 5000

[theme]
base = "dark"
```

### AI Model Selection
The application automatically selects available AI providers:
1. OpenAI GPT-4o (preferred for vision analysis)
2. Anthropic Claude (fallback option)

### Search Configuration
- **Semantic Model**: `all-MiniLM-L6-v2` (384-dimensional embeddings)
- **TF-IDF Features**: Maximum 5000 features
- **Result Limit**: Top 5 matches per query
- **Confidence Threshold**: Scores above 0.3 for reliable results

