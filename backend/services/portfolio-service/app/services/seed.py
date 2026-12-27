from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Experience, Project, Skill


def seed_portfolio(db: Session) -> None:
    if db.scalar(select(func.count()).select_from(Project)) == 0:
        db.add_all(
            [
                Project(
                    name="Synapse",
                    summary="A multi-agent research assistant that finds sources, reads relevant pages, drafts cited reports, and scores its own work.",
                    technologies="Python, LangChain, Mistral AI, Tavily, BeautifulSoup, Streamlit",
                    demo_url="https://synapse12.streamlit.app/",
                    source_url="https://github.com/niteshedu00-glitch/Multi-Agent_AI",
                    sort_order=1,
                ),
                Project(
                    name="AI Chatbot",
                    summary="Context-aware, multi-turn conversations served by a FastAPI backend and a real-time chat interface.",
                    technologies="FastAPI, Streamlit, Mistral AI, Pydantic",
                    sort_order=2,
                ),
                Project(
                    name="Information Extractor",
                    summary="Turns unstructured text into clean, validated JSON using an LLM-powered extraction pipeline.",
                    technologies="LangChain, Mistral AI, Pydantic",
                    sort_order=3,
                ),
                Project(
                    name="Office Management",
                    summary="A courier franchise dashboard for bookings, GST invoices, payments, user roles, and barcode scanning.",
                    technologies="Python, FastAPI, Django, PostgreSQL",
                    sort_order=4,
                ),
            ]
        )

    if db.scalar(select(func.count()).select_from(Experience)) == 0:
        db.add_all(
            [
                Experience(
                    organization="TCS",
                    role="Programmer",
                    period="September 2025 — Present",
                    details="Building React.js features and fixing product issues.",
                    sort_order=1,
                ),
                Experience(
                    organization="TCS",
                    role="Graduate Trainee",
                    period="2025",
                    details="Worked on GIS maps and route tracking.",
                    sort_order=2,
                ),
                Experience(
                    organization="Webify",
                    role="Web Developer",
                    period="2024 — 2025",
                    details="Created responsive websites and polished web experiences.",
                    sort_order=3,
                ),
                Experience(
                    organization="Lucknow",
                    role="Bachelor of Computer Applications",
                    period="2021 — 2024",
                    details="Studied computer applications and software development.",
                    sort_order=4,
                ),
            ]
        )

    if db.scalar(select(func.count()).select_from(Skill)) == 0:
        skills = [
            ("Python", "Languages"),
            ("Java", "Languages"),
            ("SQL", "Languages"),
            ("FastAPI", "Backend"),
            ("Django", "Backend"),
            ("React.js", "Frontend"),
            ("Node.js", "Backend"),
            ("PostgreSQL", "Data"),
            ("MongoDB", "Data"),
            ("LangChain", "AI"),
            ("RAG", "AI"),
            ("AI Agents", "AI"),
            ("FAISS", "AI"),
            ("AWS", "Cloud"),
        ]
        db.add_all(
            Skill(name=name, category=category, sort_order=index)
            for index, (name, category) in enumerate(skills, start=1)
        )

    db.commit()
