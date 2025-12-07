# 🔍 GitHub Issue AI Analyzer

Analyze GitHub issues using AI to automatically generate structured insights including summaries, type classification, priority scores, and suggested labels.

## 🎯 Overview

This full-stack application fetches GitHub issue details and sends them to a Large Language Model (LLM) to generate:

- **Issue Summary**: One-sentence problem statement
- **Issue Type**: Classification (bug, feature_request, documentation, question, other)
- **Priority Score**: 1-5 rating with justification
- **Suggested Labels**: 2-3 relevant GitHub labels
- **Potential Impact**: Description of user impact

## 🧩 Technology Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Streamlit |
| **Backend** | FastAPI (Python) |
| **LLM Integration** | Google Gemini (preferred) / OpenAI / HuggingFace |
| **Environment** | .env configuration |

## 📋 Prerequisites

- **Python 3.8+**
- **API Keys** (at least one):
  - Google Gemini: [Get API Key](https://ai.google.dev/)
  - OpenAI: [Get API Key](https://platform.openai.com/api-keys)
  - HuggingFace: [Get API Key](https://huggingface.co/settings/tokens)
- **GitHub Token** (optional but recommended): [Create Token](https://github.com/settings/tokens)
  - Required for higher rate limits
  - Scopes: `repo` (public/private access)

## ⚡ Quick Start (5 Minutes)

### Step 1: Clone & Setup

```bash
# Clone the repository (or extract the project folder)
cd github-issue-ai-analyzer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 2: Configure API Keys

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your API keys
# - At minimum, set GEMINI_API_KEY or OPENAI_API_KEY
# - Optionally set GITHUB_TOKEN for higher rate limits
```

**Example `.env` file:**
```env
GITHUB_TOKEN=ghp_your_github_token_here
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
HUGGINGFACE_API_KEY=your_huggingface_api_key_here
```

### Step 3: Install Dependencies

```bash
# Backend
cd backend
pip install -r requirements.txt
cd ..

# Frontend
cd frontend
pip install -r requirements.txt
cd ..
```

### Step 4: Run Backend

```bash
cd backend
python -m uvicorn main:app --reload
```

Backend will start at: `http://localhost:8000`

**Health check:** Visit `http://localhost:8000/health` in your browser

### Step 5: Run Frontend (in a new terminal)

```bash
cd frontend
streamlit run app.py
```

Frontend will open at: `http://localhost:8501`

## 📚 Usage

1. **Enter Repository URL**: `https://github.com/owner/repo` or `owner/repo`
2. **Enter Issue Number**: The numeric ID of the issue
3. **Click "Analyze Issue"**
4. **View Results**: Get structured JSON analysis

### Example

- **Repository**: `https://github.com/python/cpython`
- **Issue Number**: `12345`

## 🔌 API Reference

### Health Check

```bash
GET http://localhost:8000/health
```

Response:
```json
{
  "status": "ok",
  "message": "GitHub Issue AI Analyzer is running"
}
```

### Analyze Issue

```bash
POST http://localhost:8000/analyze
```

Request:
```json
{
  "repo_url": "https://github.com/owner/repo",
  "issue_number": 123
}
```

Response:
```json
{
  "summary": "User requests feature to improve performance in data processing",
  "type": "feature_request",
  "priority_score": "3 - Medium priority, affects user experience",
  "suggested_labels": ["enhancement", "performance", "backend"],
  "potential_impact": "Improves data processing speed by 20-30% for large datasets"
}
```

## 📁 Project Structure

```
github-issue-ai-analyzer/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── github_service.py       # GitHub API integration
│   ├── llm_service.py          # LLM provider integration
│   └── requirements.txt        # Backend dependencies
├── frontend/
│   ├── app.py                  # Streamlit UI
│   └── requirements.txt        # Frontend dependencies
├── .env.example               # Environment template
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🔧 Configuration Guide

### GitHub Token Setup

1. Go to [GitHub Settings → Personal Access Tokens](https://github.com/settings/tokens)
2. Click "Generate new token (classic)"
3. Select scope: `repo` (for accessing public/private repositories)
4. Copy the token and add to `.env`:
   ```
   GITHUB_TOKEN=ghp_your_token_here
   ```

### LLM Provider Setup

#### Google Gemini (Recommended)

1. Go to [Google AI Studio](https://ai.google.dev/)
2. Click "Get API Key"
3. Create API key and copy it
4. Add to `.env`:
   ```
   GEMINI_API_KEY=your_key_here
   ```

#### OpenAI

1. Go to [OpenAI API Keys](https://platform.openai.com/api-keys)
2. Create new secret key
3. Add to `.env`:
   ```
   OPENAI_API_KEY=your_key_here
   ```

#### HuggingFace

1. Go to [HuggingFace Tokens](https://huggingface.co/settings/tokens)
2. Create new token
3. Add to `.env`:
   ```
   HUGGINGFACE_API_KEY=your_token_here
   ```

**Priority**: The app tries Gemini first, then OpenAI, then HuggingFace. At least one must be configured.

## 🚀 Advanced Usage

### Running with Docker

```bash
# Build backend
docker build -t github-issue-analyzer-backend ./backend

# Build frontend
docker build -t github-issue-analyzer-frontend ./frontend

# Run backend
docker run -p 8000:8000 --env-file .env github-issue-analyzer-backend

# Run frontend (in another terminal)
docker run -p 8501:8501 --env-file .env github-issue-analyzer-frontend
```

### Custom LLM Prompt

Edit the `_create_analysis_prompt()` method in `backend/llm_service.py` to customize the analysis prompt and output format.

### Batch Analysis

Create a script to analyze multiple issues:

```python
import requests

repo_url = "https://github.com/owner/repo"
for issue_num in range(1, 100):
    response = requests.post(
        "http://localhost:8000/analyze",
        json={"repo_url": repo_url, "issue_number": issue_num}
    )
    print(f"Issue #{issue_num}: {response.json()}")
```

## 🐛 Troubleshooting

### Backend Connection Error
**Problem**: "Cannot connect to backend at http://localhost:8000"

**Solution**: 
```bash
cd backend
python -m uvicorn main:app --reload
```

### Invalid API Key
**Problem**: "No LLM API key found"

**Solution**: Ensure `.env` file has at least one of:
- `GEMINI_API_KEY`
- `OPENAI_API_KEY`
- `HUGGINGFACE_API_KEY`

### GitHub Issue Not Found
**Problem**: "Issue #123 not found in owner/repo"

**Solution**: 
- Verify repository URL format: `https://github.com/owner/repo`
- Verify issue number exists
- Ensure GitHub repository is accessible

### Rate Limiting
**Problem**: "429 Too Many Requests"

**Solution**: Set `GITHUB_TOKEN` in `.env` for higher rate limits (60 → 5000 requests/hour)

## 📊 Response Example

```json
{
  "summary": "Users report memory leaks when processing large CSV files",
  "type": "bug",
  "priority_score": "5 - Critical production issue affecting data pipelines",
  "suggested_labels": ["bug", "memory-leak", "critical"],
  "potential_impact": "Data processing pipeline fails after 2 hours, requiring restart and manual data recovery"
}
```

## 🔒 Security Notes

- Never commit `.env` file with real API keys
- Use environment-specific tokens with minimal required scopes
- Rotate API keys periodically
- Use strong GitHub tokens with expiration dates

## 📝 Output Format Specification

The AI always returns JSON with these fields:

| Field | Type | Example |
|-------|------|---------|
| `summary` | string | "User requests ability to export data in CSV format" |
| `type` | string | "feature_request", "bug", "documentation", "question", "other" |
| `priority_score` | string | "4 - High priority, frequently requested feature" |
| `suggested_labels` | array | ["enhancement", "csv-export", "backend"] |
| `potential_impact` | string | "Would improve usability for data analysts" |

## 🤝 Contributing

To extend this project:

1. **Add new LLM providers**: Edit `llm_service.py`
2. **Customize analysis**: Modify `_create_analysis_prompt()` 
3. **Improve UI**: Update `frontend/app.py`

## 📄 License

MIT License - feel free to use this project for any purpose

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section above
2. Verify all API keys are set correctly
3. Ensure backend is running: `http://localhost:8000/health`
4. Review backend logs for detailed errors

---

**Made with ❤️ for GitHub developers**
