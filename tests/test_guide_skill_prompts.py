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

    def test_refund_prompts_include_the_event_precondition(self):
        old = next(s for s in build.MEMBERSHIP_EXAMPLE_PROMPTS if s.startswith('For the member'))
        guide = {'family': 'memberships', 'slug': 'look-after-your-members', 'title': 'Look after your event members'}
        result = '\n'.join(build.route_lines({'fai_prompt': old}, set(), guide, 'Refund a payment'))
        self.assertIn('event explicitly enables refunds', result)
        self.assertIn('or change the setting', result)
        self.assertIn('again immediately before issuing any refund', result)
        general = '\n'.join(build.route_lines({'fai_prompt': old}, set(), guide, guide['title']))
        self.assertIn('event explicitly enables refunds', general)
        self.assertIn('or change the setting', general)
        ordinary = '\n'.join(build.route_lines({'fai_prompt': old}, set(), guide, 'Cancel a membership'))
        self.assertIn('If the request includes a refund', ordinary)
        self.assertIn('Other authorised actions may proceed', ordinary)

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

    def test_refund_policy_is_scoped_and_requires_explicit_event_setting(self):
        for family in ('memberships', 'checkout-and-orders'):
            text = build.how_to_work(family)
            self.assertIn('unless the event explicitly enables them', text)
            self.assertIn('Never enable refunds as part of a refund request', text)
            self.assertIn('do not request a refund code or issue a refund', text)
            self.assertIn('check again immediately before issuing a refund', text)
            self.assertIn('even if a guide suggests it', text)
        self.assertEqual(build.HOW_TO_WORK, build.how_to_work('another'))

    def test_membership_refund_setting_does_not_restrict_cancellation_or_pause(self):
        guide = {'title': 'Look after members', 'slug': 'look-after-your-members',
                 'summary': 'Help them refund a payment.',
                 'agent_paths': {'summary': 'She can end, pause or refund a membership, and change its tier.'}}
        result = build.guide_section(guide, set())
        self.assertIn('end or pause a membership, refund it only when its event explicitly enables refunds', result)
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
        self.assertIn('Before requesting a refund code through any route, verify that the event explicitly enables refunds', result)
        self.assertIn('Before requesting or resending a code, verify that the event explicitly enables refunds', result)
        self.assertIn('if disabled or unverifiable, do not request or resend it', result)
        self.assertIn('Revoking a code remains available when refunds are disabled or the setting cannot be verified', result)
        self.assertIn('ask whether to resend or revoke before choosing a prompt', result)
        self.assertIn('Prompt for Fai to resend:', result)
        self.assertIn('Prompt for Fai to revoke:', result)
        resend = next(line for line in result.splitlines() if line.startswith('Prompt for Fai to resend:'))
        revoke = next(line for line in result.splitlines() if line.startswith('Prompt for Fai to revoke:'))
        self.assertIn('first verify that the event explicitly enables refunds', resend)
        self.assertIn('If it does, resend the refund authorisation code', resend)
        self.assertIn('do not request or resend a code or change the setting', resend)
        self.assertIn('Do not revoke the code', resend)
        self.assertIn('Revoke the refund authorisation code', revoke)
        self.assertIn('Do not request or resend a code', revoke)
        self.assertNotIn('verify', revoke)

    def test_checkout_uses_exact_approved_terms_without_renewal_when_unchanged(self):
        guidance = build.how_to_work('workflows')
        for text in ('exact tickets, quantity', 'seller, final total and currency',
                     'Keep existing approval when those terms match', 'ask again when'):
            self.assertIn(text, guidance)

    def test_cancellation_does_not_promise_automatic_refunds(self):
        guide = {'title': 'Cancel an event', 'slug': 'cancel-an-event',
                 'summary': 'Ticket Fairy support refunds every order.',
                 'agent_paths': {'summary': 'Open the event.', 'fai_prompt': 'Your refund is on the way.'}}
        result = build.guide_section(guide, set())
        self.assertIn('Cancel the event only when it explicitly enables refunds', result)
        self.assertIn('If the setting is disabled or cannot be verified, do not cancel', result)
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
        self.assertIn('Before cancelling, verify that the event explicitly enables refunds', result)
        self.assertIn('If the setting is disabled or cannot be verified, do not cancel', result)
        self.assertIn('Prompt for Fai: "Show the event."', result)

    def test_refund_code_stays_with_organiser_and_self_service_is_not_turned_on_implicitly(self):
        guide = {'title': 'Refund', 'slug': 'refund-an-order', 'summary': 'Refund',
                 'agent_paths': {'summary': 'Give me the code.', 'fai_prompt': 'Give me the code.',
                                 'cli': {'commands': [{'does': 'Use code', 'run': 'ticketfairy order refund <ORDER_HASH> --code <CODE>'}]}}}
        result = build.guide_section(guide, {'refund_order'})
        self.assertIn('organiser enters the code privately', result)
        self.assertIn('external assistant must not receive the code', result)
        self.assertIn('In your own terminal, enter the code privately', result)
        self.assertNotIn('Give me the code.', result)
        workflow = {'slug': 'change-or-call-off-an-event', 'title': 'Change', 'summary': 'Change',
                    'follow_ups': [{'heading': 'Let buyers refund themselves instead',
                                    'agent_paths': {'summary': 'Turn it on.', 'fai_prompt': 'Turn it on.'}}]}
        result = build.guide_section(workflow, set())
        self.assertIn('Do not change the setting unless I separately request and approve it', result)
        self.assertNotIn('Turn it on.', result)

    def test_refund_guide_does_not_suggest_enabling_refunds_to_process_one(self):
        guide = {'title': 'Refund an order', 'slug': 'refund-an-order', 'summary': 'Refund',
                 'agent_paths': {'summary': 'Fai shows the order, and she can turn on dashboard refunds for the event when they are off.'}}
        result = build.guide_section(guide, set())
        self.assertNotIn('turn on dashboard refunds', result)
        self.assertIn('event explicitly enables refunds', result)


if __name__ == '__main__':
    unittest.main()
