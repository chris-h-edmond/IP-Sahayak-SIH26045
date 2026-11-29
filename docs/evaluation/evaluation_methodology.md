# Evaluation methodology

`data/evaluation/evaluation_questions.csv` is currently an unverified draft. Human reviewers must confirm the expected sources, provisions, answer points, jurisdiction, abstention requirement and citation against the actual source before setting `citation_verified=TRUE`. Do not use generated model answers as ground truth.

After review, compare retrieved chunk/document IDs with the gold set and report Precision@5, Recall@5 and MRR. Review citation correctness and completeness claim by claim. Independently score faithfulness and answer relevance; test abstention, conflicting versions, Hindi retrieval, cross-language retrieval and jurisdiction selection. Include unanswerable/out-of-scope questions. Keep separate results by language and jurisdiction.

The current evaluation runner provides metric primitives and a readiness check only. It intentionally exits without producing accuracy metrics while the dataset includes unverified citations. No RAG evaluation score has been measured yet.
