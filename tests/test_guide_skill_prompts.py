import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('build_guide_skills', Path(__file__).parents[1] / 'scripts/build_guide_skills.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class GuideSkillPromptTest(unittest.TestCase):
    def test_membership_followups_carry_task_without_inventing_details(self):
        old = next(s for s in build.MEMBERSHIP_EXAMPLE_PROMPTS if s.startswith('For the member'))
        prompts = []
        for task in ('Cancel a membership', 'Refund a payment', 'Post an update for members only', 'Download a list of your members'):
            result = '\n'.join(build.route_lines({'fai_prompt': old}, set(), {'family': 'memberships'}, task))
            self.assertIn(task, result)
            self.assertIn('<MY REQUEST AND PROVIDED DETAILS>', result)
            self.assertIn('approval or draft-only scope I already gave', result)
            self.assertNotIn('<MEMBER EMAIL>', result)
            prompts.append(result)
        self.assertEqual(len(prompts), len(set(prompts)))

    def test_membership_refund_requires_associated_event_without_blocking_other_actions(self):
        old = next(s for s in build.MEMBERSHIP_EXAMPLE_PROMPTS if s.startswith('For the member'))
        guide = {'family': 'memberships', 'slug': 'look-after-your-members', 'title': 'Look after your event members'}
        for task in ('Refund a payment', guide['title'], 'Cancel a membership'):
            result = '\n'.join(build.route_lines({'fai_prompt': old}, set(), guide, task))
            self.assertIn('actual associated event explicitly enables that kind of refund', result)
            self.assertIn('association or permission is off or unknown', result)
            self.assertIn('do not request a refund code or refund or choose another event', result)
            self.assertIn('Other authorised actions may proceed', result)
            self.assertNotIn('flagAllowDashboardRefunds', result)

    def test_sample_offer_prices_are_not_suggested_as_requested_terms(self):
        example = next(s for s in build.MEMBERSHIP_EXAMPLE_PROMPTS if s.startswith('Create a founder offer'))
        result = '\n'.join(build.route_lines({'fai_prompt': example}, set(), {'family': 'memberships'}, 'Create a founder offer'))
        self.assertNotIn('20%', result)
        self.assertNotIn('100 members', result)
        self.assertIn('<MY REQUEST AND PROVIDED DETAILS>', result)

    def test_new_authored_and_other_family_prompts_are_preserved(self):
        custom = 'Use the actual terms I supplied and show me the result.'
        self.assertIn(custom, '\n'.join(build.route_lines({'fai_prompt': custom}, set(), {'family': 'memberships'}, 'A task')))
        example = next(iter(build.MEMBERSHIP_EXAMPLE_PROMPTS))
        self.assertIn(example, '\n'.join(build.route_lines({'fai_prompt': example}, set(), {'family': 'another'}, 'A task')))

    def test_refund_policy_distinguishes_dashboard_and_buyer_settings(self):
        for family in ('memberships', 'checkout-and-orders', 'event-setup', 'workflows'):
            text = build.how_to_work(family)
            self.assertIn('actual associated event', text)
            self.assertIn('association or relevant setting is off or unknown, stop', text)
            self.assertIn('never substitute another event', text)
            self.assertIn('dashboard order refund', text)
            self.assertIn('`flagAllowDashboardRefunds` is explicitly true', text)
            self.assertIn('Buyer self-service uses `flagAllowCustomerRefund`', text)
            self.assertIn('`flagAllowCustomerRefundBeforePostponed` controls the pre-postponement option', text)
            self.assertIn('neither setting substitutes for dashboard permission', text)
            self.assertIn('or establishes permission for Freefund deposit refunds', text)
            self.assertNotIn('`flagRefunds` affects postponement refund options', text)
            self.assertIn('before requesting a code and again immediately before issuing a refund', text)
            self.assertIn('Do not enable refunds merely to process a refund', text)
        self.assertEqual(build.HOW_TO_WORK, build.how_to_work('another'))

    def test_membership_refund_setting_does_not_restrict_cancellation_or_pause(self):
        guide = {'title': 'Look after members', 'slug': 'look-after-your-members',
                 'summary': 'Help them refund a payment.',
                 'agent_paths': {'summary': 'She can end, pause or refund a membership, and change its tier.'}}
        result = build.guide_section(guide, set())
        self.assertIn('end or pause a membership, refund it only when its associated event is verified and explicitly enables that refund', result)
        self.assertNotIn('pause or refund a membership only when', result)

    def test_refund_code_issuance_requires_enablement_but_revocation_does_not(self):
        guide = {
            'title': 'Refund an order', 'slug': 'refund-an-order', 'summary': 'Refund',
            'agent_paths': {'summary': 'Fai can request a code.',
                            'cli': {'commands': [{'does': 'Request a code', 'run': 'ticketfairy order refund --request-code-only'}]},
                            'mcp_tools': ['request_refund_code']},
            'follow_ups': [{'heading': 'Resend or cancel a code you have not used',
                            'agent_paths': {'summary': 'Fai can resend or revoke a code.',
                                            'fai_prompt': 'Revoke the refund code'}}],
        }
        result = build.guide_section(guide, {'request_refund_code'})
        self.assertIn('Before requesting a refund code through any route, verify the order’s associated event', result)
        self.assertIn('Before requesting or resending a code, verify the order’s associated event', result)
        self.assertIn('if false or unverifiable, do not request or resend it', result)
        self.assertIn('Revoking a code remains available when refunds are disabled or the setting cannot be verified', result)
        self.assertIn('ask whether to resend or revoke before choosing a prompt', result)
        self.assertIn('Prompt for Fai to resend:', result)
        self.assertIn('Prompt for Fai to revoke:', result)
        resend = next(line for line in result.splitlines() if line.startswith('Prompt for Fai to resend:'))
        revoke = next(line for line in result.splitlines() if line.startswith('Prompt for Fai to revoke:'))
        self.assertIn('verify its actual event', resend)
        self.assertIn('`flagAllowDashboardRefunds` is explicitly true', resend)
        self.assertIn('If it is, resend the refund authorisation code', resend)
        self.assertIn('do not request or resend a code or change the setting', resend)
        self.assertIn('Do not revoke the code', resend)
        self.assertIn('Revoke the refund authorisation code', revoke)
        self.assertIn('Do not request or resend a code', revoke)
        self.assertNotIn('verify', revoke)

    def test_checkout_uses_exact_approved_terms_without_renewal_when_unchanged(self):
        guidance = build.how_to_work('workflows')
        for text in ('exact tickets, quantity', 'seller, final total and currency',
                     'same buyer and pending checkout', 'new approval for a separate purchase', 'ask again when'):
            self.assertIn(text, guidance)

    def test_claim_credentials_stay_in_runtime_and_do_not_reach_the_model(self):
        guidance = build.how_to_work('integrations')
        self.assertIn('claim-issued credentials', guidance)
        self.assertIn('outside model-visible tool output', guidance)
        self.assertIn('API keys, access tokens, refresh tokens and other secrets out of model-visible tool output', guidance)
        self.assertIn('If the claim runtime is unavailable', guidance)
        self.assertIn('CLI or Personal Access Token', guidance)
        self.assertIn('If no safe credential path is available', guidance)
        claim = (Path(__file__).parents[1] / 'skills/connect-organiser-account/SKILL.md').read_text()
        self.assertIn('model-visible tool output', claim)
        self.assertIn('If your runtime cannot do that', claim)
        self.assertIn('CLI or a Personal Access Token', claim)
        self.assertIn('API keys', claim)
        self.assertIn('runtime refreshes it without revealing the request or response', claim)
        self.assertIn('sign in again through the CLI or use a different valid Personal Access Token', claim)
        self.assertNotIn('If the person has no secret store for\nyou, use the claim ceremony instead', claim)
        cli = (Path(__file__).parents[1] / 'skills/manage-events-with-the-cli/SKILL.md').read_text()
        self.assertIn('API keys, access tokens, refresh tokens and other secrets out of model-visible tool output', cli)
        self.assertIn('Do not print or inspect `TICKET_FAIRY_API_KEY`', cli)

    def test_refund_handoff_rechecks_before_organiser_enters_code(self):
        guide = {'title': 'Refund', 'slug': 'refund-an-order', 'summary': 'Refund',
                 'agent_paths': {'summary': 'Refund', 'fai_prompt': 'Refund',
                                 'cli': {'commands': [{'does': 'Use code', 'run': 'ticketfairy order refund <ORDER_HASH> --code <CODE>'}]}}}
        result = build.guide_section(guide, {'refund_order'})
        self.assertIn('organiser must ask Fai, use organiser MCP, or run `ticketfairy event get <EVENT_ID>` to recheck', result)
        self.assertIn('immediately before entering the code', result)
        self.assertIn('If the event or setting is off or unknown, stop', result)
        self.assertIn('external assistant must not receive the code', result)
        self.assertIn('Only the organiser runs this in their own terminal', result)
        command = next(line for line in result.splitlines() if '`ticketfairy order refund <ORDER_HASH> --code <CODE>`' in line)
        self.assertIn('Immediately before this command', command)
        self.assertIn('`flagAllowDashboardRefunds` is explicitly true', command)
        self.assertIn('if either is off or unknown, stop', command)

    def test_membership_refund_prompt_does_not_request_codes_or_enable_settings(self):
        guide = {'family': 'memberships', 'slug': 'look-after-your-members', 'title': 'Members'}
        result = '\n'.join(build.route_lines({'fai_prompt': 'Refund a payment'}, set(), guide, 'Refund a payment'))
        self.assertIn('do not request a refund code or refund', result)
        self.assertIn('Do not change the setting merely to process a refund', result)
        self.assertIn('Other authorised actions may proceed', result)

    def test_cancellation_does_not_promise_automatic_refunds(self):
        guide = {'title': 'Cancel an event', 'slug': 'cancel-an-event',
                 'summary': 'Ticket Fairy support refunds every order.',
                 'agent_paths': {'summary': 'Open the event.', 'fai_prompt': 'Your refund is on the way.'}}
        result = build.guide_section(guide, set())
        self.assertIn('If cancelling would initiate a refund', result)
        self.assertIn('When cancellation will not initiate a refund', result)
        self.assertIn('Do not promise a refund before it is confirmed', result)
        self.assertNotIn('refunds every order', result)

    def test_password_examples_direct_private_dashboard_entry(self):
        guide = {'title': 'Protect', 'slug': 'password-protect-your-event', 'summary': 'Protect',
                 'agent_paths': {'summary': 'Give passwords to Fai.', 'fai_prompt': '<PASSWORDS>'},
                 'follow_ups': [{'heading': 'Replace a shared password',
                                 'agent_paths': {'summary': 'Give old password to Fai.',
                                                 'fai_prompt': '<OLD PASSWORD>'}},
                                {'heading': 'Review sales made with each password',
                                 'agent_paths': {'summary': 'Show password values.',
                                                 'fai_prompt': 'Compare passwords.'}}]}
        result = build.guide_section(guide, set())
        self.assertIn('enter passwords privately in the dashboard', result)
        self.assertIn('do not share either with an assistant', result)
        self.assertNotIn('<PASSWORDS>', result)
        self.assertNotIn('<OLD PASSWORD>', result)
        self.assertIn('Do not show password values in chat', result)
        self.assertNotIn('Compare passwords.', result)

    def test_invitation_verification_code_is_entered_privately(self):
        guide = {'title': 'Home', 'slug': 'find-your-way-around-the-dashboard-home', 'summary': 'Home',
                 'follow_ups': [{'heading': 'Accept or decline an invitation',
                                 'agent_paths': {'summary': 'Give Fai the code.',
                                                 'fai_prompt': 'Show me the invitations waiting for me'}}]}
        result = build.guide_section(guide, set())
        self.assertIn('enter the emailed verification code yourself', result)
        self.assertIn('do not share the code with an assistant', result)
        self.assertIn('Show me the invitations waiting for me', result)
        self.assertNotIn('Give Fai the code.', result)

    def test_cancellation_workflow_requires_refunds_enabled_without_blocking_reads(self):
        guide = {'title': 'Change', 'slug': 'change-or-call-off-an-event', 'summary': 'Review plans',
                 'agent_paths': {'summary': 'Read the event.', 'fai_prompt': 'Show the event.'}}
        result = build.guide_section(guide, set())
        self.assertIn('If cancelling or postponing would initiate a refund', result)
        self.assertIn('When the change will not initiate a refund', result)
        self.assertIn('Prompt for Fai: "Show the event."', result)

    def test_refund_code_stays_with_organiser_and_self_service_is_not_turned_on_implicitly(self):
        guide = {'title': 'Refund', 'slug': 'refund-an-order', 'summary': 'Refund',
                 'agent_paths': {'summary': 'Give me the code.', 'fai_prompt': 'Give me the code.',
                                 'cli': {'commands': [{'does': 'Use code', 'run': 'ticketfairy order refund <ORDER_HASH> --code <CODE>'}]}}}
        result = build.guide_section(guide, {'refund_order'})
        self.assertIn('organiser enters the code privately', result)
        self.assertIn('external assistant must not receive the code', result)
        self.assertIn('Only the organiser runs this in their own terminal', result)
        self.assertNotIn('Give me the code.', result)
        workflow = {'slug': 'change-or-call-off-an-event', 'title': 'Change', 'summary': 'Change',
                    'follow_ups': [{'heading': 'Let buyers refund themselves instead',
                                    'agent_paths': {'summary': 'Turn it on.', 'fai_prompt': 'Turn it on.'}}]}
        result = build.guide_section(workflow, set())
        self.assertIn('Do not change the setting unless I separately request and approve it', result)
        self.assertNotIn('Turn it on.', result)

    def test_membership_uses_live_organiser_tools_without_blanket_capability_claims(self):
        guidance = build.how_to_work('memberships')
        self.assertIn('inspect its live tool list', guidance)
        self.assertIn("when the organiser's access and approval allow", guidance)
        self.assertNotIn('does not offer refunds or deletions', guidance)

    def test_token_creation_output_stays_in_the_organisers_terminal(self):
        for verb in ('create', 'rotate'):
            paths = {'cli': {'commands': [{'does': 'Manage token',
                       'run': f'ticketfairy auth tokens {verb} <TOKEN>'}]}}
            result = '\n'.join(build.route_lines(paths, set(), {'slug': 'api-key'}, 'Manage token'))
            self.assertIn('organiser runs token creation or rotation in their own terminal', result)
            self.assertIn('secret output must not reach an assistant or tool call', result)
        paths = {'cli': {'commands': [{'does': 'List', 'run': 'ticketfairy auth tokens list'}]}}
        self.assertNotIn('secret output', '\n'.join(build.route_lines(paths, set(), {'slug': 'api-key'}, 'List')))

    def test_buyer_self_service_never_requires_dashboard_refund_flag(self):
        guide = {'slug': 'change-or-call-off-an-event', 'title': 'Change', 'summary': 'Change',
                 'follow_ups': [{'heading': 'Let buyers refund themselves instead',
                                  'agent_paths': {'summary': 'Open.', 'fai_prompt': 'Show it.'}}]}
        output = build.guide_section(guide, set())
        self.assertIn('`flagAllowCustomerRefund` self-service setting', output)
        self.assertNotIn('flagAllowDashboardRefunds', output)
        self.assertIn('Do not change the setting unless I separately request and approve it', output)

    def test_refund_guide_does_not_suggest_enabling_refunds_to_process_one(self):
        guide = {'title': 'Refund an order', 'slug': 'refund-an-order', 'summary': 'Refund',
                 'agent_paths': {'summary': 'Fai shows the order, and she can turn on dashboard refunds for the event when they are off.'}}
        result = build.guide_section(guide, set())
        self.assertNotIn('turn on dashboard refunds', result)
        self.assertIn('`flagAllowDashboardRefunds` is explicitly true', result)


if __name__ == '__main__':
    unittest.main()
