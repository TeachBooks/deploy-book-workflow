import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import textwrap
import unittest


ACTION = Path(__file__).resolve().parents[1] / ".github/actions/create-404-redirect/action.yml"


class Create404RedirectTest(unittest.TestCase):
    def render(self, branches, primary_branch=None):
        action = ACTION.read_text()
        script = textwrap.dedent(action.split("      run: |\n", 1)[1])
        env = os.environ.copy()
        env.update(BRANCHES_JSON=json.dumps(branches), GITHUB_REPOSITORY="owner/repo")
        env.pop("PRIMARY_BRANCH", None)
        if primary_branch is not None:
            env["PRIMARY_BRANCH"] = primary_branch
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "final").mkdir()
            subprocess.run(["bash", "-e", "-o", "pipefail", "-c", script], cwd=directory, env=env, check=True)
            return Path(directory, "final/404.html").read_text()

    def test_branch_names_with_slashes_are_preserved(self):
        branches = ["main", "widget/frequentist-style", "widget/gaussian-conditioning",
                    "widget/graph-factorization", "feature/a&$b"]
        html = self.render(branches, "main")
        branch_literal = re.search(r"let branches = (.*);", html).group(1)
        self.assertEqual(json.loads(branch_literal), branches)
        self.assertIn("'https://github.com/owner/repo'", html)

    def test_primary_branch_defaults_to_main(self):
        html = self.render(["main"])
        self.assertIn("urlParts.splice(4, 0, 'main');", html)


if __name__ == "__main__":
    unittest.main()
