from urllib.parse import urlsplit

CATALOGUE = "https://bellstech.sg/courses/"
CONTACT = "https://bellstech.sg/contact-us/"
WHATSAPP = "https://wa.me/6580870497"

# Choose a career-relevant offering first and keep an introductory option available.
COURSES = {
    "ai": ("Certificate in AI Essentials", "generative-ai-course-singapore",
           "Build confidence using AI tools for everyday work."),
    "software": ("SCTP Diploma in AI-Powered Software Engineering", "sctp-diploma-in-ai-powered-software-engineering",
                 "Explore a structured route into software development."),
    "data": ("Data & Digital Analytics", "data-analytics-course-singapore",
             "Practise turning data into evidence for decisions."),
    "visualisation": ("Data Storytelling and Visualisation", "data-storytelling-and-visualisation",
                      "Learn to explain findings with clear visual stories."),
    "marketing": ("Social Media Marketing with AI Tools", "social-media-marketing-with-ai-tools",
                  "Practise digital content planning and campaign skills."),
    "marketing_diploma": ("SCTP Diploma in Digital Marketing with AI Integration",
                          "sctp-diploma-in-digital-marketing-with-ai-integration",
                          "Explore a career transition route into digital marketing."),
    "automation": ("Robotic Process Automation (RPA)", "robotic-process-automation-rpa",
                   "Explore ways to automate repetitive reporting and workflows."),
    "iot": ("Assemble & Deploy IOT Applications", "assemble-deploy-iot-applications",
            "Explore connected devices and practical smart systems."),
    "leadership": ("Diploma in Digital Leadership and AI Driven Strategy", "diploma-in-digital-leadership-and-ai-driven-strategy",
                   "Develop skills for digital change and technology planning."),
    "procurement": ("Diploma in Digital Procurement and Supply Technologies", "diploma-in-digital-procurement-and-supply-chain",
                    "Explore procurement, sourcing and supply technologies."),
}

ADVERT_TRACKS = (
    ("AI & automation", ("ai", "automation")),
    ("Data & visualisation", ("data", "visualisation")),
    ("Software & leadership", ("software", "leadership")),
    ("Digital marketing", ("marketing", "marketing_diploma")),
)


def course_details(key):
    title, slug, reason = COURSES[key]
    return {"name": title, "url": f"https://bellstech.sg/course/{slug}/", "reason": reason}


def advert_tracks():
    return [(title, [course_details(key) for key in keys]) for title, keys in ADVERT_TRACKS]

CATEGORY_COURSES = {
    "design": ("visualisation", "ai"), "media": ("marketing", "visualisation"),
    "business": ("leadership", "automation"), "finance": ("data", "automation"),
    "marketing": ("marketing", "data"), "science": ("data", "visualisation"),
    "engineering": ("iot", "automation"), "built": ("iot", "data"),
    "education": ("ai", "visualisation"), "hospitality": ("marketing", "ai"),
    "transport": ("procurement", "automation"), "environment": ("data", "iot"),
    "trades": ("iot", "ai"),
}


def courses_for(career):
    name = career["name"].lower()
    category = career.get("category_id")
    if category == "tech":
        if any(word in name for word in ("data", "analyst", "scientist")):
            keys = ("data", "visualisation")
        elif any(word in name for word in ("software", "developer", "programmer", "ai / ml")):
            keys = ("software", "ai")
        else:
            keys = ("ai", "automation")
    else:
        keys = CATEGORY_COURSES.get(category, ("ai", "data"))
    return [course_details(key) for key in keys]


def safe_job_url(url):
    try:
        parsed = urlsplit(url or "")
        return url if parsed.scheme == "https" and parsed.hostname in {
            "www.mycareersfuture.gov.sg", "mycareersfuture.gov.sg"
        } else None
    except ValueError:
        return None
