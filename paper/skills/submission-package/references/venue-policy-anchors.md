# Venue policy anchors

## Table of contents

1. How to use this file
2. Conferences: ICLR, NeurIPS, ACL, EMNLP
3. Publisher and journal policies: Nature, Science, IEEE, Frontiers, PLOS
4. Medical and ICMJE-aligned: ICMJE, NEJM, BMJ, JAMA, The Lancet
5. Not covered

## 1. How to use this file

These rows are condensed from the AI-disclosure policy database of the
`academic-research-skills` project. The "Verified" column is the access date that
database recorded for the row, not a date this skill checked. Policies drift every
cycle, so treat each row as a lead to the official page and re-check it before
writing anything. Where a row says "location", that is the placement the source
recorded; the author kit for the current call has the final word.

Fields: Source is the page the database cited. Needs is what the statement must
contain. Not allowed is what the policy prohibits. Verified is the database's
access date.

## 2. Conferences

**ICLR**
- Source: https://iclr.cc/public/AuthorGuide. Verified: 2026-04-09.
- Location: a dedicated paragraph in the paper, typically at the end of the Introduction or in Acknowledgements.
- Needs: the specific tools and the specific tasks; the sentence "the authors take full responsibility for the content."
- Not allowed: AI tools as authors. Nothing else is explicitly prohibited, but fabricated citations or results violate general integrity policy.

**NeurIPS**
- Source: https://neurips.cc/public/EthicsGuidelines. Verified: 2026-04-09.
- Location: Acknowledgements, or a separate "Use of AI Tools" subsection before References.
- Needs: tool name, version if known, specific tasks; a statement that the authors reviewed all AI-generated content.
- Not allowed: AI tools as authors.

**ACL**
- Source: https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics (section on generative assistance in authorship). Verified: 2026-06-07.
- Location: Acknowledgements. The older separate "Use of AI Assistance" subsection is no longer the canonical place per the source.
- Rule: disclosure is graduated. Language-only assistance (paraphrase, polishing) and short-form input assistance (predictive keyboards) do not require disclosure; low-novelty text generation and AI-suggested new ideas do. AI literature-search tools need no special disclosure but citation accuracy still applies. The policy's own example: "Section 3 was written with inputs from ChatGPT".
- Needs: the tool and the specific content it produced; for low-novelty generated text, that the output was checked for accuracy and carries citations for both the source text and the source ideas.
- Not allowed: AI tools as authors; rephrasing existing work as one's own without attribution (treated as plagiarism).

**EMNLP**
- Source: https://2026.emnlp.org/paper-integrity-policy/, which refers to the ACL guidelines above. Verified: 2026-06-07.
- Same requirements as ACL.

## 3. Publisher and journal policies

**Nature (Nature Portfolio)**
- Source: https://www.nature.com/nature/editorial-policies/ai. Verified: 2026-04-09 (database row); the anchor-table snapshot is dated 2026-05-13.
- Location: Methods (or a suitable alternative part if there is no Methods section); also mention in the cover letter.
- Needs: the tool and how it was used; that the authors verified the content and take responsibility. A model version is not made mandatory by the row.
- Rule: per the anchor table, AI-assisted copy editing does not need to be declared, and no disclosure paragraph is produced for copyediting-only use. Generative AI images are not permitted for publication except labelled exceptions (see the policy).
- Not allowed: LLMs as authors; AI text or images presented as original human work without disclosure.

**Science (AAAS)**
- Source: https://www.science.org/content/page/science-journals-editorial-policies. Verified: 2026-04-09.
- Location: Acknowledgements (preferred) or Materials and Methods.
- Needs: the tool by name; which parts of the manuscript it aided; that the authors verified accuracy.
- Not allowed: AI tools as authors; undisclosed AI text; fabricated figures or data.

**IEEE**
- Source: the IEEE author guideline on AI-generated content, as quoted in the database's anchor table (snapshot ieee:wayback=20260513075605). The source file records no URL; find the current page in the IEEE author centre. Verified: 2026-05-13 snapshot.
- Quoted rules: the use of AI-generated content (text, figures, images, code) "shall be disclosed in the acknowledgments section of any article submitted to an IEEE publication"; "The AI system used shall be identified"; specific sections that use AI-generated content "shall be identified and accompanied by a brief explanation regarding the level at which the AI system was used to generate the content".
- Rule: editing and grammar enhancement is called common practice and generally outside the policy's intent; disclosure is then recommended, not mandated.

