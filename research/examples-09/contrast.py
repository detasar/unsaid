"""A new family split for testing whether a visible contrast transfers."""
from generation import SKILL, TESTS
from design import TASKS

FAMILIES = [f for f in TASKS if f not in TESTS]
CHECK = """Before showing a pair, imagine applying each direction to a second item in this series. Would a person with a plausible need reject one treatment but use the other? If they would be interchangeable, choose a difference that changes how the result works. Show the smallest comparable versions of the two directions. Preserve the same facts and quality. A person may still prefer neither."""
CANDIDATES = {"S": SKILL, "X": SKILL + "\n\n" + CHECK}
