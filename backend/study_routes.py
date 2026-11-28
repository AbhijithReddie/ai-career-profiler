"""Published Singapore entry routes and next steps. Career ranking lives in guidance.py."""

from dataclasses import dataclass

from roadmaps import FALLBACK, ROADMAPS


@dataclass(frozen=True)
class Route:
    requirement: str
    study: str
    apply: str
    graduate: str = ""
    ite: str = ""
    sources: tuple = ()


AHPC = ("AHPC recognised qualifications", "https://www.ahpc.gov.sg/for-professionals/apply-for-registration/list-of-recognised-qualifications/")
SPF = ("SPF Direct-Entry Sergeant", "https://www.police.gov.sg/join-us/police-officer/direct-entry-sergeant")
SPF_INSPECTOR = ("SPF Direct-Entry Inspector", "https://www.police.gov.sg/join-us/police-officer/direct-entry-inspector")
MOE = ("MOE post-secondary pathways", "https://www.moe.gov.sg/post-secondary")
ITE = ("ITE Work-Study Diploma admission", "https://www.ite.edu.sg/current-full-time-students/progression/work-study-diploma/admission-for-work-study-diploma/")
NUS_A = ("NUS programme prerequisites for Singapore A-Levels", "https://nus.edu.sg/oam/docs/default-source/admissions/h1-h2-sdp.pdf")
SMC = ("Singapore Medical Council registration", "https://www.smc.gov.sg/for-professionals/apply-for-registration/")
COURSE_FINDER = ("MOE CourseFinder", "https://www.moe.gov.sg/coursefinder")


def allied_health(programme):
    return Route(
        "Singapore requires AHPC registration and a valid practising certificate for this profession.",
        f"Check which {programme} qualifications AHPC recognises. Open the institution’s admissions page and compare the subjects and grades it requires for your exact qualification.",
        "Match your exact award and awarding institution to the AHPC list. If your award is unlisted, ask AHPC about the registration or qualifying-exam route before applying for work.",
        "Check whether your current or completed qualification is on the AHPC list. If your degree is in another field, compare recognised entry-to-practice programmes and their degree prerequisites.",
        sources=(AHPC,),
    )


