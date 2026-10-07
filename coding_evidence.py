import json
import requests
from urllib.parse import urlparse
from datetime import datetime, timezone, timedelta


# ============================================
# 1. EXTRACT GITHUB USERNAME
# ============================================

def extract_github_username(github_url):

    parsed = urlparse(github_url)

    parts = parsed.path.strip("/").split("/")

    if len(parts) >= 1 and parts[0]:
        return parts[0]

    return None


# ============================================
# 2. GET GITHUB PROFILE
# ============================================

def get_github_profile(github_url):

    username = extract_github_username(github_url)

    if not username:
        return {
            "error": "Invalid GitHub URL"
        }

    url = f"https://api.github.com/users/{username}/repos"

    try:

        response = requests.get(
            url,
            params={
                "per_page": 100,
                "sort": "updated"
            },
            timeout=10
        )

    except requests.RequestException as e:

        return {
            "error": f"GitHub connection error: {e}"
        }

    if response.status_code != 200:

        return {
            "error": "GitHub user not found or API request failed"
        }

    repositories = response.json()

    result = {
        "username": username,
        "repositories": [],
        "languages": {},
        "recent_activity": 0,
        "recent_commits": 0
    }

    since_date = (
        datetime.now(timezone.utc)
        - timedelta(days=30)
    )

    # ========================================
    # PROCESS REPOSITORIES
    # ========================================

    for repo in repositories:

        # Ignore forked repositories
        if repo.get("fork"):
            continue

        repo_name = repo.get("name")
        description = repo.get("description")
        language = repo.get("language")

        # ------------------------------------
        # Recent repository activity
        # ------------------------------------

        updated_at = repo.get("updated_at")

        if updated_at:

            try:

                updated_date = datetime.fromisoformat(
                    updated_at.replace("Z", "+00:00")
                )

                days_since_update = (
                    datetime.now(timezone.utc)
                    - updated_date
                ).days

                if days_since_update <= 30:

                    result["recent_activity"] += 1

            except ValueError:

                pass

        # ------------------------------------
        # Repository information
        # ------------------------------------

        result["repositories"].append({
            "name": repo_name,
            "description": description,
            "language": language,
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0)
        })

        # ------------------------------------
        # Count languages
        # ------------------------------------

        if language:

            result["languages"][language] = (
                result["languages"].get(language, 0) + 1
            )

        # ------------------------------------
        # Recent commits
        # ------------------------------------

        commits_url = (
            f"https://api.github.com/repos/"
            f"{username}/{repo_name}/commits"
        )

        try:

            commit_response = requests.get(
                commits_url,
                params={
                    "author": username,
                    "since": since_date.isoformat(),
                    "per_page": 100
                },
                timeout=10
            )

            if commit_response.status_code == 200:

                commits = commit_response.json()

                result["recent_commits"] += len(commits)

        except requests.RequestException:

            pass

    return result


# ============================================
# 3. DETECT TECHNOLOGIES
# ============================================

def detect_technologies(repositories):

    technologies = {}

    technology_keywords = [
        "python",
        "javascript",
        "typescript",
        "react",
        "node",
        "node.js",
        "fastapi",
        "django",
        "flask",
        "java",
        "spring",
        "c++",
        "c#",
        "html",
        "css",
        "sql",
        "mysql",
        "postgresql",
        "mongodb",
        "docker",
        "kubernetes",
        "aws",
        "firebase",
        "figma"
    ]

    for repo in repositories:

        text = (
            str(repo.get("name", "")) + " " +
            str(repo.get("description", ""))
        ).lower()

        for technology in technology_keywords:

            if technology in text:

                technologies[technology] = (
                    technologies.get(technology, 0) + 1
                )

    return technologies


# ============================================
# 4. GENERATE GITHUB EVIDENCE
# ============================================

