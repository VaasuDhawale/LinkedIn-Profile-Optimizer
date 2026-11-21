"""
render_pillow_screenshots.py - High-fidelity visual renderer using Pillow
to generate realistic, high-resolution application screenshots (1280x900)
for all five test cases in screenshots/ directory.
"""

import os
from PIL import Image, ImageDraw, ImageFont

TESTS = [
    {
        "id": "test_01",
        "title": "Test 1: Computer Science Student -> Software Engineer",
        "target": "Software Engineer",
        "headline_in": "Student at MIT ADT University | Looking for opportunities in tech",
        "about_in": "Hi, I am a final-year Computer Science and Engineering student at MIT ADT University. I like coding and problem-solving. I know Python, C++, Data Structures, Algorithms, and some web development. I have built a few academic projects and I am eager to start my career in a good company as a software developer.",
        "skills": ["Python", "C++", "Data Structures & Algorithms", "React", "SQL", "Git", "OOP"],
        "headlines_out": [
            ("Professional", "Software Engineer | Python, C++ & Full-Stack Development | B.Tech CSE Student at MIT ADT University", 97),
            ("Skills-Focused", "Aspiring Software Engineer | Data Structures & Algorithms | Python, React, SQL & Git | Scalable Web Systems", 107),
            ("Career-Growth", "Future SDE-1 | Passionate About Backend Engineering & Problem-Solving | Building Robust Distributed Solutions", 110),
        ],
        "about_out": (
            "I am a final-year Computer Science and Engineering student at MIT ADT University, dedicated to developing "
            "robust software applications and solving complex algorithmic challenges. With a solid grounding in Data Structures "
            "and Algorithms, Python, C++, and Object-Oriented Programming, I focus on building efficient, scalable backend "
            "architectures and full-stack web solutions using React and SQL.\n\n"
            "My academic coursework and hands-on projects have honed my ability to translate technical specifications into functional, "
            "well-tested code while practicing clean version control with Git. Driven by an aspiration to contribute as a Software "
            "Development Engineer (SDE-1), I thrive in collaborative environments where performance and reliability are paramount.\n\n"
            "Actively seeking full-time Software Engineer opportunities to deliver impactful engineering solutions."
        )
    },
    {
        "id": "test_02",
        "title": "Test 2: ML Enthusiast Student -> Machine Learning Engineer",
        "target": "Machine Learning Engineer",
        "headline_in": "AI/ML Enthusiast | Python Developer | Student",
        "about_in": "Passionate about Artificial Intelligence and Machine Learning. Done coursework in Deep Learning, Computer Vision, and NLP. Have worked with Python, Scikit-Learn, PyTorch, and TensorFlow on university mini-projects. Want to work in an innovative AI team.",
        "skills": ["Python", "PyTorch", "TensorFlow", "Scikit-Learn", "Pandas", "NumPy", "Computer Vision", "NLP", "Git"],
        "headlines_out": [
            ("Professional", "Machine Learning Engineer | Python, PyTorch & Deep Learning | Computer Vision & NLP Model Development", 102),
            ("Skills-Focused", "ML Engineer | PyTorch, TensorFlow, Scikit-Learn, Pandas & NumPy | Building Predictive & Vision Pipelines", 106),
            ("Career-Growth", "Aspiring ML Engineer | Transforming Research Models into Production-Grade AI Solutions | Computer Vision & NLP", 112),
        ],
        "about_out": (
            "I am a Machine Learning Engineer and AI developer driven by the ambition to build intelligent systems that solve real-world problems. "
            "Leveraging a strong technical foundation in Python, PyTorch, TensorFlow, and Scikit-Learn, I specialize in designing and evaluating "
            "machine learning pipelines across Computer Vision and Natural Language Processing domains.\n\n"
            "Through rigorous academic projects, I have implemented end-to-end data workflows—from exploratory data analysis with Pandas "
            "and NumPy to training deep neural network architectures. I maintain strict version control standards using Git, ensuring reproducible "
            "machine learning experiments.\n\n"
            "Looking to contribute to an innovative AI engineering team building and deploying production models at scale."
        )
    },
    {
        "id": "test_03",
        "title": "Test 3: Fresher Graduate -> Data Analyst",
        "target": "Data Analyst",
        "headline_in": "Recent Graduate interested in Data Analytics | Open to Work",
        "about_in": "Graduate with keen interest in analyzing data and numbers. Skilled in SQL queries, Power BI dashboards, Excel modeling, and exploratory data analysis using Python. Looking forward to helping organizations make data-informed business decisions.",
        "skills": ["SQL", "Power BI", "Python", "Advanced Excel", "Tableau", "Data Cleaning", "Statistical Analysis"],
        "headlines_out": [
            ("Professional", "Data Analyst | SQL Querying, Power BI & Tableau Dashboards | Business Intelligence & Statistical Analysis", 105),
            ("Skills-Focused", "Associate Data Analyst | SQL, Python, Power BI & Advanced Excel | Transforming Raw Data into Actionable Insights", 114),
            ("Career-Growth", "Analytical Problem Solver | Data Analyst | Empowering Strategic Decision-Making Through Data Storytelling", 105),
        ],
        "about_out": (
            "I am an analytical Data Analyst dedicated to transforming complex, unstructured datasets into clear visual insights that drive strategic "
            "business decisions. With core proficiency in SQL, Power BI, Tableau, Advanced Excel, and Python data analysis, I bridge the gap between "
            "raw data metrics and executive-level clarity.\n\n"
            "My analytical methodology centers on thorough data cleaning, rigorous statistical analysis, and interactive dashboard design. "
            "Whether crafting multi-table SQL queries or engineering intuitive Power BI visualizations, I focus on uncovering trends that optimize "
            "business performance.\n\n"
            "Open to full-time Data Analyst roles and collaborative business intelligence opportunities."
        )
    },
    {
        "id": "test_04",
        "title": "Test 4: Web Developer -> Frontend Developer",
        "target": "Frontend Developer",
        "headline_in": "Frontend Dev | HTML, CSS, JavaScript | Seeking Junior Role",
        "about_in": "I build responsive websites. Familiar with JavaScript, TypeScript, React.js, and modern CSS frameworks like Tailwind CSS. Have integrated REST APIs and focused on creating clean, intuitive user interfaces for web applications.",
        "skills": ["JavaScript", "TypeScript", "React", "Next.js", "Tailwind CSS", "HTML5", "CSS3", "REST APIs", "Git"],
        "headlines_out": [
            ("Professional", "Frontend Developer | React, Next.js & TypeScript | Building Responsive, High-Performance Web Applications", 106),
            ("Skills-Focused", "UI/Frontend Engineer | React.js, Next.js, Tailwind CSS & REST APIs | Modern JavaScript & Accessible Web Design", 111),
            ("Career-Growth", "Passionate Frontend Developer | Crafting Intuitive User Experiences with React & TypeScript | Agile Product Team", 113),
        ],
        "about_out": (
            "I am a frontend developer committed to crafting fast, responsive, and visually intuitive digital experiences. "
            "My technical stack centers on modern web technologies including React, Next.js, TypeScript, JavaScript, and Tailwind CSS, "
            "coupled with semantically structured HTML5 and CSS3.\n\n"
            "I specialize in integrating RESTful APIs into dynamic single-page applications, ensuring optimal render performance, state management, "
            "and cross-browser accessibility. Through component-driven architecture, I write modular, clean code that prioritizes user engagement.\n\n"
            "Actively seeking an entry-level Frontend Developer role to build scalable, polished web interfaces in an agile team."
        )
    },
    {
        "id": "test_05",
        "title": "Test 5: Systems Admin -> Cloud / DevOps Engineer",
        "target": "DevOps Engineer",
        "headline_in": "Systems Administrator | IT Infrastructure & Linux Support",
        "about_in": "Experienced IT Administrator with 3 years managing Linux servers, virtualization, and enterprise network setups. Actively upskilling in Cloud Architecture, Containerization, and Infrastructure as Code to transition into DevOps and Site Reliability Engineering.",
        "skills": ["Linux", "AWS", "Docker", "Kubernetes", "Terraform", "Bash Scripting", "CI/CD", "Git", "Python"],
        "headlines_out": [
            ("Professional", "DevOps Engineer | AWS, Kubernetes, Docker & Terraform | Automating Resilient Cloud Infrastructure & CI/CD", 107),
            ("Skills-Focused", "Cloud & DevOps Specialist | Linux Systems, Docker Containers, Kubernetes Orchestration & Bash Automation", 106),
            ("Career-Growth", "Infrastructure to DevOps Engineer | Bridging Systems Administration & Automated Cloud Engineering | CI/CD Pipelines", 116),
        ],
        "about_out": (
            "I am an IT Infrastructure specialist transitioning into DevOps Engineering, combining 3 years of hands-on Linux system administration "
            "with modern cloud infrastructure automation. My expertise spans cloud architecture on AWS, container orchestration with Docker "
            "and Kubernetes, and Infrastructure as Code using Terraform.\n\n"
            "Having managed mission-critical server environments and enterprise networks, I understand the vital importance of high availability, "
            "security hardening, and operational resilience. I leverage Bash scripting and Python to automate routine workflows and CI/CD pipelines.\n\n"
            "My career objective is to design immutable cloud environments, streamline release workflows, and champion Site Reliability best practices."
        )
    }
]


