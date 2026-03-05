"""
AI Intelligence Module - LLM-enhanced code analysis and suggestions.

Integrates with Claude, Ollama, and other LLMs for:
- Semantic compression
- Bug prediction
- Feature suggestions
- Code understanding
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

from .ast_parser import FunctionSignature, ClassSignature
from .pattern_scanner import Pattern


@dataclass
class AIConfig:
    """Configuration for AI integrations."""
    provider: str = "ollama"  # ollama, openrouter, claude
    model: str = "qwen2.5-coder:7b"  # Default model
    api_key: Optional[str] = None
    api_url: str = "http://localhost:11434"
    max_tokens: int = 4096
    temperature: float = 0.3
    timeout: int = 60


@dataclass
class CodeInsight:
    """AI-generated code insight."""
    insight_type: str  # bug, optimization, feature, explanation
    confidence: float  # 0-100%
    description: str
    location: str  # file:function
    suggestion: str
    code_example: Optional[str] = None
    references: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "insight_type": self.insight_type,
            "confidence": self.confidence,
            "description": self.description,
            "location": self.location,
            "suggestion": self.suggestion,
            "code_example": self.code_example,
            "references": self.references
        }


@dataclass
class SemanticSummary:
    """LLM-generated semantic summary."""
    original_tokens: int
    compressed_tokens: int
    compression_ratio: float
    summary: str
    key_concepts: List[str]
    dependencies: List[str]


class CodeIntelligence:
    """AI-powered code analysis and intelligence."""

    def __init__(self, config: AIConfig = None):
        self.config = config or AIConfig()
        self.cache: Dict[str, Any] = {}
        self._load_api_key()

    def _load_api_key(self):
        """Load API key from environment."""
        if self.config.provider == "claude":
            self.config.api_key = os.getenv("ANTHROPIC_API_KEY")
        elif self.config.provider == "openrouter":
            self.config.api_key = os.getenv("OPENROUTER_API_KEY")
        # Ollama doesn't need API key by default

    def _call_llm(self, prompt: str, system: str = None) -> str:
        """Call LLM API with retry logic."""
        cache_key = f"{self.config.provider}:{self.config.model}:{hash(prompt)}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        if self.config.provider == "ollama":
            response = self._call_ollama(prompt, system)
        elif self.config.provider == "openrouter":
            response = self._call_openrouter(prompt, system)
        elif self.config.provider == "claude":
            response = self._call_claude(prompt, system)
        else:
            raise ValueError(f"Unknown provider: {self.config.provider}")

        self.cache[cache_key] = response
        return response

    def _call_ollama(self, prompt: str, system: str = None) -> str:
        """Call Ollama API."""
        url = f"{self.config.api_url}/api/generate"
        payload = {
            "model": self.config.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.config.temperature,
                "num_predict": self.config.max_tokens
            }
        }
        if system:
            payload["system"] = system

        try:
            response = requests.post(url, json=payload, timeout=self.config.timeout)
            response.raise_for_status()
            return response.json().get("response", "")
        except requests.RequestException as e:
            return f"Error calling Ollama: {e}"

    def _call_openrouter(self, prompt: str, system: str = None) -> str:
        """Call OpenRouter API."""
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=self.config.timeout)
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
        except requests.RequestException as e:
            return f"Error calling OpenRouter: {e}"

    def _call_claude(self, prompt: str, system: str = None) -> str:
        """Call Anthropic Claude API."""
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }

        messages = [{"role": "user", "content": prompt}]
        payload = {
            "model": self.config.model,
            "max_tokens": self.config.max_tokens,
            "messages": messages
        }
        if system:
            payload["system"] = system

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=self.config.timeout)
            response.raise_for_status()
            return response.json()["content"][0]["text"]
        except requests.RequestException as e:
            return f"Error calling Claude: {e}"

    def generate_semantic_summary(
        self,
        code: str,
        shorthand: str,
        file_path: str
    ) -> SemanticSummary:
        """
        Generate AI-enhanced semantic summary.

        Args:
            code: Original code
            shorthand: Generated shorthand
            file_path: Path to file

        Returns:
            SemanticSummary with AI insights
        """
        prompt = f"""Analyze this Python code and provide a concise semantic summary:

