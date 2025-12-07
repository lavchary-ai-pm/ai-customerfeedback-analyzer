import json
from anthropic import Anthropic

ANALYSIS_PROMPT = """Analyze this customer feedback data and provide a structured analysis.

For each piece of feedback, determine:
1. **Category** (one of: Bug, Feature Request, UX Issue, Performance, Billing/Pricing, Integration, Positive Feedback, Support Question, Critical/Urgent)
2. **Sentiment** (Positive, Neutral, Negative)
3. **Urgency** (Critical, High, Medium, Low)
4. **Summary** (one-line summary of the issue/feedback)

Then provide:
- **Top 5 Priority Items**: The most urgent issues that need immediate attention
- **Theme Summary**: Group feedback into themes with counts
- **Quick Wins**: Easy fixes that would improve satisfaction
- **Strategic Insights**: Bigger patterns or opportunities

Return your analysis as JSON with this structure:
{
  "analyzed_feedback": [
    {
      "id": 1,
      "category": "Bug",
      "sentiment": "Negative",
      "urgency": "Critical",
      "summary": "App crashes on PDF export"
    }
  ],
  "top_priorities": [
    {
      "id": 1,
      "issue": "Description of urgent issue",
      "reason": "Why this is priority",
      "recommended_action": "What to do"
    }
  ],
  "themes": [
    {"theme": "Theme name", "count": 5, "sentiment_breakdown": {"positive": 1, "negative": 3, "neutral": 1}}
  ],
  "quick_wins": ["Quick win 1", "Quick win 2"],
  "strategic_insights": ["Insight 1", "Insight 2"]
}

Here is the feedback data to analyze:

"""

def analyze_feedback(feedback_text: str, api_key: str) -> dict:
    """Send feedback to Claude for analysis."""
    client = Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": ANALYSIS_PROMPT + feedback_text
            }
        ]
    )

    response_text = message.content[0].text

    # Extract JSON from response
    try:
        # Try to find JSON in the response
        start = response_text.find('{')
        end = response_text.rfind('}') + 1
        if start != -1 and end > start:
            json_str = response_text[start:end]
            return json.loads(json_str)
    except json.JSONDecodeError:
        pass

    return {"error": "Failed to parse analysis", "raw_response": response_text}


def format_csv_for_analysis(df) -> str:
    """Format dataframe as readable text for the LLM."""
    lines = []
    for _, row in df.iterrows():
        lines.append(f"ID: {row.get('id', 'N/A')}")
        lines.append(f"Source: {row.get('source', 'Unknown')}")
        lines.append(f"Rating: {row.get('rating', 'N/A')}/5" if 'rating' in row else "")
        lines.append(f"Date: {row.get('date', 'N/A')}")
        lines.append(f"Feedback: {row.get('feedback', row.get('text', row.get('comment', 'No content')))}")
        lines.append("---")
    return "\n".join(lines)
