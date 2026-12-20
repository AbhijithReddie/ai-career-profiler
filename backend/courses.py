"""Careers the coach suggests and lets players search for.

Only careers that BELLS short courses, SCTP programmes and diplomas lead into are offered
(software and AI, data, cybersecurity, digital marketing, business and project roles,
procurement and supply chain, finance, training, content and baking). The course names are
never shown to the player; they only decide which careers are in scope.
"""

# career id -> specific job titles the player can also search for
COURSE_TITLES = {
    # AI-Powered Software Engineering, Full Stack, Vibe Coding, Python, Angular, Azure Developer
    "software_engineer": ["Full Stack Developer", "Backend Developer", "Frontend Developer", "Python Developer",
                          "Java Developer", "Blockchain Developer", "Solutions Architect"],
    "web_developer": ["Website Developer", "WordPress Developer", "Frontend Web Developer"],
    "mobile_developer": ["Android Developer", "iOS Developer", "App Developer"],
    "qa_engineer": ["QA Analyst", "Test Automation Engineer"],
    "cloud_engineer": ["Azure Cloud Engineer", "Cloud Solutions Architect", "Cloud Administrator"],
    "devops_engineer": ["Site Reliability Engineer", "Platform Engineer"],
    # Agentic AI Specialist, AI Agent, RPA, Azure AI Engineer, AI Essentials
    "ai_engineer": ["Machine Learning Engineer", "Generative AI Engineer", "Agentic AI Specialist",
                    "AI Solutions Specialist", "RPA Developer", "Automation Specialist", "Prompt Engineer"],
    # Data Analytics with AI Tools, Data Storytelling, Tableau, Data Science
    "data_analyst": ["Business Intelligence Analyst", "Reporting Analyst", "Tableau Developer", "Power BI Developer"],
    "data_scientist": ["Applied Data Scientist", "Analytics Consultant"],
    "data_engineer": ["ETL Developer", "Analytics Engineer"],
    # Cybersecurity Professional, Penetration Testing & Ethical Hacking, CISSP, PDPA
    "cybersecurity": ["Ethical Hacker", "Penetration Tester", "Security Analyst", "SOC Analyst",
                      "Cloud Security Engineer", "Security Architect"],
    "risk_compliance": ["Data Protection Officer", "Risk Analyst", "IT Auditor", "Compliance Executive"],
    # Digital Marketing with AI, Social Media Marketing, TikTok, Shopee Livestreaming, Website without Coding
    "digital_marketer": ["SEO Specialist", "Performance Marketer", "Email Marketing Specialist", "Growth Marketer",
                         "Digital Marketing Executive"],
    "social_media_manager": ["Social Media Executive", "Community Manager", "TikTok Content Strategist"],
    "content_creator": ["Livestream Host", "Digital Content Producer", "Influencer Marketing Specialist"],
    "video_editor": ["Videographer", "Drone Videographer", "Multimedia Producer"],
    "ecommerce_manager": ["E-commerce Executive", "Online Store Manager", "Marketplace Specialist"],
    "brand_manager": ["Marketing Executive", "Marketing Manager", "Brand Executive"],
    "ux_designer": ["UI Designer", "UX Researcher", "No-code Website Designer"],
    # AI-Enhanced IT Sales & Digital Prospecting
    "sales": ["Business Development Executive", "Key Account Manager", "IT Sales Executive",
              "Pre-sales Consultant", "Inside Sales Representative"],
    # Business Digitalisation, Digital Leadership & AI Strategy, PMP, PRINCE2, Scrum, CBAP, ITIL, Lean Six Sigma
    "business_analyst": ["IT Business Analyst", "Digital Transformation Analyst", "Process Analyst"],
    "project_manager": ["IT Project Manager", "Scrum Master", "Programme Manager", "Agile Coach"],
    "product_manager": ["Digital Product Manager", "Product Owner"],
    "operations_manager": ["IT Service Manager", "Continuous Improvement Manager", "Lean Six Sigma Specialist"],
    "consultant": ["Digital Transformation Consultant", "IT Consultant", "Business Consultant",
                   "Strategy Consultant"],
    "entrepreneur": ["Small Business Owner", "Online Seller", "Startup Founder"],
    # Digital Procurement & Supply Technologies
    "procurement": ["Procurement Manager", "Buyer", "Sourcing Specialist", "Supply Planner"],
    "logistics_manager": ["Supply Chain Manager", "Supply Chain Analyst", "Warehouse Manager", "Inventory Planner"],
    # AI-Enabled Finance & Digital Transformation, ACCA
    "accountant": ["Chartered Accountant", "Auditor", "Tax Accountant", "Accounts Executive"],
    "financial_analyst": ["FP&A Analyst", "Finance Business Partner", "Credit Analyst", "Finance Manager"],
    # Performance-Based Coaching, Breakthrough Presentations, NLP Practitioner
    "corporate_trainer": ["Adult Educator", "Workplace Coach", "Technical Trainer", "Instructional Designer"],
    # BELLS Baking Studio
    "baker": ["Pastry Chef", "Home Baker", "Café Baker"],
}