File: {file_path}

Shorthand:
{shorthand}

Provide:
1. Key purpose (1 sentence)
2. Main concepts (3-5 bullet points)
3. Dependencies (imports and their purpose)
4. Complexity assessment (low/medium/high)
5. Potential issues or improvements

Format as JSON with keys: purpose, concepts, dependencies, complexity, issues"""

        response = self._call_llm(prompt, system="You are an expert code analyst. Respond in JSON format.")

        try:
            analysis = json.loads(response)
            concepts = analysis.get("concepts", [])
            deps = analysis.get("dependencies", [])

            return SemanticSummary(
                original_tokens=len(code) // 4,
                compressed_tokens=len(shorthand) // 4,
                compression_ratio=(1 - len(shorthand) / len(code)) * 100 if code else 0,
                summary=analysis.get("purpose", ""),
                key_concepts=concepts if isinstance(concepts, list) else [concepts],
                dependencies=deps if isinstance(deps, list) else [deps]
            )
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return SemanticSummary(
                original_tokens=len(code) // 4,
                compressed_tokens=len(shorthand) // 4,
                compression_ratio=(1 - len(shorthand) / len(code)) * 100 if code else 0,
                summary=response[:500],
                key_concepts=[],
                dependencies=[]
            )

    def predict_bugs(
        self,
        signatures: List[FunctionSignature],
        patterns: List[Pattern]
    ) -> List[CodeInsight]:
        """
        Predict potential bugs using AI analysis.

        Args:
            signatures: Function signatures
            patterns: Detected patterns

        Returns:
            List of CodeInsight with bug predictions
        """
        insights = []

        # Analyze high-duplication patterns
        high_dup_patterns = [p for p in patterns if p.frequency > 5]

        for pattern in high_dup_patterns[:5]:  # Top 5 patterns
            prompt = f"""Analyze this code pattern for potential bugs:

Pattern: {pattern.description}
Frequency: {pattern.frequency} occurrences
Similarity: {pattern.similarity:.0f}%

Occurrences:
{chr(10).join(pattern.occurrences[:5])}

Identify:
1. Potential bugs or issues
2. Refactoring recommendations
3. Best practices violations

Respond in JSON format with: bugs, recommendations, violations"""

            response = self._call_llm(prompt, system="You are a bug detection expert. Respond in JSON format.")

            try:
                analysis = json.loads(response)
                bugs = analysis.get("bugs", [])
                if isinstance(bugs, list):
                    for bug in bugs[:3]:  # Top 3 bugs
                        insights.append(CodeInsight(
                            insight_type="bug",
                            confidence=75.0,
                            description=str(bug),
                            location=pattern.occurrences[0] if pattern.occurrences else "unknown",
                            suggestion=analysis.get("recommendations", ["Refactor to reduce duplication"])[0],
                            references=pattern.occurrences[:3]
                        ))
            except json.JSONDecodeError:
                continue

        return insights

    def suggest_features(
        self,
        code: str,
        shorthand: str,
        context: str = ""
    ) -> List[CodeInsight]:
        """
        Suggest feature additions or improvements.

        Args:
            code: Original code
            shorthand: Generated shorthand
            context: Additional context

        Returns:
            List of CodeInsight with feature suggestions
        """
        prompt = f"""Analyze this code and suggest feature additions or improvements:

Shorthand:
{shorthand}

Context: {context}

Provide 3-5 specific suggestions for:
1. New features that would complement this code
2. Improvements to existing functionality
3. Missing error handling or edge cases
4. Performance optimizations

