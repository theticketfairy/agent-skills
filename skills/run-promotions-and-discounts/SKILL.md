---
name: run-promotions-and-discounts
description: "Create Ticket Fairy promo codes, group discounts and promoter links. Use when an organiser wants to give some buyers a better price."
---

# Run promotions and discounts

This skill covers promo codes, group discounts and promoter links on Ticket Fairy. It lists the 3 published guides for this area and what an agent can do for each one.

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

## Guides

- [Create promo codes for your event](#create-promo-codes-for-your-event)
- [Offer group discounts on your event tickets](#offer-group-discounts-on-your-event-tickets)
- [Sell a gift certificate for your event](#sell-a-gift-certificate-for-your-event)

### Create promo codes for your event

Slug `create-promo-codes`. Guide: https://www.ticketfairy.com/guides/create-promo-codes

Give a partner, a mailing list or an early crowd a better price with a promotion: you choose the discount, the ticket types it applies to, the codes people enter and the limits.

For: Offering a discount to a particular group of buyers.

What an agent can do: Fai can create a promotion with its codes, discount, ticket types, limits and dates, add a code to one later, switch a promotion off and tell you how each code is doing. She shows you the promotion before she creates it and asks you to approve it. The whole workflow is also in the dashboard.

Command line:

- List the promotions on the event, with their codes: `ticketfairy promotion list <EVENT_ID>`

Prompt for Fai: "Find my event by name and create a promotion called <NAME> with code <CODE>: <PERCENTAGE OR AMOUNT> off <TICKET TYPES>, <LIMIT PER CODE OR NO LIMIT>, valid <DATES OR ALWAYS>. Show me the tickets, the discounted prices, the limit and the dates, then ask me to approve it before you create it"

#### Then: Share a link that enters the code for the buyer

What an agent can do: Fai can give you the link for a code. MCP and the CLI do not build promotion links.

Prompt for Fai: "Give me the promotion link for code <CODE> on <EVENT NAME>"

#### Then: Give a partner a live view of what their code sold

What an agent can do: Fai can generate the tracking link for a code. MCP and the CLI do not.

Prompt for Fai: "Generate a sales tracking link for code <CODE> on <EVENT NAME> and give me the link"

#### Then: Change a promotion that is already in use

What an agent can do: Fai can add a code to a promotion or change its name, tickets, limits and dates, after showing you the change. Your own AI assistant can make the same change over the MCP server, after your approval in your MCP client, and the CLI updates a promotion from a JSON body.

CLI MCP tools that read: `select_event`, `list_promotions`.

CLI MCP tools that make changes (not available with `--read-only`): `update_promotion`.

Prompt for Fai: "On <EVENT NAME>, open the promotion <NAME>, show me its codes, tickets, limits and dates, then <THE CHANGE> and ask me to approve it before saving"

#### Then: Delete a promotion

What an agent can do: Fai can switch a promotion off, or back on, after showing you what it covers. Your own AI assistant can do the same over the MCP server, after your approval in your MCP client, and the CLI deletes one by id.

Command line:

- Delete a promotion: `ticketfairy promotion delete <EVENT_ID> <PROMOTION_ID> --force`

CLI MCP tools that read: `select_event`, `list_promotions`.

CLI MCP tools that make changes (not available with `--read-only`): `delete_promotion`.

Prompt for Fai: "Show me the promotion <NAME> on <EVENT NAME> with its codes and tickets, then ask before switching it off"

### Offer group discounts on your event tickets

Slug `offer-group-discounts-on-event-tickets`. Guide: https://www.ticketfairy.com/guides/offer-group-discounts-on-event-tickets

Give buyers a lower ticket price automatically once their basket reaches a group size you choose, with a bigger discount for bigger groups if you want one, and no code for a buyer to type.

For: Rewarding buyers who book tickets as a group.

What an agent can do: Fai can create a group discount with its code, discount, ticket types and group size, and a second one for bigger groups. She shows you the promotion before she creates it and asks you to approve it. Use the CLI to list the promotions on an event; create and change group discounts in the dashboard or through Fai.

Command line:

- List the promotions on the event, with their codes: `ticketfairy promotion list <EVENT_ID>`

Prompt for Fai: "Find my event by name and create a group discount called <NAME> with the code <CODE>: <PERCENTAGE OR AMOUNT> off <TICKET TYPES> once a basket holds <NUMBER> tickets. Show me the tickets, the discounted prices and the group size, then ask me to approve it before you create it"

#### Then: Change the group size or the discount

What an agent can do: Fai can change the group size, the discount or the ticket types on a group discount, after showing you the change. Make the change in the dashboard or through Fai.

Prompt for Fai: "On <EVENT NAME>, open the group discount <NAME>, show me its group size, tickets and discount, then change <THE CHANGE> and ask me to approve it before saving"

#### Then: Stop offering a group discount

What an agent can do: Fai can switch a group discount off, or back on, after showing you what it covers. The CLI switches a promotion off by its id; switch it back on in the dashboard or through Fai.

Command line:

- Switch a group discount off: `ticketfairy promotion delete <EVENT_ID> <PROMOTION_ID> --force`

Prompt for Fai: "Show me the group discount <NAME> on <EVENT NAME> with its group size and tickets, then ask before switching it off"

### Sell a gift certificate for your event

Slug `sell-gift-certificates`. Guide: https://www.ticketfairy.com/guides/sell-gift-certificates

Sell a certificate worth a ticket type you choose or a fixed sum, set how many months it stays valid, and let the buyer decide who uses it and when.

For: Selling to buyers who want to give a ticket as a present.

What an agent can do: Fai can list the certificates on an event, create one, change one, take one off sale and remove one. She shows you the settings and waits for your approval before saving, because a certificate is something buyers pay for.

CLI MCP tools that read: `select_event`, `get_event`.

Prompt for Fai: "Set up a gift certificate on <EVENT NAME> worth one Weekend Ticket, valid for 12 months; show me the settings before you save"

#### Then: Change or withdraw a certificate later

What an agent can do: Fai can change a certificate, take one off sale or remove one, and shows you what she is about to do first. She can also change the amount certificates that have no Edit in the dashboard.

CLI MCP tools that read: `select_event`, `get_event`.

Prompt for Fai: "On <EVENT NAME>, take the Weekend Ticket gift certificate off sale but keep the ones people have already bought working"

## More

- All guides: https://www.ticketfairy.com/guides
- Guides MCP server: https://www.ticketfairy.com/docs/mcp (tools `search_guides` and `get_guide`)
- CLI reference: https://www.npmjs.com/package/ticketfairy
- Developer documentation: https://www.ticketfairy.com/developers
- Support: support@ticketfairy.com