COURSE_CAREERS = frozenset(COURSE_TITLES)

# Shown first in the career search before the player types anything
POPULAR = ["data_analyst", "ai_engineer", "cybersecurity", "digital_marketer", "software_engineer",
           "project_manager", "business_analyst", "procurement", "financial_analyst", "sales",
           "corporate_trainer", "baker"]


# ---------- BELLS courses shown on the phone plan page and the PDF (not on the booth screen) ----------
# Course names and links checked on bellstech.sg and bells.sg in December 2026.
TECH = "https://bellstech.sg"
BELLS = "https://bells.sg"
SHORT, SCTP, DIPLOMA, CERT = "Short course", "SCTP programme", "Diploma", "Certification course"

COURSES = {
    "ai_essentials": ("Certificate in AI Essentials", SHORT, f"{TECH}/course/generative-ai-course-singapore/"),
    "ai_agent": ("AI Agent", SHORT, f"{TECH}/course/ai-agent-course/"),
    "vibe_coding": ("Vibe Coding for Web & App Development", SHORT, f"{TECH}/vibe-coding/"),
    "website": ("Building Website Without Coding", SHORT, f"{TECH}/?post_type=course&p=7392"),
    "data_analytics": ("Data & Digital Analytics", SHORT, f"{TECH}/course/data-analytics-course-singapore/"),
    "social_media": ("Social Media Marketing with AI Tools", SHORT, f"{TECH}/course/social-media-marketing-with-ai-tools/"),
    "tiktok": ("TikTok Marketing with AI Tools", SHORT, f"{TECH}/course/grow-your-business-with-tiktok-ai/"),
    "smartphone_video": ("Smartphone Photography and Videography", SHORT,
                         f"{TECH}/course/smartphone-photography-and-videography/"),
    "drones": ("Learn to Fly Drones & Master Aerial Cinematography", SHORT, f"{TECH}/course/fly-drones-aerial-cinematography/"),
    "sctp_agentic_ai": ("SCTP Agentic AI Specialist", SCTP, f"{TECH}/course/sctp-agentic-ai-specialist/"),
    "sctp_software": ("SCTP Diploma in AI-Powered Software Engineering", SCTP,
                      f"{TECH}/course/sctp-diploma-in-ai-powered-software-engineering/"),
    "sctp_full_stack": ("SCTP Full Stack Developer", SCTP, f"{TECH}/?post_type=course&p=10476"),
    "sctp_it_sales": ("SCTP AI Enhanced IT Sales & Digital Prospecting Specialist", SCTP,
                      f"{TECH}/course/sctp-ai-enhanced-it-sales-digital-prospecting-specialist/"),
    "sctp_pen_testing": ("SCTP Diploma in Penetration Testing & Real-World Ethical Hacking", SCTP,
                         f"{TECH}/course/sctp-diploma-in-penetration-testing-and-ethical-hacking/"),
    "sctp_cyber": ("SCTP Cybersecurity Professional", SCTP, f"{TECH}/course/sctp-cybersecurity-professional/"),
    "sctp_data_science": ("SCTP Data Science Professional", SCTP, f"{TECH}/?post_type=course&p=18872"),
    "sctp_business_digital": ("SCTP Business Digitalisation Specialist", SCTP, f"{TECH}/?post_type=course&p=1169"),
    "sctp_digital_marketing": ("SCTP Diploma in Digital Marketing with AI Integration", SCTP,
                               f"{TECH}/course/sctp-diploma-in-digital-marketing-with-ai-integration/"),
    "dip_leadership": ("Diploma in Digital Leadership and AI Driven Strategy", DIPLOMA,
                       f"{TECH}/course/diploma-in-digital-leadership-and-ai-driven-strategy/"),
    "dip_procurement": ("Diploma in Digital Procurement and Supply Chain", DIPLOMA,
                        f"{TECH}/course/diploma-in-digital-procurement-and-supply-chain/"),
    "dip_finance": ("Diploma in AI-Enabled Finance and Digital Transformation", DIPLOMA, f"{BELLS}/diploma-ai-finance/"),
    "acca": ("ACCA", CERT, f"{BELLS}/acca/"),
    "pmp": ("PMP® Certification Training", CERT, f"{BELLS}/courses/pmp-certification-training/"),
    "scrum": ("Certified ScrumMaster (CSM)", CERT, f"{BELLS}/courses/certified-scrummaster-csm/"),
    "lean_six_sigma": ("Lean Six Sigma Green Belt", CERT, f"{BELLS}/courses/lean-six-sigma-green-belt/"),
    "itil": ("ITIL® 4 Foundation", CERT, f"{BELLS}/courses/itil-4-foundation/"),
    "cbap": ("Certified Business Analysis Professional (CBAP)", CERT, f"{BELLS}/courses/cbap-certification/"),
    "coaching": ("Mastering Performance Based Coaching", SHORT,
                 f"{BELLS}/courses/performance-based-coaching-for-career-growth-personal-development/"),
    "pdpa": ("Fundamentals of the Personal Data Protection Act (PDPA)", SHORT,
             f"{BELLS}/courses/fundamentals-of-the-personal-data-protection-act-pdpa/"),
    "cissp": ("CISSP Certification Training", CERT, f"{BELLS}/courses/cissp-certification/"),
    "python": ("Python Training", SHORT, f"{BELLS}/courses/python-training/"),
    "storytelling": ("Data Storytelling and Visualisation", SHORT, f"{BELLS}/courses/data-storytelling-and-visualisation/"),
    "azure_developer": ("Microsoft Azure Developer Associate (AZ-204)", CERT,
                        f"{BELLS}/courses/azure-developer-associate-az-204/"),
    "devops": ("DevOps Engineer Programme", CERT, f"{BELLS}/courses/devops-engineer/"),
    "baking_cakes": ("Hands-on Baking: Cakes & Cookies", SHORT, f"{BELLS}/courses/hands-on-baking-of-cakes-cookies/"),
    "baking_bread": ("Café Style Breads, Tarts and Short-Crust Pastries", SHORT,
                     f"{BELLS}/courses/hands-on-baking-of-bread-and-tarts/"),
}