def generate_github_evidence(profile):

    evidence = []

    languages = profile.get(
        "languages",
        {}
    )

    repositories = profile.get(
        "repositories",
        []
    )

    # ----------------------------------------
    # Language evidence
    # ----------------------------------------

    for language, count in languages.items():

        if count >= 5:

            strength = 90

        elif count >= 3:

            strength = 80

        elif count >= 2:

            strength = 65

        else:

            strength = 50

        evidence.append({
            "skill": language,
            "source": "GitHub",
            "evidence_type": "repository",
            "strength": strength,
            "reason": (
                f"{language} detected in "
                f"{count} repositories"
            )
        })

    # ----------------------------------------
    # Technology evidence
    # ----------------------------------------

    technologies = detect_technologies(
        repositories
    )

    for technology, count in technologies.items():

        if count >= 3:

            tech_strength = 85

        elif count >= 2:

            tech_strength = 70

        else:

            tech_strength = 50

        evidence.append({
            "skill": technology,
            "source": "GitHub",
            "evidence_type": "technology",
            "strength": tech_strength,
            "reason": (
                f"{technology} mentioned in "
                f"{count} repositories"
            )
        })

    # ----------------------------------------
    # Project experience
    # ----------------------------------------

    project_count = len(repositories)

    if project_count >= 5:

        project_strength = 80

    elif project_count >= 3:

        project_strength = 65

    elif project_count >= 1:

        project_strength = 50

    else:

        project_strength = 0

    evidence.append({
        "skill": "Project Experience",
        "source": "GitHub",
        "evidence_type": "project_count",
        "strength": project_strength,
        "reason": (
            f"{project_count} public repositories found"
        )
    })

    # ----------------------------------------
    # Recent repository activity
    # ----------------------------------------

    recent_activity = profile.get(
        "recent_activity",
        0
    )

    if recent_activity >= 5:

        activity_strength = 90

    elif recent_activity >= 3:

        activity_strength = 75

    elif recent_activity >= 1:

        activity_strength = 60

    else:

        activity_strength = 30

    evidence.append({
        "skill": "Coding Activity",
        "source": "GitHub",
        "evidence_type": "recent_activity",
        "strength": activity_strength,
        "reason": (
            f"{recent_activity} repositories updated "
            "in the last 30 days"
        )
    })

    # ----------------------------------------
    # Recent commits
    # ----------------------------------------

    recent_commits = profile.get(
        "recent_commits",
        0
    )

    if recent_commits >= 20:

        commit_strength = 95

    elif recent_commits >= 10:

        commit_strength = 85

    elif recent_commits >= 5:

        commit_strength = 70

    elif recent_commits >= 1:

        commit_strength = 55

    else:

        commit_strength = 25

    evidence.append({
        "skill": "Git Commit Activity",
        "source": "GitHub",
        "evidence_type": "commits",
        "strength": commit_strength,
        "reason": (
            f"{recent_commits} commits found "
            "in the last 30 days"
        )
    })

    # ----------------------------------------
    # Project engagement
    # ----------------------------------------

    total_stars = sum(
        repo.get("stars", 0)
        for repo in repositories
    )

    total_forks = sum(
        repo.get("forks", 0)
        for repo in repositories
    )

    engagement_strength = min(
        100,
        (total_stars * 2) + total_forks
    )

    evidence.append({
        "skill": "Project Engagement",
        "source": "GitHub",
        "evidence_type": "stars_forks",
        "strength": engagement_strength,
        "reason": (
            f"{total_stars} total stars and "
            f"{total_forks} total forks"
        )
    })

    return evidence


# ============================================
# 5. GET LEETCODE PROFILE
# ============================================

def get_leetcode_profile(leetcode_username):

    url = "https://leetcode.com/graphql"

    query = """
    query userProfile($username: String!) {
        matchedUser(username: $username) {
            username
            submitStatsGlobal {
                acSubmissionNum {
                    difficulty
                    count
                }
            }
        }
    }
    """

    payload = {
        "query": query,
        "variables": {
            "username": leetcode_username
        }
    }

    headers = {
        "Content-Type": "application/json",
        "User-Agent": "CareerLens"
    }

    try:

        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=15
        )

    except requests.RequestException as e:

        return {
            "error": f"LeetCode connection error: {e}"
        }

    if response.status_code != 200:

        return {
            "error": "Unable to connect to LeetCode"
        }

    try:

        data = response.json()

    except ValueError:

        return {
            "error": "Invalid response from LeetCode"
        }

    user = data.get("data", {}).get(
        "matchedUser"
    )

    if not user:

        return {
            "error": "LeetCode username not found"
        }

    stats = user.get(
        "submitStatsGlobal",
        {}
    )

    submissions = stats.get(
        "acSubmissionNum",
        []
    )

    result = {
        "username": leetcode_username,
        "easy": 0,
        "medium": 0,
        "hard": 0,
        "total_solved": 0
    }

    for item in submissions:

        difficulty = item.get(
            "difficulty",
            ""
        )

        count = item.get(
            "count",
            0
        )

        if difficulty == "Easy":

            result["easy"] = count

        elif difficulty == "Medium":

            result["medium"] = count

        elif difficulty == "Hard":

            result["hard"] = count

    result["total_solved"] = (
        result["easy"]
        + result["medium"]
        + result["hard"]
    )

    return result


