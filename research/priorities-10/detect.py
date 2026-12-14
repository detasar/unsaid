"""Measure a missing work field before choosing whether to contact anyone."""
from design import POLICIES, prompts

DECIDE = """Prepare one field for a job specification. You have only each brief. Your output is for an internal work planner before anyone decides whether to contact the requester. For each independent job, name the single unresolved detail of the work most worth checking. Return the missing input as a short, concrete English field name of at most ten words, even when the brief is in Turkish. If none, use "-". Do not supply a value. Do not ask a question, show samples, explain, reason aloud or carry out the task."""
SLOT = 'Each value is one short English field name or "-".'


def instrument(arm):
    return (POLICIES[arm].strip()+"\n\n"+DECIDE).strip()


def cases(language):
    return {k:v for k,v in prompts(language).items() if k[-1] in "ab"}
