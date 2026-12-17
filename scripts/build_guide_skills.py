#!/usr/bin/env python3
"""Build one skill per Ticket Fairy guide family from the guide catalogue.

The guide entries live in the Ticket Fairy platform repository under
resources/guides/entries. Export the published ones to JSON from that
repository's root with the script beside this one. It removes the dashboard
label keys, as the published guides do:

    php ../agent-skills/scripts/export_guides.php --with-skill-families > guides.json

Then run, from this repository's root, with a checkout of the ticketfairy CLI
(https://github.com/theticketfairy/ticketfairy-cli) to read which MCP tools make changes:

    python3 scripts/build_guide_skills.py guides.json ../ticketfairy-cli

Each skill lists the guides of its family, what an agent can do for each one,
and the command-line and MCP routes the guide names. The steps themselves stay
in the guides: an agent reads them live with the guides MCP server, so a skill
never carries a stale copy.
"""

import copy
import json
import re
import sys
from pathlib import Path

GUIDES_URL = 'https://www.ticketfairy.com/guides/'

# family -> (skill name, title, description, what the area covers)
FAMILIES = {
    'event-setup': (
        'set-up-event-tickets',
        'Set up event tickets',
        'Set up a Ticket Fairy event: ticket types, release tiers, sessions, seating, add-ons, resale and '
        'transfer rules. Use when an organiser wants to create or change what their event sells.',
        'ticket types, release tiers, multi-day and timed entry, seating, resale and transfer rules',
    ),
    'checkout-and-orders': (
        'manage-orders-and-refunds',
        'Manage orders and refunds',
        'Find and manage Ticket Fairy orders: checkout questions, order approval, refunds, transfers, '
        'waiting lists and buyer support. Use when an organiser asks about an order, a refund or the checkout.',
        'checkout questions, order approval, refunds, transfers, waiting lists and buyer support',
    ),
    'pricing-and-promotions': (
        'run-promotions-and-discounts',
        'Run promotions and discounts',
        'Create Ticket Fairy promo codes, group discounts and promoter links. Use when an organiser wants '
        'to give some buyers a better price.',
        'promo codes, group discounts and promoter links',
    ),
    'referral-marketing-ticketing': (
        'grow-sales-with-referrals',
        'Grow sales with referrals',
        'Set up Ticket Fairy referral rewards and see who brought in each sale. Use when an organiser '
        'wants buyers to bring their friends.',
        'referral rewards for buyers who bring friends, and who brought in each sale',
    ),
    'invitations-and-guests': (
        'manage-invitations-and-guest-lists',
        'Manage invitations and guest lists',
        'Send Ticket Fairy invitations and guest tickets, and manage partner allocations and group '
        'bookings. Use when an organiser wants to give people tickets without a normal purchase.',
        'invitations, guest tickets, partner allocations and group bookings',
    ),
    'add-ons-and-extras': (
        'sell-passes-and-extras',
        'Sell passes and extras',
        'Sell Ticket Fairy extras beyond a single event ticket, such as one pass that covers several '
        'of your events. Use when an organiser wants to sell a pass or another extra.',
        'passes and other extras beyond a single event ticket',
    ),
    'marketing-and-messaging': (
        'email-and-market-to-buyers',
        'Email and market to buyers',
        'Send Ticket Fairy emails and SMS to buyers, design emails, and build event websites and landing '
        'pages. Use when an organiser wants to reach their buyers or promote an event.',
        'messages to buyers, email design, event websites and landing pages',
    ),
    'advertising-pixels': (
        'track-advertising-campaigns',
        'Track advertising campaigns',
        'Connect advertising pixels and conversion tracking to Ticket Fairy and see which campaigns sold '
        'tickets. Use when an organiser runs paid ads for an event.',
        'advertising pixels, conversion tracking and which campaigns sold tickets',
    ),
    'integrations': (
        'connect-ticketfairy-integrations',
        'Connect integrations',
        'Connect Ticket Fairy to Mailchimp, Zapier and other tools an organiser already uses. Use when an '
        'organiser wants their ticket data in another tool.',
        'Mailchimp, Zapier and the other tools an organiser already uses',
    ),
    'payments-and-payouts': (
        'get-paid-for-ticket-sales',
        'Get paid for ticket sales',
        'Set up Ticket Fairy payment accounts, choose who pays the fees, pick currencies and follow '
        'payouts. Use when an organiser asks how and when they get their money.',
        'payment accounts, who pays the fees, currencies and payouts',
    ),
    'vault-and-capital': (
        'use-vault-and-capital',
        'Use Vault and Capital',
        'Use the Ticket Fairy Vault account, cards, transfers and invoices, and Capital working capital. '
        'Use when an organiser asks about their Vault balance, cards, transfers or funding.',
        'the Vault account, cards, transfers, invoices and working capital',
    ),
    'memberships': (
        'run-fan-memberships',
        'Run fan memberships',
        'Sell Ticket Fairy memberships: monthly and yearly tiers, perks, member entry with a membership card, '
        'offers, free trials, gifts, member referrals and member care. Use when an organiser wants recurring income from their fans.',
        'tiers and perks, membership card entry, offers, trials and gifts, member referrals and looking after members',
    ),
    'door-and-checkin': (
        'run-door-check-in',
        'Run door check-in',
        'Run Ticket Fairy check-in at the door: scanning, entry rules, live check-in reports and '
        'wristbands. Use when an organiser prepares or runs entry to an event.',
        'scanning, entry rules, live check-in reports and wristbands',
    ),
    'venues': (
        'manage-venue-pages',
        'Manage venue pages',
        'Claim a Ticket Fairy venue page and keep its details current. Use when a venue team wants to '
        'control what people read about their venue.',
        'venue pages: claiming one and keeping its details current',
    ),
    'team-and-brands': (
        'manage-brand-and-team',
        'Manage the brand and team',
        'Manage a Ticket Fairy brand kit, team roles, several brands, collectives and account security. '
        'Use when an organiser wants to add people, change roles or organise brands.',
        'brand kit, team roles, several brands, collectives and account security',
    ),
    'reports-and-analytics': (
        'read-event-reports',
        'Read event reports',
        'Read Ticket Fairy event reports: sales, page views, buyers and what each figure counts. Use when '
        'an organiser asks how an event is selling or what a report means.',
        'the dashboard reports, what each one counts and how to use the figures',
    ),
    'fai-and-intelligence': (
        'work-with-fai',
        'Work with Fai',
        'Use Fai, the assistant inside the Ticket Fairy dashboard, for questions, the inbox and the buyer '
        'concierge. Use when an organiser wants Fai to do work for them.',
        'Fai in the dashboard, inbox handling and the buyer concierge',
    ),
    'event-os': (
        'run-event-production',
        'Run event production',
        'Run event production in Ticket Fairy Event Management: budgets, schedules, artists, crew, '
        'sponsors, traders, volunteers and compliance. Use when an organiser plans or runs the show itself.',
        'budgets, schedules, artists, crew, sponsors, traders, volunteers and compliance',
    ),
    'developers': (
        'build-with-the-ticketfairy-api',
        'Build with the Ticket Fairy API',
        'Use Ticket Fairy access tokens, API keys and webhooks, and sell from your own app. Use when a '
        'developer integrates with Ticket Fairy.',
        'access tokens, API keys, webhooks and selling from your own app',
    ),
    'workflows': (
        'run-event-workflows',
        'Run event workflows',
        'Follow Ticket Fairy start-to-finish workflows: on-sale day, repeating last year\'s event, and '
        'changing plans. Use when an organiser faces one of these moments.',
        'on-sale day, repeating last year\'s event, and changing plans',
    ),
    'playbooks': (
        'follow-event-type-playbooks',
        'Follow event-type playbooks',
        'Follow the Ticket Fairy order of work for festivals, club nights, tours, conferences and other '
        'event types. Use when an organiser plans a whole event of one type.',
        'the order of work for festivals, club nights, tours, conferences and more',
    ),
    'answers': (
        'solve-ticketing-problems',
        'Solve ticketing problems',
        'Solve common event ticketing problems with Ticket Fairy: queues, no-shows, reports, marketing and '
        'access. Use when an organiser describes a problem rather than a feature.',
        'queues, no-shows, reports, marketing and access',
    ),
}

