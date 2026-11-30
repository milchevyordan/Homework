from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app
from github_user import GitHubUser
from github_api import GitHubAPIError

client = TestClient(app)


def test_get_user_missing_username():
    response = client.get("/api/user?username=   ")
    assert response.status_code == 400
    assert response.json()["detail"] == "Please provide a GitHub username."


@patch("main.get_user_repos")
@patch("main.get_user_data")
def test_get_user_success(mock_get_user_data, mock_get_user_repos):
    mock_get_user_data.return_value = {
        "login": "octocat",
        "name": "The Octocat",
        "followers": 100,
        "avatar_url": "https://example.com/avatar.png",
        "html_url": "https://github.com/octocat",
    }
    mock_get_user_repos.return_value = [
        {"name": "repo1", "language": "Python", "url": "https://github.com/octocat/repo1", "description": "Test", "stars": 10, "fork": False},
        {"name": "repo2", "language": "Python", "url": "https://github.com/octocat/repo2", "description": "Test 2", "stars": 5, "fork": False},
        {"name": "repo3", "language": "JavaScript", "url": "https://github.com/octocat/repo3", "description": "Test 3", "stars": 2, "fork": False},
    ]

    response = client.get("/api/user?username=octocat")
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "octocat"
    assert data["followers"] == 100
    assert data["repo_count"] == 3
    assert data["most_used_language"] == "Python"
    assert len(data["languages"]) == 2
    assert data["languages"][0]["name"] == "Python"
    assert data["languages"][0]["count"] == 2


@patch("main.get_user_data")
def test_get_user_not_found(mock_get_user_data):
    mock_get_user_data.side_effect = GitHubAPIError("User not found", status_code=404)

    response = client.get("/api/user?username=nonexistent")
    assert response.status_code == 404
    assert "does not exist" in response.json()["detail"]


@patch("main.get_user_data")
def test_get_user_rate_limit(mock_get_user_data):
    mock_get_user_data.side_effect = GitHubAPIError("Rate limit exceeded", status_code=429)

    response = client.get("/api/user?username=octocat")
    assert response.status_code == 429
    assert response.json()["detail"] == "Rate limit exceeded"


def test_github_user_language_tie_breaking():
    # Test that ties are broken alphabetically
    user = GitHubUser(
        "testuser",
        repos=[
            {"name": "r1", "language": "BetaLang"},
            {"name": "r2", "language": "AlphaLang"},
            {"name": "r3", "language": "BetaLang"},
            {"name": "r4", "language": "AlphaLang"},
        ],
    )
    # Both AlphaLang and BetaLang have count 2. Alphabetically AlphaLang should come first.
    assert user.get_most_used_language() == "AlphaLang"
    all_langs = user.get_all_languages()
    assert all_langs[0] == "AlphaLang"
    assert all_langs[1] == "BetaLang"


def test_github_user_empty_states():
    user = GitHubUser("emptyuser", followers=0, repos=[])
    assert user.has_followers is False
    assert user.has_repos is False
    assert user.get_most_used_language() is None
    d = user.to_dict()
    assert "followers" in d["messages"]
    assert "repos" in d["messages"]
