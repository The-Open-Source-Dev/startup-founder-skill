"""Render a startup validation brief and its simulated profiles as a PDF."""

import argparse
import json
from collections import Counter
from datetime import date
from io import BytesIO
from math import isfinite
from pathlib import Path
from random import Random
from urllib.parse import urlsplit
from xml.sax.saxutils import escape, quoteattr

import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


VOTES = ('yes', 'conditional', 'no')
FEEDBACK = ('add', 'improve', 'cut', 'platform')
PROFILE = ('id', 'role', 'situation', 'reason', 'alternative', *FEEDBACK)
LEVELS = (0.75, 1, 1.25)
RATING_CATEGORIES = (
    'Marketing difficulty', 'Growth potential', 'Success potential', 'Customer demand',
    'Competitive differentiation', 'Monetization potential', 'Execution feasibility',
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def number(value):
    return type(value) in (int, float) and isfinite(value)


def positive_int(value):
    return type(value) is int and value > 0


def strings(values):
    return isinstance(values, list) and bool(values) and all(text(value) for value in values)


def string_fields(record, fields, label):
    require(isinstance(record, dict), f'{label} must be an object.')
    for field in fields:
        require(text(record.get(field)), f'{label}.{field} is required.')


def numeric_range(bounds):
    return (isinstance(bounds, list) and len(bounds) == 2
            and all(number(value) for value in bounds) and 0 <= bounds[0] <= bounds[1])


def source_url(url):
    require(text(url), 'A source URL is required.')
    parts = urlsplit(url)
    require(parts.scheme in ('http', 'https') and parts.netloc, 'Source URLs must use HTTP(S).')


def validate_competition_and_ratings(brief):
    if 'competition' not in brief and 'ratings' not in brief:
        return
    competition = brief.get('competition')
    string_fields(competition, ('checked_on', 'scope', 'position', 'improvement'), 'Competition')
    checked_on = competition['checked_on']
    try:
        require(date.fromisoformat(checked_on).isoformat() == checked_on, 'Use YYYY-MM-DD.')
    except ValueError as error:
        raise ValueError('competition.checked_on must use YYYY-MM-DD.') from error
    require(isinstance(competition.get('alternatives'), list), 'competition.alternatives must be a list.')
    for entry in competition['alternatives']:
        string_fields(entry, ('name', 'status', 'workflow', 'business_model', 'strength', 'gap'), 'Competitor')
        require(isinstance(entry.get('sources'), list), 'Competitor sources must be a list.')
        for url in entry['sources']:
            source_url(url)

    ratings = brief.get('ratings')
    require(isinstance(ratings, list), 'ratings must be a list.')
    categories = set()
    for rating in ratings:
        string_fields(rating, ('category', 'confidence', 'rationale'), 'Rating')
        category = rating['category'].strip().casefold()
        require(category not in categories, f'Duplicate rating category {rating["category"]!r}.')
        categories.add(category)
        score = rating.get('score')
        require(type(score) is int and 0 <= score <= 10, 'Rating scores must be integers from 0 to 10.')
        require(rating['confidence'] in ('low', 'medium', 'high'), 'Choose low, medium, or high rating confidence.')
    missing = [category for category in RATING_CATEGORIES if category.casefold() not in categories]
    require(not missing, f'Missing rating categories: {", ".join(missing)}')


def amount(value):
    return f'{value:,.2f}'.rstrip('0').rstrip('.')


def price_label(value, currency, unit):
    return f'{currency} {amount(value)} / {unit}'


def price_ceiling(value, friction, budget):
    return round(max(0, min(budget, value - friction)), 2)


def verdicts(prices, ceiling):
    return ['yes' if price <= ceiling else 'no' for price in prices]


def run_model(spec, prices, currency, unit, expected):
    require(isinstance(spec, dict) and type(spec.get('seed')) is int, 'simulation.seed must be an integer.')
    cohorts = spec.get('cohorts')
    require(isinstance(cohorts, list) and cohorts, 'simulation.cohorts must contain cohorts.')
    for i, cohort in enumerate(cohorts, 1):
        string_fields(cohort, ('role',), f'Cohort {i}')
        require(positive_int(cohort.get('count')), f'Cohort {i} requires a positive count.')
        for field in ('situations', *FEEDBACK):
            require(strings(cohort.get(field)), f'Cohort {i}.{field} must contain nonempty strings.')
        for field in ('value_range', 'friction_range', 'budget_range'):
            require(numeric_range(cohort.get(field)), f'Cohort {i}.{field} needs two ordered nonnegative numbers.')
    require(sum(cohort['count'] for cohort in cohorts) == expected, 'Cohort counts must sum to expected_profiles.')
    rng = Random(spec['seed'])
    roster = []
    seen = set()
    sensitivity = {level: [0] * len(prices) for level in LEVELS}
    for cohort in cohorts:
        for _ in range(cohort['count']):
            for attempt in range(100):
                situation = rng.choice(cohort['situations'])
                value, friction, budget = [
                    round(rng.uniform(*cohort[key]), 2)
                    for key in ('value_range', 'friction_range', 'budget_range')
                ]
                feedback = {key: rng.choice(cohort[key]) for key in FEEDBACK}
                signature = (cohort['role'], situation, value, friction, budget, *feedback.values())
                if signature not in seen:
                    seen.add(signature)
                    break
            else:
                raise ValueError(f'Add scenario variety to {cohort["role"]!r}. Repeated draws produced duplicate profiles.')
            ceiling = price_ceiling(value, friction, budget)
            reason = (
                f'Assumed incremental benefit {currency} {value:,.2f}, friction {currency} {friction:,.2f}, '
                f'and approved budget {currency} {budget:,.2f} per {unit}. The remaining value and budget '
                'determine the price decisions.'
            )
            alternative = f'Up to {price_label(ceiling, currency, unit)} on the same terms' if ceiling else 'Keep the current alternative'
            roster.append(dict(
                id=f'S{len(roster)+1:04d}', role=cohort['role'], situation=situation,
                answers=verdicts(prices, ceiling), reason=reason, alternative=alternative, **feedback,
            ))
            for level in LEVELS:
                limit = price_ceiling(value * level, friction, budget)
                for index, price in enumerate(prices):
                    sensitivity[level][index] += price <= limit
    return roster, sensitivity


def validate(brief):
    string_fields(brief, ('title', 'brief', 'market', 'decision', 'currency', 'billing_unit', 'method_notes'), 'Brief')
    prices = brief.get('prices')
    require(isinstance(prices, list) and all(number(price) and price > 0 for price in prices),
            'prices must be a list of positive amounts, or an empty list for qualitative feedback.')
    require(prices == sorted(set(prices)), 'prices must be unique and ascending.')
    require(all(round(price, 2) == price for price in prices), 'Use prices with up to two decimal places.')
    require(strings(brief.get('assumptions')), 'List the assumptions as nonempty strings.')
    expected = brief.get('expected_profiles')
    require(positive_int(expected), 'expected_profiles must be a positive integer.')
    debate = brief.get('debate')
    string_fields(debate, ('disagreement',), 'Debate')
    roles = debate.get('roles')
    require(isinstance(roles, list) and len(roles) >= 2, 'A debate needs two or more reviewers or roleplayed perspectives.')
    for role in roles:
        string_fields(role, ('origin', 'role', 'opening', 'rebuttal', 'vote', 'change_mind'), 'Debate role')
        require(role['origin'] in ('live_subagent', 'roleplay'), 'Reviewer origin must be live_subagent or roleplay.')
    require(len({role['role'].strip().casefold() for role in roles}) == len(roles), 'Use distinct debate roles.')

    require(isinstance(brief.get('evidence'), list), 'evidence must be a list. An empty list is valid.')
    for entry in brief['evidence']:
        string_fields(entry, ('kind', 'label', 'finding'), 'Evidence')
        require(entry['kind'] in ('supplied', 'verified', 'observed'), 'Choose supplied, verified, or observed for each evidence item.')
        url = entry.get('url')
        if entry['kind'] == 'verified' or url is not None:
            require(text(url), 'Verified evidence requires a source URL.')
            source_url(url)
    require(isinstance(brief.get('tests'), list) and brief['tests'], 'Provide at least one real test.')
    for test in brief['tests']:
        string_fields(test, ('title', 'method', 'advance', 'stop'), 'Test')

    validate_competition_and_ratings(brief)
    require(('profiles' in brief) != ('simulation' in brief), 'Use exactly one of profiles or simulation.')
    if 'simulation' in brief:
        require(prices, 'Use authored profiles for qualitative feedback without paid prices.')
        return run_model(brief['simulation'], prices, brief['currency'], brief['billing_unit'], expected)
    roster = brief['profiles']
    require(isinstance(roster, list) and len(roster) == expected, 'Profile count does not match expected_profiles.')
    signatures = set()
    ids = set()
    for profile in roster:
        string_fields(profile, PROFILE, 'Profile')
        answers = profile.get('answers')
        require(isinstance(answers, list) and len(answers) == len(prices) and all(vote in VOTES for vote in answers),
                f'{profile["id"]} must have one yes, conditional, or no for each price.')
        key = profile['id'].strip().casefold()
        require(key not in ids, f'Duplicate profile ID {profile["id"]!r}.')
        ids.add(key)
        signature = tuple(profile[field].strip().casefold() for field in ('role', 'situation', 'reason', 'alternative', *FEEDBACK)) + tuple(answers)
        require(signature not in signatures, f'Duplicate scenario and responses in {profile["id"]!r}.')
        signatures.add(signature)
    return roster, None


DARK = colors.HexColor('#19352E')
MUTED = colors.HexColor('#48605A')
ACCENT = colors.HexColor('#0B6A58')
PALE = colors.HexColor('#EDF5F1')


class ReportDocument(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == 'heading':
            title = flowable.getPlainText()
            self.canv.bookmarkPage(title)
            self.canv.addOutlineEntry(title, title)


def render(brief, profiles, sensitivity):
    fonts = Path(reportlab.__file__).parent / 'fonts'
    pdfmetrics.registerFont(TTFont('Report', str(fonts / 'Vera.ttf')))
    pdfmetrics.registerFont(TTFont('ReportBold', str(fonts / 'VeraBd.ttf')))
    pdfmetrics.registerFontFamily('Report', normal='Report', bold='ReportBold')
    styles = {
        'body': ParagraphStyle('body', fontName='Report', fontSize=9.8, leading=14, spaceAfter=7, textColor=DARK),
        'title': ParagraphStyle('title', fontName='ReportBold', fontSize=29, leading=35, spaceAfter=13, textColor=DARK),
        'heading': ParagraphStyle('heading', fontName='ReportBold', fontSize=15, leading=20, spaceBefore=12,
                                  spaceAfter=7, keepWithNext=True, textColor=DARK),
        'tag': ParagraphStyle('tag', fontName='ReportBold', fontSize=8.3, leading=11.5, spaceAfter=6, textColor=ACCENT),
        'record': ParagraphStyle('record', fontName='ReportBold', fontSize=8.6, leading=11, spaceAfter=2, textColor=ACCENT),
        'small': ParagraphStyle('small', fontName='Report', fontSize=8, leading=11.3, spaceAfter=3, textColor=MUTED),
    }
    story = []

    def line(value, style='body', inline=False):
        return Paragraph(value if inline else escape(value), styles[style])

    def add(value, style='body'):
        story.append(line(value, style))

    def labeled(label, value, style='body'):
        return line(f'<b>{escape(label)}</b> {escape(value)}', style, inline=True)

    def detail(fields):
        parts = [f'<b>{escape(label)}</b> {escape(value)}' for label, value in fields]
        return line(' | '.join(parts), 'small', inline=True)

    def source_link(label, url):
        return line(f'<link href={quoteattr(url)} color="#0B6A58">{escape(label)}</link>', 'small', inline=True)

    def table(headers, rows, widths):
        entries = [[line(str(cell), 'tag') for cell in headers]]
        entries.extend([[line(str(cell), 'small') for cell in row] for row in rows])
        return Table(entries, colWidths=widths, repeatRows=1, hAlign='LEFT', style=TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PALE),
            ('LINEBELOW', (0, 0), (-1, 0), 0.7, ACCENT),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))

    add('STARTUP VALIDATION BRIEF', 'tag')
    add(brief['title'], 'title')
    story.append(labeled('Verdict.', brief['decision']))
    story.append(labeled('Offer and alternative.', brief['brief']))
    story.append(labeled('Market and buyer.', brief['market']))
    debate = brief['debate']
    live = sum(role['origin'] == 'live_subagent' for role in debate['roles'])
    method = 'seeded rules model' if sensitivity is not None else 'individually authored fiction'
    add(f'{live} live subagents. {len(profiles):,} SIMULATED profiles from {method}. '
        'Hypothetical decisions do not estimate customer demand or price conversion.', 'tag')

    add('Debate and rebuttals', 'heading')
    for role in debate['roles']:
        origin = 'LIVE AI SUBAGENT' if role['origin'] == 'live_subagent' else 'SIMULATED ROLEPLAY'
        story.append(KeepTogether([
            line(f'{role["role"]} | {origin}', 'tag'), labeled('Opening.', role['opening']), labeled('Rebuttal.', role['rebuttal']),
            labeled('Vote.', role['vote']), labeled('Would change their view.', role['change_mind']),
        ]))
    story.append(labeled('Main disagreement.', debate['disagreement']))

    add('Evidence and assumptions', 'heading')
    if not brief['evidence']:
        add('No sourced, supplied, or observed evidence was included in this run.')
    for entry in brief['evidence']:
        heading = f'{entry["kind"].upper()} | {entry["label"]}'
        story.append(labeled(heading, entry['finding']))
        if entry.get('url'):
            story.append(source_link('Open source', entry['url']))
    for assumption in brief['assumptions']:
        story.append(labeled('ASSUMPTION', assumption))

    if 'competition' in brief:
        competition = brief['competition']
        add('Competitors and alternatives', 'heading')
        add(f'Research date {competition["checked_on"]}', 'tag')
        add(competition['scope'])
        for entry in competition['alternatives']:
            story.append(KeepTogether([
                line(f'{entry["name"]} | {entry["status"]}', 'tag'),
                labeled('How it works.', entry['workflow']),
                labeled('Business model.', entry['business_model']),
                labeled('Strength.', entry['strength']),
                labeled('Gap.', entry['gap']),
                *(source_link(f'Source {i}', url) for i, url in enumerate(entry['sources'], 1)),
            ]))
        story.append(labeled('Where the startup stands.', competition['position']))
        story.append(labeled('How to improve and measure it.', competition['improvement']))

    add('SIMULATED pricing and buyer feedback', 'heading')
    add(brief['method_notes'])
    labels = [price_label(price, brief['currency'], brief['billing_unit']) for price in brief['prices']]
    rows = []
    for i, label in enumerate(labels):
        counts = Counter(profile['answers'][i] for profile in profiles)
        rows.append([label, *(counts[vote] for vote in VOTES)])
    if rows:
        story.append(table(('Price', 'Yes', 'Conditional', 'No'), rows, (244, 85, 85, 86)))
    else:
        add('This run uses qualitative pricing feedback.')
    if sensitivity is not None:
        add('SIMULATED sensitivity', 'heading')
        add(f'Seed {brief["simulation"]["seed"]}. Rows count modeled yes decisions as assumed incremental '
            'benefit changes. Friction and budget stay fixed. A ceiling is the lower of approved budget and '
            'positive incremental benefit after friction. The model uses uniform draws within the specified ranges.')
        rows = [[label, *(sensitivity[level][index] for level in LEVELS)] for index, label in enumerate(labels)]
        story.append(table(('Price', '0.75x value', '1.00x value', '1.25x value'), rows, (244, 85, 85, 86)))
        for cohort in brief['simulation']['cohorts']:
            values = ', '.join(f'{field} {cohort[field + "_range"][0]}-{cohort[field + "_range"][1]}' for field in ('value', 'friction', 'budget'))
            add(f'{cohort["role"]} ({cohort["count"]:,}) | {values}', 'small')
    for key in (*FEEDBACK, 'alternative'):
        label = 'Counteroffer or condition' if key == 'alternative' else key.capitalize()
        most_common = Counter(profile[key] for profile in profiles).most_common(3)
        choices = ' | '.join(f'{choice} ({count:,})' for choice, count in most_common)
        story.append(labeled(label + '.', choices, 'small'))

    add('First real test', 'heading')
    for test in brief['tests']:
        story.append(KeepTogether([
            line(test['title'], 'tag'), line(test['method']),
            labeled('Advance if.', test['advance']), labeled('Stop or change if.', test['stop']),
        ]))

    story.append(PageBreak())
    add('SIMULATED buyer profile appendix', 'heading')
    add(f'All {len(profiles):,} fictional records. Each price refers to the same offer and billing terms.'
        if labels else f'All {len(profiles):,} fictional records with qualitative pricing feedback.')
    for profile in profiles:
        terms = f'{brief["currency"]} / {brief["billing_unit"]}'
        votes = [f'{amount(price)} {vote.upper()}' for price, vote in zip(brief['prices'], profile['answers'])]
        pricing = [(f'Prices ({terms}).', ', '.join(votes))] if votes else []
        pricing.append(('Counteroffer or condition.', profile['alternative']))
        story.append(KeepTogether([
            line(f'SIMULATED | {profile["id"]} | {profile["role"]}', 'record'),
            line(profile['situation'], 'small'),
            detail(pricing),
            labeled('Reason.', profile['reason'], 'small'),
            detail([(key.capitalize() + '.', profile[key]) for key in FEEDBACK]),
            Spacer(1, 6),
        ]))

    if 'ratings' in brief:
        story.append(PageBreak())
        add('Startup scorecard', 'heading')
        add('Ratings are evidence-informed judgments. On marketing difficulty, 10 is hardest. '
            'On the other categories, 10 is strongest. Success potential is assessed against the next milestone.')
        rows = [
            [rating['category'], f'{rating["score"]}/10', rating['confidence'].capitalize(), rating['rationale']]
            for rating in brief['ratings']
        ]
        scorecard = table(('Category', 'Rating', 'Confidence', 'Rationale'), rows, (118, 52, 66, 264))
        scorecard.splitInRow = 1
        story.append(scorecard)

    def footer(canvas, doc):
        width, _ = letter
        canvas.setStrokeColor(PALE)
        canvas.line(50, 39, width-50, 39)
        canvas.setFont('Report', 7.3)
        canvas.setFillColor(MUTED)
        canvas.drawString(50, 26, 'STARTUP VALIDATION  /  PROFILE AND PRICING RESPONSES ARE SIMULATED')
        canvas.drawRightString(width-50, 26, str(doc.page))

    data = BytesIO()
    document = ReportDocument(data, pagesize=letter, leftMargin=50, rightMargin=50, topMargin=47, bottomMargin=52,
                              title=brief['title'], author='Startup Validation')
    document.build(story, onFirstPage=footer, onLaterPages=footer)
    return data.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('brief', type=Path)
    parser.add_argument('pdf', type=Path)
    args = parser.parse_args()
    try:
        require(args.pdf.suffix.lower() == '.pdf', 'Destination must have a .pdf extension.')
        brief = json.loads(args.brief.read_text(encoding='utf-8-sig'))
        profiles, sensitivity = validate(brief)
        args.pdf.write_bytes(render(brief, profiles, sensitivity))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f'Wrote {args.pdf} with {len(profiles):,} SIMULATED profiles.')


if __name__ == '__main__':
    main()