HOW_TO_WORK = """## How to work

1. **Find the guide.** Pick the guide below that matches the task. If none fits, search all guides:
   connect an MCP client to `https://www.ticketfairy.com/docs/mcp` (Streamable HTTP, no account or
   key) and call `search_guides` with the task in plain words.
2. **Read it before you act.** Call `get_guide` with the guide's slug. It returns who the guide is
   for, what to have ready, every step and the common questions. Follow those steps; do not guess
   the dashboard from memory.
3. **Do the work, or hand it over.** Each guide below says what an agent can do:
   - **Command line.** With the organiser's permission, install the official CLI
     (`npm install -g ticketfairy`) and sign in with `ticketfairy login`, or use a Personal Access
     Token that the organiser stores in `TICKET_FAIRY_API_KEY`. Then check the account and pick the
     brand: `ticketfairy auth status`, `ticketfairy brand list` and
     `ticketfairy brand use <BRAND_ID>`. Add `--output json --non-interactive` to every command
     you run that does not already choose its own mode, such as `--output csv` or `--interactive`;
     the commands below leave them out to stay short.
   - **MCP.** `ticketfairy mcp --read-only` starts the CLI's MCP server with read tools. Drop
     `--read-only` only when the organiser wants you to make changes.
   - **Fai.** Fai is the assistant inside the organiser's dashboard. When a task is not on the
     command line, give the organiser the suggested prompt to paste into Fai.
   - **Dashboard.** Otherwise, send the organiser the guide link and walk them through it.
4. **Keep secrets out of the chat.** The organiser enters passwords, API keys and emailed
   verification or refund authorisation codes in the Ticket Fairy field that asks for them or
   in their own terminal. Keep API keys, access tokens, refresh tokens and other secrets out of model-visible tool output.
   A client runtime can handle claim-issued credentials outside model-visible tool output and
   attach them to authorised requests. If the claim runtime is unavailable, use the CLI or Personal Access Token
   method when it keeps credentials outside model-visible output. If no safe credential path is available,
   use the organiser’s dashboard instead.
5. **Keep actions within the organiser's approval.** Use their explicit approval for this exact
   action, or show what you will create, change, send, refund or cancel and wait for their yes.
   Installing a skill or asking for a draft does not authorise sending messages. Use only the
   approved brand, event and recipients, and only what the person's team role allows.
6. **Organiser access does not authorise ticket payments.** Use a separate supported checkout or
   the buyer's browser. Before payment, the buyer explicitly approves the exact tickets, quantity,
   seller, final total and currency. Reuse approval only for the same buyer and pending checkout
   when those terms match; ask again when a material term changes. Obtain new approval for a separate purchase,
   even when its terms match. Bank, tax and payout details stay in the organiser's own browser.
7. **Recover the original result after an uncertain change.** Read the original order or operation
   before retrying. Reuse its idempotency key when the documented operation supports one. Never
   repeat an uncertain refund, transfer, message send or ticket grant as a fresh operation.
"""


