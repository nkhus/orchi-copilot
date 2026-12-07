"""Text, not behavior: the entry skill and the pool reference agree on the Copilot app mechanics they rely on."""
import re

import yaml

from conftest import PLUGIN, REFERENCES, SKILLS, read

POOL_ANCHORS = {'sessions', 'roles', 'prepare-the-repository', 'assign-a-crew', 'a-stream-of-requests', 'planner-queue', 'messages',
                'questions-and-plans', 'autonomous-mode', 'merge', 'writers', 'release', 'stalls', 'limits', 'status',
                'update-orchi', 'remote-control', 'follow-ups', 'initiatives', 'lessons', 'direct-tasks',
                'shared-resources'}


def prose(path):
    return ' '.join(read(path).split())


def test_the_entry_skill_runs_only_when_the_user_types_it():
    meta = yaml.safe_load(read(SKILLS / 'orchi/SKILL.md').split('---', 2)[1])
    assert meta['disable-model-invocation'] is True and meta.get('user-invocable', True) is True
    assert 'Copilot Project' in prose(SKILLS / 'orchi/SKILL.md')


def test_pool_links_land_on_the_sections_the_seam_keeps():
    headings = {re.sub(r'[^a-z0-9 -]', '', h.lower()).replace(' ', '-')
                for h in re.findall(r'^## (.+)$', read(REFERENCES / 'pool.md'), re.M)}
    assert POOL_ANCHORS <= headings
    for path in PLUGIN.rglob('*.md'):
        for anchor in re.findall(r'pool\.md#([a-z0-9-]+)', read(path)):
            assert anchor in POOL_ANCHORS, f'{path}: pool.md#{anchor}'


def test_crews_are_child_sessions_that_report_by_session_message():
    pool, entry = prose(REFERENCES / 'pool.md'), prose(SKILLS / 'orchi/SKILL.md')
    for phrase in ('`create_session`', '`coordinate_with_creator: true`', '`notify_on_idle: "always"`',
                   '`send_session_message`', '`archive_session`', 'Nobody deletes a session'):
        assert phrase in pool, phrase
    assert '`get_sessions_status`' in entry and '`archive_session`' in entry
    assert 'gh issue edit <n> --add-assignee @me' in pool
    assert "For each crew's Issue, check that the crew exists" in entry


def test_orchi_merges_on_the_users_yes_and_never_deploys():
    pool, entry = prose(REFERENCES / 'pool.md'), prose(SKILLS / 'orchi/SKILL.md')
    assert 'Orchi merges into main on the user\'s yes' in pool
    assert 'on their yes, confirm its checks pass and merge it yourself' in entry
    assert 'merge into main without the user\'s word while it is off; deploy;' in entry


def test_every_session_starts_in_an_explicit_mode_never_plan():
    pool = prose(REFERENCES / 'pool.md')
    assert 'whose `mode` is always given, since the app otherwise starts it in plan mode' in pool
    assert '`interactive` while autonomous mode is off, `autopilot` while it is on' in pool
    assert 'Crews never run in plan mode.' in pool


def test_reports_carry_a_purpose_and_the_assignment_id():
    pool = prose(REFERENCES / 'pool.md')
    assert 'Every report up passes a `purpose`' in pool and 'passes the `assignment_id`' in pool
    for purpose in ('progress', 'needs_input', 'handoff', 'error'):
        assert f'| `{purpose}` |' in pool, purpose


def test_agent_merge_lands_a_merge_only_on_the_users_word():
    pool, entry = prose(REFERENCES / 'pool.md'), prose(SKILLS / 'orchi/SKILL.md')
    assert '`manage_agent_merge`' in pool and 'only with its `merge_pr` action' in pool
    assert 'without `merge_pr`, which needs the user\'s word per PR' in pool
    assert 'turn on Agent Merge\'s `merge_pr` without the user\'s yes to that PR' in entry
    assert 'the crew never merges' in pool


def test_autonomous_mode_keeps_a_reconcile_automation():
    pool = prose(REFERENCES / 'pool.md')
    assert '`save_session_automation`' in pool and '`clear: true`' in pool and '`get_session_automation`' in pool
    assert 'an automation with that prompt means the mode is on' in pool
    assert '`get_session_automation`' in prose(SKILLS / 'orchi/SKILL.md')


