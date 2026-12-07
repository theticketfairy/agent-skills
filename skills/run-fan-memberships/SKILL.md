---
name: run-fan-memberships
description: "Sell Ticket Fairy memberships: monthly and yearly tiers, perks, member entry with a membership card, offers, free trials, gifts, member referrals and member care. Use when an organiser wants recurring income from their fans."
---

# Run fan memberships

This skill covers tiers and perks, membership card entry, offers, trials and gifts, member referrals and looking after members on Ticket Fairy. It lists the 6 published guides for this area and what an agent can do for each one.

## How to work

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

Before a refund, verify the actual associated event and that it explicitly enables that kind of refund. If the association or relevant setting is off or unknown, stop; never substitute another event. For a dashboard order refund, use Fai `get_event_details` or organiser MCP `get_event` to check `flagAllowDashboardRefunds` is explicitly true before requesting a code and again immediately before issuing a refund. Buyer self-service uses `flagAllowCustomerRefund`; `flagAllowCustomerRefundBeforePostponed` controls the pre-postponement option; neither setting substitutes for dashboard permission or establishes permission for Freefund deposit refunds. Other refund types require their own applicable event permission and eligibility checks. Do not enable refunds merely to process a refund, even if a guide suggests it; change a setting only when the organiser separately requests and authorises it.

When suggesting a Fai prompt, replace placeholders with the organiser's actual request, supplied details and existing approval or draft-only scope. Omit optional details they did not supply and ask only for required missing details. Never invent terms or paste a placeholder as a completed request.

If the organiser MCP is connected, inspect its live tool list and use the tools available for the task when the organiser's access and approval allow.

## Guides

