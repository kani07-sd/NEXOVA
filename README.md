# NEXOVA – From Student to Skilled Professional

NEXOVA is a local Flask + SQLite student growth platform. This update expands the year-wise learning roadmaps and adds a profile-based academic-year switcher.

## Main update: one account for all four years

- Register once and continue using the same email and password throughout your degree.
- Open **Profile & Academic Settings** in the sidebar, just above Log out.
- Change the current academic year to First, Second, Third or Final Year.
- Saving the profile takes you directly to the selected year's dashboard.
- Checklist progress is stored by student + academic year + task. Switching years does not delete or reset previous-year checklist completion.
- Journal entries, projects, test attempts and application records remain in the same account.

## Year-wise learning

### First Year
- Visual game arcade: visual pattern puzzles, bug hunts, logic challenges, memory and sequence games.
- Detailed LinkedIn and GitHub profile setup guides.
- Project presentation, paper presentation, hackathon workflow and beginner resume.
- C, Python, Java and AI career awareness only; deep programming is not required in this year.

### Second Year
- Detailed Python subtopics: setup, variables, data types, operators, strings, conditions, loops, functions, collections, comprehensions, recursion, file handling, exceptions, modules, OOP, iterators, debugging and tests.
- C and Java programming, OOP, Java collections, SQL and Git/GitHub.
- DSA from complexity and arrays through linked lists, stacks, queues, hashing, trees, heaps, graphs, greedy and dynamic programming.
- AI/ML: NumPy, Pandas, data cleaning, statistics, regression, classification, clustering, PCA, model evaluation, feature engineering and scikit-learn projects.
- Deep learning: neural networks, perceptrons, activations, loss, optimizers, backpropagation, CNN, RNN/LSTM and transformer introduction.
- Generative AI: LLM basics, prompt engineering, embeddings, vector search, RAG and small AI applications.
- Web development, projects and professional portfolio.
- Checklist items include relevant free learning resource links.

### Third Year
- Advanced DSA patterns, graphs, dynamic programming and timed coding practice.
- Detailed OS, DBMS, networking, OOP and software engineering revision.
- Aptitude, research, internship readiness and technical assessments.
- 20–30 project portfolio target, company intelligence and application tracking.

### Final Year
- Company-wise preparation and role mapping.
- Advanced DSA, aptitude, core CS and timed mock assessments.
- Technical and HR interview preparation.
- Capstone implementation, testing, documentation and viva.
- Resume, applications and placement readiness.

## Run on Windows

1. Extract the ZIP.
2. Open the extracted `NEXOVA` folder in VS Code.
3. Double-click `run_windows.bat`, or run:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

4. Open `http://127.0.0.1:5000`.
5. Log in using your existing account. If this is your first run, create one account.

## Existing database safety

This update keeps the existing database path: `instance/nexova_student.db`. It does not delete or replace the database. New roadmap tasks are inserted with `INSERT OR IGNORE`; existing task completion rows are retained. Before replacing your local project folder, keep a backup copy of `instance/nexova_student.db`.

## Notes

- Resource links open third-party learning sites in a new tab. Their content and availability are controlled by those providers.
- Company links point to official career pages; verify current vacancies and eligibility on the employer's website.
- This is a local student project prototype. Before public deployment, configure a strong `SECRET_KEY`, HTTPS, CSRF protection, rate limiting, email verification and production hosting.