def test_only_orchi_starts_sessions_and_each_role_is_its_own_crew():
    pool, entry = prose(REFERENCES / 'pool.md'), prose(SKILLS / 'orchi/SKILL.md')
    assert not (SKILLS / 'orchi-work').exists()
    assert 'Git lets only one worktree check out a branch' in pool and '`.orchi-tmp/worktrees/`' in pool
    assert 'let a crew continue into another role or start a session' in entry
    for skill in ('orchi-explore', 'orchi-plan', 'orchi-design', 'orchi-deliver'):
        text = prose(SKILLS / f'{skill}/SKILL.md')
        assert 'now <role>' not in text and 'worker' not in text and 'orchi-work' not in text, skill
    for text in (pool, entry):
        assert '[worker]' not in text and 'sub-planner' not in text and 'now <role>' not in text
        assert '/clear' not in text and 'clears itself' not in text
    assert 'report `<id> shaped: #<n>` and stop' in prose(SKILLS / 'orchi-explore/SKILL.md')
    assert '| An Initiative whose Epics are all closed | Dev lead |' in pool


def test_setup_runs_from_the_bundled_script_and_checks_first():
    pool = prose(REFERENCES / 'pool.md')
    assert '`python3 <orchi-core>/scripts/setup.py --check`' in pool
    assert 'python3 <orchi-core>/scripts/setup.py --project <worktree>' in pool
    assert 'the setup PR (Orchi merges it on their yes)' in pool


def test_no_skill_names_a_host_the_plugin_does_not_run_in():
    for path in PLUGIN.rglob('*'):
        if path.is_file() and path.suffix in {'.md', '.yml', '.py', '.json'}:
            text = read(path)
            for word in ('Remote Control', 'SendMessage', 'TeamCreate', '.claude/', 'CLAUDE.md', 'Skill tool'):
                assert word not in text, f'{path}: {word}'


def test_direct_tasks_skip_the_planner_but_keep_the_issue_review_and_merge():
    pool, entry = prose(REFERENCES / 'pool.md'), prose(SKILLS / 'orchi/SKILL.md')
    deliver = prose(SKILLS / 'orchi-deliver/SKILL.md')
    for phrase in ('`orchi-deliver` with `direct: <brief>`', 'The Issue stays the shared record',
                   'the Task review', '`<id> needs a planner: <reason>`', 'with `direct: #<m>`'):
        assert phrase in pool, phrase
    assert 'other than an Initiative\'s Epic or a Direct Task' in entry
    assert 'the work is a [Direct Task](../orchi-core/references/pool.md#direct-tasks)' in deliver
    assert '[Task form](../orchi-core/assets/issues/task.yml)' in deliver
    assert 'in the repository\'s issue form' not in deliver
    assert 'Requested by: @<the user\'s login>' in deliver
    assert 'add the `Task` label if missing' in deliver
    assert 'continue with step 2 on that Issue' in deliver


def test_shared_resources_go_to_one_crew_at_a_time_without_a_state_store():
    pool, entry = prose(REFERENCES / 'pool.md'), prose(SKILLS / 'orchi/SKILL.md')
    for phrase in ('`<id> needs <resource>: <why>`', '`<resource> yours`', '`<id> <resource> free`',
                   'one crew at a time, in the order asked', 'keeps the holder and the queue in its conversation',
                   'needs no grant', 'it holds whose change is done and checked, or undone',
                   'shared resource grant, or merge of its PR'):
        assert phrase in pool, phrase
    assert 'wait for any shared slot itself' not in pool
    assert '`<resource> free`: grant as Shared resources says' in entry


def test_parallel_items_are_checked_for_shared_seams():
    pool = prose(REFERENCES / 'pool.md')
    assert 'compares the core files and shared seams their Issues name' in pool
    assert 'core files and shared seams it changes' in prose(REFERENCES / 'readiness.md')
    assert "both record the seam's agreed contract" in prose(REFERENCES / 'planning.md')


def test_a_long_autonomous_run_shows_its_structure_to_the_user():
    pool, review = prose(REFERENCES / 'pool.md'), prose(REFERENCES / 'review-delivery.md')
    entry = prose(SKILLS / 'orchi/SKILL.md')
    assert 'post a short structure note on the Initiative' in review
    assert '`continue, or simplify first in <the next Epic>?`' in pool
    assert 'starts no other Epic of the Initiative until they answer' in pool
    assert 'no crew still holds it, on Reconcile or on its `done`' in pool
    assert 'handle any Epic structure note per Autonomous mode' in entry