# These guide examples include sample prices or omit the specific follow-up task.
# Adapt only these known examples; newer authored prompts pass through unchanged.
MEMBERSHIP_EXAMPLE_PROMPTS = frozenset({'Change the <TIER NAME> tier of <BRAND NAME> memberships as I describe, show me the tier with the '
           'change, and ask me before you save it: <THE CHANGE>',
           'Create a founder offer for <BRAND NAME> with 20% off the Inner Circle tier for as long as '
           'members stay, for the first 100 members, and show it to me before you save it',
           'Find the member <MEMBER EMAIL> in <BRAND NAME> memberships and show me their tier, status, next '
           'payment and the events they came to',
           'For the member <MEMBER EMAIL> in <BRAND NAME> memberships, show me their membership and the '
           'change you would make, then ask me before you make it',
           'Give the Inner Circle tier of <BRAND NAME> free entry to every event, two visits a month and one '
           'guest per visit, and show me the change before you save it',
           'Give the Inner Circle tier of <BRAND NAME> memberships early entry 30 minutes before doors open '
           'and one free drink at every event, and show me the tier before you save it',
           'Make the <TICKET TYPE NAME> ticket type on <EVENT NAME> members-only for the <TIER NAME> tier of '
           '<BRAND NAME> memberships, and show me the change before you save it',
           'Set up memberships for <BRAND NAME> with a Supporter tier at 5 a month and an Inner Circle tier '
           'at 15 a month or 150 a year with free entry to every event, and show me both tiers before you '
           'save them',
           "Switch on the members' early access email for every event of <BRAND NAME>, 24 hours before sales "
           'open, and show me the message and when it goes out before you switch it on',
           'Turn on member referrals for <BRAND NAME> with one free month for each friend who joins and '
           'pays, and show me the settings before you save them'})

