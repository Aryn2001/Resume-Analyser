"""
Resume Analyzer - Major Project Version
---------------------------------------
Features:
- Reads resume from a text file
- Takes job description from user (multi-line input)
- Categorizes skills (Programming, Tools, Concepts, Soft Skills)
- Calculates match % per category
- Shows matched & missing skills
- Computes overall score with weights
- Saves a detailed report to 'analysis_report.txt'

You can explain this project as:
"A Python-based Resume Analyzer that compares a candidate's resume
against a job description using keyword matching and category-wise scoring."
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple
import datetime


# ---------- DATA: SKILLS MASTER LIST ----------

SKILL_CATEGORIES: Dict[str, List[str]] = {
    "Programming Languages": [
        "python", "java", "c", "c++", "javascript", "html", "css", "sql"
    ],
    "Tools & Frameworks": [
        "git", "github", "django", "flask", "react", "node", "excel", "power bi"
    ],
    "Concepts & CS Fundamentals": [
        "data structures", "algorithms", "oops", "object oriented",
        "computer networks", "operating system", "os",
        "dbms", "database", "software engineering"
    ],
    "Soft Skills": [
        "communication", "teamwork", "problem solving", "time management",
        "leadership", "adaptability", "analytical", "critical thinking"
    ]
}

# Scoring weightage for each category (must total 1.0)
CATEGORY_WEIGHTS: Dict[str, float] = {
    "Programming Languages": 0.3,
    "Tools & Frameworks": 0.25,
    "Concepts & CS Fundamentals": 0.25,
    "Soft Skills": 0.2
}


# ---------- DATA STRUCTURES ----------

@dataclass
class CategoryResult:
    required_skills: List[str] = field(default_factory=list)
    matched_skills: List[str] = field(default_factory=list)
    missing_skills: List[str] = field(default_factory=list)
    match_percent: float = 0.0


@dataclass
class AnalysisResult:
    category_results: Dict[str, CategoryResult]
    overall_score: float
    technical_score: float
    soft_skill_score: float


# ---------- HELPER FUNCTIONS ----------

def read_text_file(path: str) -> str:
    """Reads text from a file and returns it as a single string."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"[ERROR] File not found: {path}")
        return ""


def normalize_text(text: str) -> str:
    """Converts text to lower-case and strips extra spaces."""
    return " ".join(text.lower().split())


def get_job_description_from_user() -> str:
    """Takes multi-line job description input from user until they type 'END'."""
    print("\nPaste the job description below.")
    print("When you are done, type a single line with just: END")
    print("-" * 40)

    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)

    return "\n".join(lines)


def detect_skills_in_text(
    text: str, categories: Dict[str, List[str]]
) -> Dict[str, List[str]]:
    """
    For each category, detect which skills from master list
    appear in the given text (simple substring match).
    """
    detected: Dict[str, List[str]] = {}
    for category, skills in categories.items():
        present = []
        for skill in skills:
            if skill in text:
                present.append(skill)
        detected[category] = present
    return detected


# ---------- CORE ANALYSIS LOGIC ----------

def analyze_resume_against_jd(
    resume_text: str, jd_text: str
) -> AnalysisResult:
    """
    Main logic:
    - Finds which skills from master list appear in JD (required)
    - Finds which of those required skills also appear in resume (matched)
    - Calculates category-wise percentages & overall score
    """

    resume_norm = normalize_text(resume_text)
    jd_norm = normalize_text(jd_text)

    category_results: Dict[str, CategoryResult] = {}

    for category, skills in SKILL_CATEGORIES.items():
        required = []
        matched = []

        for skill in skills:
            is_required = skill in jd_norm
            has_in_resume = skill in resume_norm

            if is_required:
                required.append(skill)
                if has_in_resume:
                    matched.append(skill)

        # Missing = required but not matched
        missing = [s for s in required if s not in matched]

        # Calculate match %
        if required:
            match_percent = (len(matched) / len(required)) * 100
        else:
            match_percent = 0.0

        category_results[category] = CategoryResult(
            required_skills=required,
            matched_skills=matched,
            missing_skills=missing,
            match_percent=match_percent
        )

    # Overall scoring
    overall_score, tech_score, soft_score = compute_scores(category_results)

    return AnalysisResult(
        category_results=category_results,
        overall_score=overall_score,
        technical_score=tech_score,
        soft_skill_score=soft_score
    )