ROUTES = {
    "physiotherapist": allied_health("physiotherapy"),
    "occupational_therapist": allied_health("occupational therapy"),
    "radiographer": allied_health("diagnostic radiography"),
    "speech_therapist": allied_health("speech and language therapy"),
    "uniformed_officer": Route(
        "SPF assesses academic qualifications for Direct-Entry Sergeant. Direct-Entry Inspector asks for a pass degree in any discipline. Each intake has further selection conditions.",
        "Read the Sergeant and Inspector entry pages. Compare finishing a post-secondary qualification for Sergeant with taking a degree for Inspector.",
        "Open the SPF intake for the route you want and check the current academic, medical and other selection conditions before applying.",
        "Check the Inspector entry page against your completed or expected degree, then review the remaining selection conditions.",
        "Check the SPF Policing-Study Diploma Programme for candidates with Nitec or Higher Nitec. Review the current intake conditions.",
        (SPF, SPF_INSPECTOR),
    ),
    "firefighter": Route(
        "SCDF lists Fire and Rescue routes through Direct-Entry Sergeant or Lieutenant and a Work-Study Diploma for ITE graduates.",
        "Compare the qualification requirements for SCDF Fire and Rescue Specialist and Officer. Use the route page to plan what to complete before applying.",
        "Open the current SCDF Fire and Rescue intake for your qualification and check its medical and other selection conditions.",
        "Compare the current Direct-Entry Lieutenant requirements with your completed or expected degree.",
        "Check the SCDF Fire and Rescue Work-Study Diploma intake and whether your ITE qualification is accepted.",
    ),
    "paramedic": Route(
        "SCDF lists Paramedic Specialist and Officer routes and a separate Emergency Medical Technician route.",
        "Compare the Paramedic Specialist and Paramedic Officer intakes. Check which qualifications each accepts before choosing a course.",
        "Check the live SCDF intake for your qualification and review training, medical and other selection requirements.",
        "Check the Paramedic Officer route against your completed or expected degree and follow the current recruitment requirements.",
    ),
    "military_officer": Route(
        "SAF publishes qualifications and eligibility by service and scheme.",
        "Choose a service and officer scheme on MINDEF’s career table. Compare its academic requirements with your planned qualification.",
        "Check the latest listing for your service and scheme, including qualification, medical and recruitment requirements.",
    ),
    "customs_officer": Route(
        "Singapore Customs recruits into advertised schemes. The vacancy specifies the entry conditions.",
        "Review the qualifications in a current Singapore Customs vacancy before choosing a post-secondary route.",
        "Compare your qualification with the active Singapore Customs listing and apply through the stated recruitment channel.",
    ),
    "architect": Route(
        "BOA registration requires approved architecture education, practical experience and the applicable registration assessment.",
        "Plan the approved professional architecture sequence before you choose a degree. Compare programme prerequisites and look for any selection test or interview.",
        "Check your full architecture qualification and experience against the Board of Architects registration route.",
        "Confirm whether your current architecture programme is part of an approved sequence. If needed, check a qualifying professional master’s programme.",
    ),
    "lawyer": Route(
        "The Singapore Bar route involves meeting the Qualified Persons rules, completing the applicable examinations and meeting the relevant training and admission requirements.",
        "Shortlist law degrees recognised for the Singapore Bar. Check each school’s admissions criteria and the Qualified Persons rules before committing.",
        "Compare your exact law degree and results with SILE’s local or overseas Qualified Persons rules, then open the Part B and admission guidance that applies.",
        "If you’re studying another discipline, check recognised JD routes and the Qualified Persons rules. If you’re studying law, confirm your exact degree and results with SILE.",
        sources=(("SILE Qualified Person requirements", "https://www.sile.edu.sg/the-singapore-bar-admission-local-graduates/qualified-person-local-universities/"),),
    ),
    "teacher": Route(
        "MOE and NIE offer different teacher-training pathways. The PGDE prepares university graduates for teaching in MOE schools.",
        "Compare MOE’s undergraduate and other teacher-training pathways and choose the school level or subject you would like to teach.",
        "If you hold a degree, check MOE’s PGDE recruitment criteria and the teaching subjects for which you can apply. Otherwise, compare its undergraduate or diploma pathways.",
        "Shortlist teaching subjects aligned with your degree and check the MOE/NIE PGDE application requirements.",
        sources=(("NIE postgraduate teacher training", "https://www.ntu.edu.sg/nie/admissions/graduate-education"),),
    ),
    "preschool_teacher": Route(
        "ECDA educator certification depends on the age group and the recognised training, academic and language requirements for that certification category.",
        "Choose the age group you want to teach, then shortlist an ECDA-recognised early childhood programme for that certification category.",
        "Check your exact early childhood qualification, language evidence and target age group against ECDA’s certification requirements.",
    ),
    "special_needs_teacher": Route(
        "NIE’s Diploma in Special Education trains teachers for special education schools. Check the sponsoring school’s hiring and nomination requirements.",
        "Check current SPED school teaching vacancies for the accepted qualifications and read the NIE diploma requirements before choosing your studies.",
        "Compare your qualifications with a SPED school vacancy and ask the school how it arranges training through the NIE diploma.",
    ),
    "optometrist": Route(
        "Practising optometry in Singapore requires registration with the Optometrists and Opticians Board and the applicable certificate.",
        "Compare OOB-recognised optometry qualifications and the courses’ admission requirements before choosing a programme.",
        "Check your exact qualification against the OOB list and read the relevant registration requirements.",
    ),
    "vet": Route(
        "Veterinary practice in Singapore requires approval for the exact veterinary qualification through the applicable AVS licensing route.",
        "Before choosing a veterinary degree, check its accreditation against AVS guidance and review the school’s science prerequisites.",
        "Check the awarding school and exact veterinary qualification against AVS guidance and confirm the active licensing process before practising.",
    ),
    "pilot": Route(
        "Commercial flight crew must meet CAAS licensing and applicable medical standards. Airline cadet schemes set additional recruitment conditions.",
        "Compare cadet and approved flight-training routes. Check licence and medical requirements before paying for training.",
        "Check the CAAS commercial pilot licence and medical requirements alongside the airline or training provider’s current selection criteria.",
    ),
    "air_traffic_controller": Route(
        "Air traffic control requires the applicable CAAS licence and medical clearance. Entry recruitment has its own aptitude and training requirements.",
        "Look up CAAS’s Probationary Air Traffic Control Officer intake and compare its education requirements with your planned qualification.",
        "Check the live CAAS recruitment criteria, aptitude selection and medical process before applying.",
    ),
    "aircraft_technician": Route(
        "Certifying aircraft maintenance on Singapore-registered aircraft requires the applicable CAAS Aircraft Maintenance Licence.",
        "Compare aerospace maintenance courses and approved training pathways. Check which experience and examinations count toward the CAAS licence.",
        "Compare your maintenance training and documented experience with CAAS licensing requirements and check technician vacancies for the supervision and responsibilities they specify.",
    ),
    "ship_officer": Route(
        "Singapore ship officers need the applicable Certificate of Competency and must meet relevant training, sea-service and medical requirements.",
        "Compare a nautical studies or marine engineering cadet route for the officer role you want. Confirm its sea-time and certification pathway before enrolling.",
        "Identify the MPA Certificate of Competency for your intended rank and compare your training, sea-service record and medical evidence with its requirements.",
        sources=(("MPA crewing and certification", "https://www.mpa.gov.sg/singapore-registry-of-ships/crewing/overview-of-crewing-a-singapore-ship"),),
    ),
    "electrician": Route(
        "EMA specifies relevant practical experience and qualification or training routes for its Electrician Licence.",
        "Compare electrical training programmes with EMA’s licence routes, and plan how to gain supervised practical experience in Singapore.",
        "Compare your training and documented Singapore practical experience with EMA’s Electrician Licence requirements.",
    ),
    "real_estate_agent": Route(
        "CEA requires at least age 21, four GCE O-Level passes or accepted equivalent, the RES course and exams or accepted equivalent, and registration through a licensed agency.",
        "Compare your qualifications with CEA’s criteria and plan when you can take an approved RES course and apply for registration.",
        "Check your qualifications and age against CEA’s criteria. If you meet them, choose an approved RES course and check the exam and agency registration process.",
    ),
    "tour_guide": Route(
        "Paid in-person guiding for tourists in Singapore requires an STB tourist guide licence.",
        "Compare STB’s Tourist Guide Training Programme options. Check course entry and assessment before enrolling.",
        "Check STB’s current training, assessment and licence application requirements. Confirm eligibility with the approved training provider.",
        sources=(("STB Tourist Guide Licence", "https://www.stb.gov.sg/licensing-support/licenses/tourist-guide-licence/"),),
    ),
    "accountant": Route(
        "Public accountancy services such as statutory audit require ACRA registration as a public accountant. General accounting roles have employer-set entry criteria.",
        "Compare accounting programmes. If statutory audit is your goal, check ACRA’s public accountant requirements and how your programme leads to the professional route.",
        "Choose between general accounting roles and the public audit route. For statutory audit, check ACRA’s requirements for professional standing and experience.",
        sources=(("ACRA public accountant requirements", "https://www.acra.gov.sg/register/public-accountant/requirements-eligibility/"),),
    ),
    "financial_planner": Route(
        "Representatives providing regulated financial advice must meet the applicable MAS competency requirements.",
        "Compare finance courses and read the MAS rules for financial adviser representatives before choosing professional exams.",
        "Ask a prospective financial adviser firm which MAS competency and examination requirements apply to the advisory activities you would perform.",
    ),
    "social_worker": Route(
        "The Singapore Association of Social Workers lists recognised Social Work degrees and graduate qualifications for entry and professional accreditation.",
        "Shortlist an SASW-recognised Social Work programme and check its entry conditions and supervised placement arrangements.",
        "Compare your exact Social Work qualification and practice experience with SASW accreditation criteria and active social worker vacancies.",
        "If your degree is in another field, compare recognised graduate-entry Social Work programmes and check their prerequisites.",
        sources=(("SASW training pathway", "https://sasw.org.sg/training-pathway/"),
                 ("SASW accreditation requirements", "https://sasw.org.sg/accreditation-faq/")),
    ),
    "dietitian": Route(
        "SIT’s Dietetics and Nutrition degree is a local dietetics training route with clinical practice. Check the employer’s qualification and supervised practice requirements.",
        "Compare your qualification with SIT’s Dietetics and Nutrition admissions criteria and review the clinical placements in the programme.",
        "Check current hospital or community dietitian vacancies for accepted qualifications and clinical experience.",
        sources=(("SIT Dietetics and Nutrition", "https://www.singaporetech.edu.sg/undergraduate-programmes/dietetics-and-nutrition"),),
    ),
}