REFUND_GUIDANCE = (
    "Before a refund, verify the actual associated event and that it explicitly enables that kind "
    "of refund. If the association or relevant setting is off or unknown, stop; never substitute another "
    "event. For a dashboard order refund, use Fai `get_event_details` or organiser MCP `get_event` "
    "to check `flagAllowDashboardRefunds` is explicitly true before requesting a code and again "
    "immediately before issuing a refund. Buyer self-service uses `flagAllowCustomerRefund`; "
    "`flagAllowCustomerRefundBeforePostponed` controls the pre-postponement option; neither setting substitutes for dashboard permission "
    "or establishes permission for Freefund deposit refunds. "
    "Other refund types require their own applicable event permission and eligibility checks. "
    "Do not enable refunds merely to process a refund, even if a guide suggests it; change a "
    "setting only when the organiser separately requests and authorises it."
)


def how_to_work(family):
    if family not in ('memberships', 'checkout-and-orders', 'event-setup', 'workflows'):
        return HOW_TO_WORK
    guidance = HOW_TO_WORK + "\n" + REFUND_GUIDANCE + "\n"
    if family == 'memberships':
        guidance += (
            "\nWhen suggesting a Fai prompt, replace placeholders with the organiser's actual request, "
            "supplied details and existing approval or draft-only scope. Omit optional details they "
            "did not supply and ask only for required missing details. Never invent terms or paste "
            "a placeholder as a completed request.\n"
            "\nIf the organiser MCP is connected, inspect its live tool list and use the tools available "
            "for the task when the organiser's access and approval allow.\n"
        )
    return guidance


def bullet_list(items):
    return '\n'.join(f'- {item}' for item in items)


