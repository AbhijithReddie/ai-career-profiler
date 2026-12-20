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
