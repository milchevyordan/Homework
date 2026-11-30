from collections import Counter
from typing import Any, Dict, List, Optional


class GitHubUser:
    def __init__(
        self,
        username: str,
        followers: int = 0,
        repos: Optional[List[Dict[str, Any]]] = None,
        name: Optional[str] = None,
        avatar_url: Optional[str] = None,
        profile_url: Optional[str] = None,
    ) -> None:
        self.username: str = username
        self.followers: int = followers
        self.repos: List[Dict[str, Any]] = repos or []
        self.name: Optional[str] = name
        self.avatar_url: Optional[str] = avatar_url
        self.profile_url: Optional[str] = profile_url

    @classmethod
    def from_api(cls, user_data: Dict[str, Any], repos: List[Dict[str, Any]]) -> "GitHubUser":
        """Build a GitHubUser from the raw GitHub API user payload and the list of repos."""
        return cls(
            username=user_data.get("login", ""),
            followers=user_data.get("followers", 0),
            repos=repos,
            name=user_data.get("name"),
            avatar_url=user_data.get("avatar_url"),
            profile_url=user_data.get("html_url"),
        )

    @property
    def has_repos(self) -> bool:
        return len(self.repos) > 0

    @property
    def has_followers(self) -> bool:
        return self.followers > 0

    def get_language_counts(self) -> Counter:
        """Return a Counter of language -> number of repos using it. Repos without a language are skipped."""
        return Counter(repo["language"] for repo in self.repos if repo.get("language"))

    def get_most_used_language(self) -> Optional[str]:
        """
        Return the most used language across all repos (by number of repos), or None if no repo has one.
        Ties are broken alphabetically so the result is deterministic.
        """
        counts = self.get_language_counts()
        if not counts:
            return None
        # Sort explicitly by count descending, then language name ascending, and pick the first
        sorted_languages = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        return sorted_languages[0][0]

    def get_all_languages(self) -> List[str]:
        """Return all languages used across repos, sorted by usage (most used first)."""
        counts = self.get_language_counts()
        return sorted(counts, key=lambda lang: (-counts[lang], lang))

    def to_dict(self) -> Dict[str, Any]:
        counts = self.get_language_counts()
        messages: Dict[str, str] = {}
        if not self.has_followers:
            messages["followers"] = f"{self.username} does not have any followers yet."
        if not self.has_repos:
            messages["repos"] = f"{self.username} does not have any public repositories."
        elif not counts:
            messages["languages"] = f"None of {self.username}'s repositories have a detected language."

        return {
            "username": self.username,
            "name": self.name,
            "avatar_url": self.avatar_url,
            "profile_url": self.profile_url,
            "followers": self.followers,
            "repos": self.repos,
            "repo_count": len(self.repos),
            "most_used_language": self.get_most_used_language(),
            "languages": [{"name": lang, "count": counts[lang]} for lang in self.get_all_languages()],
            "messages": messages,
        }
