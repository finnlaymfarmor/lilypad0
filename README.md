### Welcome to the multi-task, markdown UI app!

*Few things to be aware of to get started*
- This app is designed to handle multiple tasks in a single interface.
- You can create, edit, and manage tasks using markdown syntax.
- Currently it pulls from Attio, your local markdown todo file, and GitHub issues.

**There are a couple of scripts that you need to be aware of.**
*latest.sh* -> This script opens your latest todos markdown file. This is only personal todos, and not from other apps. The main script pulls your todos to populate the parent reference file.
*newdateNotes.sh* -> This script will take only un-completed todos from latest[-1] todo markdown file, and populate with the latest date.