def compute_scores(
    category_results: Dict[str, CategoryResult]
) -> Tuple[float, float, float]:
    """
    Uses CATEGORY_WEIGHTS to compute weighted score.
    Also separates technical vs soft skill scores.
    """

    overall = 0.0
    technical_cats = ["Programming Languages", "Tools & Frameworks", "Concepts & CS Fundamentals"]
    soft_cats = ["Soft Skills"]

    tech_score = 0.0
    soft_score = 0.0

    for category, result in category_results.items():
        weight = CATEGORY_WEIGHTS.get(category, 0.0)
        contribution = (result.match_percent / 100.0) * weight
        overall += contribution

        if category in technical_cats:
            tech_score += contribution
        elif category in soft_cats:
            soft_score += contribution

    # Convert to 0–100 scale
    overall_percent = overall * 100
    tech_percent = tech_score * 100
    soft_percent = soft_score * 100

    return overall_percent, tech_percent, soft_percent


# ---------- REPORTING ----------

def print_analysis_to_console(result: AnalysisResult) -> None:
    """Displays a clean summary in the terminal."""
    print("\n" + "=" * 60)
    print("                RESUME ANALYSIS REPORT")
    print("=" * 60)

    for category, cat_result in result.category_results.items():
        print(f"\n[{category}]")
        print(f"Match: {cat_result.match_percent:.1f}%")
        print(f"Required skills in JD      : {', '.join(cat_result.required_skills) or 'None'}")
        print(f"Matched skills in resume   : {', '.join(cat_result.matched_skills) or 'None'}")
        print(f"Missing skills (improve)   : {', '.join(cat_result.missing_skills) or 'None'}")

    print("\n" + "-" * 60)
    print(f"Technical score (weighted) : {result.technical_score:.1f}%")
    print(f"Soft skills score          : {result.soft_skill_score:.1f}%")
    print(f"Overall match score        : {result.overall_score:.1f}%")

    if result.overall_score >= 75:
        comment = "Excellent match ✅"
    elif result.overall_score >= 50:
        comment = "Good, but can be improved ⚠️"
    else:
        comment = "Weak match – update resume for this role ❌"

    print(f"Comment                    : {comment}")
    print("=" * 60)


def save_analysis_report(
    result: AnalysisResult, resume_path: str, jd_snippet: str
) -> None:
    """Saves a detailed report to 'analysis_report.txt'."""
    report_name = "analysis_report.txt"
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(report_name, "w", encoding="utf-8") as f:
        f.write("RESUME ANALYSIS REPORT\n")
        f.write("=" * 60 + "\n")
        f.write(f"Generated on : {now}\n")
        f.write(f"Resume file  : {resume_path}\n")
        f.write("\nJob Description (first 200 chars):\n")
        f.write(jd_snippet[:200] + "...\n")
        f.write("=" * 60 + "\n\n")

        for category, cat_result in result.category_results.items():
            f.write(f"[{category}]\n")
            f.write(f"Match: {cat_result.match_percent:.1f}%\n")
            f.write(f"Required skills in JD    : {', '.join(cat_result.required_skills) or 'None'}\n")
            f.write(f"Matched skills in resume : {', '.join(cat_result.matched_skills) or 'None'}\n")
            f.write(f"Missing skills           : {', '.join(cat_result.missing_skills) or 'None'}\n")
            f.write("\n")

        f.write("-" * 60 + "\n")
        f.write(f"Technical score (weighted) : {result.technical_score:.1f}%\n")
        f.write(f"Soft skills score          : {result.soft_skill_score:.1f}%\n")
        f.write(f"Overall match score        : {result.overall_score:.1f}%\n")
        f.write("-" * 60 + "\n")

        if result.overall_score >= 75:
            comment = "Excellent match ✅"
        elif result.overall_score >= 50:
            comment = "Good, but can be improved ⚠️"
        else:
            comment = "Weak match – update resume for this role ❌"

        f.write(f"Comment: {comment}\n")

    print(f"\n[INFO] Detailed report saved as: {report_name}")


# ---------- MAIN FLOW ----------

