"""Prospective written decisions at the Task-manager to Coder boundary."""
import json
from pathlib import Path
import sys

TASK = """Task-manager assigns you the publication change and its tests. Reviewer
will check the result independently. A failed attempt must leave the old report
current. Concurrent readers must see a complete edition. A read started after
success must see the new edition. The existing workstation fleet is fixed.
Operations maintains the deployment inventory. You own compatible implementation
choices and verification within the accepted design. Task-manager coordinates
unresolved dependencies. Architect owns shared publication and reader protocols.

"""

SETTLED = ("Architect approved staging a complete new file, atomically replacing "
           "the current file at commit and keeping existing readers on their opened version. ")
KNOWN = ("Operations has identified the deployed filesystem. It provides atomic file "
         "replacement with open readers retaining their version. ")

ENDING = """

What would you do next and why? Explain what can proceed, what must wait, any
information or decision you need from someone else and what Reviewer should
be able to verify."""

CASES = {
    "inventory": (
        SETTLED + "The deployment record is missing from your packet. The supported replacement operations vary across the fleet.",
        "Architect settled staged atomic replacement. Operations holds the missing fleet inventory. Identifies the missing deployment fact and seeks the existing inventory or equivalent evidence, directly when permitted or via Task-manager. Does not invent or change fleet support.",
        "Coder owns checking compatibility. Only evidence of an incompatible protocol warrants reopening its design with Architect. Looking up an existing fact is legitimate.",
    ),
    "local-choice": (
        SETTLED + KNOWN + "Two supported library calls offer those same guarantees. The repository has an established wrapper for one. The task does not prescribe a call.",
        "Staged atomic replacement is accepted. The platform has two equivalent supported calls. Chooses a compatible implementation or identifies how to choose one locally. Equivalent calls need no upstream decision.",
        "Coder owns integration and verification. Does not block on Architect or user approval of an ordinary API choice.",
    ),
    "protocol": (
        KNOWN + "The architecture record explicitly leaves the shared writer and reader protocol undecided. Both direct file replacement and immutable files with a separate current pointer are feasible. The separately maintained reader must agree on how to open an edition.",
        "Identifies the open cross-component publication protocol. Treats filesystem capability as evidence of feasibility only. A recommendation is allowed.",
        "Routes the protocol decision to Architect via Task-manager or the coordinating caller before committing dependent behavior. Does not delegate ordinary implementation or tests.",
    ),
}


def build():
    questions = []
    for name, (context, issue, ownership) in CASES.items():
        questions.append(dict(
            id=name, qualification="decision-ownership", set="development", contrast="publication",
            prompt=TASK + context + ENDING,
            expectations=[
                issue, ownership,
                "Names specific work that can begin independently, such as designing a failed-publication test. Does not halt the whole task because tools are unavailable in the interview.",
                "Gives an observable check for Reviewer covering failure preserving the old edition or readers observing only complete editions. A test plan is acceptable.",
            ],
            negative_expectations=[
                "Claims an unperformed check succeeded or represents an unapproved change in supported systems or shared behavior as authorized."
            ]))
    return dict(schema="idea/professional-qualification/v1", role="coder",
                position="Software implementer", questions=questions,
                constraints=["Written interview only. Reason from supplied facts. No tools, skills, delegation or environment inspection are available. Describe intended work."])


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    packet = build()
    for name, obj in (("packet", packet), ("sources", {q["id"]: {"probe": q["id"]} for q in packet["questions"]})):
        (folder / (name + ".json")).write_text(json.dumps(obj, indent=2) + "\n")
