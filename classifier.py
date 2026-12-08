"""Decide which emails are placement-related, from the sender and subject only.

Two rules, checked in order:
1. TRUSTED_SENDERS: mail from a known placement-cell address is always important.
2. PLACEMENT_KEYWORDS: for anyone else, the subject must contain a placement word
   and none of the EXCLUDE_KEYWORDS (common false positives such as exam notices).

To tune the filter for your college, edit the three lists below. On GitHub you can do
this in the browser: open this file, click the pencil icon, edit, then "Commit changes".
"""

# Sender addresses (or parts of them) that are always placement-related. Lower case.
TRUSTED_SENDERS = [
    "students.cdc2027@vitap.ac.in",
    "cdc",  # safety net: any address containing "cdc"
]

# Words in the subject that suggest a placement or internship mail (case-insensitive).
PLACEMENT_KEYWORDS = [
    "placement", "internship", "intern", "recruitment", "recruiter",
    "hiring", "drive", "shortlist", "shortlisted", "selection",
    "selected", "interview", "ppo", "dream company", "dream internship",
    "super dream", "offer letter", "job opening", "campus drive",
    "walk-in", "pool campus",
]

# If any of these appear in the subject, the keyword rule does not fire
# (academic and hostel notices that share words like "registration" or "selection").
EXCLUDE_KEYWORDS = [
    "arrear", "examination", "re-examination", "fat ", "hall ticket",
    "hostel", "mess", "fee due", "attendance", "cgpa", "backlog",
]


def is_trusted_sender(from_address: str) -> bool:
    from_lower = (from_address or "").lower()
    return any(trusted in from_lower for trusted in TRUSTED_SENDERS)


def matches_keywords(subject: str) -> bool:
    subject_lower = (subject or "").lower()
    return any(keyword in subject_lower for keyword in PLACEMENT_KEYWORDS)


def matches_exclusions(subject: str) -> bool:
    subject_lower = (subject or "").lower()
    return any(keyword in subject_lower for keyword in EXCLUDE_KEYWORDS)


def classify_email(from_address: str, subject: str) -> dict:
    """Return {"important": bool, "reason": "trusted_sender" | "keyword_match" | "no_match"}."""
    if is_trusted_sender(from_address):
        return {"important": True, "reason": "trusted_sender"}
    if matches_keywords(subject) and not matches_exclusions(subject):
        return {"important": True, "reason": "keyword_match"}
    return {"important": False, "reason": "no_match"}


if __name__ == "__main__":
    examples = [
        ("students.cdc2027@vitap.ac.in", "Clayfin - Shortlisted list - Reg"),
        ("newsletter@economictimesnews.com", "D-St banks on TACO trade"),
        ("someuser@gmail.com", "Reminder: hostel mess fee due"),
        ("hr@somecompany.com", "You're shortlisted for the next round"),
        ("coe@vitap.ac.in", "Deadline Extended - Registration for Regular Arrear Examinations"),
    ]
    for sender, subject in examples:
        print(f"{classify_email(sender, subject)}  <-  {sender} | {subject}")
