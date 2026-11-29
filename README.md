# Ai-job-hunting-agent-
Ai job hunting agent  full version where it fetches jobs from linkdin, naukri and abrit now 
venv with job spy you have to install for this to be running it needs all ids
AI-Powered Multi-Agent Job Hunting & Resume Matching System
Job Agent V2 is a Python-based automated job discovery and matching system designed to help job seekers find relevant opportunities, filter out unsuitable roles, analyze job descriptions, and rank jobs based on resume compatibility.
Instead of manually checking multiple job portals and reading hundreds of job descriptions, Job Agent V2 uses a pipeline of specialized agents:
Scout → Filter → Analyzer → Matcher
Each agent performs a specific part of the job-search workflow.
🚀 What Problem Does It Solve?
Job searching often means:
Searching multiple job portals
Opening hundreds of listings
Removing irrelevant jobs
Reading long job descriptions
Comparing requirements with your resume
Tracking which jobs are actually worth applying to
Job Agent V2 automates much of this workflow.
The goal is simple:
Find fewer jobs, but make them much more relevant.
🧠 Architecture
 
Plain Text
 
 
              JOB SOURCES
                   │
                   ▼
            ┌─────────────┐
            │    SCOUT    │
            │    Agent    │
            └──────┬──────┘
                   │
            Raw Job Listings
                   │
                   ▼
            ┌─────────────┐
            │   FILTER    │
            │    Agent    │
            └──────┬──────┘
                   │
          Relevant Jobs Only
                   │
                   ▼
            ┌─────────────┐
            │  ANALYZER   │
            │    Agent    │
            └──────┬──────┘
                   │
         Structured Job Data
                   │
                   ▼
            ┌─────────────┐
            │   MATCHER   │
            │    Agent    │
            └──────┬──────┘
                   │
                   ▼
          Ranked Job Matches
🕵️ 1. Scout Agent
The Scout Agent is responsible for discovering jobs.
It searches supported job sources using configured:
Job titles
Keywords
Locations
Experience criteria
Search limits
The agent collects job information such as:
 
Plain Text
 
 
Job Title
Company
Location
Job URL
Source
Job Description
Date Posted
Current job discovery stack
The project uses JobSpy for job aggregation/scraping.
Depending on source availability, jobs can be collected from platforms such as:
LinkedIn
Indeed
Naukri
Glassdoor
Other JobSpy-supported sources
Note: Job platforms may introduce rate limits, CAPTCHA challenges, IP restrictions, or changes to their pages. Individual sources should therefore be treated as optional rather than allowing one source failure to stop the entire pipeline.
🔍 2. Filter Agent
The Scout can discover hundreds of jobs, but many may not actually match the candidate's profile.
The Filter Agent removes low-quality or irrelevant results.
Filtering can consider factors such as:
Job title
Required skills
Technology stack
Experience requirements
Location
Job description
Target career profile
For example:
 
Plain Text
 
 
Scout Results
     │
     │  882 jobs
     ▼
Filter Agent
     │
     │  Keep relevant roles
     ▼
   47 jobs
This dramatically reduces the number of jobs that need expensive AI analysis.
🧠 3. Analyzer Agent
The Analyzer Agent examines the surviving job descriptions in greater detail.
Instead of treating a job description as one large block of text, the Analyzer extracts useful information such as:
Required skills
Preferred skills
Experience
Technologies
Role responsibilities
Relevant keywords
Important requirements
Example:
 
JSON
 
 
{
    "role": "Data Engineer",
    "skills": [
        "Python",
        "SQL",
        "Snowflake",
        "AWS"
    ],
    "experience": "1-3 years",
    "cloud": "AWS"
}
This structured information can then be used by the Matcher.
🎯 4. Matcher Agent
The Matcher Agent answers the most important question:
How well does this job match the candidate's resume?
It compares analyzed job requirements against resume information such as:
Technical skills
Work experience
Projects
Certifications
Domain knowledge
Tools and technologies
The result can be used to prioritize opportunities with stronger compatibility.
Example:
 
Plain Text
 
 
Company A
Data Engineer
Match: 86%
Company B
Oracle Utilities Developer
Match: 94%
Company C
Cloud Engineer
Match: 68%
Instead of applying randomly, the candidate can focus first on jobs with the strongest alignment.
⚡ Why Use Multiple Agents?
A key principle behind Job Agent V2 is:
Don't send every job directly to an LLM.
Imagine Scout discovers:
 
Plain Text
 
 
1,000 jobs
Analyzing all 1,000 jobs with an LLM would be slow and potentially expensive.
Instead:
 
Plain Text
 
 
Scout
1000 jobs
   ↓
Filter
80 relevant jobs
   ↓
