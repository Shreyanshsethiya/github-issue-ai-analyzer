"""
FastAPI backend for GitHub Issue AI Analyzer
Handles API endpoint for analyzing GitHub issues using LLM services
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import logging
from typing import Optional

from github_service import GitHubService
from llm_service import LLMService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="GitHub Issue AI Analyzer",
    description="Analyzes GitHub issues using AI",
    version="1.0.0"
)

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
github_service = GitHubService()
llm_service = LLMService()


# Request and Response models
class AnalyzeRequest(BaseModel):
    """Request model for issue analysis"""
    repo_url: str = Field(..., description="GitHub repository URL (e.g., https://github.com/owner/repo)")
    issue_number: int = Field(..., description="GitHub issue number")


class AnalysisResult(BaseModel):
    """Response model for issue analysis"""
    summary: str = Field(..., description="One-sentence summary of the issue")
    type: str = Field(..., description="Type of issue: bug, feature_request, documentation, question, other")
    priority_score: str = Field(..., description="Priority score (1-5) with justification")
    suggested_labels: list = Field(..., description="Relevant GitHub labels")
    potential_impact: str = Field(..., description="Brief description of user impact")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "message": "GitHub Issue AI Analyzer is running"}


@app.post("/analyze", response_model=AnalysisResult)
async def analyze_issue(request: AnalyzeRequest):
    """
    Analyze a GitHub issue using AI.
    
    Args:
        request: AnalyzeRequest containing repo_url and issue_number
        
    Returns:
        AnalysisResult with AI-generated analysis
        
    Raises:
        HTTPException: For invalid inputs or API failures
    """
    try:
        logger.info(f"Processing analysis request for {request.repo_url}#{request.issue_number}")
        
        # Parse repository URL
        owner, repo = github_service.parse_repo_url(request.repo_url)
        logger.info(f"Parsed repo: owner={owner}, repo={repo}")
        
        # Fetch issue details from GitHub
        issue_data = github_service.fetch_issue(owner, repo, request.issue_number)
        logger.info(f"Successfully fetched issue #{request.issue_number}")
        
        # Concatenate issue content
        issue_content = github_service.concatenate_issue_content(issue_data)
        logger.info(f"Concatenated issue content ({len(issue_content)} characters)")
        
        # Send to LLM for analysis
        analysis = llm_service.analyze_issue(issue_content)
        logger.info("Successfully received AI analysis")
        
        return AnalysisResult(**analysis)
        
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
