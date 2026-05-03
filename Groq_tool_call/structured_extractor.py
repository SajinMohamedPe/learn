"""
Extract structured data from unstructured text using tool calling.
One LLM call. No agent loop. Demonstrates: tool/function calling,
Pydantic validation, schema design.
"""
import json, os
from dotenv import load_dotenv
from pydantic import BaseModel
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)

class JobPosting(BaseModel):
    title: str
    company: str
    required_skills: list[str]
    salary_range: str | None
    remote: bool
    seniority: str  # junior / mid / senior / staff

TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "extract_job_posting",
        "description": "Extract structured fields from a job posting",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "company": {"type": "string"},
                "required_skills": {"type": "array", "items": {"type": "string"}},
                "salary_range": {"type": "string"},
                "remote": {"type": "boolean"},
                "seniority": {"type": "string", "enum": ["junior", "mid", "senior", "staff"]}
            },
            "required": ["title", "company", "required_skills", "remote", "seniority"]
        }
    }
}

def extract(text: str) -> JobPosting:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": f"Extract from:\n\n{text}"}],
        tools=[TOOL_SCHEMA],
        tool_choice={"type": "function", "function": {"name": "extract_job_posting"}},
    )
    tool_call = response.choices[0].message.tool_calls[0]
    return JobPosting(**json.loads(tool_call.function.arguments))  # Pydantic validates the output

if __name__ == "__main__":
    sample = """
    We're hiring a Senior ML Engineer at Stripe (remote OK).
    You'll need Python, PyTorch, distributed training experience.
    TC: $220k–$280k. 5+ years required.
    """
    result = extract(sample)
    print(result.model_dump_json(indent=2))
