"""Reproducible synthetic character-volume benchmark, not a model evaluation."""
import json
import tempfile
from pathlib import Path
from tools.studio_pack import make_pack


def benchmark():
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / 'studio'
        vault = Path(temp) / 'vault'

        def put(base, rel, content):
            path = base / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')

        role = 'core/agents/gameplay-programmer.md'
        put(root, 'AGENTS.md', 'Require human approval and free tools.')
        put(root, role, 'Implement gameplay with verified tests.')
        skills = [f'.agents/skills/skill-{i:02}/SKILL.md' for i in range(28)]
        for i, path in enumerate(skills):
            put(root, path, f'SKILL-{i:02}\n' + f'Procedure {i:02}. ' * 90)
        notes = [f'note-{i:02}.md' for i in range(40)]
        for i, path in enumerate(notes):
            put(vault, path, f'NOTE-{i:02}\n' + f'Project evidence {i:02}. ' * 90)
        plan = {'task': 'Prototype', 'acceptance': 'Test evidence', 'owner': 'gameplay-programmer',
                'cost_policy': 'free-only', 'approval_required': True}
        baseline = make_pack({**plan, 'context_paths': [role, *skills]}, vault, notes[:1], notes[1:], 200000, root)
        selected = make_pack({**plan, 'context_paths': [role, *skills[:2]]}, vault, notes[:1], notes[1:3], 12000, root)
        expected = ['SKILL-00', 'SKILL-01', 'NOTE-00', 'NOTE-01', 'NOTE-02']
        found = sum(marker in selected['context'] for marker in expected)
        return {'fixture': 'synthetic; manually selected relevant sources',
                'baseline_chars': baseline['context_chars'], 'selected_chars': selected['context_chars'],
                'reduction_pct': round(100 * (1 - selected['context_chars'] / baseline['context_chars']), 2),
                'required_markers_found': found, 'required_markers_total': len(expected),
                'limitations': 'Not token counts, automated relevance evaluation, task quality or cost savings.'}


if __name__ == '__main__':
    print(json.dumps(benchmark(), indent=2))
