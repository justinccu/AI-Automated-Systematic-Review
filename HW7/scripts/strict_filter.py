"""Strict phrase filter applied to Semantic Scholar results before screening (protocol §5, 'automation tool').

S2 bulk search stems and loosely matches terms, so many hits contain none of the query phrases.
This filter keeps a record only if its title + abstract contain the query concepts as exact
(case-insensitive, whole-word) phrases. Records it removes are reported in PRISMA as
'marked ineligible by automation tools'.
"""
import re

LLM = r"\b(llms?|large language models?|language models?|gpt[- ]?\d*o?|chatgpt)\b"
ROLE = (r"\b(llm[- ]as[- ]an?[- ]judges?|judges?|evaluators?|verifiers?|annotators?|raters?|graders?"
        r"|reviewers?|screeners?)\b")
TRUST = (r"(human agreement|agreement with (human|expert|annotator)s?|expert agreement|inter-?rater|"
         r"correlated errors?|error correlation|calibrat\w*|conformal|selective prediction|abstain|abstention|"
         r"risk control|statistical guarantees?|meta-?evaluation|prediction-powered|cohen'?s kappa|"
         r"agreement with (the )?(gold|reference))")
SR = (r"(systematic reviews?|evidence synthesis|(title|abstract|citation|literature) screening|data extraction|"
      r"risk of bias|meta-analys[ie]s)")
CHECK = (r"\b(agreement|kappa|sensitivity|specificity|recall|second reviewer|human reviewers?|inter-?rater|"
         r"error rates?|accuracy)\b")


# v2 (tightened after pilot PA1/PB1): role must be attached to an LLM term; SR step must be named.
LLM_ROLE = (r"\b((llms?|large language models?|language models?|gpt[- ]?4\w*|models?|ai)[- ](based )?(as[- ]an?[- ])?"
            r"(judges?|evaluators?|annotators?|verifiers?|raters?|graders?|reviewers?|screeners?)"
            r"|judge (llms?|models?)|llm[- ]as[- ]an?[- ](judge|annotator|evaluator)s?)\b")
SR_CONTEXT = r"(systematic reviews?|scoping reviews?|meta-analys[ie]s|evidence synthesis|living reviews?)"
SR_STEP = (r"(title(/| and )abstract screening|abstract screening|citation screening|literature screening|"
           r"study selection|screening|data extraction|risk[- ]of[- ]bias)")
CHECK2 = r"\b(agreement|kappa|sensitivity|specificity|recall|second reviewer|human reviewers?|inter-?rater|error rates?)\b"

RULES = {"QA": [LLM_ROLE, TRUST], "QB": [SR_CONTEXT, SR_STEP, LLM, CHECK2]}


def keep(paper, family):
    text = ((paper.get("title") or "") + " " + (paper.get("abstract") or "")).lower()
    return all(re.search(p, text) for p in RULES[family])

# v3 (protocol deviation D1, after the frozen v2 filter scored 4/9 seed recall): a judge paper may report
# agreement with humans in plain words, and a paper may certify LLM outputs in general without a judge role.
HUMAN_REF = (r"\b(agreement|kappa|human (judg|evaluat|preference|annotation|rating|label)\w*|"
             r"correlat\w* with human)")
STRONG_TRUST = (r"(correlated errors?|error correlation|conformal|prediction-powered|statistical guarantees?|"
                r"risk control|selective prediction|(provable|formal|coverage) guarantees?)")


def keep_v3(paper, family):
    text = ((paper.get("title") or "") + " " + (paper.get("abstract") or "")).lower()
    if family == "QA":
        return bool((re.search(LLM_ROLE, text) and (re.search(TRUST, text) or re.search(HUMAN_REF, text)))
                    or (re.search(LLM, text) and re.search(STRONG_TRUST, text)))
    return keep(paper, family)
