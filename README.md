# GitHub Repository Analyser

A command-line Python tool that connects to the GitHub API, retrieves repository metadata, and prints a complete listing of every file in a repository alongside its size.

It was built as my first Python back end project to be uploaded to my GitHub repository to demonstrate and to explore API authentication, the GitHub API, command-line argument parsing, and performance optimisation with the Git Trees API.

## What It Does

When you point this tool at any public GitHub repository, it authenticates with the GitHub API using a Personal Access Token, fetches all repository metadata in a single call, and then retrieves the complete file tree — printing every file path and its size in KB, followed by a summary of total file count and total repository size. Results can optionally be saved to a text file using the `--output` flag.

## Example Output

```
============================================================
REPOSITORY METADATA
============================================================
Name:              fastapi/fastapi
Description:       FastAPI framework, high performance, easy to learn, fast to code, ready for production
Primary Language:  Python
Stars:             95,564
Forks:             8,747
Open Issues:       149
Visibility:        Public
Last Commit:       2026-02-25 10:38:23 UTC

============================================================
FILE LISTING
============================================================
fastapi/__init__.py                                            4.21 KB
fastapi/applications.py                                       18.43 KB
fastapi/background.py                                          1.11 KB
...
============================================================
Total files: 2,879   |   Total size: 32447.92 KB  (31.69 MB)
============================================================
```

---

## Requirements

This project requires Python 3.8 or higher. The following third-party libraries are needed and can be installed with the single pip command below.

```bash
pip install PyGithub python-dotenv
```

You will also need a GitHub Personal Access Token (PAT) to authenticate with the GitHub API. Instructions for creating one are in the [Setup](#setup) section below.

---

## Setup

**Step 1 — Get a GitHub Personal Access Token.**
Go to [https://github.com/settings/tokens](https://github.com/settings/tokens), click *Generate new token*, and choose *Fine-grained token*. Give it a descriptive name, set an expiration date (90 days is a reasonable starting point), and under *Repository permissions* enable *Contents → Read-only*. This is the minimum permission the tool needs — always request only the permissions a script actually requires. Copy the token immediately, as GitHub will only show it to you once.

**Step 2 — Store your token as an environment variable.**
Never paste your token directly into code. Instead, store it in your shell environment so the script can read it at runtime without the secret ever appearing in your source files. Add the following line to your `~/.bashrc` (or `~/.zshrc` on macOS):

```bash
export GITHUB_TOKEN="your_token_here"
```

Then reload your shell configuration:

```bash
source ~/.bashrc
```

**Alternatively, use a `.env` file.** Create a file called `.env` in the same directory as the script and add:

```
GITHUB_TOKEN=your_token_here
```

The script uses `python-dotenv` to load this file automatically. If you use this approach, make sure `.env` is listed in your `.gitignore` so it is never accidentally committed to version control.

**Step 3 — Clone or download this repository**, navigate into the project folder, and you are ready to run.

---

## Usage

The tool accepts the repository URL as a positional argument, with an optional flag to save the output to a file.

**Basic usage** — prints metadata and file listing to the terminal:

```bash
python "Repository Analyser.py" https://github.com/owner/repo
```

**Save output to a text file:**

```bash
python "Repository Analyser.py" https://github.com/owner/repo --output results.txt
```

The tool also accepts `.git` clone URLs (e.g. `https://github.com/owner/repo.git`) and will strip the suffix automatically, so you can paste directly from GitHub's clone button without any editing.

You can view the full help output at any time by running:

```bash
python "Repository Analyser.py" --help
```

---

## How It Works

The tool is built on top of [PyGithub](https://pygithub.readthedocs.io/), a Python library that wraps GitHub's REST API. Authentication uses a Personal Access Token passed through `github.Auth.Token`, which is the modern approach recommended by PyGithub since the older `Github(token)` positional argument was deprecated.

For fetching the file tree, rather than making one API call per directory (which would result in hundreds of requests for a large repository — a pattern known as the N+1 problem), the tool uses GitHub's Git Trees API via `repo.get_git_tree(sha="HEAD", recursive=True)`. This retrieves the entire file tree in a single API call regardless of how deeply nested the repository structure is, making the tool fast and efficient even on large codebases.

The URL parsing step handles both standard browser URLs and `.git` clone URLs using Python's built-in `urllib.parse` module. Basic validation checks that the extracted slug follows the expected `owner/repo` format before making any API calls, so malformed input produces a helpful error message rather than a cryptic API response.

---

## Project Structure

```
GitHub-Repository-Analyser/
├── Repository Analyser.py   # Main script
├── README.md
├── LICENSE
├── .gitignore
└── .env                     # Your token — not committed (excluded by .gitignore)
```

---

## Known Limitations

For extremely large repositories (such as the Linux kernel), GitHub's Git Trees API may return a truncated response. The tool will warn you explicitly if this happens rather than silently returning incomplete results. Private repositories are supported as long as your token has the appropriate permissions — for private repos you will need the broader `repo` scope rather than just `public_repo`.

---

## Built With

- [PyGithub](https://pygithub.readthedocs.io/) — GitHub API wrapper for Python
- [python-dotenv](https://pypi.org/project/python-dotenv/) — Environment variable loading from `.env` files

---

## Licence

This project is licensed under the MIT Licence. See the [LICENSE](LICENSE) file for details.

---

## Author

Gebrialghirmay