# Script Workflow: Repository Analyser.py

This document walks through the script section by section, explaining what each block of code does, why it was written that way, and what role it plays in the overall flow of the program. It is intended as a companion to the script itself for anyone reading the code for the first time.

---

## Lines 1–3: Importing the Necessary Libraries

```python
import os
from urllib.parse import urlparse
from github import Github, Auth
```

Before any script can run, Python needs to load the external tools it is going to use. These three import statements bring in everything the script depends on.

`os` is part of Python's standard library — it gives the script access to the operating system's environment, which is how the script will later read the `GITHUB_TOKEN` variable that holds the API credential. It is a built-in module that requires no separate installation.

`urlparse` is imported from Python's `urllib.parse` module, also part of the standard library. Its job is to take a URL string like `https://github.com/fastapi/fastapi` and break it apart into its individual components — scheme, host, path, and so on — so the script can extract just the part it needs (`fastapi/fastapi`) without fragile string manipulation.

`Github` and `Auth` are imported from the `PyGithub` third-party library. `Github` is the main entry point for talking to GitHub's API, and `Auth` is the authentication module that wraps the personal access token in the structured format that modern versions of PyGithub require.

---

## Lines 5–11: Reading and Validating the API Token

```python
token = os.environ.get("GITHUB_TOKEN")

if not token:
    raise ValueError("GITHUB_TOKEN environment variable is not set. Please set it before running this script.")
```

This section retrieves the GitHub Personal Access Token from the operating system's environment variables rather than from the script itself. Storing secrets directly in source code is a serious security risk — if the code were ever shared or uploaded to a public repository, the token would be exposed. By keeping it in the environment, the credential lives outside the codebase entirely.

`os.environ` behaves like a Python dictionary containing all the environment variables currently active in the shell session. Using `.get("GITHUB_TOKEN")` is safer than accessing it directly with square brackets (`os.environ["GITHUB_TOKEN"]`) because `.get()` returns `None` if the variable does not exist, whereas direct access would crash the script with a `KeyError`. The `if not token` check then catches that `None` case and raises a `ValueError` with a clear, human-readable message — so if someone tries to run the script without setting the token first, they receive a helpful explanation rather than a confusing crash.

---

## Lines 13–17: Authenticating with the GitHub API

```python
auth = Auth.Token(token)
g = Github(auth=auth)
```

With the token retrieved, these two lines establish the authenticated connection to GitHub's API.

`Auth.Token(token)` wraps the raw token string in PyGithub's structured authentication object. This two-step approach — creating an `auth` object first, then passing it to `Github()` — is the modern pattern introduced in newer versions of PyGithub, replacing the older `Github(token)` positional argument that was deprecated. Using the current approach ensures the script will continue to work as PyGithub evolves.

`g = Github(auth=auth)` creates the main GitHub client object. Think of `g` as an open, authenticated door to GitHub's API — every subsequent API call in the script is made through this object.

---

## Lines 23–27: Accepting the Repository URL from the User

```python
repo_url = input("Please enter the GitHub repository URL (e.g. https://github.com/owner/repo): ").strip()
```

This single line pauses the script and waits for the user to type a URL and press Enter. The `input()` function displays the prompt message and then returns whatever the user typed as a string. The `.strip()` call chained onto the end removes any accidental leading or trailing whitespace or newline characters that might have crept in if the user pasted the URL from their clipboard — a small defensive measure that prevents hard-to-diagnose failures caused by invisible characters.

---

## Lines 32–49: Parsing, Cleaning, and Validating the URL

```python
parsed = urlparse(repo_url)
repo_slug = parsed.path.strip("/")

if repo_slug.endswith(".git"):
    repo_slug = repo_slug[:-4]

if "/" not in repo_slug or len(repo_slug.split("/")) != 2:
    raise ValueError(f"Could not extract a valid owner/repo from the URL you entered: '{repo_url}'")
```

This section bridges the gap between the URL format a human naturally uses and the format the GitHub API actually requires. A user might type `https://github.com/fastapi/fastapi`, but PyGithub's `get_repo()` method needs only `fastapi/fastapi` — the `owner/repo` slug without the domain or any surrounding slashes.