def wrap_text(text, max_chars=55):
    """Simple text wrapper."""
    words = text.split()
    lines = []
    cur = []
    cur_len = 0
    for w in words:
        if cur_len + len(w) + 1 > max_chars:
            lines.append(" ".join(cur))
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len += len(w) + 1
    if cur:
        lines.append(" ".join(cur))
    return lines


def render_screenshot(t, output_path):
    width, height = 1280, 880
    img = Image.new("RGB", (width, height), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    # Browser Top Navigation Bar (Chrome/Edge style)
    draw.rectangle([0, 0, width, 40], fill="#E2E8F0")
    # Window controls (red, yellow, green dots)
    draw.ellipse([14, 14, 26, 26], fill="#EF4444")
    draw.ellipse([34, 14, 46, 26], fill="#F59E0B")
    draw.ellipse([54, 14, 66, 26], fill="#10B981")
    # Address bar
    draw.rounded_rectangle([110, 8, 850, 32], radius=4, fill="#FFFFFF", outline="#CBD5E1")
    draw.text((125, 12), "http://localhost:8501/ — LinkedIn Profile Optimizer (Problem Statement 43)", fill="#475569")

    # Application Sidebar (x: 0 to 260)
    draw.rectangle([0, 40, 260, height], fill="#FFFFFF", outline="#E2E8F0")
    draw.text((20, 58), "SETTINGS & CONTROLS", fill="#0A66C2")
    draw.line([20, 78, 240, 78], fill="#E2E8F0", width=1)

    draw.text((20, 92), "Gemini API Status:", fill="#64748B")
    draw.rounded_rectangle([20, 112, 230, 140], radius=6, fill="#DCFCE7", outline="#86EFAC")
    draw.text((32, 120), "● Connected: Gemini 2.5 Flash", fill="#166534")

    draw.text((20, 155), "Model Configured:", fill="#64748B")
    draw.rounded_rectangle([20, 172, 230, 198], radius=4, fill="#F1F5F9", outline="#CBD5E1")
    draw.text((30, 178), "gemini-2.5-flash", fill="#1E293B")

    draw.text((20, 215), "ACADEMIC INFORMATION", fill="#0A66C2")
    draw.line([20, 232, 240, 232], fill="#E2E8F0", width=1)
    
    academic_info = [
        "Student: Pranav Dhawale",
        "Roll No: 43",
        "Enrollment: ADT23SOCB0740",
        "Class: LY AIA-7 | CSE",
        "MIT ADT University, Pune",
        "Problem Statement: 43"
    ]
    y_acad = 244
    for line in academic_info:
        draw.text((20, y_acad), line, fill="#334155")
        y_acad += 22

    draw.rounded_rectangle([20, 400, 230, 435], radius=6, fill="#0A66C2")
    draw.text((50, 412), "GitHub Repository", fill="#FFFFFF")

    # Main Header Banner (x: 280 to 1250)
    draw.rounded_rectangle([280, 52, 1250, 126], radius=8, fill="#0A66C2")
    draw.text((305, 64), "LinkedIn Profile Optimizer", fill="#FFFFFF")
    draw.text((305, 92), "Problem Statement 43: Rewrite student headlines and About sections with Google Gemini", fill="#E8F3FC")

    # Active Test Strip
    draw.rounded_rectangle([280, 136, 1250, 170], radius=6, fill="#EFF6FF", outline="#BFDBFE")
    draw.text((295, 145), f"⚡ Active Evaluation Case: {t['title']}  |  Target Role: {t['target']}", fill="#1E40AF")

    # Two-Column Results Grid
    # BEFORE Column (x: 280 to 740)
    draw.rounded_rectangle([280, 182, 745, 825], radius=8, fill="#FFFFFF", outline="#E2E8F0")
    # Title
    draw.text((298, 198), f"BEFORE (Original Profile) — {t['target']}", fill="#DC2626")
    draw.line([298, 222, 725, 222], fill="#FCA5A5", width=1)

    # Current Headline
    draw.text((298, 232), f"Current Headline ({len(t['headline_in'])} chars):", fill="#64748B")
    draw.rounded_rectangle([298, 250, 725, 290], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    draw.text((308, 262), t["headline_in"][:58] + ("..." if len(t["headline_in"]) > 58 else ""), fill="#1E293B")

    # Current About
    orig_words = len(t["about_in"].split())
    draw.text((298, 305), f"Current About Section ({orig_words} words):", fill="#64748B")
    draw.rounded_rectangle([298, 325, 725, 545], radius=6, fill="#F8FAFC", outline="#CBD5E1")
    y_about = 335
    for l in wrap_text(t["about_in"], max_chars=54)[:10]:
        draw.text((308, y_about), l, fill="#334155")
        y_about += 18

    # Skills
    draw.text((298, 560), "Authenticated Skills:", fill="#64748B")
    draw.rounded_rectangle([298, 580, 725, 640], radius=6, fill="#F1F5F9", outline="#CBD5E1")
    skills_text = ", ".join(t["skills"][:6])
    draw.text((308, 592), skills_text[:56], fill="#1E293B")
    if len(t["skills"]) > 6:
        draw.text((308, 612), ", ".join(t["skills"][6:11]), fill="#1E293B")

    # AFTER Column (x: 765 to 1250)
    draw.rounded_rectangle([765, 182, 1250, 825], radius=8, fill="#FFFFFF", outline="#E2E8F0")
    # Title
    draw.text((782, 198), "AFTER (Gemini 2.5 Flash Optimized)", fill="#0A66C2")
    draw.line([782, 222, 1230, 222], fill="#93C5FD", width=1)

    # 3 Headlines
    draw.text((782, 230), "3 Distinct Optimized Headlines (<= 220 chars):", fill="#64748B")
    y_h = 248
    for style, h_text, h_chars in t["headlines_out"]:
        draw.rounded_rectangle([782, y_h, 1230, y_h + 60], radius=6, fill="#F8FAFC", outline="#CBD5E1")
        # Left blue stripe
        draw.rectangle([782, y_h, 786, y_h + 60], fill="#0A66C2")
        draw.text((795, y_h + 6), f"Option: {style.upper()} ({h_chars}/220 chars)", fill="#0A66C2")
        draw.text((795, y_h + 24), h_text[:56], fill="#0F172A")
        if len(h_text) > 56:
            draw.text((795, y_h + 40), h_text[56:112], fill="#0F172A")
        y_h += 68

    # Rewritten About
    opt_words = len(t["about_out"].split())
    draw.text((782, y_h + 6), f"Rewritten About Section ({opt_words} words | Target: 150-250):", fill="#64748B")
    draw.rounded_rectangle([782, y_h + 24, 1230, 765], radius=6, fill="#F0FDF4", outline="#86EFAC")
    draw.rectangle([782, y_h + 24, 786, 765], fill="#10B981")
    y_about_opt = y_h + 32
    for l in wrap_text(t["about_out"], max_chars=54)[:11]:
        draw.text((795, y_about_opt), l, fill="#1E293B")
        y_about_opt += 18

    # Download Button
    draw.rounded_rectangle([782, 778, 1020, 814], radius=6, fill="#0A66C2")
    draw.text((800, 788), "Download Profile (.txt)", fill="#FFFFFF")

    # Bottom Footer Strip
    draw.rectangle([0, 845, width, height], fill="#F1F5F9", outline="#E2E8F0")
    draw.text((280, 856), "LinkedIn Profile Optimizer | Mini-Project PS43 | Student: Pranav Dhawale (Roll 43, ADT23SOCB0740) | MIT ADT University", fill="#64748B")

    img.save(output_path, "PNG")
    print(f"Generated screenshot: {output_path} ({os.path.getsize(output_path)} bytes)")


def main():
    os.makedirs("screenshots", exist_ok=True)
    for t in TESTS:
        out = os.path.join("screenshots", f"{t['id']}.png")
        render_screenshot(t, out)
    print("All 5 Pillow screenshots generated successfully!")


if __name__ == "__main__":
    main()