# career id -> the courses that build its skills, best fit first
CAREER_COURSES = {
    "software_engineer": ["sctp_software", "sctp_full_stack"],
    "web_developer": ["vibe_coding", "website"],
    "mobile_developer": ["vibe_coding", "sctp_full_stack"],
    "qa_engineer": ["sctp_software", "python"],
    "cloud_engineer": ["azure_developer", "devops"],
    "devops_engineer": ["devops", "azure_developer"],
    "ai_engineer": ["sctp_agentic_ai", "ai_agent"],
    "data_analyst": ["data_analytics", "storytelling"],
    "data_scientist": ["sctp_data_science", "python"],
    "data_engineer": ["sctp_data_science", "python"],
    "cybersecurity": ["sctp_cyber", "sctp_pen_testing"],
    "risk_compliance": ["pdpa", "cissp"],
    "digital_marketer": ["sctp_digital_marketing", "social_media"],
    "social_media_manager": ["social_media", "tiktok"],
    "content_creator": ["tiktok", "smartphone_video"],
    "video_editor": ["smartphone_video", "drones"],
    "ecommerce_manager": ["sctp_business_digital", "tiktok"],
    "brand_manager": ["sctp_digital_marketing", "social_media"],
    "ux_designer": ["website", "vibe_coding"],
    "sales": ["sctp_it_sales", "ai_essentials"],
    "business_analyst": ["cbap", "sctp_business_digital"],
    "project_manager": ["pmp", "scrum"],
    "product_manager": ["scrum", "dip_leadership"],
    "operations_manager": ["lean_six_sigma", "itil"],
    "consultant": ["dip_leadership", "sctp_business_digital"],
    "entrepreneur": ["sctp_business_digital", "website"],
    "procurement": ["dip_procurement", "ai_essentials"],
    "logistics_manager": ["dip_procurement", "lean_six_sigma"],
    "accountant": ["acca", "dip_finance"],
    "financial_analyst": ["dip_finance", "data_analytics"],
    "corporate_trainer": ["coaching", "ai_essentials"],
    "baker": ["baking_cakes", "baking_bread"],
}


def courses_for(career_id):
    """[{name, kind, url}] for the plan page and PDF; empty for careers outside the course list."""
    return [{"name": COURSES[key][0], "kind": COURSES[key][1], "url": COURSES[key][2]}
            for key in CAREER_COURSES.get(career_id, [])]
