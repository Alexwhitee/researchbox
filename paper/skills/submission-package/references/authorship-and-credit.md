# Authorship and contribution statements

## Table of contents

1. Authorship criteria
2. The 14 CRediT roles
3. Who goes in Acknowledgements instead
4. Building the statement
5. Venue requirement for CRediT
6. AI and authorship

## 1. Authorship criteria

The ICMJE criteria are widely cited outside medicine. All four must hold for a person to be an author:

1. Substantial contributions to the conception or design, or to the acquisition, analysis, or interpretation of data.
2. Drafting the manuscript or critically revising it for important intellectual content.
3. Final approval of the version to be submitted.
4. Agreement to be accountable for all aspects of the work.

Check each listed author against these four. Report a gap to the author; the model does not decide who is an author.

## 2. The 14 CRediT roles

Use these names exactly. They are the closed set the checker accepts.

| Role | Definition (CRediT) |
|---|---|
| Conceptualization | Ideas; formulation or evolution of overarching research goals and aims |
| Data curation | Managing, annotating, and maintaining research data, including code needed to interpret the data |
| Formal analysis | Statistical, mathematical, computational, or other formal analysis of study data |
| Funding acquisition | Acquiring the financial support for the project |
| Investigation | Conducting the research, specifically experiments or data and evidence collection |
| Methodology | Development or design of methodology; creation of models |
| Project administration | Management and coordination of research planning and execution |
| Resources | Providing study materials, reagents, instruments, computing resources, or other tools |
| Software | Programming, software development, designing computer programs, implementing code and algorithms |
| Supervision | Oversight and leadership responsibility for the research activity |
| Validation | Verifying the replication or reproducibility of results and outputs |
| Visualization | Preparing, creating, or presenting the published work visually |
| Writing - original draft | Preparing the initial draft, including substantive translation |
| Writing - review & editing | Critical review, commentary, or revision, including pre- or post-publication stages |

Write the two writing roles with a plain hyphen, or with an en dash if the venue
form uses one; the checker accepts both. In CS and ML papers the roles that most
often need an explicit decision are Software, Data curation, Validation, and
Resources (compute).

## 3. Who goes in Acknowledgements instead

Typically not authorship: funding only; administrative or resource support only;
language editing or translation only; data entry or transcription only; heading a
department without involvement in the research. These people and the funder belong
in Acknowledgements, with their consent where the venue requires it.

## 4. Building the statement

1. Fill `assets/credit-statement.md`: one row per author, one column per role, mark each cell the author confirms.
2. Every author confirms their own row. A role the model infers from the git log or the draft is a suggestion to show the author, not an entry.
3. Every role should have at least one author, otherwise say so to the author rather than assigning one.
4. Output one line per author: `Name: Role, Role, Role.` in the order the venue asks.

## 5. Venue requirement for CRediT

The source guide records the following as general practice, not as current policy; confirm on each publisher's page.

| Publisher | Recorded stance |
|---|---|
| Most Elsevier journals | mandatory, selected in the submission system |
| PLOS ONE | mandatory, stated in the manuscript |
| MDPI journals | mandatory, a dedicated section at the end |
| Some Springer Nature, Wiley, Taylor & Francis journals | encouraged |

Most CS conferences do not ask for a CRediT statement. Check the call before adding one.

## 6. AI and authorship

Every venue in `references/venue-policy-anchors.md` that states a rule says an AI
tool cannot be an author, because it cannot take responsibility for the work. If an
author list or contribution table names a tool, remove it and route the use to the
disclosure statement.