# ============================================
# 6. GENERATE LEETCODE EVIDENCE
# ============================================

def generate_leetcode_evidence(profile):

    evidence = []

    if "error" in profile:

        return [{
            "skill": "LeetCode",
            "source": "LeetCode",
            "evidence_type": "profile",
            "strength": 0,
            "reason": profile["error"]
        }]

    total_solved = profile.get(
        "total_solved",
        0
    )

    easy = profile.get(
        "easy",
        0
    )

    medium = profile.get(
        "medium",
        0
    )

    hard = profile.get(
        "hard",
        0
    )

    # ----------------------------------------
    # Overall LeetCode evidence
    # ----------------------------------------

    if total_solved >= 300:

        strength = 95

    elif total_solved >= 200:

        strength = 90

    elif total_solved >= 100:

        strength = 80

    elif total_solved >= 50:

        strength = 70

    elif total_solved >= 20:

        strength = 55

    elif total_solved >= 1:

        strength = 40

    else:

        strength = 20

    evidence.append({
        "skill": "Problem Solving",
        "source": "LeetCode",
        "evidence_type": "problems_solved",
        "strength": strength,
        "reason": (
            f"{total_solved} problems solved"
        )
    })

    # ----------------------------------------
    # Medium problem evidence
    # ----------------------------------------

    if medium >= 100:

        medium_strength = 95

    elif medium >= 50:

        medium_strength = 85

    elif medium >= 20:

        medium_strength = 70

    elif medium >= 5:

        medium_strength = 55

    elif medium >= 1:

        medium_strength = 40

    else:

        medium_strength = 20

    evidence.append({
        "skill": "Medium Problem Solving",
        "source": "LeetCode",
        "evidence_type": "medium_problems",
        "strength": medium_strength,
        "reason": (
            f"{medium} medium problems solved"
        )
    })

    # ----------------------------------------
    # Hard problem evidence
    # ----------------------------------------

    if hard >= 50:

        hard_strength = 100

    elif hard >= 20:

        hard_strength = 90

    elif hard >= 10:

        hard_strength = 80

    elif hard >= 5:

        hard_strength = 65

    elif hard >= 1:

        hard_strength = 50

    else:

        hard_strength = 20

    evidence.append({
        "skill": "Advanced Problem Solving",
        "source": "LeetCode",
        "evidence_type": "hard_problems",
        "strength": hard_strength,
        "reason": (
            f"{hard} hard problems solved"
        )
    })

    return evidence


# ============================================
# 7. MAIN PROGRAM
# ============================================

if __name__ == "__main__":

    # ----------------------------------------
    # GitHub
    # ----------------------------------------

    github_url = input(
        "Enter GitHub URL: "
    ).strip()

    github_profile = get_github_profile(
        github_url
    )

    print("\nGitHub Profile:")

    print(
        json.dumps(
            github_profile,
            indent=2
        )
    )

    github_evidence = []

    if "error" not in github_profile:

        github_evidence = (
            generate_github_evidence(
                github_profile
            )
        )

    # ----------------------------------------
    # LeetCode
    # ----------------------------------------

    leetcode_username = input(
        "\nEnter LeetCode username "
        "(press Enter to skip): "
    ).strip()

    leetcode_profile = None
    leetcode_evidence = []

    if leetcode_username:

        leetcode_profile = (
            get_leetcode_profile(
                leetcode_username
            )
        )

        print("\nLeetCode Profile:")

        print(
            json.dumps(
                leetcode_profile,
                indent=2
            )
        )

        leetcode_evidence = (
            generate_leetcode_evidence(
                leetcode_profile
            )
        )

    # ----------------------------------------
    # Combined Coding Evidence
    # ----------------------------------------

    combined_evidence = (
        github_evidence
        + leetcode_evidence
    )

    print("\n========================================")
    print("COMBINED CODING EVIDENCE")
    print("========================================")

    print(
        json.dumps(
            combined_evidence,
            indent=2
        )
    )