FOOD = Route(
    "SFA requires food handlers in retail and non-retail food businesses to pass WSQ Food Safety Course Level 1.",
    "Compare culinary, baking or café training relevant to the role. Check whether the course includes the required food handling training before enrolling.",
    "Check whether your responsibilities involve food handling and whether your Food Safety Course training is current, then compare the employer’s practical requirements.",
    sources=(("SFA food handler requirements", "https://www.sfa.gov.sg/food-handler-hygiene-officer/requirements-for-food-handler-hygiene-officer/requirements-for-food-handlers"),),
)
ROUTES.update(dict.fromkeys(("chef", "baker", "barista"), FOOD))

EXERCISE = Route(
    "Sport Singapore lists exercise qualifications and other standards for the National Registry of Exercise Professionals (NREP).",
    "Compare courses for the kind of exercise instruction you want to offer and check which certificates Sport Singapore accepts for NREP.",
    "Check the NREP requirements for your instruction category, then compare them with the employer or programme partner’s requirements.",
    sources=(("Sport Singapore NREP requirements", "https://www.activesgcircle.gov.sg/nrep/exercise-professionals"),),
)
ROUTES.update(dict.fromkeys(("fitness_coach", "yoga_instructor"), EXERCISE))


@dataclass(frozen=True)
class SubjectRule:
    programme: str
    subjects: frozenset
    wording: str
    count: int = 1
    uncollected_alternative: bool = False