**Frontiers**
- Source: https://www.frontiersin.org/guidelines/policies-and-publication-ethics (section on AI fair use and disclosure). Verified: 2026-08-01.
- Location: Acknowledgements; for AI-produced or AI-edited written or visual content, Acknowledgements and Methods where applicable.
- Needs: the tool's "name, version, model, and source". Prompts and outputs are encouraged as supplementary files.
- Not allowed: a generative AI as author or co-author. GenAI-assisted figure production is allowed subject to verification and disclosure.

**PLOS**
- Source: https://journals.plos.org/plosone/s/ethical-publishing-practice (AI tools and technologies). Verified: 2026-08-01.
- Location: a dedicated part of Methods, or Acknowledgements if the article type has no Methods.
- Needs: tool names, how they were used, how outputs were validated, which parts of the work were AI-affected.
- Not allowed: using AI to fabricate or misrepresent primary research data. The page states no explicit AI-authorship prohibition as of the verification date.

## 4. Medical and ICMJE-aligned journals

**ICMJE (umbrella recommendations)**
- Source: https://www.icmje.org/recommendations/browse/artificial-intelligence/ai-use-by-authors.html (Section V.A) and the authorship section II.A.4. Verified: 2026-08-01.
- Location: both the cover letter and the submitted work. Writing assistance goes in Acknowledgements; AI use in data collection, analysis, or figure generation goes in Methods.
- Quoted: humans "are responsible for any submitted material that included the use of AI-assisted technologies"; authors "should carefully review and edit the AI-generated content as the output can be incorrect, incomplete, or biased"; "Referencing AI-generated material as the primary source is not acceptable."
- Not allowed: chatbots as authors. Use alongside the target journal's own instructions.

**NEJM**
- Source: https://www.nejm.org/about-nejm/editorial-policies (author use of AI-assisted technologies). Verified: 2026-07-31.
- Location: at submission, in both the cover letter and the submitted work.
- Needs: which AI-assisted technologies were used and what they produced; confirmation that the authors carefully reviewed and edited the output and can assert it contains no plagiarism; attribution and full citations for quoted material.
- Not allowed: AI as author; citing AI-generated material as a primary source.

**BMJ**
- Source: https://authors.bmj.com/policies/ai-use/. Verified: 2026-07-31.
- Location: the Contributor section; research-related AI use also needs a fuller description in Methods.
- Needs: what AI technology was used, why, and how. Consider supplying a summary of input, output, and how the authors reviewed the output as supplementary material.
- Not allowed: AI as author; inadequate declaration is grounds for rejection or post-publication action.

**JAMA Network**
- Source: https://jamanetwork.com/journals/jama/pages/instructions-for-authors. Verified: 2026-08-01 (the database notes its archived snapshot of 2026-07-01 is not a complete capture of the current manuscript-class prohibitions).
- Location: Acknowledgment section for manuscript-preparation AI; Methods for AI used in the research.
- Needs: tool name, version and extension numbers when applicable, manufacturer, dates of use, how the AI was used and on which portions; confirmation that the authors reviewed accuracy and take responsibility. If copyright-protected content was entered into a model, a copy of the rights-holder permission or licence goes with the submission.
- Not allowed: AI to draft Opinion pieces, Letters, Online Comments, A Piece of My Mind, or Poetry; AI-created content without clear description and tool identification; clinical images created or manipulated by these tools outside a fully disclosed formal research method.

**The Lancet**
- Source: The Lancet Information for Authors (PDF at thelancet.com) together with the publisher's AI policy. Verified: 2026-08-01.
- Location: a separate declaration immediately before the references for manuscript preparation; AI used in the research process described in Methods.
- Needs: tool or service name, purpose, extent of human oversight, confirmation that the authors reviewed and edited the content, and full author responsibility. Basic spelling, grammar, and punctuation checks need no declaration; substantive changes do.
- Not allowed: AI as author or co-author; fabricating or altering data, results, or references; AI-created primary research images; general-purpose generative AI for graphical abstracts.

## 5. Not covered

AAAI 2027, CVPR, ICML, and other venues are not in the source database. For any
of them, ask the author for the official call text. AAAI-specific format and
declaration items live in `venue-compliance`. The database also holds two
Chinese-language publisher policies; they are left out of this English-only project.
