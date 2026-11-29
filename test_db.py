import sys
sys.path.insert(0, "src")
from database import create_tables, add_job, get_jobs, update_job, status_summary

create_tables()

print("Insert 1:", add_job("test", "PwC", "Oracle MDM Developer", "Gurugram",
                           "https://example.com/job1", "Oracle MDM, SQL, OUAF"))
print("Insert duplicate:", add_job("test", "PwC", "Oracle MDM Developer", "Gurugram",
                                   "https://example.com/job1"))

job = get_jobs("NEW")[0]
update_job(job["id"], status="FILTERED")

for row in status_summary():
    print(row["status"], row["total"])
