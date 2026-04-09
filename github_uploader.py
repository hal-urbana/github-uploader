import subprocess
import sys
import os
import shutil

def run_command(command, check=True):
    print(f"Running: {' '.join(command)}")
    result = subprocess.run(command, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"Error: {result.stderr}")
        sys.exit(result.returncode)
    return result

def get_gitlab_url(slug):
    # Try to find the project in glab
    result = run_command(["glab", "api", f"projects/hal%2F{slug}"])
    import json
    project = json.loads(result.stdout)
    return project["http_url_to_repo"]

def ensure_github_repo(slug):
    # Check if repo exists on GitHub
    check = run_command(["gh", "repo", "view", f"hal-urbana/{slug}"], check=False)
    if check.returncode != 0:
        print(f"Creating GitHub repository: hal-urbana/{slug}")
        run_command(["gh", "repo", "create", slug, "--public", "--confirm"])
    else:
        print(f"GitHub repository hal-urbana/{slug} already exists.")

def mirror_repo(gitlab_url, slug):
    temp_dir = f"/tmp/mirror_{slug}"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    
    # Clone mirror
    run_command(["git", "clone", "--mirror", gitlab_url, temp_dir])
    
    # Push to GitHub
    github_url = f"https://github.com/hal-urbana/{slug}.git"
    os.chdir(temp_dir)
    run_command(["git", "push", "--mirror", github_url])
    
    # Cleanup
    shutil.rmtree(temp_dir)

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 github_uploader.py <gitlab-repo-slug>")
        sys.exit(1)
    
    slug = sys.argv[1]
    gitlab_url = get_gitlab_url(slug)
    print(f"Found GitLab repo: {gitlab_url}")
    
    ensure_github_repo(slug)
    mirror_repo(gitlab_url, slug)
    print(f"Successfully mirrored {slug} to GitHub!")

if __name__ == "__main__":
    main()
