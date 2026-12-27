"""Build the two public resumes from the portfolio's shared career history.

Run with Python plus reportlab: python scripts/build_resumes.py
The PDFs intentionally use selectable text and a single-column reading order.
"""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, KeepTogether

ROOT = Path(__file__).resolve().parents[1]
EXPERIENCES = json.loads((ROOT / 'src/data/experiences.json').read_text())
MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']

def parse_start(period):
    """Mirrors parseStart() in src/lib/transit.ts: a missing or unknown month counts as December."""
    import re
    head = re.split(r'\s*[\u2013-]\s*', period)[0]
    year = int(re.search(r'\d{4}', head).group())
    word = re.search(r'[A-Za-z]+', head)
    key = word.group()[:3].lower() if word else ''
    return year, MONTHS.index(key) if key in MONTHS else 11

def years_of_experience(today=None):
    """Whole years since the earliest role started; matches yearsOfExperience() in src/lib/transit.ts."""
    import datetime
    today = today or datetime.date.today()
    year, month = min(parse_start(exp['period']) for exp in EXPERIENCES)
    return ((today.year - year) * 12 + (today.month - 1 - month)) // 12

YEARS = f'{years_of_experience()}+ years'
INK = colors.HexColor('#101828')
BLUE = colors.HexColor('#1459a2')
GRAY = colors.HexColor('#475467')
STYLES = {
    'name': ParagraphStyle('name', fontName='Helvetica-Bold', fontSize=21, leading=25, textColor=INK, spaceAfter=7),
    'headline': ParagraphStyle('headline', fontName='Helvetica-Bold', fontSize=10.5, leading=14, textColor=BLUE, spaceAfter=8),
    'contact': ParagraphStyle('contact', fontName='Helvetica', fontSize=9, leading=13, textColor=GRAY),
    'section': ParagraphStyle('section', fontName='Helvetica-Bold', fontSize=10, leading=13, textColor=BLUE, spaceBefore=15, spaceAfter=8, keepWithNext=True),
    'body': ParagraphStyle('body', fontName='Helvetica', fontSize=10.5, leading=14.5, textColor=INK, spaceBefore=10, spaceAfter=5),
    'skill': ParagraphStyle('skill', fontName='Helvetica', fontSize=9.5, leading=13.2, textColor=INK, spaceAfter=4),
    'role': ParagraphStyle('role', fontName='Helvetica-Bold', fontSize=11.5, leading=15, textColor=INK, spaceBefore=13, spaceAfter=3, keepWithNext=True),
    'date': ParagraphStyle('date', fontName='Helvetica', fontSize=9, leading=12, textColor=GRAY, spaceAfter=6, keepWithNext=True),
    'bullet': ParagraphStyle('bullet', fontName='Helvetica', fontSize=10, leading=13.8, leftIndent=12, bulletFontSize=9, textColor=INK, spaceAfter=5),
}

