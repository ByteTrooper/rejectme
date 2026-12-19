"""The vocabulary the rules reason over.

Every skill is a canonical name plus the aliases that count as a mention. Keeping
this in one file means a rule can say "the JD asked for X and the resume never
says X", and a reader can see exactly what counts as saying it.
"""

SKILLS = {
    "python": ["python"],
    "java": ["java "],
    "go": ["golang", "go lang"],
    "typescript": ["typescript"],
    "javascript": ["javascript"],
    "node": ["node.js", "nodejs"],
    "react": ["react"],
    "fastapi": ["fastapi"],
    "django": ["django"],
    "flask": ["flask"],
    "rest api": ["rest api", "restful", "rest apis"],
    "graphql": ["graphql"],
    "microservices": ["microservice"],
    "postgres": ["postgres", "postgresql"],
    "mysql": ["mysql"],
    "redis": ["redis"],
    "mongodb": ["mongodb", "mongo"],
    "kafka": ["kafka"],
    "rabbitmq": ["rabbitmq"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s", "eks", "gke"],
    "terraform": ["terraform"],
    "aws": ["aws", "amazon web services"],
    "gcp": ["gcp", "google cloud"],
    "azure": ["azure"],
    "ci/cd": ["ci/cd", "cicd", "continuous integration", "github actions"],
    "pytest": ["pytest", "unit test", "unit tests"],
    "langchain": ["langchain"],
    "langgraph": ["langgraph"],
    "rag": ["rag", "retrieval augmented", "retrieval-augmented"],
    "vector database": ["pgvector", "pinecone", "qdrant", "weaviate", "faiss", "vector database", "vector db"],
    "llm": ["llm", "large language model", "gpt-4", "openai", "claude", "gemini"],
    "fine-tuning": ["fine-tun", "finetun"],
    "prompt engineering": ["prompt engineering", "prompt design", "prompt assembly", "prompting"],
    "evals": ["eval", "evaluation", "ragas", "llm-as-judge", "llm as judge"],
    "guardrails": ["guardrail", "safety filter", "moderation"],
    "observability": ["observability", "tracing", "langfuse", "opentelemetry"],
    "asr": ["asr", "speech to text", "speech-to-text", "transcription", "deepgram", "whisper", "sarvam"],
    "tts": ["tts", "text to speech", "text-to-speech", "elevenlabs", "voice synthesis"],
    "voice agents": ["voice agent", "voice bot", "voicebot", "conversational ai", "voice ai"],
    "telephony": ["sip", "pstn", "twilio", "exotel", "plivo", "did ", "telephony"],
    "webrtc": ["webrtc", "livekit", "pipecat"],
    "pytorch": ["pytorch", "torch"],
    "tensorflow": ["tensorflow"],
    "hugging face": ["hugging face", "huggingface", "transformers"],
    "nlp": ["nlp", "natural language processing"],
    "mlops": ["mlops", "model serving", "model deployment", "vllm"],
    "airflow": ["airflow"],
    "spark": ["spark", "pyspark"],
    "dbt": ["dbt"],
    "snowflake": ["snowflake"],
    "data pipelines": ["data pipeline", "etl", "ingestion"],
    "product sense": ["product sense", "product thinking", "0 to 1", "zero to one"],
}

DOMAINS = {
    "healthcare": ["healthcare", "clinical", "patient", "medical", "hipaa"],
    "fintech": ["fintech", "banking", "payments", "lending", "collections", "financial services"],
    "ecommerce": ["ecommerce", "e-commerce", "marketplace", "retail"],
    "telecom": ["telecom", "contact centre", "contact center", "call center", "call centre"],
    "insurance": ["insurance", "claims"],
    "edtech": ["edtech", "education", "learning platform"],
    "logistics": ["logistics", "supply chain", "fleet"],
    "enterprise saas": ["enterprise saas", "b2b saas", "enterprise software"],
    "security": ["security", "threat", "soc", "compliance"],
}

SENIORITY = [
    ("principal", 4),
    ("staff", 3),
    ("lead", 3),
    ("senior", 2),
    ("sr.", 2),
    ("sr ", 2),
    ("junior", 0),
    ("associate", 0),
]

CITIES = [
    "bengaluru", "hyderabad", "pune", "mumbai", "delhi", "noida",
    "gurugram", "chennai", "kolkata", "ahmedabad", "jaipur",
    "san francisco", "new york", "london", "singapore", "dubai",
]

# The same place written two ways. A screen does not care, so neither do the rules.
CITY_ALIASES = {
    "bengaluru": ["bengaluru", "bangalore"],
    "gurugram": ["gurugram", "gurgaon"],
    "mumbai": ["mumbai", "bombay"],
    "kolkata": ["kolkata", "calcutta"],
    "delhi": ["delhi", "new delhi", "ncr"],
}


def find_cities(text):
    low = " " + text.lower() + " "
    hits = []
    for canonical, aliases in CITY_ALIASES.items():
        if any(a in low for a in aliases):
            hits.append(canonical)
    for c in CITIES:
        if c not in CITY_ALIASES and c in low:
            hits.append(c)
    return sorted(set(hits))

DEGREE_WORDS = ["bachelor", "b.tech", "b.e.", "be/b.tech", "btech", "master", "m.tech",
                "mba", "phd", "degree in", "graduate in", "bs in", "ms in"]


def find_skills(text):
    """Return the canonical skills mentioned in a block of text."""
    low = " " + text.lower() + " "
    hits = []
    for canonical, aliases in SKILLS.items():
        if any(a in low for a in aliases):
            hits.append(canonical)
    return hits


def find_domains(text):
    low = " " + text.lower() + " "
    return [d for d, words in DOMAINS.items() if any(w in low for w in words)]

# How a skill is written when a person reads it. The rules match on the canonical
# key; this is only for the sentence in front of them.
LABELS = {
    "gcp": "GCP", "aws": "AWS", "ci/cd": "CI/CD", "rag": "RAG", "llm": "LLMs",
    "nlp": "NLP", "asr": "ASR", "tts": "TTS", "webrtc": "WebRTC", "fastapi": "FastAPI",
    "postgres": "Postgres", "mongodb": "MongoDB", "mysql": "MySQL", "graphql": "GraphQL",
    "langchain": "LangChain", "langgraph": "LangGraph", "pytorch": "PyTorch",
    "tensorflow": "TensorFlow", "mlops": "MLOps", "dbt": "dbt", "snowflake": "Snowflake",
    "hugging face": "Hugging Face", "rest api": "REST APIs", "microservices": "microservices",
    "vector database": "vector databases", "prompt engineering": "prompt engineering",
    "fine-tuning": "fine-tuning", "voice agents": "voice agents", "data pipelines": "data pipelines",
    "product sense": "product sense", "go": "Go", "node": "Node.js", "redis": "Redis",
    "docker": "Docker", "kubernetes": "Kubernetes", "kafka": "Kafka", "airflow": "Airflow",
    "spark": "Spark", "evals": "evaluations", "guardrails": "guardrails",
    "observability": "observability", "telephony": "telephony", "python": "Python",
}


def label(skill):
    return LABELS.get(skill, skill)
