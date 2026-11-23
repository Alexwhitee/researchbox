# Data, code, and ethics statements

## Table of contents

1. What goes here
2. Data availability
3. Code availability
4. Ethics and consent
5. Rules for all three

## 1. What goes here

Statements that describe artifacts and approvals. Each states a fact the author
controls. The model drafts the sentence; the author supplies and confirms the
facts: repository, access terms, approval body, approval number, consent.

Templates are in `assets/availability-ethics.md`.

## 2. Data availability

The three shapes recorded in the source guide:

- Open: The data that support the findings of this study are openly available in {repository} at {URL or DOI}.
- Restricted: The data that support the findings of this study are available from {source} but restrictions apply to the availability of these data, which were used under license for the current study, and so are not publicly available. Data are available from the authors upon reasonable request and with permission of {source}.
- No new data: Data sharing is not applicable to this article as no new data were created or analyzed in this study.

Add, when true: dataset licence, version or commit, whether the data are
de-identified, and the dataset's own citation. For benchmark papers, release
commitments (what is already public versus promised) must be stated as such;
"will be released" is a promise, not availability.

## 3. Code availability

General practice, not a source rule: state where the code lives, the version or
commit that produced the reported results, the licence, and the environment needed
to rerun it. If code is withheld, say why (for example a dependency on proprietary
data) and what a reader can still do. For double-blind review, an anonymized
repository link is a venue matter: check the call and `venue-compliance`.

Make sure the link resolves and the repository holds what the paper claims, since
a dead link is a common reviewer complaint. Check it, do not assume.

## 4. Ethics and consent

Include only what applies and only what the author confirms:

- Human participants: the approving body, the approval or exemption number, and that informed consent was obtained, in the author's own terms.
- Existing datasets with personal data: the data's own terms of use and any de-identification the authors performed.
- Animal studies, field collection, or sensitive domains: the approval body and number.
- AI-specific: where a venue asks for a broader-impact, limitations, or LLM-use statement, route to the disclosure procedure for the LLM part and to `venue-compliance` for the checklist item.

If nothing applies, say what was considered: for example, that the work uses only
public benchmarks and involves no human participants. Do not invent an approval
number, an IRB name, or a consent procedure.

## 5. Rules for all three

- The author supplies every fact. A blank in the template is a question for the author.
- No placeholder text may remain in the delivered statement.
- Keep the wording the venue's form asks for; some systems have their own fields.
- Recheck after revisions: new experiments or datasets change the statement.