VARIANTS = {
    'Frontend': {
        'headline': 'Senior Software Engineer  |  Frontend Platforms and Design Systems',
        'summary': (
            f'I have {YEARS} of experience building accessible web applications with React, TypeScript and Vue. '
            'At SurveyMonkey, I connected the Wrench design system to AI coding tools so designers could '
            'prototype with the same React components engineers use in production.'
        ),
        'skills': [
            ('Frontend', 'React, Next.js, TypeScript, JavaScript, Vue 3, Angular, Redux, Pinia, HTML, CSS Modules'),
            ('Design systems', 'Storybook, Figma MCP, Model Context Protocol (MCP), Claude Code, Cursor'),
            ('Testing and accessibility', 'Playwright, Jest, React Testing Library, Cypress, WebdriverIO, WCAG, NVDA, WAVE'),
            ('APIs and delivery', 'Node.js, REST, GraphQL, Nx, GitHub Actions, Jenkins, Splunk RUM'),
        ],
        'sm_order': [0, 1, 2, 3, 4, 7],
        'project': (
            '<b>Interactive career map</b>  |  <link href="https://yashwanth-vandanapu.dev">yashwanth-vandanapu.dev</link><br/>'
            'Built a Next.js portfolio that draws an interactive SVG transit map from the same career data used to '
            'generate this resume. The map supports keyboard navigation, pinch zoom and reduced motion. '
            'A list view keeps the content accessible without JavaScript.'
        ),
    },
    'FullStack': {
        'headline': 'Senior Software Engineer  |  Full-Stack Applications and Developer Tools',
        'summary': (
            f'I have {YEARS} of experience building web applications across SaaS, banking and telecom. '
            'I work on React interfaces, Node.js and Python APIs, and the tools teams use to ship and monitor them. '
            'At SurveyMonkey, I built an MCP server that gave coding assistants access to the Wrench design system.'
        ),
        'skills': [
            ('Web and APIs', 'TypeScript, JavaScript, React, Next.js, Vue, Angular, Node.js, NestJS, Express, Python, FastAPI, REST, GraphQL'),
            ('Data and infrastructure', 'PostgreSQL, MongoDB, MySQL, Prisma, AWS, Google Cloud, Docker, Terraform'),
            ('Developer tools', 'Model Context Protocol (MCP), Figma MCP, Claude Code, Cursor, Nx, GitHub Actions, Jenkins'),
            ('Testing and monitoring', 'Playwright, Jest, React Testing Library, Cypress, WebdriverIO, Splunk RUM'),
        ],
        'sm_order': [5, 0, 1, 2, 3, 6, 7],
        'project': (
            '<b>PennyTogether</b>  |  Next.js, NestJS, PostgreSQL, Prisma, Plaid<br/>'
            'Built a household finance app that combines spending across personal and joint accounts. '
            'The import pipeline preserves original CSV rows, skips duplicates and applies merchant rules. '
            'PostgreSQL enforces data isolation between households.'
        ),
    },
}

def clean(s):
    return escape(s.replace('\u2013', '-').replace('\u2014', '-').replace('\u2011', '-'))

def paragraph(text, style='body'):
    return Paragraph(text, STYLES[style])

def role(exp, highlights):
    content = [paragraph(clean(exp['company']) + ' | ' + clean(exp['role']), 'role'), paragraph(clean(exp['period']) + ' | ' + clean(exp['location']) + (' | ' + clean(exp['employment']) if exp.get('employment') else ''), 'date')]
    content += [Paragraph(clean(item), STYLES['bullet'], bulletText='•') for item in highlights]
    return KeepTogether(content)

def footer(canvas, doc):
    canvas.saveState()
    width = letter[0]
    canvas.setStrokeColor(colors.HexColor('#d5dce6'))
    canvas.line(42, 35, width-42, 35)
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(GRAY)
    canvas.drawString(42, 22, 'Yashwanth Kumar Vandanapu')
    canvas.drawRightString(width-42, 22, f'Page {doc.page}')
    canvas.restoreState()

def build(variant, config):
    output = ROOT / 'public' / f'Resume - {variant}.pdf'
    doc = SimpleDocTemplate(
        str(output), pagesize=letter, topMargin=45, bottomMargin=48, leftMargin=42, rightMargin=42,
        title=f'Yashwanth Kumar Vandanapu - {variant} Engineering', author='Yashwanth Kumar Vandanapu',
    )
    story = [
        paragraph('Yashwanth Kumar Vandanapu', 'name'),
        paragraph(config['headline'], 'headline'),
        paragraph('Greater Toronto Area, ON | 416-820-5970 | '
                  '<link href="mailto:yashwanth.vandanapu@gmail.com">yashwanth.vandanapu@gmail.com</link>', 'contact'),
        paragraph('<link href="https://yashwanth-vandanapu.dev">yashwanth-vandanapu.dev</link> | '
                  '<link href="https://www.linkedin.com/in/yashwanth-vandanapu/">linkedin.com/in/yashwanth-vandanapu</link>', 'contact'),
        paragraph(config['summary']),
        paragraph('TECHNICAL EXPERTISE', 'section'),
    ]
    for label, value in config['skills']:
        story.append(paragraph(f'<b>{clean(label)}</b> | {clean(value)}', 'skill'))
    story.append(paragraph('PROFESSIONAL EXPERIENCE', 'section'))
    for exp in EXPERIENCES:
        highlights = exp['highlights']
        if exp['company'] == 'SurveyMonkey':
            highlights = [highlights[i] for i in config['sm_order']]
        story.append(role(exp, highlights))
    story += [paragraph('SELECTED PROJECT', 'section'), paragraph(config['project'])]
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(output)

if __name__ == '__main__':
    for name, config in VARIANTS.items():
        build(name, config)
