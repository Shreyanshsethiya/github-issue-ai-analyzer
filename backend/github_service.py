"""
GitHub Service
Handles all GitHub API interactions for fetching issue data
"""

import requests
import re
import os
from typing import Tuple, Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class GitHubService:
    """Service for interacting with GitHub API"""
    
    def __init__(self):
        """Initialize GitHub service with API token from environment"""
        self.github_token = os.getenv("GITHUB_TOKEN")
        self.base_url = "https://api.github.com"
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "Authorization": f"token {self.github_token}" if self.github_token else ""
        }
    
    def parse_repo_url(self, repo_url: str) -> Tuple[str, str]:
        """
        Parse GitHub repository URL to extract owner and repository name.
        
        Args:
            repo_url: GitHub URL (e.g., https://github.com/owner/repo)
            
        Returns:
            Tuple of (owner, repo)
            
        Raises:
            ValueError: If URL format is invalid
        """
        # Remove trailing slash and .git suffix if present
        repo_url = repo_url.rstrip('/').rstrip('.git')
        
        # Extract from various URL formats
        # Support: https://github.com/owner/repo or github.com/owner/repo or owner/repo
        patterns = [
            r'(?:https?://)?(?:www\.)?github\.com/([^/]+)/([^/]+)/?$',  # Full URL format
            r'^([^/]+)/([^/]+)$'  # Short format owner/repo
        ]
        
        for pattern in patterns:
            match = re.match(pattern, repo_url)
            if match:
                owner, repo = match.groups()
                if not owner or not repo:
                    raise ValueError("Repository URL must contain owner and repo name")
                return owner, repo
        
        raise ValueError(
            f"Invalid repository URL format: {repo_url}. "
            "Use https://github.com/owner/repo or owner/repo"
        )
    
    def fetch_issue(self, owner: str, repo: str, issue_number: int) -> Dict[str, Any]:
        """
        Fetch issue details from GitHub API.
        
        Args:
            owner: Repository owner
            repo: Repository name
            issue_number: Issue number
            
        Returns:
            Dictionary containing issue data
            
        Raises:
            ValueError: If issue not found or API fails
        """
        url = f"{self.base_url}/repos/{owner}/{repo}/issues/{issue_number}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                raise ValueError(
                    f"Issue #{issue_number} not found in {owner}/{repo}"
                )
            raise ValueError(f"GitHub API error: {e.response.status_code} - {e.response.text}")
        except requests.exceptions.RequestException as e:
            raise ValueError(f"Failed to fetch issue from GitHub: {str(e)}")
    
    def fetch_issue_comments(self, owner: str, repo: str, issue_number: int) -> List[Dict[str, Any]]:
        """
        Fetch all comments for an issue.
        
        Args:
            owner: Repository owner
            repo: Repository name
            issue_number: Issue number
            
        Returns:
            List of comment dictionaries
            
        Raises:
            ValueError: If API fails
        """
        url = f"{self.base_url}/repos/{owner}/{repo}/issues/{issue_number}/comments"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.warning(f"Failed to fetch comments: {str(e)}")
            return []
    
    def concatenate_issue_content(self, issue_data: Dict[str, Any]) -> str:
        """
        Concatenate issue title, body, and comments into a single content string.
        
        Args:
            issue_data: Issue data from GitHub API
            
        Returns:
            Concatenated issue content as string
        """
        content_parts = []
        
        # Add title
        if issue_data.get("title"):
            content_parts.append(f"Title: {issue_data['title']}")
        
        # Add body
        if issue_data.get("body"):
            content_parts.append(f"Description: {issue_data['body']}")
        
        # Fetch and add comments
        owner_repo = issue_data.get("repository_url", "").split("/repos/")[-1]
        if owner_repo and "/" in owner_repo:
            owner, repo = owner_repo.split("/")
            issue_number = issue_data.get("number")
            
            if issue_number:
                comments = self.fetch_issue_comments(owner, repo, issue_number)
                if comments:
                    comment_text = "\n\n".join([
                        f"Comment by {c.get('user', {}).get('login', 'unknown')}:\n{c.get('body', '')}"
                        for c in comments
                    ])
                    content_parts.append(f"Comments:\n{comment_text}")
        
        return "\n\n".join(content_parts)
