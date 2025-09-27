"""
Sync tasks from Attio, GH Issues, and local markdown file.
Prioritise and extend using Claude, then write back to markdown.
"""

import os
import json
from datetime import datetime
import anthropic
import requests


class TodoSync:
    """
    Sync tasks from Attio, GitHub Issues, and a local markdown file.
    """

    def __init__(self, md_file: str):
        # init stuff
        # don't forget to set your env vars in yo' system
        self.md_file = md_file
        self.attio_api_key = os.getenv("ATTIO_API_KEY")
        self.github_token = os.getenv("GITHUB_TOKEN")
        self.claude_api_key = os.getenv("CLAUDE_API_KEY")
        self.attio_task_assignee = os.getenv("ATTIO_TASK_ASSIGNEE")
        self.github_username = os.getenv("GITHUB_USERNAME")
        self.todo_file_path = os.getenv("TODO_FILE_PATH")
        self.claude_model = os.getenv(
            "CLAUDE_TODO_MODEL", "claude-sonnet-4-20250514"
        )
        self.timeout = 30

    @classmethod
    def get_latest_todo_file_name(cls, date=None):
        """
        Get the latest todo fil, format correctly based on date
        """
        if date is None:
            date = datetime.now()

        formatted_name = f"todos-{date.strftime('%d-%m-%y')}.md"

        return formatted_name

    def fetch_local_todos(self):
        """
        Fetch tasks from the local markdown file
        """
        if not os.path.exists(self.md_file):
            print(f"File {self.md_file} does not exist.")
            return []

        with open(self.md_file, "r") as file:
            content = file.read()

        tasks = []
        for line in content.splitlines():
            if line.startswith("- [ ] "):
                task_content = line[6:].strip()

                # split by | to get title and priority
                if "|" in task_content:
                    parts = task_content.split("|", 1)
                    title = parts[0].strip()
                    priority = parts[1].strip()
                else:
                    title = task_content
                    priority = None

                tasks.append({"title": title, "priority": priority})

        print(json.dumps(tasks, indent=4))
        return tasks

    def fetch_attio_tasks(self):
        """
        Fetch tasks assigned to the user from Attio
        """
        attio_url = "https://api.attio.com/v2"
        tasks_url = "/tasks"

        url = attio_url + tasks_url

        headers = {"Authorization": f"Bearer {self.attio_api_key}"}

        params = {
            "assignee": self.attio_task_assignee,
            "is_completed": "false",
        }

        response = requests.get(
            url, headers=headers, params=params, timeout=self.timeout
        )
        data = response.json()

        filtered_data = [
            {
                "content_plaintext": task["content_plaintext"],
                "deadline_at": task["deadline_at"],
                "source": "attio",
                "id": task["id"]["task_id"],
            }
            for task in data["data"]
        ]

        print(json.dumps(filtered_data, indent=4))

        return filtered_data

    def fetch_github_issues(self):
        """
        Fetch issues assigned to the user from GitHub
        """
        github_url = "https://api.github.com"
        issues_url = "/issues"

        url = github_url + issues_url

        headers = {
            "Authorization": f"Bearer {self.github_token}",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        params = {"filter": "assigned"}

        response = requests.get(
            url, headers=headers, params=params, timeout=self.timeout
        ).json()
        data = json.dumps(response, indent=4)

        filtered_data = [
            {
                "title": issue["title"],
                "description": issue.get("body"),
                "labels": [label["name"] for label in issue.get("labels", [])],
                "source": f"github.{issue['repository']['full_name']}",
            }
            for issue in response
            if issue.get("repository")
            and issue["repository"].get("full_name")
            not in [
                "farmorsoftware/fluency-backend",
                "farmorsoftware/fluency-monorepo",
            ]
        ]

        print(json.dumps(filtered_data, indent=4))
        return data

    def setup_claude(self):
        """
        Setup the Claude client
        """
        client = anthropic.Anthropic(api_key=self.claude_api_key)
        return client

    def prioritise_and_extend(self):
        # TODO - format and prioritise frogs and todos
        # using claude
        claude = self.setup_claude()
        response = claude.messages.create(
            model=self.claude_model,
            max_tokens=10000,
            messages=[{"role": "user", "content": "hi"}],
        )
        print(response)

    def merge_and_write(self):
        # TODO - consolidate everything, preserve manual todos
        pass


if __name__ == "__main__":
    todo = TodoSync(TodoSync.get_latest_todo_file_name())
    # todo.fetch_attio_tasks()
    todo.prioritise_and_extend()
    # todo.fetch_github_issues()
    # todo.fetch_local_todos()
