import os
from typing import Any, Dict, List, Optional
import requests

BASE_URL: str = "https://api.github.com"
TIMEOUT: int = 10
PER_PAGE: int = 100


class GitHubAPIError(Exception):
    """Raised when GitHub responds with something other than success / not found."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _headers() -> Dict[str, str]:
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _get(url: str, params: Optional[Dict[str, Any]] = None) -> Any:
    try:
        response = requests.get(url, headers=_headers(), params=params, timeout=TIMEOUT)
    except requests.RequestException as exc:
        raise GitHubAPIError(f"Could not reach GitHub: {exc}") from exc

    if response.status_code == 404:
        raise GitHubAPIError("GitHub user does not exist.", status_code=404)
    if response.status_code in (403, 429) and response.headers.get("X-RateLimit-Remaining") == "0":
        raise GitHubAPIError(
            "GitHub API rate limit exceeded. Please try again later.", status_code=429
        )
    if not response.ok:
        raise GitHubAPIError(f"GitHub API returned an error ({response.status_code}).")
    return response.json()


def get_user_data(username: str) -> Dict[str, Any]:
    """
    Call the GitHub API and return a dict with the user's data.
    """
    return _get(f"{BASE_URL}/users/{username}")


def get_user_repos(username: str) -> List[Dict[str, Any]]:
    """
    Call the GitHub API and return a list of dicts (repo name, language/technology),
    following pagination so all public repos are returned.
    """
    repos: List[Dict[str, Any]] = []
    page: int = 1
    while True:
        try:
            data = _get(
                f"{BASE_URL}/users/{username}/repos",
                params={"per_page": PER_PAGE, "page": page, "sort": "updated"},
            )
        except GitHubAPIError as exc:
            if exc.status_code == 404 and page > 1:
                break
            raise
        if not data:
            break

        repos.extend(
            {
                "name": repo.get("name"),
                "language": repo.get("language"),
                "url": repo.get("html_url"),
                "description": repo.get("description"),
                "stars": repo.get("stargazers_count", 0),
                "fork": repo.get("fork", False),
            }
            for repo in data
        )

        if len(data) < PER_PAGE:
            break
        page += 1
    return repos