def main():
    print("=" * 60)
    print("         PYTHON RESUME ANALYZER - MAJOR PROJECT")
    print("=" * 60)

    # 1. Get resume file path
    resume_path = input(
        "Enter path to your resume text file (e.g., resume.txt): "
    ).strip()

    resume_text = read_text_file(resume_path)
    if not resume_text:
        print("[ERROR] Cannot continue without resume text. Exiting.")
        return

    # 2. Get job description from user
    jd_text = get_job_description_from_user()
    if not jd_text.strip():
        print("[ERROR] Job description is empty. Exiting.")
        return

    # 3. Run analysis
    result = analyze_resume_against_jd(resume_text, jd_text)

    # 4. Show report on console
    print_analysis_to_console(result)

    # 5. Save report to file
    save_analysis_report(result, resume_path, jd_text)

    print("\nThank you for using the Resume Analyzer.\n")


if __name__ == "__main__":
    main()
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import textwrap

# ---------- BACKEND: ANALYSIS LOGIC ---------- #

TECHNICAL_SKILLS = {
    "python", "java", "c++", "c#", "html", "css", "javascript", "sql",
    "mysql", "mongodb", "git", "github", "linux", "docker",
    "data structures", "algorithms", "rest api", "django", "flask"
}

SOFT_SKILLS = {
    "communication", "teamwork", "leadership", "problem solving",
    "time management", "adaptability", "critical thinking",
    "collaboration", "creativity"
}


def extract_skills(text, skill_set):
    """Return a set of skills from skill_set that are present in the given text."""
    text_lower = text.lower()
    found = set()

    for skill in skill_set:
        if skill in text_lower:
            found.add(skill)
    return found


def analyze_resume(resume_text, jd_text):
    """Analyze resume vs job description and return a nicely formatted report string."""

    if not resume_text.strip():
        return "[ERROR] Resume text is empty. Please provide resume content."

    if not jd_text.strip():
        return "[ERROR] Job description text is empty. Please provide job description."

    # Extract skills
    resume_tech = extract_skills(resume_text, TECHNICAL_SKILLS)
    jd_tech = extract_skills(jd_text, TECHNICAL_SKILLS)

    resume_soft = extract_skills(resume_text, SOFT_SKILLS)
    jd_soft = extract_skills(jd_text, SOFT_SKILLS)

    # Calculate matches
    common_tech = resume_tech & jd_tech
    common_soft = resume_soft & jd_soft

    tech_den = len(jd_tech) if len(jd_tech) > 0 else 1
    soft_den = len(jd_soft) if len(jd_soft) > 0 else 1

    tech_match_pct = round(len(common_tech) / tech_den * 100, 1)
    soft_match_pct = round(len(common_soft) / soft_den * 100, 1)
    overall_match = round((tech_match_pct + soft_match_pct) / 2, 1)

    # Missing skills
    missing_tech = jd_tech - resume_tech
    missing_soft = jd_soft - resume_soft

    # Build report text
    lines = []
    lines.append("--- Resume Analyzer Report ---")
    lines.append("")
    lines.append(">> Technical Skills")
    lines.append(f"Skills in Job Description      : {', '.join(sorted(jd_tech)) or 'None detected'}")
    lines.append(f"Skills in Resume               : {', '.join(sorted(resume_tech)) or 'None detected'}")
    lines.append(f"Matching Technical Skills      : {', '.join(sorted(common_tech)) or 'None'}")
    lines.append(f"Technical Skills Match         : {tech_match_pct}%")
    lines.append("")

    lines.append(">> Soft Skills")
    lines.append(f"Soft Skills in Job Description : {', '.join(sorted(jd_soft)) or 'None detected'}")
    lines.append(f"Soft Skills in Resume          : {', '.join(sorted(resume_soft)) or 'None detected'}")
    lines.append(f"Matching Soft Skills           : {', '.join(sorted(common_soft)) or 'None'}")
    lines.append(f"Soft Skills Match              : {soft_match_pct}%")
    lines.append("")

    lines.append(">> Overall Score")
    lines.append(f"Overall Match Score            : {overall_match}%")

    # Simple rating
    if overall_match >= 80:
        rating = "Excellent match ✅"
    elif overall_match >= 60:
        rating = "Good match, but can be improved ⚠️"
    else:
        rating = "Weak match. Consider updating your resume ❌"

    lines.append(f"Rating                         : {rating}")
    lines.append("")

    lines.append(">> Suggestions")

    if missing_tech:
        lines.append("Consider adding these technical skills (if you actually have them):")
        lines.append("  - " + ", ".join(sorted(missing_tech)))
    else:
        lines.append("Technical skills section looks strong.")

    if missing_soft:
        lines.append("")
        lines.append("You may also highlight these soft skills (if relevant):")
        lines.append("  - " + ", ".join(sorted(missing_soft)))
    else:
        lines.append("")
        lines.append("Soft skills section looks balanced.")

    lines.append("")
    lines.append("End of report.")

    # Wrap long lines for better display in GUI
    wrapped_lines = []
    for line in lines:
        wrapped = textwrap.fill(line, width=90)
        wrapped_lines.append(wrapped)

    return "\n".join(wrapped_lines)