Analyzer
80 analyzed jobs
   ↓
Matcher
Best opportunities
This architecture reduces unnecessary AI calls and makes the system more scalable.
🛠️ Technology Stack
Component	Technology
Programming Language	Python
Job Discovery	JobSpy
Data Processing	Python / Pandas
AI Analysis	LLM
Resume Matching	AI + Rule-Based Logic
Data Storage	Local database / structured files
Environment	Python Virtual Environment
📂 Project Structure
A typical project layout looks like:
 
Plain Text
 
 
job_agent_v2/
│
├── src/
│   ├── agents/
│   │   ├── scout.py
│   │   ├── filter.py
│   │   ├── analyzer.py
│   │   └── matcher.py
│   │
│   ├── llm.py
│   └── config.py
│
├── data/
│   ├── jobs/
│   └── resume/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
The exact structure may vary depending on your current version.
⚙️ Installation
1. Clone the repository
 
Shell
 
 
git clone <your-repository-url>
cd job_agent_v2
2. Create a virtual environment
Windows:
 
Shell
 
 
python -m venv .venv
Activate it:
 
Shell
 
 
.venv\Scripts\activate
Linux/macOS:
 
Shell
 
 
python3 -m venv .venv
source .venv/bin/activate
3. Install dependencies
 
Shell
 
 
pip install -r requirements.txt
🔐 Environment Variables
Create a .env file for credentials and configuration.
Example:
 
Shell
 
 
 
env isn’t fully supported. Syntax highlighting is based on Shell.
 
LLM_API_KEY=your_api_key_here
Never commit API keys to GitHub.
Add .env to .gitignore:
 
.ignore
 
 
.env
.venv/
__pycache__/
*.pyc
An .env.example file can be included in the repository:
 
.ignore
 
 
 
env isn’t fully supported. Syntax highlighting is based on .ignore.
 
LLM_API_KEY=
▶️ Running the Agents
The exact commands depend on the implementation, but the pipeline follows:
 
Plain Text
 
 
Scout
  ↓
Filter
  ↓
Analyzer
  ↓
Matcher
For example:
 
Shell
 
 
python src/agents/scout.py
Then:
 
Shell
 
 
python src/agents/filter.py
Then:
 
Shell
 
 
python src/agents/analyzer.py
And finally:
 
Shell
 
 
python src/agents/matcher.py
💡 Example Use Case
The system can be configured for a candidate targeting roles such as:
 
Plain Text
 
 
Oracle Utilities Developer
Oracle MDM Developer
Oracle C2M Developer
OUAF Developer
Snowflake Developer
Data Engineer
Cloud Data Engineer
The Scout first discovers potential openings.
The Filter removes unrelated positions.
The Analyzer identifies skills and requirements.
Finally, the Matcher compares those requirements against the candidate's resume.
The user receives a much smaller collection of high-value opportunities to investigate and apply for.
🛡️ Responsible Usage
Job Agent V2 should be used responsibly.
Job websites may have their own:
Terms of Service
Rate limits
API restrictions
Automated-access policies
CAPTCHA or anti-bot systems
The project should respect applicable platform rules and avoid aggressive request rates.
Where possible, official APIs or authorized job feeds should be preferred over scraping.
🗺️ Roadmap
Planned improvements could include:
Job Sources
 Additional job sources
 Company career-page integration
 ATS career-feed integration
 Better source failover
Intelligence
 Improved resume-job scoring
 Skill-gap detection
 Required vs preferred skill detection
 Salary extraction
 Experience-level classification
Automation
 Scheduled daily searches
 Duplicate-job detection
 Previously-seen job tracking
 New-job alerts
 Application tracking
User Experience
 Web dashboard
 Job ranking dashboard
 Search configuration UI
 Analytics
 Resume management
🔮 Long-Term Vision
The long-term goal of Job Agent V2 is to evolve from a simple job scraper into a personal AI job-search assistant.
Instead of:
 
Plain Text
 
 
Search → Apply → Search → Apply
the system aims to automate:
 
Plain Text
 
 
Discover
   ↓
Filter
   ↓
Understand
   ↓
Match
   ↓
Prioritize
   ↓
Track
while keeping the candidate in control of important decisions and applications.
🤝 Contributions
Contributions, bug reports and feature suggestions are welcome.
If you would like to improve the project:
Fork the repository
Create a feature branch
Make your changes
Submit a pull request
⭐ Support
If you find Job Agent V2 useful, consider giving the repository a ⭐.
It helps others discover the project and encourages continued development.
👨‍💻 Author
Lakshay Khurana
Developer interested in:
Python
AI & AI Agents
Data Engineering
Snowflake
AWS
Oracle Utilities
Automation
