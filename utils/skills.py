"""Step 8: predefined skill dictionary + skill extraction.

Each key is the skill name shown to the user; the list holds the different
ways that skill may be written in a resume (aliases).
"""
import re

SKILL_DICTIONARY = {
    # Programming languages
    "Python": ["python"], "Java": ["java"], "C++": ["c++"], "C#": ["c#"], "C": ["c programming", "c language"],
    "JavaScript": ["javascript", "js", "ecmascript"], "TypeScript": ["typescript"], "PHP": ["php"],
    "Ruby": ["ruby"], "Go": ["golang"], "R": ["r programming", "r language"], "MATLAB": ["matlab"],
    "Kotlin": ["kotlin"], "Swift": ["swift"], "Scala": ["scala"], "Bash": ["bash", "shell scripting"],
    # Web
    "HTML": ["html", "html5"], "CSS": ["css", "css3"], "Bootstrap": ["bootstrap"], "React": ["react", "reactjs", "react.js"],
    "Angular": ["angular", "angularjs"], "Vue": ["vue", "vue.js", "vuejs"], "Node.js": ["node.js", "nodejs", "node js"],
    "Express": ["express.js", "expressjs"], "Django": ["django"], "Flask": ["flask"], "Spring": ["spring boot", "spring framework", "spring"],
    "REST API": ["rest api", "restful", "rest apis", "restful api"], ".NET": [".net", "asp.net", "dotnet"], "jQuery": ["jquery"],
    # Databases
    "SQL": ["sql"], "MySQL": ["mysql"], "PostgreSQL": ["postgresql", "postgres"], "MongoDB": ["mongodb", "mongo"],
    "Oracle": ["oracle"], "SQLite": ["sqlite"], "NoSQL": ["nosql"], "Redis": ["redis"],
    # Data / ML
    "Machine Learning": ["machine learning"], "Deep Learning": ["deep learning"], "NLP": ["nlp", "natural language processing"],
    "Computer Vision": ["computer vision"], "TensorFlow": ["tensorflow"], "Keras": ["keras"], "PyTorch": ["pytorch"],
    "Scikit-learn": ["scikit-learn", "scikit learn", "sklearn"], "Pandas": ["pandas"], "NumPy": ["numpy"],
    "Matplotlib": ["matplotlib"], "Data Analysis": ["data analysis", "data analytics"], "Data Visualization": ["data visualization", "data visualisation"],
    "Statistics": ["statistics", "statistical analysis"], "Power BI": ["power bi", "powerbi"], "Tableau": ["tableau"],
    "Excel": ["excel", "ms excel", "microsoft excel"], "Hadoop": ["hadoop"], "Spark": ["spark", "pyspark"], "ETL": ["etl"],
    "Data Mining": ["data mining"], "Regression": ["regression"], "Classification": ["classification"],
    # DevOps / Cloud
    "Git": ["git"], "GitHub": ["github"], "Docker": ["docker"], "Kubernetes": ["kubernetes", "k8s"], "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"], "GCP": ["gcp", "google cloud"], "Linux": ["linux", "unix"], "Jenkins": ["jenkins"], "CI/CD": ["ci/cd", "cicd", "continuous integration"],
    "Terraform": ["terraform"], "Ansible": ["ansible"], "Nginx": ["nginx"],
    # Software engineering
    "OOP": ["oop", "object oriented", "object-oriented"], "Data Structures": ["data structures"], "Algorithms": ["algorithms"],
    "Agile": ["agile"], "Scrum": ["scrum"], "JIRA": ["jira"], "Unit Testing": ["unit testing", "unit tests"], "Selenium": ["selenium"],
    "Microservices": ["microservices"], "Android": ["android"], "iOS": ["ios"], "Firebase": ["firebase"],
    # Testing / Security / Networking
    "Manual Testing": ["manual testing"], "Automation Testing": ["automation testing", "test automation"], "Cybersecurity": ["cybersecurity", "cyber security", "information security"],
    "Networking": ["networking", "tcp/ip"], "Cisco": ["cisco"], "Penetration Testing": ["penetration testing", "pentesting"],
    # Design / Business / Misc
    "Photoshop": ["photoshop"], "Illustrator": ["illustrator"], "Figma": ["figma"], "UI/UX": ["ui/ux", "ux design", "ui design"],
    "SEO": ["seo"], "Digital Marketing": ["digital marketing"], "SAP": ["sap"], "Accounting": ["accounting"], "Tally": ["tally"],
    "Project Management": ["project management"], "Communication": ["communication skills", "communication"],
    "Leadership": ["leadership"], "Teamwork": ["teamwork", "team work"], "Problem Solving": ["problem solving", "problem-solving"],
    # Electrical / Electronics (relevant to EEE students)
    "AutoCAD": ["autocad"], "PLC": ["plc"], "SCADA": ["scada"], "Embedded Systems": ["embedded systems", "embedded"],
    "Arduino": ["arduino"], "Circuit Design": ["circuit design"], "Simulink": ["simulink"], "Power Systems": ["power systems", "power system"],
}


def _compile(alias: str):
    # (?<![a-z0-9+#.]) ... (?![a-z0-9+#]) = match the alias as a whole word,
    # so "java" does not match inside "javascript" and "c++" works properly.
    return re.compile(r"(?<![a-z0-9+#.])" + re.escape(alias) + r"(?![a-z0-9+#])")


_PATTERNS = {skill: [_compile(a) for a in aliases] for skill, aliases in SKILL_DICTIONARY.items()}


def extract_skills(text: str) -> set:
    """Return the set of dictionary skills found in the given raw text."""
    text = str(text).lower()
    found = set()
    for skill, patterns in _PATTERNS.items():
        if any(p.search(text) for p in patterns):
            found.add(skill)
    return found


def compare_skills(resume_text: str, job_text: str):
    """Return (matched, missing, extra) skill lists.

    matched = skills required by the job AND present in the resume
    missing = skills required by the job but NOT in the resume
    extra   = skills in the resume that the job did not ask for
    """
    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_text)
    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)
    extra = sorted(resume_skills - job_skills)
    return matched, missing, extra, sorted(resume_skills), sorted(job_skills)
