"""Single source of truth for SkillTrace's skill taxonomy.

Everything (questions, challenges, mentor tags, opportunity tags, profile
dimensions) references the short codes defined here, so the profile, matching
engine and roadmap always speak the same language.
"""

# --- The six profile dimensions -------------------------------------------
# Order matters: it is the order used on the radar chart and profile cards.
DIMENSIONS = [
    {
        "code": "technical",
        "label": "Technical understanding",
        "short": "Technical",
        "blurb": "Programming, electronics and tool-based execution.",
        "colour": "#0f7f63",
    },
    {
        "code": "problem_solving",
        "label": "Problem solving",
        "short": "Problem solving",
        "blurb": "Breaking down problems, reasoning and choosing an approach.",
        "colour": "#2c6c8a",
    },
    {
        "code": "communication",
        "label": "Communication",
        "short": "Communication",
        "blurb": "Explaining ideas, writing clearly and presenting.",
        "colour": "#a8740f",
    },
    {
        "code": "creative",
        "label": "Creative thinking & design",
        "short": "Creative",
        "blurb": "Generating ideas and making design decisions.",
        "colour": "#8a5a72",
    },
    {
        "code": "research",
        "label": "Research & analysis",
        "short": "Research",
        "blurb": "Finding, comparing and interpreting information.",
        "colour": "#5b6b86",
    },
    {
        "code": "execution",
        "label": "Practical execution",
        "short": "Execution",
        "blurb": "Turning a plan into something that actually works.",
        "colour": "#9c5040",
    },
]

DIMENSION_CODES = [d["code"] for d in DIMENSIONS]
DIMENSION_BY_CODE = {d["code"]: d for d in DIMENSIONS}


def dimension_label(code: str) -> str:
    return DIMENSION_BY_CODE.get(code, {}).get("label", code.replace("_", " ").title())


def dimension_short(code: str) -> str:
    return DIMENSION_BY_CODE.get(code, {}).get("short", dimension_label(code))


def dimension_colour(code: str) -> str:
    return DIMENSION_BY_CODE.get(code, {}).get("colour", "#0f7f63")


# --- Skill categories used by assessments and challenges ------------------
CATEGORIES = [
    {
        "code": "programming",
        "label": "Programming & technology",
        "dimension": "technical",
        "blurb": "Debugging, algorithms and reasoning about code.",
        "interests": ["coding", "building apps", "automation", "games", "robotics"],
    },
    {
        "code": "problem-solving",
        "label": "Problem solving",
        "dimension": "problem_solving",
        "blurb": "Puzzles, scenarios and structured decision making.",
        "interests": ["puzzles", "strategy games", "maths", "tinkering"],
    },
    {
        "code": "communication",
        "label": "Communication",
        "dimension": "communication",
        "blurb": "Explaining, presenting and responding to people.",
        "interests": ["debating", "teaching", "public speaking", "club activities"],
    },
    {
        "code": "creative-design",
        "label": "Creative thinking & design",
        "dimension": "creative",
        "blurb": "Ideation, visual thinking and design decisions.",
        "interests": ["drawing", "graphic design", "photography", "music", "storytelling"],
    },
    {
        "code": "research-analysis",
        "label": "Research & analysis",
        "dimension": "research",
        "blurb": "Reading sources, comparing data and drawing conclusions.",
        "interests": ["reading", "current affairs", "science experiments", "data"],
    },
    {
        "code": "electronics",
        "label": "Electronics & practical engineering",
        "dimension": "technical",
        "blurb": "Circuits, sensors, troubleshooting and hands-on builds.",
        "interests": ["electronics", "robotics", "fixing things", "making"],
    },
    {
        "code": "writing",
        "label": "Writing & content creation",
        "dimension": "communication",
        "blurb": "Structuring written work for a real audience.",
        "interests": ["writing", "blogging", "journalism", "storytelling"],
    },
]

CATEGORY_CODES = [c["code"] for c in CATEGORIES]
CATEGORY_BY_CODE = {c["code"]: c for c in CATEGORIES}


def category_label(code: str) -> str:
    return CATEGORY_BY_CODE.get(code, {}).get("label", code.replace("-", " ").title())


def category_dimension(code: str) -> str:
    return CATEGORY_BY_CODE.get(code, {}).get("dimension", "technical")


