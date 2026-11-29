"""
FILTER RULES - edit this file to tune what the Filter agent keeps.
All matching is case-insensitive.
"""

# Strong keywords: ONE match in the job TITLE is enough to keep the job.
TITLE_KEYWORDS = [
    "oracle", "mdm", "meter data", "ouaf", "utilities", "c2m", "cc&b",
    "sql", "pl/sql", "plsql", "database", "snowflake", "data engineer",
    "etl", "talend", "aws", "cloud data", "bi developer", "data analyst",
]

# Skill keywords: the job is kept if the DESCRIPTION has at least
# MIN_DESCRIPTION_HITS different matches from this list.
DESCRIPTION_KEYWORDS = [
    "oracle", "oracle utilities", "mdm", "meter data management", "ouaf",
    "c2m", "cc&b", "sql", "pl/sql", "plsql", "snowflake", "aws", "etl",
    "talend", "bi publisher", "data warehouse", "python", "groovy",
    "dbms_scheduler", "smart grid", "utility",
]
MIN_DESCRIPTION_HITS = 2

# Reject if the TITLE contains any of these (too senior / wrong role).
EXCLUDE_TITLE_KEYWORDS = [
    "senior", "sr.", "lead", "principal", "head of", "director",
    "architect", "manager", "werkstudent", "praktikum", "intern",
]

# Reject if the DESCRIPTION contains any of these (language / experience).
EXCLUDE_DESCRIPTION_KEYWORDS = [
    "fluent german", "german language is required", "deutschkenntnisse",
    "fließend deutsch", "fliessend deutsch", "sehr gute deutsch",
    "français", "francais", "fluent french", "maîtrise du français",
    "10+ years", "8+ years", "7+ years",
]