`urlparse()` dissects the URL into its components and `.path` extracts just the path portion (e.g. `/fastapi/fastapi`). The `.strip("/")` removes the leading forward slash, producing the clean slug.

The `.git` check handles a very common user mistake: copying the clone URL from GitHub's interface, which ends in `.git` (e.g. `https://github.com/fastapi/fastapi.git`). The `.git` suffix is a Git protocol concept used when cloning a repository — it has no meaning to GitHub's REST API, which would respond with a 404 error if sent a slug like `fastapi/fastapi.git`. The fix strips the last four characters when that suffix is detected.

Finally, the validation check confirms the resulting slug contains exactly one forward slash, meaning it follows the expected `owner/repo` pattern. If the URL was completely malformed — say the user typed just a word, or a non-GitHub URL — this check catches the problem early and raises a `ValueError` with a message that points directly at the input that caused the issue, rather than letting a confusing API error surface later.

---

## Line 55: Loading the Repository Object

```python
repo = g.get_repo(repo_slug)
```

This single line makes an API call to GitHub and returns a `Repository` object, stored in the variable `repo`. Despite being just one line, it is doing meaningful work — it sends an authenticated HTTP request to GitHub's API, receives a JSON response containing all of the repository's metadata, and PyGithub automatically maps every field in that response onto the corresponding Python attributes of the `repo` object.

From this point on, `repo` is the gateway to everything the script needs to know about the repository. Properties like `repo.stargazers_count`, `repo.language`, and `repo.full_name` are all available immediately without any further API calls, because they were all included in this single response.

---

## Lines 61–80: Displaying Repository Metadata

```python
print("\n" + "="*60)
print("REPOSITORY METADATA")
print("="*60)
print(f"Name:              {repo.full_name}")
print(f"Description:       {repo.description or 'No description provided'}")
print(f"Primary Language:  {repo.language or 'Not specified'}")
print(f"Stars:             {repo.stargazers_count:,}")
print(f"Forks:             {repo.forks_count:,}")
print(f"Open Issues:       {repo.open_issues_count:,}")
print(f"Visibility:        {'Private' if repo.private else 'Public'}")

last_commit = repo.get_commits().get_page(0)[0]
last_commit_date = last_commit.commit.author.date
print(f"Last Commit:       {last_commit_date.strftime('%Y-%m-%d %H:%M:%S UTC')}")
```

This section formats and prints the repository's core metadata as a readable panel. A few design decisions here are worth understanding.

The `or` expressions — such as `repo.description or 'No description provided'` — handle the case where a GitHub field has not been filled in. When a repository has no description, GitHub's API returns `None` for that field rather than an empty string. Printing `None` directly would look odd, so the `or` operator provides a meaningful fallback: if the value is `None` (which Python treats as falsy), the expression evaluates to the fallback string instead.

The `:,` format specifier inside the f-strings for stars, forks, and issues inserts comma separators into large numbers automatically — so `95564` is displayed as `95,564`, which is considerably easier to read at a glance.

The last commit date requires a slightly different approach from the other properties, because GitHub does not expose it as a simple attribute on the repository object. Instead, `repo.get_commits()` returns a `PaginatedList` — a lazy sequence that fetches commit data in pages only when requested, avoiding the cost of loading an entire commit history. Calling `.get_page(0)[0]` fetches only the first page and takes its first element, which is always the most recent commit. The `.commit.author.date` chain navigates to the timestamp, and `.strftime('%Y-%m-%d %H:%M:%S UTC')` formats it from a raw Python `datetime` object into a clean, human-readable string.

---

## Lines 86–88: File Listing Header

```python
print("\n" + "="*60)
print("FILE LISTING")
print("="*60)
```

A straightforward visual separator that marks the transition from the metadata panel to the file listing below it. The `"="*60` syntax repeats the equals sign character 60 times, creating a horizontal rule that helps the eye parse the output as distinct sections.

---

## Lines 98–106: Fetching the Complete File Tree