# --- Onboarding interest domains ------------------------------------------
# Broad domains shown as cards during onboarding. Each one only maps to an
# interest label and a suggested assessment category: choosing a domain is
# NEVER treated as evidence of a skill.
ONBOARDING_DOMAINS = [
    {
        "code": "web-development",
        "label": "Web development",
        "blurb": "Build websites and web apps, from layout to server logic.",
        "dimension": "technical",
        "category": "programming",
        "interests": ["coding", "building apps"],
    },
    {
        "code": "cybersecurity",
        "label": "Cybersecurity",
        "blurb": "Understand how systems break and how to protect them.",
        "dimension": "technical",
        "category": "programming",
        "interests": ["coding", "puzzles"],
    },
    {
        "code": "ai",
        "label": "Artificial intelligence",
        "blurb": "Explore how computers reason, learn patterns and answer questions.",
        "dimension": "technical",
        "category": "programming",
        "interests": ["coding", "maths"],
    },
    {
        "code": "data-science",
        "label": "Data science",
        "blurb": "Read data, find patterns and explain what the numbers mean.",
        "dimension": "research",
        "category": "research-analysis",
        "interests": ["data", "maths"],
    },
    {
        "code": "design",
        "label": "Design",
        "blurb": "Shape interfaces, visuals and experiences people can use.",
        "dimension": "creative",
        "category": "creative-design",
        "interests": ["graphic design", "drawing"],
    },
    {
        "code": "electronics",
        "label": "Electronics & hardware",
        "blurb": "Circuits, sensors, robots and hands-on builds.",
        "dimension": "technical",
        "category": "electronics",
        "interests": ["electronics", "robotics"],
    },
    {
        "code": "business",
        "label": "Business",
        "blurb": "Plan projects, understand users and make practical decisions.",
        "dimension": "communication",
        "category": "communication",
        "interests": ["management", "public speaking"],
    },
    {
        "code": "communication",
        "label": "Communication",
        "blurb": "Explain ideas clearly, present and work with people.",
        "dimension": "communication",
        "category": "communication",
        "interests": ["debating", "public speaking"],
    },
    {
        "code": "research",
        "label": "Research & analysis",
        "blurb": "Find sources, compare information and draw conclusions.",
        "dimension": "research",
        "category": "research-analysis",
        "interests": ["reading", "science experiments"],
    },
    {
        "code": "writing",
        "label": "Writing & content",
        "blurb": "Write clear articles, stories, reports and documentation.",
        "dimension": "communication",
        "category": "writing",
        "interests": ["writing", "blogging"],
    },
]

DOMAIN_BY_CODE = {d["code"]: d for d in ONBOARDING_DOMAINS}
DOMAIN_BY_LABEL = {d["label"]: d for d in ONBOARDING_DOMAINS}


# --- Exploration-first interest chips ------------------------------------
# An interest only NUDGES suggestions; it is never treated as proof of skill.
INTEREST_OPTIONS = [
    "coding", "puzzles", "drawing", "debating", "reading", "electronics",
    "writing", "robotics", "photography", "management", "music", "sports",
    "science experiments", "social service", "games", "teaching",
]


# --- Profile levels -------------------------------------------------------
LEVELS = {
    "not_assessed": {
        "label": "Not yet assessed",
        "tone": "muted",
        "description": "No evidence has been collected for this dimension yet.",
        "advice": "Start with a short assessment or a starter challenge.",
    },
    "insufficient": {
        "label": "Insufficient evidence",
        "tone": "info",
        "description": "There is an early signal, but not enough to draw a conclusion.",
        "advice": "Add a verified piece of evidence or complete one more activity.",
    },
    "developing": {
        "label": "Developing",
        "tone": "amber",
        "description": "Skills are forming. Targeted practice will move this forward fast.",
        "advice": "Pick a mid-level challenge in this dimension and explain your work.",
    },
    "demonstrated": {
        "label": "Demonstrated competency",
        "tone": "teal",
        "description": "Repeated evidence shows this skill in practical situations.",
        "advice": "Use this strength in a real project or mentor it forward.",
    },
}

LEVEL_ORDER = ["not_assessed", "insufficient", "developing", "demonstrated"]

# --- Difficulty labels ----------------------------------------------------
DIFFICULTY_LABELS = {
    1: "Foundation",
    2: "Intermediate",
    3: "Advanced",
}

# --- Where evidence comes from -------------------------------------------
SOURCE_LABELS = {
    "assessment": "Adaptive assessment",
    "challenge": "Practical challenge",
    "evidence": "Submitted evidence",
    "discovery": "Interest exploration",
    "mentor": "Mentor feedback",
}
