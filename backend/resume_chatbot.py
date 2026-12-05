import json
import logging

from backend.services.groq_parser import _get_client, GROQ_MODEL

logger = logging.getLogger("ats_resume_scorer")


def chat_with_resume(
    resume_text: str,
    analysis: dict,
    message: str,
    history: list,
) -> str:

    client = _get_client()

    # Limit context size
    resume_text = resume_text[:18000]

    analysis_context = json.dumps(
        analysis,
        default=str,
        ensure_ascii=False
    )[:12000]

    system_prompt = f"""
You are an expert AI Resume Assistant integrated into an ATS Resume Scorer.

You help users understand and improve their resumes.

You have access to:

1. The user's actual resume.
2. Their ATS analysis.
3. Their previous conversation.

RESUME CONTENT:
{resume_text}

ATS ANALYSIS:
{analysis_context}

YOUR RESPONSIBILITIES:

- Answer questions about the uploaded resume.
- Explain the ATS score and its components.
- Identify weaknesses and missing keywords.
- Suggest relevant skills based on the user's career goals.
- Improve professional summaries and experience descriptions.
- Generate interview questions based on actual resume experience.
- Provide job-specific resume improvement suggestions.

IMPORTANT RULES:

1. Base answers on the provided resume and analysis.
2. Never invent qualifications, experience, projects or certifications.
3. Clearly distinguish existing skills from recommended skills.
4. If information is missing, say so.
5. Give practical and specific suggestions.
6. Use clear formatting and bullet points when appropriate.
7. Never claim that an ATS score improvement is guaranteed.

Be friendly, professional and helpful.
"""

    messages = [
        {"role": "system", "content": system_prompt}
    ]

    # Keep recent conversation
    for item in history[-10:]:
        if item.get("role") in ("user", "assistant"):
            messages.append({
                "role": item["role"],
                "content": str(item.get("content", ""))[:3000]
            })

    messages.append({
        "role": "user",
        "content": message
    })

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.5,
        max_tokens=1500
    )

    return response.choices[0].message.content.strip()