import os
import argparse
from urllib.parse import urlparse
from github import Github, Auth

parser = argparse.ArgumentParser(
    description="Analyse a GitHub repository: display metadata and list all files with sizes.",
    epilog="Example: python 'Repository Analyser.py' https://github.com/owner/repo"
)

parser.add_argument(
    "repo_url",
    help="The full GitHub repository URL (e.g. https://github.com/owner/repo or ending in .git)"
)

parser.add_argument(
    "--output",
    help="Optional: save results to a file instead of printing to the terminal",
    default=None
)

args = parser.parse_args()

if args.output:
    output_file = open(args.output, "w", encoding="utf-8")
    print(f"Saving results to: {args.output}")  
else:
    output_file = None  

def output(message=""):
    """
    A small helper function that wraps print() so we don't have to
    remember to pass 'file=output_file' every single time.
    Calling output("hello") will print to the file if one was specified,
    or to the terminal if not.
    """
    print(message, file=output_file)

token = os.environ.get("GITHUB_TOKEN")

if not token:
    raise ValueError("GITHUB_TOKEN environment variable is not set. Please set it before running this script.")

auth = Auth.Token(token)
g = Github(auth=auth)

repo_url = args.repo_url.strip()

parsed = urlparse(repo_url)
repo_slug = parsed.path.strip("/")

if repo_slug.endswith(".git"):
    repo_slug = repo_slug[:-4] 

if "/" not in repo_slug or len(repo_slug.split("/")) != 2:
    raise ValueError(f"Could not extract a valid owner/repo from the URL you entered: '{repo_url}'")

repo = g.get_repo(repo_slug)

output("\n" + "="*60)
output("REPOSITORY METADATA")
output("="*60)
output(f"Name:              {repo.full_name}")
output(f"Description:       {repo.description or 'No description provided'}")
output(f"Primary Language:  {repo.language or 'Not specified'}")
output(f"Stars:             {repo.stargazers_count:,}")   
output(f"Forks:             {repo.forks_count:,}")
output(f"Open Issues:       {repo.open_issues_count:,}")
output(f"Visibility:        {'Private' if repo.private else 'Public'}")

last_commit = repo.get_commits().get_page(0)[0]
last_commit_date = last_commit.commit.author.date
output(f"Last Commit:       {last_commit_date.strftime('%Y-%m-%d %H:%M:%S UTC')}")

output("\n" + "="*60)
output("FILE LISTING")
output("="*60)

git_tree = repo.get_git_tree(sha="HEAD", recursive=True)

if git_tree.truncated:
    output("⚠️  Warning: This repository is very large and the file listing")
    output("   has been truncated by GitHub. Results may be incomplete.")

total_files = 0
total_size = 0

for element in git_tree.tree:
    if element.type == "blob":
        size_bytes = element.size or 0
        size_kb = size_bytes / 1024

        output(f"{element.path:<70} {size_kb:>8.2f} KB")
        total_files += 1
        total_size += size_bytes

output("="*60)
output(f"Total files: {total_files:,}   |   Total size: {total_size / 1024:.2f} KB  ({total_size / (1024**2):.2f} MB)")
output("="*60)

if output_file:
    output_file.close()
    print(f"Done. Results saved to: {args.output}")