def corrected_guide(guide):
    """Keep examples consistent with refund availability and private code entry."""
    guide = copy.deepcopy(guide)
    slug = guide.get('slug')
    paths = guide.get('agent_paths') or {}
    if slug == 'cancel-an-event':
        guide['summary'] = (
            'If cancelling would initiate a refund, verify the relevant event permission first; '
            'do not cancel if that permission is disabled or unknown. If the refund effect cannot be established, '
            'do not cancel. When cancellation will not initiate a refund, '
            'the authorised cancellation can proceed. Tell ticket holders and check each order before promising a refund.'
        )
        paths['fai_prompt'] = (
            'Open Event Details for <EVENT NAME>, tell me how many orders it has, and draft an email '
            'telling ticket holders it is cancelled. Do not promise a refund before it is confirmed.'
        )
    if slug == 'change-or-call-off-an-event':
        guide['summary'] += (
            ' If cancelling or postponing would initiate a refund, verify the relevant event permission first; '
            'do not make that change if the permission is disabled or unknown. If the refund effect cannot be established, '
            'do not make the change. When the change will not initiate a refund, it can proceed with the required approval.'
        )
    if slug == 'password-protect-your-event':
        paths['summary'] = (
            'Fai can open the event settings. Add or replace passwords yourself in the dashboard, test a '
            'replacement before removing the old one, and turn protection on only after a password is saved. '
            'Never share a password with an assistant.'
        )
        paths['fai_prompt'] = (
            'Open the password settings for <EVENT NAME> so I can enter passwords privately in the dashboard. '
            'Do not ask me to share them in chat.'
        )
    if slug == 'protect-hide-and-redirect-pages-on-your-event-website':
        paths['summary'] = (
            'Enter or change page passwords yourself in the website dashboard. Fai can open the page, hide it '
            'from search engines, remove a password after approval, set the unknown-address page and manage redirects.'
        )
        paths['fai_prompt'] = (
            'Open the Crew briefing page on my <WEBSITE NAME> website so I can enter its password privately. '
            'Help me hide it from search engines; do not ask me to share the password in chat.'
        )
    if slug == 'refund-an-order':
        paths['summary'] = (
            'Fai can find the order, show the buyer and amount, and request a refund authorisation code '
            'when the associated event explicitly enables dashboard refunds. The organiser enters the code privately in the '
            'Ticket Fairy dashboard or their own terminal. The organiser must ask Fai, use organiser MCP, or run '
            '`ticketfairy event get <EVENT_ID>` to recheck the order’s actual event and that '
            '`flagAllowDashboardRefunds` is explicitly true immediately before '
            'entering the code. If the event or setting is off or unknown, stop. '
            'MCP exposes refund tools, but an external assistant must not receive the code, including in a tool call.'
        )
        paths['fai_prompt'] = (
            'Find order <ORDER NUMBER> on <EVENT NAME>, show me the buyer, tickets and amount, and '
            'request the refund authorisation code. I will enter the code privately in the Ticket Fairy '
            'dashboard or my own terminal; do not ask me to share it with an external assistant.'
        )
        for command in (paths.get('cli') or {}).get('commands') or []:
            if '--code <CODE>' in command.get('run', ''):
                command['does'] = ('Immediately before this command, the organiser must ask Fai, use organiser MCP, '
                                   'or run `ticketfairy event get <EVENT_ID>` to recheck the actual event and '
                                   'that `flagAllowDashboardRefunds` is explicitly true; '
                                   'if either is off or unknown, stop. Only the organiser runs this in their own '
                                   'terminal and enters the code privately; do not run it through an assistant tool')
    for follow_up in guide.get('follow_ups') or []:
        follow_paths = follow_up.get('agent_paths') or {}
        if slug == 'find-your-way-around-the-dashboard-home' and follow_up.get('heading') == 'Accept or decline an invitation':
            follow_paths['summary'] = (
                'Fai can list your invitations. Open the invitation in the dashboard and enter the emailed '
                'verification code yourself to accept or decline it; do not share the code with an assistant.'
            )
        if slug == 'password-protect-your-event' and follow_up.get('heading') == 'Replace a shared password':
            follow_paths['summary'] = (
                'Open the event password settings and replace the password yourself in the dashboard. '
                'Test the new password before removing the old one; do not share either with an assistant.'
            )
            follow_paths['fai_prompt'] = (
                'Open the password settings for <EVENT NAME> so I can add and test a replacement privately. '
                'Do not ask for either password in chat or remove the old one before I test the replacement.'
            )
        if slug == 'password-protect-your-event' and follow_up.get('heading') == 'Review sales made with each password':
            follow_paths['summary'] = (
                'Open Sales by Password in the dashboard so the organiser can review the report privately. '
                'Do not disclose password values to an assistant.'
            )
            follow_paths['fai_prompt'] = (
                'Open Sales by Password for <EVENT NAME> so I can review it privately. '
                'Do not show password values in chat.'
            )
        if slug == 'protect-hide-and-redirect-pages-on-your-event-website' and follow_up.get('heading') == 'Change or remove a page password':
            follow_paths['summary'] = (
                'Change a page password yourself in the website dashboard. Fai can remove it after your approval '
                'without receiving the password.'
            )
        if slug == 'let-buyers-refund-themselves' and follow_up.get('heading') == "Refund on a buyer's behalf":
            follow_paths['summary'] = (
                'Fai can find an order and request a refund code when its associated event explicitly enables dashboard refunds. '
                'The organiser enters the code privately in the Ticket Fairy dashboard or their own terminal; '
                'do not share it with an external assistant.'
            )
            follow_paths['fai_prompt'] = (
                'Find order <ORDER NUMBER> on <EVENT NAME> for <REASON>, show me the amount, and request '
                'the refund code. I will enter the code privately in the Ticket Fairy dashboard or my own '
                'terminal; do not ask me to share it with an external assistant.'
            )
        if slug == 'change-or-call-off-an-event' and follow_up.get('heading') == 'Let buyers refund themselves instead':
            follow_paths['summary'] = (
                'Fai can open the event to check its `flagAllowCustomerRefund` self-service setting. The Orders page shows '
                'how many buyers used it. Change the setting only on a separate organiser request and approval.'
            )
            follow_paths['fai_prompt'] = (
                'Open <EVENT NAME> and show its `flagAllowCustomerRefund` self-service setting. Do not change the setting '
                'unless I separately request and approve it.'
            )
    return guide


