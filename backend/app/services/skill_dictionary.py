from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class SkillEntry:
    canonical_name: str
    category: str
    is_technical: bool = True
    aliases: List[str] = field(default_factory=list)
    learning_area: str = ""


# Extensible skill taxonomy used for rule-based + phrase extraction
DEFAULT_SKILL_TAXONOMY: List[SkillEntry] = [
    # Programming Languages
    SkillEntry("Python", "Programming Languages", True, ["python3", "py"], "Python Core & Standard Library"),
    SkillEntry("JavaScript", "Programming Languages", True, ["js", "ecmascript", "es6"], "Modern JavaScript (ES6+)"),
    SkillEntry("TypeScript", "Programming Languages", True, ["ts"], "TypeScript Type System"),
    SkillEntry("Java", "Programming Languages", True, ["java 8", "java 11", "java 17", "jdk"], "Java Backend Development"),
    SkillEntry("C++", "Programming Languages", True, ["cpp", "c/c++"], "C++ Systems Programming"),
    SkillEntry("C#", "Programming Languages", True, ["csharp", "c-sharp"], "C# & .NET Ecosystem"),
    SkillEntry("Go", "Programming Languages", True, ["golang"], "Go Concurrency & Services"),
    SkillEntry("Rust", "Programming Languages", True, ["rustlang"], "Rust Systems Programming"),
    SkillEntry("SQL", "Programming Languages", True, ["t-sql", "pl/sql", "postgres sql"], "Relational Querying & SQL"),
    SkillEntry("R", "Programming Languages", True, ["r programming", "rstudio"], "Statistical Computing in R"),
    SkillEntry("Scala", "Programming Languages", True, [], "Scala & Functional Data Pipelines"),
    SkillEntry("Bash", "Programming Languages", True, ["shell scripting", "bash scripting", "powershell"], "Shell & Automation Scripting"),

    # Frontend & UI
    SkillEntry("React", "Frontend & UI", True, ["react.js", "reactjs"], "React Component Architecture"),
    SkillEntry("Next.js", "Frontend & UI", True, ["nextjs"], "Next.js Full-Stack React"),
    SkillEntry("Vue.js", "Frontend & UI", True, ["vue", "vuejs"], "Vue.js Frontend Development"),
    SkillEntry("Angular", "Frontend & UI", True, ["angularjs"], "Angular Application Architecture"),
    SkillEntry("Tailwind CSS", "Frontend & UI", True, ["tailwindcss", "tailwind"], "Utility-First Styling with Tailwind"),
    SkillEntry("HTML5", "Frontend & UI", True, ["html"], "Semantic HTML5 & Accessibility"),
    SkillEntry("CSS3", "Frontend & UI", True, ["css", "scss", "sass"], "Modern CSS Layouts & Responsive Design"),
    SkillEntry("Redux", "Frontend & UI", True, ["redux toolkit"], "State Management with Redux"),
    SkillEntry("Vite", "Frontend & UI", True, ["vitejs"], "Vite Frontend Tooling"),
    SkillEntry("Framer Motion", "Frontend & UI", True, [], "UI Motion & Interactive Animations"),

    # Backend & APIs
    SkillEntry("FastAPI", "Backend & APIs", True, ["fast api"], "Async Python APIs with FastAPI"),
    SkillEntry("Django", "Backend & APIs", True, ["django rest framework", "drf"], "Django Web Framework"),
    SkillEntry("Flask", "Backend & APIs", True, [], "Flask Microservices"),
    SkillEntry("Node.js", "Backend & APIs", True, ["nodejs", "node"], "Node.js Runtime & Async I/O"),
    SkillEntry("Express.js", "Backend & APIs", True, ["express", "expressjs"], "Express.js REST Services"),
    SkillEntry("Spring Boot", "Backend & APIs", True, ["spring", "spring framework"], "Java Spring Boot Microservices"),
    SkillEntry("REST APIs", "Backend & APIs", True, ["rest", "restful", "restful api", "rest api"], "RESTful API Design"),
    SkillEntry("GraphQL", "Backend & APIs", True, [], "GraphQL Schema & Resolvers"),
    SkillEntry("Microservices", "Backend & APIs", True, ["microservice"], "Distributed Microservice Architecture"),
    SkillEntry("Pydantic", "Backend & APIs", True, [], "Schema Validation with Pydantic"),
    SkillEntry("Celery", "Backend & APIs", True, [], "Distributed Task Queues (Celery)"),

    # Data Science & AI / ML
    SkillEntry("Machine Learning", "Data Science & AI/ML", True, ["ml", "supervised learning", "unsupervised learning"], "Applied Machine Learning"),
    SkillEntry("Deep Learning", "Data Science & AI/ML", True, ["dl", "neural networks"], "Deep Neural Networks"),
    SkillEntry("NLP", "Data Science & AI/ML", True, ["natural language processing", "text mining"], "Natural Language Processing"),
    SkillEntry("Computer Vision", "Data Science & AI/ML", True, ["cv", "opencv"], "Computer Vision"),
    SkillEntry("PyTorch", "Data Science & AI/ML", True, ["torch"], "Deep Learning with PyTorch"),
    SkillEntry("TensorFlow", "Data Science & AI/ML", True, ["tf"], "TensorFlow Modeling"),
    SkillEntry("Scikit-learn", "Data Science & AI/ML", True, ["sklearn", "scikit learn"], "Classical ML with Scikit-learn"),
    SkillEntry("spaCy", "Data Science & AI/ML", True, [], "Linguistic Pipelines with spaCy"),
    SkillEntry("NLTK", "Data Science & AI/ML", True, [], "Text Preprocessing with NLTK"),
    SkillEntry("Hugging Face", "Data Science & AI/ML", True, ["transformers", "huggingface"], "Transformer Models & Hugging Face"),
    SkillEntry("Sentence Transformers", "Data Science & AI/ML", True, ["sentence-transformers", "sbert"], "Semantic Embeddings & SBERT"),
    SkillEntry("LLM", "Data Science & AI/ML", True, ["llms", "large language models", "generative ai", "genai"], "Large Language Models & Prompting"),
    SkillEntry("RAG", "Data Science & AI/ML", True, ["retrieval augmented generation", "retrieval-augmented generation"], "Retrieval-Augmented Generation"),
    SkillEntry("LangChain", "Data Science & AI/ML", True, [], "Agent & LLM Orchestration"),
    SkillEntry("Pandas", "Data Science & AI/ML", True, [], "Data Manipulation with Pandas"),
    SkillEntry("NumPy", "Data Science & AI/ML", True, [], "Numerical Computing with NumPy"),
    SkillEntry("XGBoost", "Data Science & AI/ML", True, [], "Gradient Boosted Trees (XGBoost)"),
    SkillEntry("TF-IDF", "Data Science & AI/ML", True, ["tfidf"], "Information Retrieval & TF-IDF"),
    SkillEntry("Data Visualization", "Data Science & AI/ML", True, ["matplotlib", "seaborn", "recharts", "plotly", "tableau", "power bi"], "Analytics & Data Visualization"),

    # Databases & Storage
    SkillEntry("PostgreSQL", "Databases & Storage", True, ["postgres", "psql"], "PostgreSQL Relational Modeling"),
    SkillEntry("MySQL", "Databases & Storage", True, [], "MySQL Database Administration"),
    SkillEntry("MongoDB", "Databases & Storage", True, ["mongo"], "NoSQL Modeling with MongoDB"),
    SkillEntry("Redis", "Databases & Storage", True, [], "In-Memory Caching with Redis"),
    SkillEntry("SQLAlchemy", "Databases & Storage", True, [], "ORM & Database Modeling with SQLAlchemy"),
    SkillEntry("Elasticsearch", "Databases & Storage", True, ["elastic search"], "Full-Text Search with Elasticsearch"),
    SkillEntry("Vector Databases", "Databases & Storage", True, ["pinecone", "pgvector", "faiss", "qdrant", "chroma", "weaviate"], "Vector Search & Embeddings Storage"),
    SkillEntry("Snowflake", "Databases & Storage", True, [], "Cloud Data Warehousing (Snowflake)"),

    # Cloud & DevOps
    SkillEntry("AWS", "Cloud & DevOps", True, ["amazon web services", "ec2", "s3", "lambda"], "Amazon Web Services (AWS)"),
    SkillEntry("GCP", "Cloud & DevOps", True, ["google cloud", "google cloud platform"], "Google Cloud Platform"),
    SkillEntry("Azure", "Cloud & DevOps", True, ["microsoft azure"], "Microsoft Azure Cloud"),
    SkillEntry("Docker", "Cloud & DevOps", True, ["containers", "containerization"], "Containerization with Docker"),
    SkillEntry("Kubernetes", "Cloud & DevOps", True, ["k8s"], "Container Orchestration with Kubernetes"),
    SkillEntry("Terraform", "Cloud & DevOps", True, ["iac", "infrastructure as code"], "Infrastructure as Code (Terraform)"),
    SkillEntry("CI/CD", "Cloud & DevOps", True, ["github actions", "jenkins", "gitlab ci", "continuous integration"], "CI/CD Automation Pipelines"),
    SkillEntry("Linux", "Cloud & DevOps", True, ["ubuntu", "unix"], "Linux Systems & CLI"),
    SkillEntry("Nginx", "Cloud & DevOps", True, [], "Reverse Proxy & Web Serving (Nginx)"),

    # Engineering & Testing
    SkillEntry("Git", "Engineering & Testing", True, ["github", "gitlab", "version control"], "Git Version Control Workflows"),
    SkillEntry("Pytest", "Engineering & Testing", True, ["unit testing", "automated testing", "jest", "playwright"], "Automated Software Testing"),
    SkillEntry("System Design", "Engineering & Testing", True, ["distributed systems", "architecture"], "Scalable System Design"),
    SkillEntry("Agile", "Engineering & Testing", True, ["scrum", "kanban"], "Agile Delivery Practices"),
    SkillEntry("OAuth2 / JWT", "Engineering & Testing", True, ["jwt", "oauth", "oauth2", "authentication"], "API Security & Authentication"),

    # Soft Skills (Non-technical)
    SkillEntry("Communication", "Soft Skills", False, ["written communication", "verbal communication", "storytelling"], "Technical & Stakeholder Communication"),
    SkillEntry("Leadership", "Soft Skills", False, ["team lead", "tech lead", "people management"], "Engineering Leadership"),
    SkillEntry("Teamwork", "Soft Skills", False, ["collaboration", "cross-functional", "cross functional"], "Cross-Functional Collaboration"),
    SkillEntry("Problem Solving", "Soft Skills", False, ["analytical thinking", "troubleshooting", "debugging"], "Structured Problem Solving"),
    SkillEntry("Project Management", "Soft Skills", False, ["stakeholder management", "roadmap", "delivery"], "Project & Stakeholder Management"),
    SkillEntry("Mentoring", "Soft Skills", False, ["coaching", "mentorship", "code review"], "Mentoring & Peer Review"),
    SkillEntry("Adaptability", "Soft Skills", False, ["fast-paced", "self-motivated", "ownership"], "Ownership & Adaptability"),
    SkillEntry("Presentation", "Soft Skills", False, ["public speaking", "documentation"], "Documentation & Presentation"),
]


class SkillDictionary:
    """Extensible dictionary of normalized skills and metadata."""

    def __init__(self) -> None:
        self._entries: Dict[str, SkillEntry] = {}
        for entry in DEFAULT_SKILL_TAXONOMY:
            self.register_skill(entry)

    def register_skill(self, entry: SkillEntry) -> None:
        self._entries[entry.canonical_name.lower()] = entry

    def all_entries(self) -> List[SkillEntry]:
        return list(self._entries.values())

    def get(self, name: str) -> SkillEntry | None:
        return self._entries.get(name.lower())


skill_dictionary = SkillDictionary()
