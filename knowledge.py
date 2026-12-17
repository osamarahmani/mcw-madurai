from dataclasses import dataclass


SITE = "https://mcw-madurai.ac.in"
SOURCES = {
    "home": ("College website", "/"),
    "about": ("About the college", "/about/"),
    "establishment": ("College establishment date", "/wp-content/uploads/2022/05/SSR-2nd-Cycle.pdf#page=9"),
    "admissions": ("Admission procedure", "/admission-proceedure1/"),
    "apply": ("Online admission", "/mcw_adm/login_adm.php"),
    "programmes": ("Programmes offered", "/programme-offered/"),
    "departments": ("Departments", "/mcw-dept/"),
    "contact": ("College contact page", "/contact/"),
    "facilities": ("Campus facilities", "/gallery/infrastructure-2/"),
    "library": ("Central library", "/central-library/"),
    "hostel": ("AISHE 2023–24 report", "/wp-content/uploads/2025/02/AISHE-23-24-.pdf#page=2"),
    "placement": ("Placement Cell", "/placementcell/"),
    "counselling": ("Counselling Cell", "/counselling/"),
    "sports": ("Sports and games", "/mcw-sports-2/"),
    "calendar": ("Academic calendar", "/academic-calendar/"),
    "events": ("College events", "/events/"),
    "exams": ("Examination Cell", "/mcw-exam/"),
    "certificates": ("Certificate courses", "/certificatecourse/"),
    "refund": ("Fee refund policy", "/fee-refund-policy/"),
    "scholarship": ("Scholarship policy document", "/wp-content/uploads/2024/06/policy-Document.pdf"),
}


@dataclass(frozen=True)
class Entry:
    title: str
    terms: str
    text: str
    sources: tuple[str, ...]


