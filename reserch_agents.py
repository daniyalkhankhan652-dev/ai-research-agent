import os

from crewai import Agent, Crew, LLM, Process, Task
from crewai.tools import tool
from ddgs import DDGS


def _get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set.")

    return LLM(
        model="groq/openai/gpt-oss-120b",
        api_key=api_key,
        temperature=0.2,
    )


@tool("DuckDuckGo web search")
def search_web(query: str) -> str:
    """Search the public web for useful pages about the supplied research query."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))

        if not results:
            return f"No results were returned for: {query}"

        lines = []
        for item in results:
            title = item.get("title", "Untitled")
            url = item.get("href", "")
            snippet = item.get("body", "")
            lines.append(
                f"Title: {title}\nURL: {url}\nSnippet: {snippet}"
            )
        return "\n\n".join(lines)

    except Exception as exc:
        return f"Search failed for '{query}': {exc}"


def generate_research_report(
    topic: str,
    depth: str = "standard",
    results_count: int = 5,
) -> str:
    """Run one CrewAI agent that researches and writes a report."""
    if not topic.strip():
        raise ValueError("Please provide a research topic.")

    llm = _get_llm()

    researcher = Agent(
        role="Web Research Analyst",
        goal=(
            "Research the user's topic using web search, compare information "
            "from multiple sources, and write a clear evidence-aware report."
        ),
        backstory=(
            "You are a careful research analyst. You distinguish source claims "
            "from established facts, prefer authoritative and recent sources, "
            "and never invent citations, statistics, quotations, or URLs."
        ),
        llm=llm,
        tools=[search_web],
        allow_delegation=False,
        max_iter=8,
        verbose=False,
    )

    detail_instruction = (
        "Provide a detailed report with substantial explanation and examples."
        if depth == "detailed"
        else "Provide a concise but useful report with clear explanations."
    )

    task = Task(
        description=f"""
Research topic: {topic}

Instructions:
1. Use the DuckDuckGo web search tool several times with focused search queries.
2. Search for background, important findings, current developments, and challenges.
3. Prefer primary sources, official organizations, academic publications, and
   reputable institutions where possible.
4. Compare information across sources. Do not present a search snippet as
   independently verified evidence.
5. Do not invent facts, statistics, publication dates, authors, or source URLs.
6. If a claim cannot be verified from the available search results, qualify it.
7. Include source URLs next to the relevant claims and in the references section.
8. {detail_instruction}

Write the final answer in Markdown with these sections:
# Research Report: [topic]
## Executive Summary
## 1. Introduction
## 2. Background and Context
## 3. Key Findings
## 4. Analysis and Discussion
## 5. Benefits and Opportunities
## 6. Challenges and Limitations
## 7. Future Outlook
## 8. Conclusion
## References

Only include sections that make sense for the topic. Make the report readable,
organized, and suitable for a student or general reader.
""",
        expected_output=(
            "A well-structured Markdown research report with careful analysis "
            "and real source URLs returned by web search."
        ),
        agent=researcher,
    )

    crew = Crew(
        agents=[researcher],
        tasks=[task],
        process=Process.sequential,
        verbose=False,
    )

    result = crew.kickoff()
    return str(result.raw if hasattr(result, "raw") else result)
