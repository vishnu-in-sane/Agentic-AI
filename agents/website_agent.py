from groq import Groq
import json
import re
import os
from typing import Dict


client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


def website_agent(state: Dict):

    print("🔥 WEBSITE AGENT STARTED (Groq)")

    resume_context = state["resume_context"]

    # ===============================
    # LOAD HTML TEMPLATE
    # ===============================
    with open("template.html", "r", encoding="utf-8") as f:
        template = f.read()

    # ===============================
    # PROMPT
    # ===============================
    prompt = f"""
You are a STRICT JSON generator.

RULES:

- Return ONLY valid JSON
- NO explanations
- NO markdown
- NO comments
- Use ONLY resume content

FORMAT:

{{
"name":"",
"role":"",
"about":"",
"skills":[],
"projects":[{{"title":"","description":""}}],
"experience":[{{"position":"","company_name":"","description":""}}],
"education":[{{"degree":"","institution":"","duration":"","cgpa":""}}],
"contact":{{"email":"","phone_number":"","linkedin_profile":""}}
}}

Resume:

{resume_context}
"""

    # ===============================
    # GROQ LLM CALL
    # ===============================
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    content = response.choices[0].message.content

    print("\n===== RAW AI OUTPUT =====")
    print(content)

    # ===============================
    # SAFE JSON CLEANING
    # ===============================
    start = content.find("{")
    end = content.rfind("}") + 1

    if start != -1 and end != -1:
        content = content[start:end]

    content = re.sub(r'//.*', '', content)

    print("\n===== FINAL JSON TEXT =====")
    print(content)

    try:
        data = json.loads(content)
    except Exception as e:
        print("❌ JSON parse failed:", e)
        data = {}

    # ===============================
    # BUILD HTML BLOCKS
    # ===============================
    skills_html = "".join(
        f'<div class="card p-6 rounded text-center">{s}</div>'
        for s in data.get("skills", [])
    )

    projects_html = "".join(
        f'''
        <div class="card p-6 rounded">
            <h3 class="text-xl font-bold neon">{p.get("title","")}</h3>
            <p>{p.get("description","")}</p>
        </div>
        '''
        for p in data.get("projects", [])
    )

    experience_html = "".join(
        f'''
        <div class="card p-6 rounded">
            <h3>{e.get("position","")}</h3>
            <p>{e.get("company_name","")}</p>
            <p>{e.get("description","")}</p>
        </div>
        '''
        for e in data.get("experience", [])
    )

    education_html = "".join(
        f'''
        <div class="card p-6 rounded">
            <h3>{ed.get("degree","")}</h3>
            <p>{ed.get("institution","")}</p>
            <p>{ed.get("duration","")}</p>
            <p>{ed.get("cgpa","")}</p>
        </div>
        '''
        for ed in data.get("education", [])
    )

    contact = data.get("contact", {})

    contact_html = f"""
    <div class="card p-6 rounded">
        Email: {contact.get("email","")}
        <br>Phone: {contact.get("phone_number","")}
        <br>LinkedIn: {contact.get("linkedin_profile","")}
    </div>
    """

    html_output = template \
        .replace("{{NAME}}", data.get("name", "")) \
        .replace("{{ROLE}}", data.get("role", "")) \
        .replace("{{ABOUT}}", data.get("about", "")) \
        .replace("{{SKILLS}}", skills_html) \
        .replace("{{PROJECTS}}", projects_html) \
        .replace("{{EXPERIENCE}}", experience_html) \
        .replace("{{EDUCATION}}", education_html) \
        .replace("{{CONTACT}}", contact_html)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html_output)

    print("✅ Portfolio generated successfully (Groq)")

    state["html"] = html_output
    return state