```python
git_tree = repo.get_git_tree(sha="HEAD", recursive=True)

if git_tree.truncated:
    print("⚠️  Warning: This repository is very large and the file listing")
    print("   has been truncated by GitHub. Results may be incomplete.")
```

This is one of the most important technical decisions in the script, and it replaces what would otherwise be a much slower approach. The naive way to list all files in a repository is to call `repo.get_contents("")` for the root directory, then make an additional API call for each subdirectory encountered — one call per folder. For a repository with hundreds of nested directories like FastAPI, this can mean 200 or more separate round trips to GitHub's servers, each adding latency. This is a well-known performance anti-pattern called the N+1 problem.

`repo.get_git_tree(sha="HEAD", recursive=True)` solves this entirely by using GitHub's Git Trees API, which returns the complete file tree — every file and directory at every level of nesting — in a single API call. GitHub does all the traversal work on its own servers and sends back one comprehensive response. The `sha="HEAD"` argument tells GitHub to use the latest commit on the default branch as the reference point, and `recursive=True` (a Python boolean, not the string `"true"`) instructs it to include all nested subdirectories.

The `truncated` check immediately after handles an edge case: for extremely large repositories, GitHub's response has a size limit and it may not be able to include every file in a single response. If this limit is hit, `git_tree.truncated` is set to `True`. Rather than silently returning an incomplete listing, the script explicitly warns the user — a small but important piece of defensive design.

---

## Lines 111–127: Iterating the Tree and Printing Each File

```python
total_files = 0
total_size = 0

for element in git_tree.tree:
    if element.type == "blob":
        size_bytes = element.size or 0
        size_kb = size_bytes / 1024

        print(f"{element.path:<70} {size_kb:>8.2f} KB")
        total_files += 1
        total_size += size_bytes
```

`total_files` and `total_size` are initialised to zero here so they can act as running accumulators — incremented with each file encountered — before being used in the summary at the very end.

The `for` loop iterates over every element in the tree response. Crucially, the tree contains both files and directories, and the script only wants to print files. In Git's internal terminology, a file is called a "blob" and a directory is called a "tree" — so `if element.type == "blob"` filters out all directory entries, leaving only actual files.

`element.size or 0` is another defensive fallback. For certain special entries like Git submodules, the size field can be `None`, and trying to do arithmetic on `None` would cause a `TypeError` crash. The `or 0` ensures a safe numeric default.

The `size_bytes / 1024` converts the raw byte count into kilobytes, which is a more human-readable unit for the sizes typically encountered in a codebase.

The f-string format `{element.path:<70}` left-aligns the file path in a 70-character wide column, and `{size_kb:>8.2f}` right-aligns the size as a floating-point number with two decimal places in an 8-character wide column. Together these two alignment specifiers ensure that regardless of how long or short any filename is, the size column always lines up neatly on the right — producing a clean two-column table rather than a ragged scatter of numbers.

---

## Lines 130–132: Summary Footer

```python
print("="*60)
print(f"Total files: {total_files:,}   |   Total size: {total_size / 1024:.2f} KB  ({total_size / (1024**2):.2f} MB)")
print("="*60)
```

After the loop has finished processing every file, this section prints the accumulated totals as a closing summary. The total size is expressed in both KB and MB — dividing by `1024` gives kilobytes, and dividing by `1024**2` (which is `1024 × 1024 = 1,048,576`) gives megabytes. Showing both units is a deliberate usability choice: a number like `32447.92 KB` is not intuitively meaningful, but `31.69 MB` is immediately understandable. Providing both gives the reader both precision and context.

---

## Overall Data Flow

To see the script as a whole, it is worth tracing the single path that data follows from start to finish. The user provides a URL → the URL is parsed and cleaned into a slug → the slug is sent to GitHub's API to retrieve the repository object → the repository object's properties are printed as metadata → a second API call fetches the entire file tree in one request → the tree is iterated, files are filtered and printed, and their sizes are accumulated → the accumulated totals are printed as a summary. Every step feeds naturally into the next, and each piece of validation or error handling along the way is designed to produce a clear, useful message if something goes wrong rather than allowing a cryptic failure to surface unexpectedly.
