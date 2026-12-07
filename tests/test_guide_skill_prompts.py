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

    def test_refund_guide_does_not_suggest_enabling_refunds_to_process_one(self):
        guide = {'title': 'Refund an order', 'slug': 'refund-an-order', 'summary': 'Refund',
                 'agent_paths': {'summary': 'Fai shows the order, and she can turn on dashboard refunds for the event when they are off.'}}
        result = build.guide_section(guide, set())
        self.assertNotIn('turn on dashboard refunds', result)
        self.assertIn('event to have explicitly enabled them', result)


if __name__ == '__main__':
    unittest.main()
