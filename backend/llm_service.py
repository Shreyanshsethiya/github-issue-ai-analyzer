"""
LLM Service
Handles integration with multiple LLM providers (Gemini, OpenAI, HuggingFace)
"""

import os
import json
import requests
import logging
from typing import Dict, Any
import re

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with LLM APIs"""
    
    def __init__(self):
        """Initialize LLM service with API credentials from environment"""
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.huggingface_api_key = os.getenv("HUGGINGFACE_API_KEY")
    
    def analyze_issue(self, issue_content: str) -> Dict[str, Any]:
        """
        Analyze issue content using available LLM service.
        
        Args:
            issue_content: Concatenated issue content (title + body + comments)
            
        Returns:
            Dictionary with analysis results
            
        Raises:
            ValueError: If no LLM service is available or analysis fails
        """
        # Try providers in order of preference: Gemini > OpenAI > HuggingFace
        if self.gemini_api_key:
            logger.info("Using Google Gemini for analysis")
            return self._analyze_with_gemini(issue_content)
        elif self.openai_api_key:
            logger.info("Using OpenAI for analysis")
            return self._analyze_with_openai(issue_content)
        elif self.huggingface_api_key:
            logger.info("Using HuggingFace for analysis")
            return self._analyze_with_huggingface(issue_content)
        else:
            raise ValueError(
                "No LLM API key found. Set GEMINI_API_KEY, OPENAI_API_KEY, or HUGGINGFACE_API_KEY in .env"
            )
    
    def _analyze_with_gemini(self, issue_content: str) -> Dict[str, Any]:
        """Analyze using Google Gemini API"""
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
            
            prompt = self._create_analysis_prompt(issue_content)
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 1024,
                }
            }
            
            response = requests.post(
                url,
                json=payload,
                params={"key": self.gemini_api_key},
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            response_text = result['candidates'][0]['content']['parts'][0]['text']
            
            return self._parse_json_response(response_text)
            
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise ValueError(f"Failed to analyze with Gemini: {str(e)}")
    
    def _analyze_with_openai(self, issue_content: str) -> Dict[str, Any]:
        """Analyze using OpenAI API"""
        try:
            url = "https://api.openai.com/v1/chat/completions"
            
            prompt = self._create_analysis_prompt(issue_content)
            
            headers = {
                "Authorization": f"Bearer {self.openai_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a GitHub issue analyzer. Respond ONLY with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 1024
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            response_text = result['choices'][0]['message']['content']
            
            return self._parse_json_response(response_text)
            
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise ValueError(f"Failed to analyze with OpenAI: {str(e)}")
    
    def _analyze_with_huggingface(self, issue_content: str) -> Dict[str, Any]:
        """Analyze using HuggingFace API"""
        try:
            url = "https://api-inference.huggingface.co/models/meta-llama/Llama-2-7b-chat-hf"
            
            prompt = self._create_analysis_prompt(issue_content)
            
            headers = {
                "Authorization": f"Bearer {self.huggingface_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 1024,
                    "temperature": 0.7,
                    "do_sample": True
                }
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            response_text = result[0]['generated_text'] if isinstance(result, list) else result.get('generated_text', '')
            
            return self._parse_json_response(response_text)
            
        except Exception as e:
            logger.error(f"HuggingFace API error: {str(e)}")
            raise ValueError(f"Failed to analyze with HuggingFace: {str(e)}")
    
    def _create_analysis_prompt(self, issue_content: str) -> str:
        """
        Create a structured prompt for LLM to analyze GitHub issue.
        
        Args:
            issue_content: The issue content to analyze
            
        Returns:
            Prompt string
        """
        return f"""Analyze the following GitHub issue and respond ONLY with a valid JSON object (no markdown, no extra text) matching this exact format:
{{
  "summary": "A one-sentence summary of the user's problem or request.",
  "type": "bug|feature_request|documentation|question|other",
  "priority_score": "1-5 with a short justification (e.g., '4 - Critical user-facing bug affecting production')",
  "suggested_labels": ["label1", "label2", "label3"],
  "potential_impact": "A brief sentence describing user impact if it's a bug or feature request."
}}

GitHub Issue:
{issue_content}

Requirements:
- 'type' must be one of: bug, feature_request, documentation, question, other
- 'priority_score' must start with a number 1-5 followed by justification
- 'suggested_labels' should be an array of 2-3 relevant GitHub labels
- All fields must be strings except 'suggested_labels' which is an array
- Respond with ONLY the JSON object, no additional text"""
    
    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """
        Parse JSON response from LLM, handling potential formatting issues.
        
        Args:
            response_text: Raw response text from LLM
            
        Returns:
            Parsed JSON as dictionary
            
        Raises:
            ValueError: If JSON cannot be parsed
        """
        try:
            # Try direct JSON parsing first
            return json.loads(response_text)
        except json.JSONDecodeError:
            pass
        
        # Try to extract JSON from markdown code blocks
        json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', response_text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass
        
        # Try to find JSON object in the text
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass
        
        raise ValueError(f"Failed to parse JSON from LLM response: {response_text[:200]}")