ENTRIES = {
    "about": Entry("About the college", "about mcw|about college|about the college|about this college|about mangayarkarasi|college history|founder|founded|established|establishment|college started|when did the college start|when did college start|when did mcw start|what is mcw",
        "Mangayarkarasi College of Arts and Science for Women was established on 1 September 1997. Its founder was Amarar Pitchiah Pillai. The college is in Paravai, Madurai, and was established to expand access to higher education for rural women.", ("establishment", "about")),
    "accreditation": Entry("Affiliation and accreditation", "accreditation|naac|accredited|affiliated|affiliation|madurai kamaraj university|ugc|iso",
        "The college is affiliated with Madurai Kamaraj University. Its website lists an ‘A’ grade from NAAC in its third cycle, UGC Section 2(f) status, and ISO 9001:2015 certification.", ("home", "about")),
    "admissions": Entry("How to apply", "how do i apply|how to apply|apply online|apply for admission|new registration|admission process|admission procedure|admissions|admission|apply|registration|prospectus|application form|online application|join the college",
        "Start at the college’s Online Admission portal. Choose New Registration if you’re a new applicant. Check the admission procedure page for programme-specific eligibility and the documents you’ll need.", ("apply", "admissions")),
    "documents": Entry("Admission documents", "documents|mark sheet|marksheet|transfer certificate|aadhaar|migration certificate|what do i need to bring",
        "The college asks applicants to submit these documents at admission:\n\n- Class 10 and Class 12/HSC mark sheets\n- Transfer and conduct certificates\n- Community certificate, if applicable\n- Migration certificate for CBSE or other-state applicants\n- Six passport-size photos\n- A copy of the Aadhaar card", ("admissions",)),
    "eligibility": Entry("Admission eligibility", "eligibility|eligible|cutoff|cut off|minimum marks|required marks|admission criteria|entry requirements|minimum percentage|marks required",
        "Eligibility depends on the programme you choose. The college lists qualifying subjects and marks for each degree on its admission procedure page. Which programme are you interested in?", ("admissions",)),
    "programmes": Entry("Programmes offered", "what courses can i study|what courses|courses offered|available courses|programmes offered|programs offered|degree list|course list|courses|degrees|programmes|programs|what can i study|what degrees|what programmes|what programs",
        "The college lists 15 undergraduate programmes and 6 postgraduate programmes. Undergraduate options span arts, commerce, management, sciences, computing and fashion technology. Postgraduate options include M.A., M.Com. and M.Sc. degrees.", ("programmes",)),
    "undergraduate": Entry("Undergraduate courses", "undergraduate|under graduate|ug courses|ug programmes|ug programs|bachelor degrees|bachelors|ug degree|ug",
        "The undergraduate programmes listed by the college are:\n\n- B.A. in English, Tamil or History\n- B.Sc. in Computer Science, Computer Science (AI), Computer Science (Data Science & Analytics), Mathematics, Physics, Chemistry, or Costume Design & Fashion Technology\n- B.Com. (General), B.Com. (Computer Applications), or B.Com. (Professional Accounting)\n- B.B.A. and B.C.A.", ("programmes",)),
    "postgraduate": Entry("Postgraduate courses", "postgraduate|post graduate|pg courses|pg programmes|pg programs|masters|master degrees|pg degree|pg",
        "The college lists six postgraduate programmes: M.Sc. Computer Science, M.Sc. Mathematics, M.Com., M.Com. (Computer Applications), M.A. English, and M.A. Tamil.", ("programmes",)),
    "departments": Entry("Academic departments", "department|departments|faculties|academic departments",
        "The departments page lists subject areas including Tamil, English, History, Computer Science, AI, Data Science, Computer Applications, Chemistry, Physics, Commerce, Mathematics, Business Administration, and Costume Design & Fashion Technology.", ("departments",)),
    "contact": Entry("Contact the college", "contact the college|college office|phone number|telephone|mobile number|contact|email|e mail|phone|number to call|call the college|reach the college|get in touch",
        "For general enquiries, call +91 95007 06435 or +91 84383 06435, or email mangaiarts1997@gmail.com. The college also lists landlines +91 452 266 8635 and +91 452 266 5455.", ("contact",)),
    "location": Entry("College address", "where is the college|where is college|where is mcw|how do i get there|how can i get to|how to reach|how to get|address|location|directions|map|where is it|where are you located|college located",
        "The college is at 7-1-139, Brindhavan Nagar, Mangayarkarasi Nagar, Paravai, Madurai 625402. The college’s contact page includes a map.", ("contact",)),
    "facilities": Entry("Campus facilities", "campus life|campus facilities|available on campus|facilities|infrastructure|canteen|cafeteria|laboratory|laboratories|labs|auditorium|campus",
        "The college’s campus facilities page shows computing and science labs, a library with print and digital resources, a multipurpose auditorium, sports grounds, a cafeteria, and transport facilities.", ("facilities",)),
    "library": Entry("Central library", "library|reading hall|digital library|borrow books|question bank",
        "The Central Library provides print and digital resources, including books, e-books, journals, newspapers and question banks. It has a 150-seat reading hall and a digital section with 20 internet-connected computers.", ("library",)),
    "library-hours": Entry("Library opening hours", "library hours|library timings|library open|library opening|library close|library closing|library time|working hours of the library|library opening hours",
        "The library lists these hours: 9 a.m.–5 p.m. on working days, 9 a.m.–6 p.m. on exam days, and 9 a.m.–4 p.m. during vacations. It is closed on Sundays and national holidays.", ("library",)),
    "hostel": Entry("Student hostel", "hostel|residence|accommodation|dormitory|dorm|stay on campus",
        "The college’s 2023–24 AISHE report lists a girls’ hostel called Nightingale. Contact the college for current room availability and charges.", ("hostel", "contact")),
    "transport": Entry("College transport", "transport|transportation|college bus|buses|bus|commute|bus service",
        "The college lists transport among its campus facilities. Contact the college to confirm current routes and timings.", ("facilities", "contact")),
    "placement": Entry("Placements and career training", "placement|placements|placement training|recruitment|job support|career guidance|resume|mock interview|interview training|job training",
        "The Placement and Career Development Cell offers career guidance and recruitment preparation. Its page describes a three-day annual programme for final-year UG and PG students covering interviews, group discussions, corporate etiquette, and mock interviews.", ("placement",)),
    "counselling": Entry("Student counselling", "counselling|counseling|academic support|personal guidance|student support",
        "The college has a Counselling Cell with faculty from several departments. It supports students in their academic and non-academic development.", ("counselling",)),
    "sports": Entry("Sports and games", "sports|sports facilities|athletics|games|physical education|fitness",
        "The college lists sports grounds and both indoor and outdoor activities. Its Sports and Games page has details about the activities and achievements.", ("facilities", "sports")),
    "calendar": Entry("Academic calendar", "academic calendar|college calendar|term dates|semester dates|academic year schedule|college holidays|semester start",
        "The college publishes its academic calendar on the Academic Calendar page. Open it for the dates shown on the calendar.", ("calendar",)),
    "events": Entry("College events", "events|event|seminar|workshop|college news|latest news|college festival",
        "The college posts campus activities on its Events page and highlights news on the homepage.", ("events", "home")),
    "exams": Entry("Examination rules", "exam rules|examination cell|exam instructions|hall ticket|exam|examination",
        "The Examination Cell says hall tickets depend on meeting attendance and other requirements. Candidates should sit in their allotted seats at least 10 minutes before an exam begins and write in blue or black ink.", ("exams",)),
    "certificates": Entry("Certificate courses", "certificate courses|certificate course|short courses|tally|power bi|advanced excel|digital marketing|robotics|drone technology",
        "Examples on the college’s certificate course page include Robotics and Drone Technology, Tally, Power BI, Advanced Excel, Data Analytics, and Digital Marketing. The page lists the dates for the published batches.", ("certificates",)),
    "refund": Entry("Fee refund policy", "refund|fee refund|withdrawal policy",
        "The college provides a Fee Refund Policy page. Check the published policy for the applicable conditions or contact the college office.", ("refund", "contact")),
    "scholarship": Entry("Scholarships and fee concessions", "scholarship|scholarships|fee concession|financial aid",
        "The college publishes a scholarship policy that describes fee concessions for eligible students. Contact the college office to confirm which schemes are available for your admission year and how to apply.", ("scholarship", "contact")),
}


