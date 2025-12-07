"""
Streamlit Frontend for GitHub Issue AI Analyzer
Provides user interface for analyzing GitHub issues
"""

import streamlit as st
import requests
import json
import re
from typing import Optional, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="GitHub Issue AI Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
        .main {
            padding: 2rem;
        }
        .stButton > button {
            width: 100%;
            height: 50px;
            font-size: 16px;
            font-weight: bold;
        }
        .success-box {
            background-color: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
            padding: 1rem;
            border-radius: 4px;
            margin-top: 1rem;
        }
        .error-box {
            background-color: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
            padding: 1rem;
            border-radius: 4px;
            margin-top: 1rem;
        }
        .analysis-result {
            background-color: #e7f3ff;
            border-left: 4px solid #2196F3;
            padding: 1.5rem;
            border-radius: 4px;
            margin-top: 1.5rem;
        }
    </style>
""", unsafe_allow_html=True)

# Backend configuration
BACKEND_URL = "http://localhost:8000"


def validate_inputs(repo_url: str, issue_number: str) -> tuple[bool, Optional[str], Optional[int]]:
    """
    Validate user inputs.
    
    Args:
        repo_url: GitHub repository URL
        issue_number: GitHub issue number
        
    Returns:
        Tuple of (is_valid, error_message, parsed_issue_number)
    """
    if not repo_url.strip():
        return False, "❌ Repository URL cannot be empty", None
    
    if not issue_number.strip():
        return False, "❌ Issue number cannot be empty", None
    
    try:
        issue_num = int(issue_number)
        if issue_num <= 0:
            return False, "❌ Issue number must be positive", None
        return True, None, issue_num
    except ValueError:
        return False, "❌ Issue number must be a valid integer", None


def check_backend_health() -> bool:
    """Check if backend is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


def analyze_issue(repo_url: str, issue_number: int) -> Optional[Dict[str, Any]]:
    """
    Call backend API to analyze issue.
    
    Args:
        repo_url: GitHub repository URL
        issue_number: GitHub issue number
        
    Returns:
        Analysis result dictionary or None if failed
    """
    try:
        payload = {
            "repo_url": repo_url.strip(),
            "issue_number": issue_number
        }
        
        with st.spinner("🔄 Analyzing issue... (fetching from GitHub & querying AI)"):
            response = requests.post(
                f"{BACKEND_URL}/analyze",
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            return response.json()
            
    except requests.exceptions.Timeout:
        st.error("⏱️ Request timed out. Please try again.")
        return None
    except requests.exceptions.HTTPError as e:
        try:
            error_detail = e.response.json().get("detail", str(e))
        except:
            error_detail = str(e)
        st.error(f"❌ Analysis failed: {error_detail}")
        return None
    except requests.exceptions.ConnectionError:
        st.error(f"❌ Cannot connect to backend at {BACKEND_URL}. Is the backend running?")
        return None
    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")
        return None


def display_analysis_result(result: Dict[str, Any]) -> None:
    """
    Display the analysis result in a formatted way.
    
    Args:
        result: Analysis result dictionary
    """
    st.markdown("### 📊 Analysis Result")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📝 Summary**")
        st.info(result.get("summary", "N/A"))
        
        st.markdown("**🏷️ Issue Type**")
        issue_type = result.get("type", "N/A").replace("_", " ").title()
        st.write(issue_type)
    
    with col2:
        st.markdown("**⚡ Priority Score**")
        priority = result.get("priority_score", "N/A")
        st.warning(priority)
        
        st.markdown("**💬 Potential Impact**")
        st.write(result.get("potential_impact", "N/A"))
    
    # Suggested labels
    st.markdown("**🏷️ Suggested Labels**")
    labels = result.get("suggested_labels", [])
    if labels:
        label_cols = st.columns(len(labels))
        for i, label in enumerate(labels):
            with label_cols[i]:
                st.code(label, language="text")
    else:
        st.write("No labels suggested")
    
    # Display raw JSON
    with st.expander("📋 View Raw JSON"):
        st.json(result)


def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown("# 🔍 GitHub Issue AI Analyzer")
    st.markdown("Analyze GitHub issues using AI to get structured insights")
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ℹ️ Instructions")
        st.markdown("""
        1. Enter a GitHub repository URL
        2. Provide an issue number
        3. Click "Analyze Issue"
        4. Get AI-powered analysis
        
        **Example:**
        - URL: `https://github.com/python/cpython`
        - Issue: `12345`
        """)
        
        st.markdown("---")
        st.markdown("### 🔧 Backend Status")
        
        if check_backend_health():
            st.success("✅ Backend is running")
        else:
            st.error("❌ Backend is not running")
            st.markdown("""
            Start the backend with:
            ```bash
            cd backend
            python -m uvicorn main:app --reload
            ```
            """)
    
    # Main content
    st.markdown("---")
    
    # Input fields
    col1, col2 = st.columns([3, 1])
    
    with col1:
        repo_url = st.text_input(
            "GitHub Repository URL",
            placeholder="https://github.com/owner/repo",
            help="Full GitHub URL or owner/repo format"
        )
    
    with col2:
        issue_number = st.text_input(
            "Issue Number",
            placeholder="123",
            help="The issue number to analyze"
        )
    
    # Analyze button
    if st.button("🚀 Analyze Issue", use_container_width=True):
        # Validate inputs
        is_valid, error_msg, parsed_issue_num = validate_inputs(repo_url, issue_number)
        
        if not is_valid:
            st.error(error_msg)
        else:
            # Check backend availability
            if not check_backend_health():
                st.error("❌ Backend is not available. Please start the backend first.")
                st.info(f"Start backend: `python -m uvicorn main:app --reload` in the `backend` directory")
            else:
                # Analyze issue
                result = analyze_issue(repo_url, parsed_issue_num)
                
                if result:
                    st.markdown('<div class="success-box">✅ Analysis completed successfully!</div>', 
                              unsafe_allow_html=True)
                    display_analysis_result(result)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 12px;">
    GitHub Issue AI Analyzer | Powered by FastAPI + Streamlit + Gemini/OpenAI
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