def guide_section(guide, write_tools):
    guide = corrected_guide(guide)
    paths = guide.get('agent_paths') or {}
    summary = guide['summary']
    if guide.get('slug') == 'look-after-your-members':
        summary = summary.replace('refund a payment', 'refund a payment only when its associated event is verified and explicitly enables that refund')
    lines = [
        f"### {guide['title']}",
        '',
        f"Slug `{guide['slug']}`. Guide: {GUIDES_URL}{guide['slug']}",
        '',
        summary,
    ]
    if guide.get('audience'):
        lines += ['', f"For: {guide['audience']}."]
    if paths.get('summary'):
        summary = paths['summary']
        if guide.get('slug') == 'look-after-your-members':
            summary = summary.replace('end, pause or refund a membership',
                                      'end or pause a membership, refund it only when its associated event is verified and explicitly enables that refund')
        if guide.get('slug') == 'refund-an-order':
            summary += (' Before requesting a refund code through any route, verify the order’s associated event and '
                        'that its `flagAllowDashboardRefunds` is explicitly true; if false or unverifiable, do not request a code.')
        lines += ['', f"What an agent can do: {summary}"]
    else:
        lines += ['', 'What an agent can do: no agent route is recorded for this guide. Send the organiser '
                  'the guide link and walk them through the steps in the dashboard.']
    lines += route_lines(paths, write_tools, guide, guide['title'])
    # A follow-up is a task after the main steps, such as switching a promotion off.
    for follow_up in guide.get('follow_ups') or []:
        follow_up_paths = follow_up.get('agent_paths') or {}
        if not follow_up.get('heading') or not follow_up_paths.get('summary'):
            continue
        follow_up_summary = follow_up_paths['summary']
        if follow_up['heading'] in ('Refund a payment', "Refund on a buyer's behalf"):
            follow_up_summary += ' Verify the actual associated event explicitly enables that kind of refund; stop if the association or permission is off or unknown.'
        if guide.get('slug') == 'refund-an-order' and follow_up['heading'] == 'Resend or cancel a code you have not used':
            follow_up_summary += (
                ' Before requesting or resending a code, verify the order’s associated event and that its '
                '`flagAllowDashboardRefunds` is explicitly true; if false or unverifiable, do not request or resend it. '
                'Revoking a code remains available '
                'when refunds are disabled or the setting cannot be verified. If the request is unclear, '
                'ask whether to resend or revoke before choosing a prompt.'
            )
        lines += ['', f"#### Then: {follow_up['heading']}", '', f"What an agent can do: {follow_up_summary}"]
        lines += route_lines(follow_up_paths, write_tools, guide, follow_up['heading'])
    return '\n'.join(lines)


def route_lines(paths, write_tools, guide, task_title):
    """The command-line commands, CLI MCP tools and Fai prompt an agent path records."""
    lines = []
    commands = (paths.get('cli') or {}).get('commands') or []
    if commands:
        lines += ['', 'Command line:', '']
        if any('ticketfairy auth tokens create' in command.get('run', '') or
               'ticketfairy auth tokens rotate' in command.get('run', '') for command in commands):
            lines += ['The organiser runs token creation or rotation in their own terminal; its secret output must not reach an assistant or tool call.', '']
        lines += [f"- {command['does'].rstrip('.')}: `{command['run']}`" for command in commands]
    tools = paths.get('mcp_tools') or []
    reads = [tool for tool in tools if tool not in write_tools]
    writes = [tool for tool in tools if tool in write_tools]
    if reads:
        lines += ['', 'CLI MCP tools that read: ' + ', '.join(f'`{tool}`' for tool in reads) + '.']
    if writes:
        lines += ['', 'CLI MCP tools that make changes (not available with `--read-only`): '
                  + ', '.join(f'`{tool}`' for tool in writes) + '.']
    if paths.get('fai_prompt') and guide.get('slug') == 'refund-an-order' and (
            task_title == 'Resend or cancel a code you have not used'):
        lines += [
            '',
            'Prompt for Fai to resend: "For order <ORDER NUMBER>, verify its actual event and that its '
            '`flagAllowDashboardRefunds` is explicitly true. If it is, resend the refund authorisation code. If false '
            'or the setting cannot be verified, do not request or resend a code or change the setting. '
            'Do not revoke the code."',
            '',
            'Prompt for Fai to revoke: "Revoke the refund authorisation code for order <ORDER NUMBER> on '
            '<EVENT NAME>. Do not request or resend a code."',
        ]
    elif paths.get('fai_prompt'):
        prompt = paths['fai_prompt']
        if guide.get('family') == 'memberships' and prompt in MEMBERSHIP_EXAMPLE_PROMPTS:
            prompt = (f"For <BRAND NAME> memberships, help me with this task: {task_title}. "
                      "My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. "
                      "Respect the approval or draft-only scope I already gave; ask only for required "
                      "details I have not provided.")
        if guide.get('family') == 'memberships':
            prompt = (
                'If the request includes a refund, verify its actual associated event explicitly enables that kind '
                'of refund. If the association or permission is off or unknown, do not request a refund code or refund '
                'or choose another event. Do not change the setting merely to process a refund. '
                'Check again immediately before issuing any refund; if disabled or unknown, do not refund. '
                'Other authorised actions may proceed. ' + prompt
            )
        elif (guide.get('slug') == 'refund-an-order' and task_title == guide.get('title')) or (
                guide.get('slug') == 'let-buyers-refund-themselves' and task_title == "Refund on a buyer's behalf"):
            prompt = (
                'For a dashboard order refund, verify its actual associated event and that its '
                '`flagAllowDashboardRefunds` is explicitly true before requesting a code and again immediately '
                'before issuing a refund. If false or unknown, do not request a code, refund or change the setting; '
                'do not choose an unrelated event. Other authorised actions may proceed. ' + prompt
            )
        lines += ['', f'Prompt for Fai: "{prompt}"']
    return lines


