# Homework
run backend with

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd backend
uvicorn main:app --reload

run tests with
python3 -m pytest --verbose


how data flows when you enter a username and click Search:
1. frontend trigger - input with name="githubUsername" is connected with ngSubmit and clicking Search / submit button triggers search() function in app.component.ts
2. github.service.ts makes HTTP GET request with ?username=... to the backend api defined in apiUrl
3. backend processing - main.py receives the request and calls github api to receive user data
   1. if github api is not available we raise exception 
   2. if user is not found we raise error
   3. if user is found we continue to get user repos in a separate request 
4. Github_user computes and returns structured json response for frontend
5. app.component.html receives the data and re-renders the page instantly and displays avatar, profile name, statistics cards, technologies used and repositories