UG_MATH = "Applicants need Class 12 in the science stream with Mathematics and a score above 60%."
PG_GENERAL = "The admissions page asks for a degree from a recognised university and a score above 60% in Part III papers."

COURSE_GROUPS = (
    ("B.C.A.", "bca|b c a|bachelor of computer applications", "Applicants need Class 12 in any stream, Mathematics or Business Mathematics, and a score above 55%."),
    ("B.B.A.", "bba|b b a|bachelor of business administration|business administration", "Applicants need Class 12 in any stream with a score above 55%."),
    ("B.Sc. Computer Science, including AI and Data Science & Analytics", "bsc computer science|b sc computer science|bsc cs|b sc cs|artificial intelligence|data science|computer science|bsc ai|b sc ai", f"{UG_MATH} The college reserves two-thirds of seats for applicants who studied Computer Science in Class 12 and one-third for those who did not."),
    ("B.Sc. Mathematics or Physics", "bsc mathematics|b sc mathematics|bsc maths|b sc maths|bsc physics|b sc physics|mathematics|maths|physics", UG_MATH),
    ("B.Sc. Chemistry", "bsc chemistry|b sc chemistry|chemistry", "Applicants need Class 12 in the science stream and a score above 60%."),
    ("B.Sc. Costume Design & Fashion Technology", "costume design|costume designing|fashion design|fashion technology", "Applicants need Class 12 in any stream with a score above 55%."),
    ("B.A. English, Tamil or History", "ba english|b a english|ba tamil|b a tamil|ba history|b a history|english degree|tamil degree|history degree", "Applicants need Class 12 in any stream with a score above 55%."),
    ("B.Com. General, Computer Applications or Professional Accounting", "bcom|b com|bachelor of commerce|professional accounting", "Applicants need Class 12 in the commerce stream with Commerce and Accountancy and a score above 60%. The college reserves 20% of seats for commerce vocational applicants."),
    ("M.Sc. Mathematics", "msc maths|m sc maths|msc mathematics|m sc mathematics", f"{PG_GENERAL} Mathematics must have been the main subject in the undergraduate degree."),
    ("M.A. English, M.A. Tamil, M.Com., or M.Sc. Computer Science", "ma english|m a english|ma tamil|m a tamil|mcom|m com|msc computer science|m sc computer science|msc cs|m sc cs", PG_GENERAL),
)

for index, (name, terms, requirements) in enumerate(COURSE_GROUPS):
    ENTRIES[f"degree-{index}"] = Entry(name, terms, f"The college offers {name}. {requirements}", ("programmes", "admissions"))