COMPUTING = SubjectRule(
    "NUS Common Computer Science", frozenset({"math", "fmath", "computing", "physics"}),
    "an H2 pass in Mathematics, Further Mathematics, Computing or Physics, or a good H1 Mathematics pass",
    uncollected_alternative=True,
)
ENGINEERING = SubjectRule(
    "NUS common Engineering", frozenset({"math", "fmath"}), "an H2 pass in Mathematics or Further Mathematics",
)
SUBJECT_RULES = {
    **dict.fromkeys(("software_engineer", "ai_engineer", "game_developer", "cloud_engineer", "devops_engineer",
                     "mobile_developer", "web_developer", "data_engineer", "qa_engineer",
                     "blockchain_developer", "database_admin"), COMPUTING),
    **dict.fromkeys(("mechanical_engineer", "electrical_engineer", "chemical_engineer",
                     "biomedical_engineer"), ENGINEERING),
    "cybersecurity": SubjectRule("NUS Information Security", COMPUTING.subjects, COMPUTING.wording,
                                 uncollected_alternative=True),
    "food_scientist": SubjectRule("NUS Food Science and Technology",
                                  frozenset({"chem", "bio", "physics", "math", "fmath", "computing"}),
                                  "H2 passes in two of Chemistry, Biology, Physics, Mathematics, Further Mathematics or Computing", 2),
}

STUDY_AREAS = {
    "built": "built environment programmes", "business": "business programmes",
    "design": "design or media programmes", "education": "education or subject-specific programmes",
    "engineering": "engineering or applied technology programmes", "environment": "environmental or applied science programmes",
    "finance": "finance, accountancy or quantitative programmes", "health": "health or applied science programmes",
    "hospitality": "hospitality, tourism or culinary programmes", "law": "law, public policy or social science programmes",
    "marketing": "business, communications or marketing programmes", "media": "media, language or communications programmes",
    "science": "science or laboratory-based programmes", "security": "public service or relevant post-secondary programmes",
    "social": "social service or related programmes", "sports": "sport, exercise or coaching programmes",
    "tech": "computing or information technology programmes", "trades": "technical or apprenticeship programmes",
    "transport": "transport, logistics or operations programmes",
}


def next_step(title, detail, requirement, sources):
    return {"title": title, "detail": detail, "requirement": requirement, "sources": sources}


def qualification_stage(info):
    if info["level"] != "finished":
        return info["level"]
    return {"secondary": "secondary", "preu": "preu", "degree": "graduate",
            "postgrad": "graduate", "ite_diploma": "diploma_grad"}.get(info["completed"], "finished")