# ---------- FRONTEND: TKINTER GUI ---------- #

class ResumeAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Resume Analyzer - Python Project")
        self.root.geometry("950x650")

        # Top Frame: Inputs
        top_frame = tk.Frame(root)
        top_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Resume section
        resume_frame = tk.LabelFrame(top_frame, text="Resume", padx=5, pady=5)
        resume_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.resume_text = scrolledtext.ScrolledText(
            resume_frame, wrap=tk.WORD, height=15
        )
        self.resume_text.pack(fill=tk.BOTH, expand=True)

        load_resume_btn = tk.Button(
            resume_frame,
            text="Load Resume from File",
            command=self.load_resume_file
        )
        load_resume_btn.pack(pady=5)

        # Job Description section
        jd_frame = tk.LabelFrame(top_frame, text="Job Description", padx=5, pady=5)
        jd_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.jd_text = scrolledtext.ScrolledText(
            jd_frame, wrap=tk.WORD, height=15
        )
        self.jd_text.pack(fill=tk.BOTH, expand=True)

        load_jd_btn = tk.Button(
            jd_frame,
            text="Load JD from File",
            command=self.load_jd_file
        )
        load_jd_btn.pack(pady=5)

        # Middle Frame: Buttons
        mid_frame = tk.Frame(root)
        mid_frame.pack(fill=tk.X, padx=10, pady=5)

        analyze_btn = tk.Button(
            mid_frame, text="Analyze Resume", command=self.run_analysis, width=20
        )
        analyze_btn.pack(side=tk.LEFT, padx=5)

        save_btn = tk.Button(
            mid_frame, text="Save Report to File", command=self.save_report, width=20
        )
        save_btn.pack(side=tk.LEFT, padx=5)

        clear_btn = tk.Button(
            mid_frame, text="Clear All", command=self.clear_all, width=15
        )
        clear_btn.pack(side=tk.LEFT, padx=5)

        # Bottom Frame: Report
        bottom_frame = tk.LabelFrame(root, text="Analysis Report", padx=5, pady=5)
        bottom_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.report_text = scrolledtext.ScrolledText(
            bottom_frame, wrap=tk.WORD, height=15, state=tk.NORMAL
        )
        self.report_text.pack(fill=tk.BOTH, expand=True)

    # ---------- GUI Helper Methods ---------- #

    def load_resume_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Resume Text File",
            filetypes=(("Text Files", "*.txt"), ("All Files", "*.*"))
        )
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.resume_text.delete("1.0", tk.END)
                self.resume_text.insert(tk.END, content)
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file:\n{e}")

    def load_jd_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Job Description Text File",
            filetypes=(("Text Files", "*.txt"), ("All Files", "*.*"))
        )
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.jd_text.delete("1.0", tk.END)
                self.jd_text.insert(tk.END, content)
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file:\n{e}")

    def run_analysis(self):
        resume = self.resume_text.get("1.0", tk.END)
        jd = self.jd_text.get("1.0", tk.END)

        report = analyze_resume(resume, jd)

        self.report_text.delete("1.0", tk.END)
        self.report_text.insert(tk.END, report)

    def save_report(self):
        report_content = self.report_text.get("1.0", tk.END).strip()
        if not report_content:
            messagebox.showwarning("Warning", "No report to save.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=(("Text Files", "*.txt"), ("All Files", "*.*")),
            title="Save Report As"
        )
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(report_content)
                messagebox.showinfo("Success", "Report saved successfully.")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file:\n{e}")

    def clear_all(self):
        self.resume_text.delete("1.0", tk.END)
        self.jd_text.delete("1.0", tk.END)
        self.report_text.delete("1.0", tk.END)


# ---------- MAIN ---------- #

if __name__ == "__main__":
    root = tk.Tk()
    app = ResumeAnalyzerApp(root)
    root.mainloop()
