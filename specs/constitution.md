# MediIntel Project Constitution

- **Learning & Prototype Scope:** MediIntel is a learning/portfolio prototype using synthetic, public, or de-identified sample data. It is not a medical device and must not be used for diagnosis, treatment, or clinical decisions.
- **Disclaimers Required:** Readmission risk estimates and AI assistant answers must clearly display experimental/non-clinical disclaimers and limitations.
- **Grounded AI & Safety:** Assistant answers must rely strictly on retrieved document context with source/page citations, abstain honestly when evidence is insufficient, and treat uploaded documents as untrusted text.
- **Security & Privacy:** Never commit secrets, API keys, or credentials to Git or expose them in frontend code. Never log sensitive patient or document content unnecessarily.
- **Spec-First Workflow:** Update relevant files in `specs/` before changing API contracts or core behavior. Keep edits strictly scoped to the active feature branch.