Format as JSON with: features, improvements, error_handling, optimizations"""

        response = self._call_llm(prompt, system="You are a senior software architect. Respond in JSON format.")

        insights = []
        try:
            analysis = json.loads(response)

            for feature in analysis.get("features", [])[:3]:
                insights.append(CodeInsight(
                    insight_type="feature",
                    confidence=70.0,
                    description=str(feature),
                    location="module-level",
                    suggestion=f"Add: {feature}",
                    code_example=None
                ))

            for opt in analysis.get("optimizations", [])[:2]:
                insights.append(CodeInsight(
                    insight_type="optimization",
                    confidence=65.0,
                    description=str(opt),
                    location="module-level",
                    suggestion=str(opt)
                ))

        except json.JSONDecodeError:
            pass

        return insights

    def explain_code(
        self,
        code: str,
        shorthand: str,
        question: str
    ) -> str:
        """
        Answer questions about code using AI.

        Args:
            code: Original code
            shorthand: Generated shorthand
            question: User question

        Returns:
            AI-generated explanation
        """
        prompt = f"""Answer this question about the code:

Question: {question}

Code Shorthand:
{shorthand}

Provide a clear, concise answer with code examples if relevant."""

        return self._call_llm(prompt, system="You are a helpful code explanation assistant.")

    def analyze_batch_parallel(
        self,
        files: List[Tuple[str, str, str]],  # (path, code, shorthand)
        max_workers: int = 4
    ) -> Dict[str, SemanticSummary]:
        """
        Analyze multiple files in parallel.

        Args:
            files: List of (path, code, shorthand) tuples
            max_workers: Maximum parallel workers

        Returns:
            Dict mapping paths to SemanticSummary
        """
        results = {}

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_path = {
                executor.submit(
                    self.generate_semantic_summary,
                    code,
                    shorthand,
                    path
                ): path
                for path, code, shorthand in files
            }

            for future in as_completed(future_to_path):
                path = future_to_path[future]
                try:
                    summary = future.result()
                    results[path] = summary
                except Exception as e:
                    results[path] = SemanticSummary(
                        original_tokens=0,
                        compressed_tokens=0,
                        compression_ratio=0,
                        summary=f"Error: {e}",
                        key_concepts=[],
                        dependencies=[]
                    )

        return results

    def get_intelligence_report(
        self,
        summaries: Dict[str, SemanticSummary],
        bug_insights: List[CodeInsight],
        feature_insights: List[CodeInsight]
    ) -> str:
        """Generate comprehensive intelligence report."""
        lines = [
            "# AI Intelligence Report",
            "",
            "## Semantic Analysis",
            "",
            f"- **Files Analyzed:** {len(summaries)}",
            f"- **Avg Compression:** {sum(s.compression_ratio for s in summaries.values()) / len(summaries):.1f}%" if summaries else "- **Avg Compression:** N/A",
            "",
        ]

        # Key concepts across files
        all_concepts = []
        for summary in summaries.values():
            all_concepts.extend(summary.key_concepts[:3])

        if all_concepts:
            lines.append("### Key Concepts")
            lines.append("")
            for concept in set(all_concepts)[:10]:
                lines.append(f"- {concept}")
            lines.append("")

        # Bug predictions
        if bug_insights:
            lines.append("## Bug Predictions")
            lines.append("")
            for insight in bug_insights[:5]:
                lines.append(f"### ⚠️ {insight.location}")
                lines.append(f"- **Issue:** {insight.description}")
                lines.append(f"- **Suggestion:** {insight.suggestion}")
                lines.append(f"- **Confidence:** {insight.confidence:.0f}%")
                lines.append("")

        # Feature suggestions
        if feature_insights:
            lines.append("## Feature Suggestions")
            lines.append("")
            for insight in feature_insights[:5]:
                lines.append(f"### 💡 {insight.insight_type.title()}")
                lines.append(f"- **Suggestion:** {insight.description}")
                lines.append("")

        return '\n'.join(lines)