- [Give members early entry, free drinks and more at your events](#give-members-early-entry-free-drinks-and-more-at-your-events)
- [Grow your event membership with offers, free trials and gifts](#grow-your-event-membership-with-offers-free-trials-and-gifts)
- [Let members into your events with their membership card](#let-members-into-your-events-with-their-membership-card)
- [Look after your event members and their perks](#look-after-your-event-members-and-their-perks)
- [Reward members who bring friends into your event membership](#reward-members-who-bring-friends-into-your-event-membership)
- [Sell monthly and yearly memberships to your event fans](#sell-monthly-and-yearly-memberships-to-your-event-fans)

### Give members early entry, free drinks and more at your events

Slug `give-members-early-entry-free-drinks-and-more`. Guide: https://www.ticketfairy.com/guides/give-members-early-entry-free-drinks-and-more

Add perks to a membership tier that members use at your events: early entry before doors open, a free drink or other extra scanned at the bar, re-entry, a members' area, members-only seats, credit to spend on your tickets each month or year, a birthday reward, guest passes, first place on waiting lists, last-chance tickets, a higher ticket limit, a member travel rate, partner codes and priority support.

For: Giving members perks they use at your events.

What an agent can do: Fai can add any of these perks to a tier with the settings you choose, and read the vouchers each member has. She shows you the tier with the change and asks before she saves it.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Give members early entry, free drinks and more at your events. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Tell your members first about an on-sale

What an agent can do: Fai can switch on the members' early access email for your events and change when it goes out, or draft a one-off email to your members. She shows you the message and when it goes out, and asks before she switches it on or sends it.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Tell your members first about an on-sale. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Keep a section of your seat map for members

What an agent can do: Fai can change a tier's perks and its card colours for you. She shows you the tier with the change and asks before she saves it.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Keep a section of your seat map for members. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Give each tier its own card colours

What an agent can do: Fai can change a tier's perks and its card colours for you. She shows you the tier with the change and asks before she saves it.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Give each tier its own card colours. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Remove a perk from a tier

What an agent can do: Fai can change a tier's perks and its card colours for you. She shows you the tier with the change and asks before she saves it.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Remove a perk from a tier. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

### Grow your event membership with offers, free trials and gifts

Slug `run-membership-offers-free-trials-and-gift-memberships`. Guide: https://www.ticketfairy.com/guides/run-membership-offers-free-trials-and-gift-memberships

Win new members for your events with a founder price, a code for a launch campaign or a free trial, and let fans buy a membership as a gift for someone else.

For: Growing your membership with offers, trials and gifts.

What an agent can do: Fai can create, change and archive offers, set a free trial on a tier, and read how many members used each offer. She shows you each change and asks before she saves it.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Grow your event membership with offers, free trials and gifts. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

### Let members into your events with their membership card

Slug `let-members-into-your-events-with-their-membership-card`. Guide: https://www.ticketfairy.com/guides/let-members-into-your-events-with-their-membership-card

Give a membership tier free entry to your events, choose which events it covers, how many visits each billing period and how many guests, then let members reserve a place ahead or show their card at the door.

For: Letting members into your events with their membership card.

What an agent can do: Fai can add free entry to a tier with the events, visit limit and guests you choose, reserve a place at an event for a member, and cancel a member's reservation. She asks before each change.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Let members into your events with their membership card. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

### Look after your event members and their perks

Slug `look-after-your-members`. Guide: https://www.ticketfairy.com/guides/look-after-your-members

Find a member, see their payments, their entries to your events and their history, and help them: cancel or pause a membership, refund a payment only when its associated event is verified and explicitly enables that refund, change their tier, add people to a household, deliver perks and post members-only updates.

For: Looking after your members from day to day.

What an agent can do: Fai can find a member and read their history, payments and entries, and download your members list. She can also end or pause a membership, refund it only when its associated event is verified and explicitly enables that refund, change a member's tier, add people to a household, replace a card, mark perks delivered and post updates, and she asks you before each change.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Look after your event members and their perks. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Cancel a membership

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Cancel a membership. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Undo a cancellation

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Undo a cancellation. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Refund a payment

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money. Verify the actual associated event explicitly enables that kind of refund; stop if the association or permission is off or unknown.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Refund a payment. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Pause a membership

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Pause a membership. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Move a member to another tier

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Move a member to another tier. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Add people to a household membership

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Add people to a household membership. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Replace a lost or shared card

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Replace a lost or shared card. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Give someone a free membership

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Give someone a free membership. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Deliver perks from your To deliver list

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Deliver perks from your To deliver list. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Post an update for members only

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Post an update for members only. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Download a list of your members

What an agent can do: Fai can do this for you once you approve it: she shows you the member and the change first, because it changes their membership or their money.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Download a list of your members. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

### Reward members who bring friends into your event membership

Slug `reward-members-who-bring-in-new-members`. Guide: https://www.ticketfairy.com/guides/reward-members-who-bring-in-new-members

Give every paying member of your event membership their own referral link, and reward them with free months when a friend joins through it and pays.

For: Growing your membership through your members' friends.

What an agent can do: Fai can turn member referrals on or off, set the free months each referral earns and the yearly limit, and read your referral results. She asks before she saves a change.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Reward members who bring friends into your event membership. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

### Sell monthly and yearly memberships to your event fans

Slug `sell-memberships-to-your-fans`. Guide: https://www.ticketfairy.com/guides/sell-memberships-to-your-fans

Set up membership tiers for your brand, free or with a monthly or yearly price, choose the perks members get, then share your join page with the fans who come to your events.

For: Building a paying membership around your brand.

What an agent can do: Fai can set up your membership page and refund policy, create and change tiers with their prices and perks, open or archive a tier, make tickets, tables and add-ons members-only or give them member prices, and read your members and earnings. She shows you each change and asks before she saves it.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Sell monthly and yearly memberships to your event fans. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

#### Then: Keep a ticket, table or add-on for members

What an agent can do: Fai can make a ticket type, table or add-on members-only for any member or the tiers you choose, give it member prices, or put it back on sale to everyone. She shows you the change and asks before she saves it.

Prompt for Fai: "If the request includes a refund, verify its actual associated event explicitly enables that kind of refund. If the association or permission is off or unknown, do not request a refund code or refund or choose another event. Do not change the setting merely to process a refund. Check again immediately before issuing any refund; if disabled or unknown, do not refund. Other authorised actions may proceed. For <BRAND NAME> memberships, help me with this task: Keep a ticket, table or add-on for members. My exact request and the details I provided are: <MY REQUEST AND PROVIDED DETAILS>. Respect the approval or draft-only scope I already gave; ask only for required details I have not provided."

## More

- All guides: https://www.ticketfairy.com/guides
- Guides MCP server: https://www.ticketfairy.com/docs/mcp (tools `search_guides` and `get_guide`)
- CLI reference: https://www.npmjs.com/package/ticketfairy
- Developer documentation: https://www.ticketfairy.com/developers
- Support: support@ticketfairy.com
