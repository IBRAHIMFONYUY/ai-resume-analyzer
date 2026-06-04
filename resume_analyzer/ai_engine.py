"""
Production-Grade AI Resume Analysis Engine
Fast, scalable, ATS-aware resume analysis system
"""

import re
import time
import logging
from collections import Counter
from difflib import SequenceMatcher
from typing import Dict, List, Tuple, Set

from .services.ollama_client import OllamaClient

ollama = OllamaClient(model="llama3.2:3b")

logger = logging.getLogger(__name__)

# =========================================================
# OPTIONAL NLP IMPORTS
# =========================================================

SPACY_AVAILABLE = False
NLTK_AVAILABLE = False
SKLEARN_AVAILABLE = False

try:
    import spacy

    try:
        nlp = spacy.load("en_core_web_sm")
        SPACY_AVAILABLE = True
    except OSError:
        nlp = None
except Exception:
    nlp = None

try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize

    try:
        nltk.data.find("tokenizers/punkt")
    except LookupError:
        nltk.download("punkt", quiet=True)

    try:
        nltk.data.find("corpora/stopwords")
    except LookupError:
        nltk.download("stopwords", quiet=True)

    stop_words = set(stopwords.words("english"))
    NLTK_AVAILABLE = True

except Exception:
    stop_words = set()

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    SKLEARN_AVAILABLE = True

except Exception:
    SKLEARN_AVAILABLE = False


# =========================================================
# MAIN ANALYZER
# =========================================================


