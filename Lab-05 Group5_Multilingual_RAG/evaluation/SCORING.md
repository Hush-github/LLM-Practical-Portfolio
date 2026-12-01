# Human evaluation rubric
For each successful answer, two competent bilingual reviewers inspect the question, English reference answer, retrieved passages and output. Review independently and reconcile disagreement. Use 1 / 0.5 / 0, leaving unavailable scores blank. Score failed requests separately as errors, not successful answers. Report number scored and disagreement before reconciliation.

- Correctness: 1 = fully answers the question with all required facts and no contradictions; 0.5 = partly correct with omission but no major contradiction; 0 = wrong, unsupported refusal on answerable item, or contradiction.
- Faithfulness: 1 = every material claim supported by retrieved passages; 0.5 = mixed supported and unsupported minor claims; 0 = major unsupported claim or fabricated citation. A faithful abstention may still receive 0 correctness.
- Language quality: 1 = correct requested language, clear and semantically accurate; 0.5 = understandable but noticeable code-switching or language errors; 0 = wrong language or unintelligible. Proper names/module codes may stay in English.
- Review notes: note mistranslations, negation errors, incorrect citations, numbers and script issues. Validate Sinhala/Tamil question equivalence before using the dataset for assessed claims.

Page-level Recall@5 equals 1 if the single labelled supporting page appears anywhere in the top 5 chunks, else 0. MRR@5 is 1 divided by rank of the first matching page, else 0. Aggregate over successful queries. Record error counts and report end-to-end success as well. This is not exhaustive relevance judgement; additional relevant pages are not labelled.