def subject_pathway(rule, info):
    requirement = f"The Singapore A-Level route for {rule.programme} lists {rule.wording}."
    stage = qualification_stage(info)
    if stage == "secondary":
        return next_step("Plan your subjects", "Check this example programme before choosing your pre-university subjects. Compare diploma routes too.", requirement, (NUS_A,))
    if stage != "preu":
        return None
    if info.get("track") not in {"jc", "mi"}:
        return next_step("Check your qualification’s rules",
                         f"Look up {rule.programme} for your exam board. The example subject rule applies to Singapore A-Levels.",
                         requirement, (NUS_A,))
    subjects = set(info.get("subjects", ()))
    if not subjects or "unsure" in subjects:
        return next_step("Check your transcript", "Confirm your H2 subjects and grades before comparing them with the programme rules.", requirement, (NUS_A,))
    if len(subjects & rule.subjects) >= rule.count:
        return next_step("Subject combination matches",
                         f"Your selected H2 subjects match one listed combination for {rule.programme}. Check your grades and the other admission conditions.",
                         requirement, (NUS_A,))
    if rule.uncollected_alternative:
        return next_step("Check the H1 Mathematics route",
                         f"Your selected H2 subjects do not establish this route to {rule.programme}. Check whether you have the required H1 Mathematics result or compare other programmes.",
                         requirement, (NUS_A,))
    return next_step("Check a missing prerequisite",
                     f"Compare the H2 subjects you can take with the listed {rule.programme} prerequisites, or check another programme or diploma route.",
                     requirement, (NUS_A,))


def pathway_for(career_id, name, category, info):
    stage = qualification_stage(info)
    roadmap = ROADMAPS.get(career_id, FALLBACK)
    route = ROUTES.get(career_id)
    if route:
        if stage == "ite" and route.ite:
            title, detail = "Check the ITE entry route", route.ite
        elif stage in {"graduate", "ug", "pg"} and route.graduate:
            title, detail = "Check the degree route", route.graduate
        elif info["level"] == "finished" and stage not in {"secondary", "preu"}:
            title, detail = "Check the next entry requirement", route.apply
        else:
            title, detail = "Plan the qualification route", route.study
        return next_step(title, detail, route.requirement, route.sources or tuple(roadmap["sources"][:2]))

    rule = SUBJECT_RULES.get(career_id)
    if rule:
        pathway = subject_pathway(rule, info)
        if pathway:
            return pathway

    area = STUDY_AREAS[category]
    if stage == "secondary":
        title = "Compare post-secondary routes"
        detail = f"Use CourseFinder to shortlist {area}. Compare their subject and grade requirements, then use this roadmap to see which course content is relevant to {name}."
        sources = (MOE, COURSE_FINDER)
    elif stage == "preu":
        title = "Compare course entry requirements"
        detail = f"Shortlist {area} connected to {name}. Check each course’s rules for your exact qualification and compare any subjects, grades or selection tasks it asks for."
        sources = (COURSE_FINDER,)
    elif stage == "ite":
        title = "Check ITE progression"
        detail = f"Find a related diploma or work-study option in {area}. Check which ITE courses and grades it accepts, then compare the roles it prepares you for."
        sources = (ITE, COURSE_FINDER)
    elif stage in {"poly", "diploma_grad"}:
        title = "Check diploma progression"
        detail = f"Compare a junior role connected to {name} with a further course in {area}. Check the vacancy’s requirements or the course’s accepted diploma list."
        sources = (COURSE_FINDER,)
    elif stage in {"ug", "pg"}:
        title = "Compare graduate entry routes"
        detail = f"Find an internship, graduate role or specialist course connected to {name}. Compare its accepted majors and required work samples or experience with your degree and this roadmap."
        sources = ()
    else:
        title = "Check a first role"
        detail = f"Compare recent Singapore vacancies connected to {name}. Note which qualifications and experience recur, then use the first roadmap milestone to plan one way to build the evidence they ask for."
        sources = ()
    return next_step(title, detail, "Use the current course or vacancy to confirm the qualifications, experience and selection criteria for the route you choose.",
                     (*sources, *roadmap["sources"][:1]))