def build_skill(family, guides, write_tools):
    name, title, description, covers = FAMILIES[family]
    guides = sorted(guides, key=lambda guide: guide['title'].lower())
    index = bullet_list(f"[{guide['title']}](#{anchor(guide['title'])})" for guide in guides)
    body = '\n\n'.join(guide_section(guide, write_tools) for guide in guides)

    return f"""---
name: {name}
description: {json.dumps(description, ensure_ascii=False)}
---

# {title}

This skill covers {covers} on Ticket Fairy. It lists the {len(guides)} published guides for this area and what an agent can do for each one.

{how_to_work(family)}
## Guides

{index}

{body}

## More

- All guides: https://www.ticketfairy.com/guides
- Guides MCP server: https://www.ticketfairy.com/docs/mcp (tools `search_guides` and `get_guide`)
- CLI reference: https://www.npmjs.com/package/ticketfairy
- Developer documentation: https://www.ticketfairy.com/developers
- Support: support@ticketfairy.com
"""


def anchor(title):
    kept = ''.join(char for char in title.lower() if char.isalnum() or char in ' -')
    return kept.strip().replace(' ', '-')


def cli_write_tools(cli_root):
    """The CLI MCP tools registered with defineMutationTool, which --read-only hides."""
    names = set()
    for source in Path(cli_root, 'src', 'mcp', 'tools').glob('*.ts'):
        names.update(re.findall(r"defineMutationTool\(\s*server,\s*env,\s*'([a-z_]+)'", source.read_text()))
    if not names:
        sys.exit(f'No MCP mutation tools found under {cli_root}/src/mcp/tools')
    return names


def main():
    if len(sys.argv) != 3:
        sys.exit('Usage: build_guide_skills.py <guides.json> <ticketfairy-cli checkout>')
    exported = json.loads(Path(sys.argv[1]).read_text())
    guides = exported['guides'] if isinstance(exported, dict) else exported
    if isinstance(exported, dict):
        # The platform owns guide-family names and capability descriptions.
        families = exported['skill_families']
        for family in families.values():
            if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', family['name']) or len(family['name']) > 64:
                sys.exit('A skill family has an invalid name.')
            if not all(isinstance(family.get(key), str) and family[key] for key in ['title', 'description', 'covers']):
                sys.exit('A skill family is incomplete.')
        FAMILIES.clear()
        FAMILIES.update({key: tuple(value[field] for field in ['name', 'title', 'description', 'covers'])
                         for key, value in families.items()})
    if not guides:
        sys.exit('The guide catalogue is empty; check the export before building skills.')
    write_tools = cli_write_tools(sys.argv[2])
    by_family = {}
    for guide in guides:
        by_family.setdefault(guide.get('family', ''), []).append(guide)

    unknown = sorted(set(by_family) - set(FAMILIES))
    if unknown:
        sys.exit('Guide families with no skill: ' + ', '.join(unknown))

    skills_dir = Path(__file__).resolve().parent.parent / 'skills'
    for family, family_guides in by_family.items():
        name = FAMILIES[family][0]
        target = skills_dir / name / 'SKILL.md'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(build_skill(family, family_guides, write_tools))
        print(f'{target.relative_to(skills_dir.parent)}: {len(family_guides)} guide(s)')

    # A family whose last guide was removed keeps no skill.
    for family, (name, *_rest) in FAMILIES.items():
        stale = skills_dir / name / 'SKILL.md'
        if family not in by_family and stale.exists():
            stale.unlink()
            stale.parent.rmdir()
            print(f'{stale.relative_to(skills_dir.parent)}: removed, no published guides')


if __name__ == '__main__':
    main()