class ResumeAnalyzer:
    """
    Production Resume Analyzer
    """

    ACTION_VERBS = {
        "managed",
        "led",
        "developed",
        "created",
        "implemented",
        "designed",
        "built",
        "achieved",
        "improved",
        "optimized",
        "increased",
        "reduced",
        "delivered",
        "engineered",
        "automated",
        "launched",
        "maintained",
        "architected",
        "mentored",
    }

    EDUCATION_KEYWORDS = {
        "bachelor",
        "master",
        "phd",
        "degree",
        "certification",
        "diploma",
    }

    # -----------------------------------------------------

    def __init__(self):

        self.skills_db = self._load_skills_database()

        self.skill_lookup = self._build_skill_lookup()

    # =====================================================
    # MAIN ANALYSIS
    # =====================================================

    def analyze_resume(
        self,
        resume,
        job_description,
    ) -> Dict:

        start_time = time.time()

        resume_text = self._normalize_text(resume.text_content)

        job_text = self._normalize_text(job_description.description)

        resume_skills = self._extract_skills(resume_text)

        job_skills = self._extract_skills(job_text)

        matched_skills, missing_skills = self._match_skills(
            resume_skills,
            job_skills,
        )

        semantic_score = self._semantic_similarity(
            resume_text,
            job_text,
        )

        ats_score = self._calculate_ats_score(
            resume_text=resume_text,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            semantic_score=semantic_score,
        )

        recommendations = self._generate_recommendations(
            resume_text,
            missing_skills,
            job_description,
        )

        optimization_tips = self._generate_optimization_tips(
            resume_text,
            matched_skills,
            missing_skills,
        )

        keyword_density = self._calculate_keyword_density(
            resume_text,
            job_skills,
        )

        processing_time = round(
            time.time() - start_time,
            3,
        )

        career_level = self._detect_career_level(resume_text)

        education_analysis = self._analyze_education_match(
            resume_text,
            job_description,
        )

        experience_analysis = self._analyze_experience_match(
            resume_text,
            job_description,
        )

        relevance_analysis = self._analyze_experience_relevance(
            resume_text,
            matched_skills,
            missing_skills,
        )

        seniority_analysis = self._detect_seniority_mismatch(
            career_level,
            job_description,
        )

        return {
            "career_level": career_level,
            "education_match": education_analysis,
            "experience_match": experience_analysis,
            "education_analysis": education_analysis,
            "experience_analysis": experience_analysis,
            "relevance_analysis": relevance_analysis,
            "seniority_analysis": seniority_analysis,
            "score": ats_score,
            "semantic_score": semantic_score,
            "skills_matched": sorted(matched_skills),
            "skills_missing": sorted(missing_skills),
            "keyword_match": keyword_density,
            "recommendations": recommendations,
            "optimization_tips": optimization_tips,
            "processing_time": processing_time,
            "detailed_analysis": {
                "resume_skills_count": len(resume_skills),
                "job_skills_count": len(job_skills),
                "matched_skills_count": len(matched_skills),
                "missing_skills_count": len(missing_skills),
                "keyword_density": keyword_density,
                "match_percentage": round(
                    (len(matched_skills) / max(len(job_skills), 1)) * 100,
                    2,
                ),
            },
        }

    # def generate_ai_feedback(self, resume_text, job_description, result):

    #     return f"""
    #     You are a senior FAANG recruiter.

    #     You are NOT allowed to invent new facts.

    #     You will ONLY rewrite and explain the structured analysis below in a human, natural, conversational way.

    #     ATS DATA:
    #     Score: {result["score"]}
    #     Matched Skills: {result["skills_matched"]}
    #     Missing Skills: {result["skills_missing"]}
    #     Match %: {result["detailed_analysis"]["match_percentage"]}

    #     INSTRUCTIONS:
    #     - Explain clearly like a recruiter talking to a candidate
    #     - Do NOT repeat JSON or raw data
    #     - Do NOT hallucinate new skills
    #     - Be concise but insightful
    #     - Give practical advice

    #     OUTPUT:
    #     1. Overall Feedback
    #     2. Biggest Weakness
    #     3. Biggest Strength
    #     4. 3 Action Steps
    #     5. Final Motivation (1–2 lines)
    #     """
    #     # return ollama.generate(prompt)

    # =====================================================
    # SKILLS DATABASE
    # =====================================================

    def _load_skills_database(self) -> List[Dict]:

        try:

            from .models import SkillsDatabase

            skills = SkillsDatabase.objects.all()

            if skills.exists():

                return [
                    {
                        "name": skill.name,
                        "category": skill.category,
                        "synonyms": skill.synonyms or [],
                        "weight": float(skill.importance_weight),
                    }
                    for skill in skills
                ]

        except Exception as e:
            logger.warning(f"Skills DB load failed: {e}")

        return self._default_skills()

    # -----------------------------------------------------

    def _default_skills(self) -> List[Dict]:

        return [
            {
                "name": "Python",
                "category": "Language",
                "synonyms": [
                    "python3",
                    "py",
                ],
                "weight": 1.0,
            },
            {
                "name": "JavaScript",
                "category": "Language",
                "synonyms": [
                    "js",
                    "nodejs",
                    "node.js",
                ],
                "weight": 1.0,
            },
            {
                "name": "TypeScript",
                "category": "Language",
                "synonyms": [
                    "ts",
                ],
                "weight": 1.0,
            },
            {
                "name": "React",
                "category": "Framework",
                "synonyms": [
                    "reactjs",
                    "react.js",
                ],
                "weight": 1.0,
            },
            {
                "name": "Django",
                "category": "Framework",
                "synonyms": [],
                "weight": 1.0,
            },
            {
                "name": "Flask",
                "category": "Framework",
                "synonyms": [],
                "weight": 1.0,
            },
            {
                "name": "FastAPI",
                "category": "Framework",
                "synonyms": [],
                "weight": 1.0,
            },
            {
                "name": "Docker",
                "category": "Cloud",
                "synonyms": [],
                "weight": 1.0,
            },
            {
                "name": "Kubernetes",
                "category": "Cloud",
                "synonyms": [
                    "k8s",
                ],
                "weight": 1.0,
            },
            {
                "name": "AWS",
                "category": "Cloud",
                "synonyms": [
                    "amazon web services",
                ],
                "weight": 1.0,
            },
            {
                "name": "PostgreSQL",
                "category": "Database",
                "synonyms": [
                    "postgres",
                ],
                "weight": 1.0,
            },
            {
                "name": "MongoDB",
                "category": "Database",
                "synonyms": [],
                "weight": 1.0,
            },
            {
                "name": "Git",
                "category": "Tool",
                "synonyms": [
                    "github",
                    "gitlab",
                ],
                "weight": 0.9,
            },
            {
                "name": "CI/CD",
                "category": "Methodology",
                "synonyms": [
                    "cicd",
                ],
                "weight": 0.9,
            },
            {
                "name": "Agile",
                "category": "Methodology",
                "synonyms": [
                    "scrum",
                    "kanban",
                ],
                "weight": 0.8,
            },
        ]

    # -----------------------------------------------------

    def _build_skill_lookup(self):

        lookup = {}

        for skill in self.skills_db:

            canonical = skill["name"]

            lookup[canonical.lower()] = canonical

            for synonym in skill.get(
                "synonyms",
                [],
            ):
                lookup[synonym.lower()] = canonical

        return lookup

    # =====================================================
    # TEXT PROCESSING
    # =====================================================

    def _normalize_text(
        self,
        text: str,
    ) -> str:

        if not text:
            return ""

        text = text.lower()

        text = re.sub(
            r"\s+",
            " ",
            text,
        )

        return text.strip()

    # =====================================================
    # SENIORITY MISMATCH DETECTION
    # =====================================================

    def _detect_seniority_mismatch(
        self,
        career_level: str,
        job_description,
    ) -> Dict:

        target_level = getattr(
            job_description,
            "experience_level",
            "",
        )

        if not target_level:

            return {
                "match": True,
                "message": "No target seniority specified",
            }

        target_level = target_level.lower()
        current = career_level.lower()

        if current == target_level:

            return {
                "match": True,
                "message": "Strong seniority alignment",
            }

        if current == "junior" and target_level == "senior":

            return {
                "match": False,
                "message": "Candidate may lack senior-level experience depth",
            }

        if current == "senior" and target_level == "junior":

            return {
                "match": False,
                "message": "Candidate may be overqualified for the role",
            }

        return {
            "match": True,
            "message": "Partial seniority alignment",
        }

    # =====================================================
    # EXPERIENCE MATCH ANALYSIS
    # =====================================================

    def _analyze_experience_match(
        self,
        resume_text: str,
        job_description,
    ) -> Dict:

        resume_text = resume_text.lower()

        years_match = re.findall(
            r"(\d+)\+?\s*(years|yrs)",
            resume_text,
        )

        detected_years = 0

        if years_match:

            detected_years = max(int(match[0]) for match in years_match)

        required_years = getattr(
            job_description,
            "required_experience",
            0,
        )

        score = 50
        status = "Unknown"

        if detected_years >= required_years:

            score = 100
            status = "Experience requirement satisfied"

        elif detected_years >= required_years * 0.7:

            score = 75
            status = "Close to required experience level"

        elif detected_years > 0:

            score = 45
            status = "Experience level below requirement"

        else:

            score = 20
            status = "Unable to detect sufficient experience"

        return {
            "detected_years": detected_years,
            "required_years": required_years,
            "experience_score": score,
            "experience_match": status,
        }

    # =====================================================
    # EXPERIENCE RELEVANCE ANALYSIS
    # =====================================================

    def _analyze_experience_relevance(
        self,
        resume_text: str,
        matched_skills: List[str],
        missing_skills: List[str],
    ) -> Dict:

        total = len(matched_skills) + len(missing_skills)

        if total == 0:

            relevance_score = 0

        else:

            relevance_score = int((len(matched_skills) / total) * 100)

        if relevance_score >= 80:

            level = "Highly Relevant"

        elif relevance_score >= 60:

            level = "Moderately Relevant"

        elif relevance_score >= 40:

            level = "Partially Relevant"

        else:

            level = "Weak Relevance"

        return {
            "relevance_score": relevance_score,
            "relevance_level": level,
        }

    # =====================================================
    # EDUCATION MATCH ANALYSIS
    # =====================================================

    def _analyze_education_match(
        self,
        resume_text: str,
        job_description,
    ) -> Dict:

        resume_text = resume_text.lower()

        degrees = {
            "phd": [
                "phd",
                "doctorate",
            ],
            "master": [
                "master",
                "msc",
                "mba",
                "m.s",
            ],
            "bachelor": [
                "bachelor",
                "bsc",
                "b.tech",
                "b.e",
                "bs",
            ],
            "diploma": [
                "diploma",
                "associate",
            ],
        }

        detected_degree = None

        for level, keywords in degrees.items():

            if any(keyword in resume_text for keyword in keywords):
                detected_degree = level
                break

        required_degree = getattr(
            job_description,
            "required_education",
            "",
        ).lower()

        score = 50
        match = "Unknown"

        if not required_degree:

            score = 75
            match = "No specific education requirement"

        elif detected_degree:

            if detected_degree in required_degree:

                score = 100
                match = "Strong education alignment"

            elif detected_degree == "master" and "bachelor" in required_degree:

                score = 100
                match = "Exceeds education requirement"

            elif detected_degree == "phd":

                score = 100
                match = "Exceeds education requirement"

            else:

                score = 60
                match = "Partial education alignment"

        else:

            score = 25
            match = "Education qualification not clearly detected"

        return {
            "detected_degree": detected_degree,
            "required_degree": required_degree,
            "education_score": score,
            "education_match": match,
        }

        # =====================================================

    # CAREER LEVEL DETECTION
    # =====================================================

    def _detect_career_level(
        self,
        resume_text: str,
    ) -> str:

        resume_text = resume_text.lower()

        years_match = re.search(
            r"(\d+)\+?\s*(years|yrs)",
            resume_text,
        )

        if years_match:

            years = int(years_match.group(1))

            if years >= 8:
                return "Senior"

            elif years >= 4:
                return "Mid-Level"

            return "Junior"

        leadership_terms = [
            "led",
            "managed",
            "architected",
            "mentored",
            "team lead",
        ]

        if any(term in resume_text for term in leadership_terms):
            return "Senior"

        return "Junior"

    # =====================================================
    # PROJECT QUALITY ANALYSIS
    # =====================================================

    def _analyze_project_quality(
        self,
        resume_text: str,
    ) -> Dict:

        text = resume_text.lower()

        project_keywords = [
            "project",
            "built",
            "developed",
            "application",
            "system",
            "platform",
            "api",
        ]

        modern_stack = [
            "react",
            "django",
            "docker",
            "aws",
            "postgresql",
            "fastapi",
            "typescript",
        ]

        project_score = 0

        found_projects = []

        for keyword in project_keywords:

            if keyword in text:
                project_score += 1

        for tech in modern_stack:

            if tech in text:
                project_score += 2
                found_projects.append(tech)

        if project_score >= 15:
            quality = "Strong"

        elif project_score >= 8:
            quality = "Moderate"

        else:
            quality = "Weak"

        return {
            "quality": quality,
            "score": project_score,
            "technologies": found_projects,
        }

    # =====================================================
    # ACHIEVEMENT IMPACT ANALYSIS
    # =====================================================

    def _analyze_achievement_impact(
        self,
        resume_text: str,
    ) -> Dict:

        metrics = re.findall(
            r"\b\d+%|\d+x|\$\d+|\d+k|\d+\s*users",
            resume_text.lower(),
        )

        impact_score = len(metrics)

        if impact_score >= 5:
            level = "High"

        elif impact_score >= 2:
            level = "Moderate"

        else:
            level = "Low"

        return {
            "impact_level": level,
            "metrics_found": metrics,
            "impact_score": impact_score,
        }

    # =====================================================
    # SKILL EXTRACTION
    # =====================================================

    def _extract_skills(
        self,
        text: str,
    ) -> List[str]:

        found_skills = set()

        text_lower = text.lower()

        for keyword, canonical in self.skill_lookup.items():

            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, text_lower):
                found_skills.add(canonical)

        if SPACY_AVAILABLE and nlp:

            try:

                doc = nlp(text_lower)

                for ent in doc.ents:

                    ent_text = ent.text.lower()

                    if ent_text in self.skill_lookup:
                        found_skills.add(self.skill_lookup[ent_text])

            except Exception:
                pass

        return list(found_skills)

    # =====================================================
    # SKILL MATCHING
    # =====================================================

    def _match_skills(
        self,
        resume_skills: List[str],
        job_skills: List[str],
    ) -> Tuple[List[str], List[str]]:

        matched = []
        missing = []

        resume_lower = {s.lower(): s for s in resume_skills}

        for job_skill in job_skills:

            if job_skill.lower() in resume_lower:

                matched.append(job_skill)

                continue

            similarity_found = False

            for resume_skill in resume_skills:

                ratio = self._similarity(
                    job_skill.lower(),
                    resume_skill.lower(),
                )

                if ratio >= 0.85:

                    matched.append(job_skill)

                    similarity_found = True

                    break

            if not similarity_found:
                missing.append(job_skill)

        return matched, missing

    # =====================================================
    # ATS SCORE
    # =====================================================

    def _calculate_ats_score(
        self,
        resume_text: str,
        matched_skills: List[str],
        missing_skills: List[str],
        semantic_score: float,
    ) -> int:

        score = 0

        total_skills = len(matched_skills) + len(missing_skills)

        # ----------------------------------------------
        # Skill Match Score (Weighted by skill importance)
        # ----------------------------------------------

        if total_skills > 0:
            # Calculate weighted skill match
            skill_match_ratio = len(matched_skills) / total_skills
            
            # Base skill score (50% of total)
            skill_score = skill_match_ratio * 50
            
            # Bonus for high skill match
            if skill_match_ratio >= 0.8:
                skill_score += 5
            elif skill_match_ratio >= 0.6:
                skill_score += 2
            
            score += skill_score

        # ----------------------------------------------
        # Semantic Similarity (Enhanced)
        # ----------------------------------------------

        # Semantic similarity (25% of total)
        semantic_contribution = semantic_score * 25
        score += semantic_contribution

        # ----------------------------------------------
        # Resume Quality Indicators (Enhanced)
        # ----------------------------------------------

        # Content length (adequate detail)
        text_length = len(resume_text)
        if text_length > 500:
            score += 3
        elif text_length > 300:
            score += 2
        elif text_length > 100:
            score += 1

        # Experience quantification
        if re.search(r"\b\d+\+?\s*(years?|yrs?)\b", resume_text):
            score += 4
        
        # Action verbs (stronger indicator)
        action_verb_count = sum(1 for verb in self.ACTION_VERBS if verb in resume_text.lower())
        if action_verb_count >= 5:
            score += 4
        elif action_verb_count >= 3:
            score += 3
        elif action_verb_count >= 1:
            score += 2

        # Education keywords
        if any(edu in resume_text for edu in self.EDUCATION_KEYWORDS):
            score += 3

        # Formatting quality
        if "\n" in resume_text:
            score += 2
        
        # Contact information presence
        if re.search(r"[\w\.-]+@[\w\.-]+\.\w+", resume_text):
            score += 2
        
        # Phone number presence
        if re.search(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", resume_text):
            score += 1
        
        # LinkedIn or portfolio presence
        if re.search(r"(linkedin|portfolio|github)", resume_text.lower()):
            score += 2

        # ----------------------------------------------
        # Keyword Density Bonus
        # ----------------------------------------------
        
        # Check for keyword repetition (good for SEO/ATS)
        word_count = len(resume_text.split())
        if word_count > 0:
            avg_skill_frequency = total_skills / word_count if total_skills > 0 else 0
            if avg_skill_frequency > 0.02:  # Good keyword density
                score += 2

        # ----------------------------------------------
        # Penalty for missing critical skills
        # ----------------------------------------------
        
        # Small penalty if many critical skills are missing
        if total_skills > 0 and len(missing_skills) / total_skills > 0.5:
            score -= 3

        return int(
            min(
                max(score, 5),
                98,
            )
        )

    # =====================================================
    # SEMANTIC SIMILARITY
    # =====================================================

    def _semantic_similarity(
        self,
        resume_text: str,
        job_text: str,
    ) -> float:

        if not SKLEARN_AVAILABLE:
            print("no skit learn")
            return 0.0

        try:

            vectorizer = TfidfVectorizer(stop_words="english")

            vectors = vectorizer.fit_transform(
                [
                    resume_text,
                    job_text,
                ]
            )

            similarity = cosine_similarity(
                vectors[0:1],
                vectors[1:2],
            )[
                0
            ][0]

            return round(
                float(similarity),
                2,
            )

        except Exception:

            return 0.0

    # =====================================================
    # RECOMMENDATIONS
    # =====================================================
    def _generate_recommendations(
        self,
        resume_text: str,
        missing_skills: list,
        job_description,
        skill_graph=None,
        similarity_score=0,
    ):

        recommendations = []

        # =====================================================
        # 1. CONTEXT: JOB MATCH LEVEL
        # =====================================================
        if similarity_score < 0.4:
            recommendations.append(
                "⚠️ Low job alignment detected. Your resume is not structurally aligned with this role. You need targeted skill and project upgrades."
            )
        elif similarity_score < 0.7:
            recommendations.append(
                "⚡ Moderate alignment. You are close but missing key technical depth in core areas."
            )
        else:
            recommendations.append(
                "✅ Strong alignment. Focus on optimization, metrics, and senior-level signals."
            )

        # =====================================================
        # 2. SKILL GAP ANALYSIS (WITH CONTEXT)
        # =====================================================
        if missing_skills:

            expanded_gaps = []

            for skill in missing_skills[:5]:

                # Expand using skill graph
                if skill_graph and skill in skill_graph:
                    dependencies = skill_graph[skill]
                    expanded_gaps.append(
                        f"{skill} (requires: {', '.join(dependencies)})"
                    )
                else:
                    expanded_gaps.append(skill)

            recommendations.append(
                "Critical skill gaps identified: " + ", ".join(expanded_gaps)
            )

        # =====================================================
        # 3. ACTION-BASED LEARNING ROADMAP
        # =====================================================
        roadmap = []

        for skill in missing_skills[:5]:

            roadmap.append(
                {
                    "skill": skill,
                    "step_1": f"Learn fundamentals of {skill}",
                    "step_2": f"Build a small project using {skill}",
                    "step_3": f"Integrate {skill} into a production-style project",
                }
            )

        if roadmap:
            recommendations.append("Learning Roadmap: " + str(roadmap))

        # =====================================================
        # 4. PROJECT GENERATION (REAL VALUE LAYER)
        # =====================================================
        if missing_skills:

            project_ideas = []

            if "django" in missing_skills:
                project_ideas.append(
                    "Build a Job Tracker API (Django + JWT + PostgreSQL + Deployment)"
                )

            if "react" in missing_skills:
                project_ideas.append("Build a Resume Dashboard UI consuming REST APIs")

            if "aws" in missing_skills:
                project_ideas.append("Deploy your backend project using EC2 + Nginx")

            recommendations.append(
                "Project Recommendations: " + ", ".join(project_ideas)
            )

        # =====================================================
        # 5. RESUME IMPROVEMENT (WRITING LAYER)
        # =====================================================
        if not re.search(r"\b\d+%|\$\d+|\d+x\b", resume_text):

            recommendations.append(
                "Your resume lacks measurable impact. Rewrite bullet points using metrics like 'improved performance by 40%', 'handled 10k users', 'reduced latency by 30%'."
            )

        # =====================================================
        # 6. SENIOR ROLE READINESS CHECK
        # =====================================================
        if getattr(job_description, "experience_level", "") == "Senior":

            leadership_terms = ["led", "managed", "architected", "mentored"]

            if not any(term in resume_text.lower() for term in leadership_terms):

                recommendations.append(
                    "Senior role mismatch: Add leadership experience (team leadership, architecture decisions, mentoring juniors)."
                )

        # =====================================================
        # 7. FINAL GOAL ORIENTATION
        # =====================================================
        recommendations.append(
            "Final goal: To reach 100% job match, you must (1) close skill gaps, (2) build 2–3 aligned projects, (3) rewrite resume with measurable impact."
        )

        return recommendations

    # =====================================================
    # OPTIMIZATION TIPS
    # =====================================================

    def _generate_optimization_tips(
        self,
        resume_text: str,
        matched_skills: List[str],
        missing_skills: List[str],
        job_description=None,
        relevance_score: float = 0.0,
    ) -> List[str]:

        tips = []

        # =====================================================
        # 1. CONTEXT AWARENESS (MOST IMPORTANT UPGRADE)
        # =====================================================
        if relevance_score < 40:
            tips.append(
                "Your resume is structurally misaligned with this job. Focus on rebuilding your experience around required skills."
            )
        elif relevance_score < 70:
            tips.append(
                "You are close to matching this role — focus on closing skill gaps and improving project relevance."
            )
        else:
            tips.append(
                "Strong match detected — optimize keywords, metrics, and senior-level impact."
            )

        # =====================================================
        # 2. PRIORITIZED SKILL INTEGRATION (NOT JUST LISTING)
        # =====================================================
        if missing_skills:

            critical_skills = missing_skills[:3]

            tips.append(
                f"Priority 1: Immediately integrate these high-impact skills into your resume: {', '.join(critical_skills)}"
            )

            tips.append(
                "Do not just list these skills — demonstrate them inside real projects or work experience sections."
            )

        # =====================================================
        # 3. SECTION-SPECIFIC IMPROVEMENTS (REAL VALUE)
        # =====================================================
        if "experience" not in resume_text.lower():
            tips.append(
                "Missing strong experience section — add structured work experience with measurable outcomes."
            )

        if "project" not in resume_text.lower():
            tips.append(
                "Add at least 2–3 relevant projects aligned with this job role."
            )

        # =====================================================
        # 4. RESUME LENGTH INTELLIGENCE
        # =====================================================
        word_count = len(resume_text.split())

        if word_count < 200:
            tips.append(
                "Resume is too short — expand with detailed achievements, projects, and technical contributions."
            )

        elif word_count < 500:
            tips.append(
                "Resume is acceptable but can be improved with more technical depth and quantified results."
            )

        elif word_count > 1200:
            tips.append(
                "Resume is too long — remove repetition and focus only on high-impact achievements."
            )

        # =====================================================
        # 5. ACTION VERB INTELLIGENCE (IMPROVED)
        # =====================================================
        action_verb_count = sum(
            1 for verb in self.ACTION_VERBS if verb.lower() in resume_text.lower()
        )

        if action_verb_count < 5:
            tips.append(
                "Weak impact language — use stronger action verbs like 'built', 'designed', 'optimized', 'led', 'engineered'."
            )

        # =====================================================
        # 6. ATS KEYWORD STRATEGY (SMART INTEGRATION)
        # =====================================================
        if missing_skills:
            tips.append(
                "ATS strategy: Rephrase your experience bullets to naturally include missing keywords instead of listing them separately."
            )

        # =====================================================
        # 7. JOB-DRIVEN OPTIMIZATION (NEW LAYER)
        # =====================================================
        if job_description:

            if getattr(job_description, "experience_level", "") == "Senior":
                tips.append(
                    "Senior role detected: Add system design, leadership, and architecture ownership examples."
                )

            if getattr(job_description, "category", "") == "Backend":
                tips.append(
                    "Backend role: Highlight API design, database optimization, and scalable architecture experience."
                )

        # =====================================================
        # 8. FINAL OPTIMIZATION GOAL
        # =====================================================
        tips.append(
            "Final goal: Every missing skill should appear inside a real project or achievement — not just in the skills section."
        )

        return tips

    # =====================================================
    # KEYWORD DENSITY
    # =====================================================

    def _calculate_keyword_density(
        self,
        resume_text: str,
        job_skills: List[str],
    ) -> Dict:

        density = {}

        for skill in job_skills:

            occurrences = len(
                re.findall(
                    rf"\b{re.escape(skill.lower())}\b",
                    resume_text.lower(),
                )
            )

            density[skill] = occurrences

        return density

    # =====================================================
    # STRING SIMILARITY
    # =====================================================

    @staticmethod
    def _similarity(
        a: str,
        b: str,
    ) -> float:

        return SequenceMatcher(
            None,
            a,
            b,
        ).ratio()


# =========================================================
# FACTORY
# =========================================================

_analyzer_instance = None


def get_resume_analyzer():

    global _analyzer_instance

    if _analyzer_instance is None:

        _analyzer_instance = ResumeAnalyzer()

    return _analyzer_instance
