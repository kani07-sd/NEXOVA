import os, sqlite3, json, secrets
from datetime import date, datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash

BASE=os.path.abspath(os.path.dirname(__file__))
os.makedirs(os.path.join(BASE,'instance'),exist_ok=True)
app=Flask(__name__); app.secret_key=os.environ.get('SECRET_KEY','nexova-local-dev-key-change-before-deploy')
DB=os.path.join(BASE,'instance','nexova_student.db')
YEARS={'First Year':'first','Second Year':'second','Third Year':'third','Final Year':'final'}

# Each year receives a deliberately separate curriculum and navigation.
CURRICULA={
'First Year':[
('Game-Based Learning','game','Explore bug hunts, visual puzzles, pattern games, debugging missions and logic challenges.',['Complete visual pattern and image puzzles','Find bugs in beginner-friendly code snippets','Solve algorithm ordering and logic missions','Practise memory, observation and sequencing games','Complete a weekly challenge and review explanations']),
('LinkedIn – Complete Guide','linkedin','Step-by-step professional profile setup, networking and posting for a First-Year student.',['Understand LinkedIn: profile, feed, connections and professional networking','Create an account with a professional email and secure password','Choose a clear profile photo and create a minimal professional banner','Write a headline: First-Year B.Tech AIDS Student | Exploring AI & Data Science','Add college, degree, department, start year and a concise About section','Add beginner skills, languages, workshops and genuine certificates','Add presentations, hackathons, volunteering and mini-projects as experience or projects','Customise the LinkedIn public profile URL and review privacy settings','Find alumni, seniors, faculty and professionals using search','Send a personalised connection request with a short introduction','Write a professional first message and thank-you follow-up','Create a post about a real learning milestone with a clear image and relevant hashtags','Check profile strength, spelling, links and consistency before sharing']),
('GitHub – Complete Guide','github','Step-by-step GitHub profile and repository setup for a beginner.',['Understand Git vs GitHub and why developers use version control','Create a GitHub account with a professional username and email','Set a profile photo, bio, location (optional) and portfolio links','Understand repositories, files, commits, issues and stars','Create a public repository with a clear name and description','Add a README with project title, problem, features, tools and screenshots','Upload files using Add file → Upload files on GitHub website','Make a commit and write a meaningful commit message','Learn the idea of branches, pull requests and collaboration','Pin your best repositories and organise your profile','Add a project link to LinkedIn and resume','Follow GitHub safety: never upload passwords, API keys or private data']),
('Project Presentation','presentation','Learn to plan, design and deliver a clear project presentation.',['Choose a simple real-world problem','Prepare title and introduction slides','Write problem statement and objectives','Explain proposed solution and methodology','Show results, demo and conclusion','Prepare 6–10 clean slides and practise Q&A']),
('Paper Presentation','paper','Understand research papers and student symposium presentations.',['Understand paper presentation and symposiums','Choose a topic and search trusted papers','Read abstract, problem and methodology','Prepare summary in your own words','Create slides with citations','Practise delivery and plagiarism awareness']),
('Hackathon – Complete Guide','hackathon','From choosing a problem statement to final demo and pitch.',['Understand hackathons and formats','Find legitimate college and external events','Read themes and select a problem statement','Identify users and validate the problem','Form a balanced team and divide roles','Plan prototype, build MVP and test','Prepare demo, pitch deck and final submission']),
('First-Year Resume','resume','Build an honest, simple resume from early achievements.',['Understand a student resume','Add contact, education and objective','Describe skills honestly','Add presentations, events and mini projects','Add certificates and achievements','Format, proofread and export as PDF']),
('Basic Learning & Course Awareness','awareness','Short introductions only – no detailed coding lessons in First Year.',['What are C, Python and Java?','What is AI & Data Science?','What are AI, ML and Data Science?','What are software, hardware and operating systems?','Explore careers: AI Engineer, Developer and Data Analyst'])],
'Second Year':[
('Technical Skill Development','skills','Learn programming and practical technical foundations.',['Python setup, variables and data types','Python operators and input/output','Conditional statements and nested conditions','For loops, while loops and pattern programs','Functions, parameters and return values','Lists, tuples, sets and dictionaries','Strings, file handling and exception basics','C / Java syntax and control flow practice','Object-oriented programming: classes, objects and inheritance','SQL queries, joins and database fundamentals','Git branches, commits and collaborative workflow','Complete a weekly coding practice set']),
('Career Specialisation','career','Choose a direction and follow a skill path.',['Explore AI Engineer and Machine Learning paths','Explore Data Scientist and Data Analyst paths','Explore Software and Web Developer paths','Explore Cybersecurity and Cloud paths','Choose a target path and review skills']),
('Daily & Weekly Learning Roadmap','roadmap','Career-based weekly plans with daily tasks and exercises.',['Set a 12-week learning goal','Break topics into daily lessons','Complete practice exercises','Review weak topics every week','Submit a weekly self-assessment']),
('Data Structures & Algorithms','dsa','Build a strong problem-solving foundation.',['Array traversal, insertion, deletion and searching','String traversal, palindrome and anagram problems','Linear search and binary search','Bubble, selection and insertion sort','Merge sort and quick sort concepts','Singly linked list operations','Stack operations and applications','Queue and circular queue operations','HashMap and HashSet practice','Recursion and base cases','Tree traversal and binary search tree basics','Solve easy and medium problems and analyse complexity']),
('Advanced Concept Learning','advanced','Learn concepts relevant to the selected specialisation.',['AI / ML: mathematics, statistics and NumPy introduction','Data: statistics, SQL and data visualisation','Software: OOP, DBMS, APIs and backend foundations','Web: HTML, CSS, JavaScript and responsive design','Complete one practical concept exercise']),
('Project Development','projects','Start building individual, team, software and hardware projects.',['Identify a small real-world problem','Write requirements and feature list','Build a mini project','Document setup and usage in README','Demo and collect feedback']),
('External Events & Competitions','events','Participate beyond the college campus.',['Find inter-college technical fests','Explore hackathons and coding contests','Find workshops and paper presentations','Check eligibility, deadlines and official links','Record registrations and participation']),
('Professional Profile Development','profile','Improve profiles created in First Year.',['Update GitHub repositories and README files','Publish project updates on LinkedIn','Add skills, certificates and achievements','Connect with peers, alumni and mentors','Update the student resume']),
('Daily Progress & Reports','reports','Track learning, coding and projects.',['Record daily learning topics','Record programs and problems solved','Update project milestones','Review weekly progress','Write monthly reflection'])],
'Third Year':[
('Advanced Technical Skills','advanced-skills','Deepen skills for the selected career direction.',['Advanced programming and debugging','APIs, databases and software testing','Cloud, deployment and DevOps foundations','Career-specific advanced technologies','Build an end-to-end practical application']),
('DSA Learning & Practice','dsa','Structured DSA learning from core patterns to advanced topics.',['Array traversal, prefix sums and subarrays','Strings, frequency counting and anagrams','HashMap, HashSet and duplicate detection','Two pointers and pair-sum patterns','Sliding window: fixed and variable window','Binary search and answer-space search','Linked list reversal, cycle detection and merging','Stack, monotonic stack and queue patterns','Heap and priority queue problems','Trees, BST, traversals and recursion','Graphs: representation, BFS and DFS','Greedy algorithms and interval problems','Backtracking: subsets, permutations and combinations','Dynamic programming: memoization and tabulation','Timed easy, medium and selected hard problem sets']),
('Aptitude & Reasoning','aptitude','Prepare early for placement aptitude rounds.',['Number systems, divisibility and remainders','HCF, LCM and simplification','Percentages and averages','Ratio, proportion and partnership','Profit, loss and discount','Simple and compound interest','Time and work, pipes and cisterns','Speed, distance and trains','Permutation, combination and probability','Series, coding-decoding and directions','Seating arrangements and logical puzzles','Verbal ability and data interpretation']),
('Core Technical Subjects','core','Revise computer science fundamentals.',['OOP concepts and programming output','DBMS, SQL, joins and normalization','Operating systems and process concepts','Computer networks and protocols','Software engineering and computer architecture']),
('Company Intelligence','companies','Start researching target employers in Third Year.',['Explore product-based and service-based companies','Compare roles, skills and eligibility','Study verified hiring stages and official career pages','Choose target companies and job roles','Create a company preparation checklist']),
('Technical Quizzes & Coding Tests','quiz','Frequent short tests with explanations and performance tracking.',['Topic-wise DSA MCQ quizzes','Programming output and debugging tests','SQL and core CS quizzes','Daily 5-question aptitude practice','Weekly timed coding challenge','Review incorrect answers and retry']),
('Major Project Portfolio – 20 to 30 Target','portfolio','Build a credible portfolio across software and hardware.',['Audit projects built in earlier years','Plan a balanced project portfolio','Build intermediate and advanced projects','Include software, AI or hardware work as relevant','Document, test and demo every project','Track 20–30 quality project milestones']),
('Internships & Industry Experience','internships','Prepare for internships and practical exposure.',['Find verified internship opportunities','Prepare role-specific resume','Apply through official channels','Track applications and interview stages','Record internship learning and outcomes']),
('Research & Competitions','research','Gain research and innovation experience.',['Read technical and research papers','Identify a problem and research gap','Prepare a methodology and experiment','Explore hackathons and project expos','Prepare a paper or poster presentation']),
('Mock Tests & Performance Reports','mock','Measure readiness from Third Year itself.',['Weekly aptitude assessment','Weekly DSA and coding assessment','Monthly core technical test','Quarterly company-style simulation','Review weak areas and set improvement goals'])],
'Final Year':[
('Advanced Company Intelligence','companies','Research current hiring and roles using reliable sources.',['Review target company and role profiles','Check current official job openings','Verify eligibility and application deadlines','Compare role requirements with personal skills','Track hiring stages and application status']),
('Company-Wise Placement Roadmap','company-roadmap','Prepare for selected companies and job roles.',['Select target company and role','Map required DSA and technical topics','Prepare company-relevant aptitude','Practise role-specific coding and CS subjects','Review verified interview experiences','Track preparation completion']),
('Advanced DSA & Coding Assessment','dsa','Practise advanced patterns under time constraints.',['Advanced arrays, strings and hashing','Trees, graphs and dynamic programming','Greedy, backtracking and sliding window','Company-tagged coding practice','Timed coding assessments and review']),
('Advanced Aptitude & Reasoning','aptitude','Improve speed and accuracy for placement tests.',['Quantitative aptitude full-topic revision','Advanced logical reasoning and puzzles','Verbal ability and reading comprehension','Data interpretation under time limit','Company-style timed aptitude tests']),
('Technical Assessments','technical','Test programming and core CS knowledge.',['Programming output and debugging assessments','SQL query writing and DBMS tests','OOP, OS and networking assessments','Scenario-based technical questions','Career-specialisation technical tests']),
('Full-Length Company Mock Tests','mock-tests','Simulate multi-round hiring assessments.',['Take timed aptitude mock tests','Take technical MCQ mock tests','Complete coding-round simulations','Attempt company-style combined assessments','Analyse scores, accuracy and time management']),
('Mock Technical Interviews','technical-interview','Practise explaining solutions and projects.',['DSA problem-solving interview','Programming and core CS interview','SQL and database interview','Project architecture and implementation discussion','Career-specific technical mock interview']),
('Mock HR Interviews & Communication','hr','Prepare confident and structured responses.',['Self-introduction and resume walkthrough','Behavioural and situational questions','Teamwork, leadership and conflict examples','Why this role and company?','Practise spoken answers and receive feedback']),
('Final-Year Project & Viva','capstone','Complete and defend a strong capstone project.',['Finalise problem statement and scope','Complete implementation and testing','Prepare documentation and presentation','Practise demo and viva questions','Track faculty feedback and final submission']),
('Resume, Applications & Placement Tracker','applications','Manage applications and placement outcomes.',['Prepare ATS-friendly master resume','Customise resume for each role','Review LinkedIn, GitHub and portfolio','Track applications, tests and interviews','Record offers and follow-up actions']),
('Higher Studies & Alternative Careers','alternatives','Explore other pathways alongside placements.',['Explore GATE and postgraduate options','Research MS and study-abroad pathways','Explore research and entrepreneurship','Review government and other career routes','Create a personal next-step plan']),
('Final Placement Readiness & Reports','readiness','Track overall readiness and close remaining gaps.',['Review DSA and aptitude readiness','Review technical and HR interview readiness','Review project and resume completion','Analyse mock test and interview trends','Create final placement action plan'])]
}


# Expanded, topic-level curriculum additions. Existing checklist rows and completion
# records are retained; these are inserted with INSERT OR IGNORE during sign-in/dashboard.
def _extend_curriculum(year, section_name, slug, description, items):
    sections = CURRICULA[year]
    for i, section in enumerate(sections):
        if section[0] == section_name:
            merged = list(dict.fromkeys(section[3] + items))
            sections[i] = (section[0], section[1], section[2], merged)
            return
    sections.append((section_name, slug, description, items))

_extend_curriculum('Second Year','Technical Skill Development','skills','Detailed programming foundations with small practice milestones.',[
'Python: install Python, configure PATH and run a .py file',
'Python: variables, identifiers, comments and naming conventions',
'Python: int, float, complex, bool, string and type conversion',
'Python: arithmetic, comparison, logical, assignment and membership operators',
'Python: input(), print(), format strings and formatted output',
'Python: string indexing, slicing and immutability',
'Python: string methods – strip, split, join, replace, find and count',
'Python: if, elif, else, nested conditions and conditional expressions',
'Python: for, while, range and nested loops',
'Python: break, continue, pass and loop else',
'Python: functions, parameters, arguments and return values',
'Python: default, keyword, positional and *args/**kwargs arguments',
'Python: local/global scope, lambda and recursion',
'Python: lists – indexing, slicing, methods and nested lists',
'Python: tuples, packing, unpacking and immutability',
'Python: sets, set operations and duplicate removal',
'Python: dictionaries, keys, values, items and nested dictionaries',
'Python: list, set and dictionary comprehensions',
'Python: file handling – open, read, write, append and with',
'Python: exceptions – try, except, else, finally and raise',
'Python: modules, imports, packages, pip and virtual environments',
'Python: OOP – classes, objects, __init__, self and attributes',
'Python: OOP – inheritance, overriding, polymorphism and encapsulation',
'Python: iterators, generators and yield – introductory practice',
'Python: debugging, assertions and unit testing basics',
'C: program structure, compilation, variables and data types',
'C: operators, input/output, conditions and loops',
'C: functions, recursion, arrays and strings',
'C: pointers, structures, unions and dynamic memory',
'Java: JDK/JVM, variables, types, operators and control flow',
'Java: methods, arrays, strings and StringBuilder',
'Java: classes, objects, constructors and this keyword',
'Java: inheritance, overriding, polymorphism and abstraction',
'Java: interfaces, packages and access modifiers',
'Java: exceptions, file handling and Collections framework',
'Java Collections: ArrayList, LinkedList, HashSet and HashMap',
'SQL: SELECT, WHERE, ORDER BY, DISTINCT and LIMIT',
'SQL: INSERT, UPDATE, DELETE and constraints',
'SQL: aggregate functions, GROUP BY and HAVING',
'SQL: INNER, LEFT, RIGHT and SELF JOIN',
'SQL: subqueries, views, indexes and normalization',
'Git: init, clone, status, add, commit, push and pull',
'GitHub: branches, merge conflicts, pull requests and README'
])
_extend_curriculum('Second Year','Data Structures & Algorithms','dsa','Learn each data structure, its operations, complexity and common problem patterns.',[
'Complexity analysis: Big-O, time complexity and space complexity',
'Arrays: traversal, insertion, deletion, update and searching',
'Arrays: prefix sums, subarrays and two-dimensional arrays',
'Strings: palindrome, anagram, frequency counting and pattern matching',
'Searching: linear search and binary search with boundary cases',
'Sorting: bubble, selection and insertion sort with complexity',
'Sorting: merge sort and quick sort with recursion',
'Linked lists: nodes, traversal, insertion and deletion',
'Linked lists: reverse, middle node, cycle detection and merge',
'Stacks: push, pop, peek and balanced parentheses',
'Queues: simple queue, circular queue, deque and priority queue',
'Hashing: hash maps, hash sets, collisions and frequency maps',
'Recursion: base cases, call stack and recursion tree',
'Backtracking: subsets, permutations and combination generation',
'Trees: terminology, binary tree representation and traversals',
'Binary search trees: search, insert, delete and validation',
'Heaps: min heap, max heap and top-K problems',
'Graphs: adjacency list, adjacency matrix and representations',
'Graphs: BFS, DFS, connected components and cycle detection',
'Greedy: intervals, activity selection and local-choice reasoning',
'Dynamic programming: memoization and tabulation',
'Dynamic programming: 1D DP, grid paths, knapsack and LIS',
'Problem practice: solve, explain approach, analyse complexity and review'
])
_extend_curriculum('Second Year','Career Specialisation','career','Explore roles and select a direction based on interests and skills.',[
'Compare AI Engineer, ML Engineer, Data Scientist and Data Analyst roles',
'Compare Software Engineer, Full Stack, Cloud and Cybersecurity roles',
'Read real job descriptions and list repeated required skills',
'Choose one primary career path and one backup path',
'Create a 6-month skill plan and review it monthly'
])
_extend_curriculum('Second Year','AI & Machine Learning','ai-ml','Understand the full machine-learning workflow and build practical models.',[
'AI vs ML vs Deep Learning vs Data Science',
'Python data stack: NumPy arrays, shapes, indexing and broadcasting',
'Pandas: Series, DataFrames, selection, filtering and groupby',
'Data cleaning: missing values, duplicates, outliers and data types',
'Visualisation: Matplotlib charts, labels, legends and subplots',
'Statistics: mean, median, variance, standard deviation and distributions',
'Probability, correlation, covariance and hypothesis-testing awareness',
'ML workflow: problem framing, dataset, features, labels and baseline',
'Supervised learning: regression vs classification',
'Linear regression: fit, coefficients, residuals and assumptions',
'Logistic regression: sigmoid, decision boundary and classification',
'Decision trees: splits, impurity, depth and overfitting',
'Random forests: bagging, feature randomness and feature importance',
'K-nearest neighbours: distance metrics, scaling and k selection',
'Naive Bayes: conditional probability and text classification use cases',
'Support vector machines: margin, kernels and scaling',
'Unsupervised learning: clustering and dimensionality reduction',
'K-means: centroids, inertia and choosing K',
'Hierarchical clustering: dendrograms and linkage',
'PCA: dimensionality reduction and explained variance',
'Train/validation/test split and cross-validation',
'Metrics: accuracy, precision, recall, F1-score and confusion matrix',
'Regression metrics: MAE, MSE, RMSE and R-squared',
'Feature engineering, encoding, scaling and data leakage prevention',
'Scikit-learn pipelines, model comparison and reproducibility',
'Mini-project: clean a dataset, train models and explain evaluation'
])
_extend_curriculum('Second Year','Deep Learning & Generative AI','deep-genai','Progress from neural-network fundamentals to modern generative AI applications.',[
'Neural network basics: neurons, weights, biases and layers',
'Perceptron and the intuition behind learning',
'Activation functions: sigmoid, tanh, ReLU and softmax',
'Forward propagation and prediction',
'Loss functions: MSE, binary cross-entropy and categorical cross-entropy',
'Gradient descent, learning rate and optimizers',
'Backpropagation and chain-rule intuition',
'Overfitting, dropout, regularisation and validation',
'CNN basics: filters, convolution, pooling and image classification',
'RNN basics and sequence modelling',
'LSTM and GRU: gates and long-term dependencies',
'Transformer introduction: attention, tokens and positional information',
'Use PyTorch or TensorFlow to train a small neural network',
'Generative AI and large language model fundamentals',
'Prompt engineering: instructions, context, examples and constraints',
'Embeddings and semantic similarity',
'Vector databases and nearest-neighbour retrieval',
'RAG: document loading, chunking, embedding, retrieval and generation',
'Fine-tuning vs prompting vs RAG – when to use each',
'Build a small LLM-powered application with safe handling of API keys',
'Mini-project: create a document question-answering prototype'
])
_extend_curriculum('Second Year','Projects & Practical Portfolio','project-lab','Apply the topics through small, documented and demonstrable projects.',[
'Build a Python CLI utility using functions and file handling',
'Build a Python OOP mini application with classes and validation',
'Build a SQL-backed CRUD application',
'Build a responsive HTML/CSS/JavaScript website',
'Build a DSA visualiser or problem-solving tracker',
'Build a data analysis notebook with charts and written insights',
'Build one supervised ML project with model evaluation',
'Build one AI/GenAI prototype and document its limitations',
'Write a README with problem, features, setup, screenshots and learnings',
'Publish selected projects to GitHub and add them to LinkedIn'
])

_extend_curriculum('Third Year','DSA Learning & Practice','dsa', 'Advanced coding patterns and interview-level problem solving.',[
'Two pointers: opposite-direction and fast/slow pointer patterns',
'Sliding window: fixed-size and variable-size windows',
'Prefix sums, difference arrays and range queries',
'Binary search on answer and monotonic search spaces',
'Monotonic stack and next greater/smaller element patterns',
'Heap and priority queue: top-K, merge-K and scheduling',
'Tries: prefix search and word dictionary',
'Segment tree and Fenwick tree awareness',
'Graph algorithms: topological sort and cycle detection',
'Shortest paths: Dijkstra, Bellman-Ford and Floyd-Warshall overview',
'Minimum spanning tree: Kruskal and Prim',
'Dynamic programming: state definition, transitions and optimisation',
'Bit manipulation and common bitwise patterns',
'Timed mixed-topic coding sets and post-test error analysis'
])
_extend_curriculum('Third Year','Core Technical Subjects','core','Detailed revision of the core subjects expected in technical interviews.',[
'OS: process vs thread, process states and context switching',
'OS: CPU scheduling algorithms and evaluation',
'OS: synchronization, mutex, semaphore and critical sections',
'OS: deadlocks, memory management, paging and virtual memory',
'DBMS: keys, ER model, functional dependencies and normalization',
'DBMS: joins, nested queries, indexes and query optimisation basics',
'DBMS: transactions, ACID, concurrency and isolation',
'CN: OSI and TCP/IP models, addressing and subnet basics',
'CN: TCP vs UDP, DNS, HTTP/HTTPS and common status codes',
'OOP: SOLID principles, composition and design pattern awareness',
'Software engineering: SDLC, testing levels and version control workflows'
])
_extend_curriculum('Third Year','Internships & Industry Experience','internships','Prepare a credible internship and research profile.',[
'Prepare a one-page role-focused resume with measurable evidence',
'Build a target list of internship and research programmes',
'Read a technical paper: abstract, problem, method, results and limitations',
'Reproduce a small experiment and record environment and results',
'Create a GitHub contribution plan and make a meaningful open-source contribution',
'Practise technical screening and explain projects in depth',
'Track application date, role, source, status and follow-up'
])
_extend_curriculum('Final Year','Advanced DSA & Coding Assessment','dsa','Company-level timed coding preparation with revision and mock practice.',[
'Arrays and strings: intervals, prefix sums and advanced window patterns',
'Hashing, heaps, monotonic stack and binary search patterns',
'Trees: LCA, tree DP, serialization and balanced BST concepts',
'Graphs: shortest paths, topological ordering and union-find',
'Dynamic programming: subsequences, knapsack, grid and interval DP',
'Greedy proofs, backtracking pruning and bit manipulation',
'Company-tagged timed coding rounds and solution explanation',
'Maintain a revision notebook of failed and repeated patterns'
])
_extend_curriculum('Final Year','Mock Technical Interviews','technical-interview','Prepare structured technical explanations and behavioural stories.',[
'Explain time and space complexity for every coding solution',
'Practise debugging unfamiliar code and discussing trade-offs',
'Prepare project architecture, database schema and API explanations',
'Prepare examples for teamwork, ownership, conflict and learning from failure',
'Use STAR: Situation, Task, Action and Result for behavioural answers',
'Practise concise self-introduction and resume walkthrough',
'Run mock interviews, record feedback and repeat weak areas'
])
_extend_curriculum('Final Year','Final-Year Project & Viva','capstone','Finish the capstone with strong engineering evidence.',[
'Freeze problem statement, users, scope and success criteria',
'Prepare architecture, database schema and module diagrams',
'Maintain version control, issues and milestone plan',
'Write test cases and record functional test evidence',
'Prepare deployment/demo instructions and backup demo video',
'Prepare abstract, report, references and plagiarism checks',
'Prepare viva questions on design choices, limitations and future work'
])

# Topic-level free learning resources shown alongside the checklist.
TOPIC_RESOURCES = {
'linkedin': ('LinkedIn Help – Profile & networking', 'https://www.linkedin.com/help/linkedin'),
'github': ('GitHub Docs – Getting started', 'https://docs.github.com/en/get-started'),
'presentation': ('Canva Design School', 'https://www.canva.com/designschool/'),
'paper': ('IEEE Author Center', 'https://ieeeauthorcenter.ieee.org/'),
'hackathon': ('Devpost – Hackathons', 'https://devpost.com/'),
'resume': ('Harvard Resume Guide', 'https://careerservices.fas.harvard.edu/resources/create-a-resume/'),
'awareness': ('Python Official Tutorial', 'https://docs.python.org/3/tutorial/'),
'skills': ('Python Official Tutorial', 'https://docs.python.org/3/tutorial/'),
'dsa': ('VisuAlgo – Visual DSA', 'https://visualgo.net/en'),
'career': ('Google Careers – Explore roles', 'https://www.google.com/about/careers/applications/'),
'ai-ml': ('Google Machine Learning Crash Course', 'https://developers.google.com/machine-learning/crash-course'),
'deep-genai': ('Hugging Face Learn', 'https://huggingface.co/learn'),
'project-lab': ('GitHub Skills', 'https://skills.github.com/'),
'core': ('GeeksforGeeks – Computer Science', 'https://www.geeksforgeeks.org/'),
'internships': ('Google Careers', 'https://www.google.com/about/careers/applications/'),
'advanced-skills': ('Microsoft Learn', 'https://learn.microsoft.com/en-us/training/'),
'companies': ('Official company careers', 'https://careers.google.com/'),
'aptitude': ('IndiaBIX', 'https://www.indiabix.com/'),
'portfolio': ('GitHub Docs', 'https://docs.github.com/en/get-started'),
'technical': ('GeeksforGeeks Interview Preparation', 'https://www.geeksforgeeks.org/'),
'technical-interview': ('Pramp – Interview practice', 'https://www.pramp.com/'),
'capstone': ('GitHub Skills', 'https://skills.github.com/')
}

CAREERS=['AI Engineer','Machine Learning Engineer','Data Scientist','Data Analyst','Software Engineer','Full Stack Developer','Web Developer','Cybersecurity Engineer','Cloud Engineer']
COMPANIES=[
('Google','Product','Software, AI/ML, Cloud','https://careers.google.com/'),
('Microsoft','Product','Software, Cloud, AI','https://careers.microsoft.com/'),
('Amazon','Product','Software, Cloud, Data','https://www.amazon.jobs/'),
('NVIDIA','Product','AI, GPU computing, Systems','https://www.nvidia.com/en-in/about-nvidia/careers/'),
('Adobe','Product','Creative software, AI, Cloud','https://careers.adobe.com/'),
('Salesforce','Product','Cloud, CRM, AI','https://careers.salesforce.com/'),
('Oracle','Product & Services','Database, Cloud, Enterprise software','https://www.oracle.com/in/corporate/careers/'),
('IBM','Product & Services','AI, Cloud, Software','https://www.ibm.com/careers/'),
('Intel','Product','Semiconductors, Software, AI','https://jobs.intel.com/'),
('Cisco','Product & Services','Networking, Cybersecurity, Software','https://jobs.cisco.com/'),
('Apple','Product','Software, Hardware, Systems','https://jobs.apple.com/'),
('Meta','Product','AI, Software, Platforms','https://www.metacareers.com/'),
('Zoho','Product','Software, Cloud, Business applications','https://www.zoho.com/careers/'),
('Freshworks','Product','SaaS, CRM, IT service software','https://www.freshworks.com/company/careers/'),
('TCS','Services','IT services, Digital engineering','https://www.tcs.com/careers'),
('Infosys','Services','Consulting, Software, Digital','https://www.infosys.com/careers/'),
('Wipro','Services','IT services, Cloud, Cybersecurity','https://careers.wipro.com/'),
('HCLTech','Services','Engineering, Cloud, Software','https://www.hcltech.com/careers'),
('Accenture','Services','Technology, Consulting, AI','https://www.accenture.com/in-en/careers'),
('Cognizant','Services','Digital engineering, Data, Cloud','https://careers.cognizant.com/'),
('Capgemini','Services','Engineering, Data, Cloud','https://www.capgemini.com/in-en/careers/'),
('Tech Mahindra','Services','IT, Telecom, Engineering','https://careers.techmahindra.com/'),
('LTIMindtree','Services','Digital, Data, Cloud','https://www.ltimindtree.com/careers/'),
('Kovai.co','Product','SaaS, Azure, DevOps, Software','https://www.kovai.co/careers/')
]

# Curated employer directory. Local listings are based on company websites or
# Tamil Nadu government employer records; a careers link is not a guarantee of vacancies.
COMPANY_DIRECTORY = [
# Erode district
{'name':'Inzovate Technologies','group':'Local','city':'Erode','focus':'Web and mobile development, cloud, AI/ML, enterprise software','roles':'Software development, full-stack, React, cloud, data analysis, AI/ML','careers':'https://inzovate-technologies.com/careers/','website':'https://inzovate-technologies.com/','note':'Based in Bhavani, Erode district. Check the careers page for role location and eligibility.'},
{'name':'SBS Technologies','group':'Local','city':'Erode','focus':'AI, software, web/mobile apps, ERP and SaaS','roles':'Python/full-stack development, AI/ML, mobile apps, cloud and software engineering','careers':'https://www.sbstechnologies.in/sbs/jobs/','website':'https://www.sbstechnologies.in/','note':'Erode-based technology company. Verify current openings and internship terms directly.'},
{'name':'Saishnaa Software Solutions','group':'Local','city':'Erode','focus':'Custom software, web platforms, mobile apps, cloud and automation','roles':'Software development, web/mobile engineering, UI/UX and technical consulting','careers':'https://www.saishnaa.com/','website':'https://www.saishnaa.com/','note':'Erode-based software solutions company; use the official site to enquire about opportunities.'},
{'name':'Zigma Software','group':'Local','city':'Erode','focus':'Business software, accounting, payroll, analytics and mobile applications','roles':'Software development, business applications, support and analytics','careers':'https://zigma.pepsoftwares.in/','website':'https://zigma.pepsoftwares.in/','note':'Erode-based software provider. No live vacancy is implied; contact the company to confirm opportunities.'},
{'name':'Erode Technologies','group':'Local','city':'Erode','focus':'Website and app development, digital services for MSMEs','roles':'Web development, app development, digital solutions and client support','careers':'https://erodetechnologies.com/','website':'https://erodetechnologies.com/','note':'Erode-based digital services provider; check directly for student or fresher opportunities.'},
# Coimbatore
{'name':'KGiSL','group':'Local','city':'Coimbatore','focus':'Enterprise software, AI, analytics, digital solutions and IT services','roles':'Software engineering, QA, data/analytics, cloud and enterprise technology','careers':'https://www.kgisl.com/careers/','website':'https://www.kgisl.com/','note':'Coimbatore-headquartered technology group; official careers page includes current openings and talent network.'},
{'name':'Kovai.co','group':'Local','city':'Coimbatore','focus':'SaaS products, Azure management, documentation and DevOps software','roles':'Software engineering, product, cloud/DevOps, QA and customer-facing technology roles','careers':'https://www.kovai.co/careers/','website':'https://www.kovai.co/','note':'Its team includes a Coimbatore, India location. Filter openings by location on the careers portal.'},
{'name':'ANGLER Technologies','group':'Local','city':'Coimbatore','focus':'Software engineering, SaaS, web and enterprise applications','roles':'.NET, SQL, full-stack, web development and UI/UX','careers':'https://careers.angleritech.com/','website':'https://www.angleritech.com/','note':'Official careers portal lists Coimbatore roles; check experience requirements before applying.'},
{'name':'Agal Apps','group':'Local','city':'Coimbatore','focus':'Business software, GST billing, inventory, accounting and payroll products','roles':'Frontend, full-stack, mobile, QA and customer success','careers':'https://www.agalapps.com/careers','website':'https://www.agalapps.com/','note':'Coimbatore product company. Review each role’s experience requirement on the careers page.'},
{'name':'BrightUI Technologies','group':'Local','city':'Coimbatore','focus':'Software, web/mobile apps, cloud, DevOps and AI/data science','roles':'Software, web/mobile, cloud, AI/data and technical support','careers':'https://brightuitechnologies.com/careers','website':'https://brightuitechnologies.com/','note':'Located at KCT Tech Park, Coimbatore. Verify role type and fresher eligibility on the official page.'},
{'name':'Tanto Infotech','group':'Local','city':'Coimbatore','focus':'ERP, web/mobile applications and CAD software','roles':'ERP/software development, frontend, mobile apps and software internships','careers':'https://www.tantoinfotech.com/careers.html','website':'https://www.tantoinfotech.com/','note':'Coimbatore-based company; career page describes engineering and internship opportunities.'},
{'name':'G2 TechSoft','group':'Local','city':'Coimbatore','focus':'Software engineering, data systems and analytics','roles':'Web development, frontend/backend engineering, data systems and technical support','careers':'https://www.g2techsoft.com/career/','website':'https://www.g2techsoft.com/','note':'Official career page lists Coimbatore roles; confirm experience criteria.'},
# National / global top technology employers
{'name':'Google','group':'Top Company','city':'India / Global','focus':'AI/ML, software engineering, cloud, research and platforms','roles':'Software Engineer, AI/ML, Data, Cloud, Research and UX','careers':'https://careers.google.com/','website':'https://about.google/','note':'Use location filters for India; internships and early-career roles have separate eligibility.'},
{'name':'Microsoft','group':'Top Company','city':'India / Global','focus':'Azure, AI, software, developer tools and enterprise platforms','roles':'Software Engineer, AI/ML, Cloud, Data, Security and Product','careers':'https://careers.microsoft.com/','website':'https://www.microsoft.com/','note':'Filter the official portal by India and student/early-career opportunities.'},
{'name':'Amazon','group':'Top Company','city':'India / Global','focus':'AWS, e-commerce technology, distributed systems and AI','roles':'SDE, Cloud, Data, Applied Science and Operations Technology','careers':'https://www.amazon.jobs/','website':'https://www.amazon.jobs/','note':'Search India locations and student programmes on Amazon Jobs.'},
{'name':'NVIDIA','group':'Top Company','city':'India / Global','focus':'AI computing, GPUs, accelerated computing and deep learning','roles':'AI/ML, Systems, Software, CUDA and Research Engineering','careers':'https://www.nvidia.com/en-in/about-nvidia/careers/','website':'https://www.nvidia.com/','note':'Highly technical roles; review each role’s degree and skill requirements.'},
{'name':'Adobe','group':'Top Company','city':'India / Global','focus':'Creative software, digital experience, AI and cloud','roles':'Software Engineering, AI/ML, Data and Product Engineering','careers':'https://careers.adobe.com/','website':'https://www.adobe.com/','note':'Filter by India and university/early-career roles.'},
{'name':'Salesforce','group':'Top Company','city':'India / Global','focus':'CRM, cloud platforms, enterprise AI and software','roles':'Software Engineering, AI, Data, Cloud and Security','careers':'https://careers.salesforce.com/','website':'https://www.salesforce.com/','note':'Use the official location filter for India.'},
{'name':'IBM','group':'Top Company','city':'India / Global','focus':'AI, hybrid cloud, consulting and enterprise software','roles':'Software, AI, Data, Cloud, Cybersecurity and Consulting','careers':'https://www.ibm.com/careers/','website':'https://www.ibm.com/','note':'Check entry-level and internship filters for India.'},
{'name':'Oracle','group':'Top Company','city':'India / Global','focus':'Databases, cloud infrastructure and enterprise applications','roles':'Software Engineering, Cloud, Database and AI','careers':'https://www.oracle.com/in/corporate/careers/','website':'https://www.oracle.com/','note':'Filter by India and job family.'},
{'name':'Cisco','group':'Top Company','city':'India / Global','focus':'Networking, cybersecurity, cloud and collaboration','roles':'Software, Network Engineering, Security and Data','careers':'https://jobs.cisco.com/','website':'https://www.cisco.com/','note':'Search India roles and early-career programmes.'},
{'name':'Intel','group':'Top Company','city':'India / Global','focus':'Semiconductors, hardware/software and AI systems','roles':'Software, Firmware, Validation, Systems and AI','careers':'https://jobs.intel.com/','website':'https://www.intel.com/','note':'Check location, degree and technical specialisation requirements.'},
{'name':'Zoho','group':'Top Company','city':'Tamil Nadu / India','focus':'SaaS, business applications, cloud and product engineering','roles':'Software Developer, QA, Product Engineering and Support','careers':'https://www.zoho.com/careers/','website':'https://www.zoho.com/','note':'Tamil Nadu-rooted product company; review official fresher hiring information.'},
{'name':'Freshworks','group':'Top Company','city':'India / Global','focus':'SaaS, customer experience, IT service management and AI','roles':'Software Engineering, Product, Data and Cloud','careers':'https://www.freshworks.com/company/careers/','website':'https://www.freshworks.com/','note':'Use the official careers portal and India location filters.'},
{'name':'TCS','group':'Top Company','city':'India','focus':'IT services, digital engineering, cloud and AI','roles':'Software Engineer, Digital, Data, Cloud and Cybersecurity','careers':'https://www.tcs.com/careers','website':'https://www.tcs.com/','note':'Check current campus/off-campus tracks, eligibility and test dates.'},
{'name':'Infosys','group':'Top Company','city':'India','focus':'Consulting, software, digital transformation and AI','roles':'Systems Engineer, Specialist Programmer, Data and Cloud','careers':'https://www.infosys.com/careers/','website':'https://www.infosys.com/','note':'Use official graduates and early-career hiring information.'},
{'name':'Wipro','group':'Top Company','city':'India','focus':'IT services, cloud, cybersecurity and engineering','roles':'Project Engineer, Software, Cloud, Data and Security','careers':'https://careers.wipro.com/','website':'https://www.wipro.com/','note':'Verify current fresher hiring route and eligibility.'},
{'name':'HCLTech','group':'Top Company','city':'India','focus':'Engineering, software, cloud and digital services','roles':'Software, Infrastructure, Data, Cloud and Cybersecurity','careers':'https://www.hcltech.com/careers','website':'https://www.hcltech.com/','note':'Filter job search by India and entry-level roles.'},
{'name':'Accenture','group':'Top Company','city':'India','focus':'Technology consulting, AI, cloud and digital engineering','roles':'Associate Software Engineer, AI, Data, Cloud and Security','careers':'https://www.accenture.com/in-en/careers','website':'https://www.accenture.com/','note':'Review India hiring programmes and role-specific eligibility.'},
{'name':'Cognizant','group':'Top Company','city':'India','focus':'Digital engineering, data, cloud and IT services','roles':'Programmer Analyst, Software, Data and Cloud','careers':'https://careers.cognizant.com/','website':'https://www.cognizant.com/','note':'Check India fresher hiring and campus pathways.'},
{'name':'Capgemini','group':'Top Company','city':'India','focus':'Engineering, cloud, data and consulting','roles':'Software Engineer, Data, Cloud and Engineering','careers':'https://www.capgemini.com/in-en/careers/','website':'https://www.capgemini.com/','note':'Filter by India and graduate hiring.'},
{'name':'Tech Mahindra','group':'Top Company','city':'India','focus':'IT, telecom, software and engineering services','roles':'Software, Network, Data, Cloud and AI','careers':'https://careers.techmahindra.com/','website':'https://www.techmahindra.com/','note':'Verify role location and fresher eligibility.'},
{'name':'LTIMindtree','group':'Top Company','city':'India','focus':'Digital transformation, data, cloud and engineering','roles':'Software, Data, Cloud, Testing and AI','careers':'https://www.ltimindtree.com/careers/','website':'https://www.ltimindtree.com/','note':'Use official careers portal for India opportunities.'}
]
COMPANY_PREP={
'Google':['Review the selected role and official job description','Practise DSA patterns: arrays, strings, trees, graphs and dynamic programming','Revise algorithms, complexity and core CS fundamentals','Practise explaining trade-offs and problem-solving aloud','Prepare project deep-dives and behavioural examples'],
'Microsoft':['Map the role requirements to DSA and programming skills','Practise coding, debugging and complexity analysis','Revise OOP, DBMS, OS and networking fundamentals','Prepare project architecture and collaboration examples','Practise technical and behavioural interview questions'],
'Amazon':['Review the target role and current official hiring information','Practise DSA, problem solving and coding under time limits','Prepare examples aligned to leadership principles','Practise project ownership, trade-offs and operational thinking','Complete timed mock assessments and interview practice'],
'Zoho':['Review the specific fresher role and selection information','Strengthen one programming language and problem-solving fundamentals','Practise output prediction, debugging and coding exercises','Revise OOP, SQL and project implementation details','Practise explaining solutions clearly'],
'TCS':['Review current hiring track and eligibility from the official portal','Practise quantitative aptitude, reasoning and verbal ability','Revise programming fundamentals and coding exercises','Prepare technical subjects and project explanations','Complete timed combined assessments'],
'Infosys':['Review the role, hiring track and official eligibility','Practise aptitude, logical reasoning and verbal ability','Strengthen programming, DSA and SQL basics','Prepare project discussion and technical fundamentals','Complete role-relevant mock assessments']
}
QUIZ=[
('Aptitude','If 20% of a number is 50, what is the number?',['150','200','250','300'],2,'20% = 0.2, so number = 50 / 0.2 = 250.'),
('Aptitude','A can finish a task in 10 days. What fraction is completed in one day?',['1/5','1/10','1/20','10'],1,'One-day work is 1 divided by 10.'),
('Logical Reasoning','Find the next number: 2, 6, 12, 20, 30, __',['36','40','42','44'],2,'Differences are 4, 6, 8, 10; next difference is 12.'),
('DSA','Which data structure follows LIFO?',['Queue','Stack','Graph','Tree'],1,'A stack follows Last In, First Out.'),
('DSA','Average lookup time in a well-distributed hash table is typically:',['O(n)','O(log n)','O(1)','O(n²)'],2,'Average lookup is constant time under normal hashing assumptions.'),
('Programming','Which Java keyword is used to inherit a class?',['implements','extends','inherits','superclass'],1,'Java uses extends for class inheritance.'),
('DBMS','Which SQL command retrieves rows from a table?',['UPDATE','DELETE','SELECT','ALTER'],2,'SELECT retrieves data from database tables.'),
('Operating Systems','Which is responsible for choosing the next process for CPU execution?',['Compiler','Scheduler','Linker','Loader'],1,'The CPU scheduler selects a process from the ready queue.'),
('Networks','What does DNS primarily do?',['Encrypt files','Map domain names to IP addresses','Allocate RAM','Compile code'],1,'DNS resolves domain names to IP addresses.'),
('Verbal Ability','Choose the closest meaning of “concise”.',['Lengthy','Brief','Unclear','Repeated'],1,'Concise means brief but clear.')]

def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c

def init_db():
    c=connect(); c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL, year TEXT NOT NULL, department TEXT, college TEXT, career TEXT DEFAULT '', created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, year TEXT NOT NULL, section TEXT NOT NULL, title TEXT NOT NULL, done INTEGER DEFAULT 0, completed_at TEXT, UNIQUE(user_id,year,section,title), FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS journal(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL,entry_date TEXT NOT NULL,learned TEXT,programs INTEGER DEFAULT 0,hours REAL DEFAULT 0,next_goal TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL,title TEXT NOT NULL,category TEXT,status TEXT DEFAULT 'Planned',description TEXT,link TEXT,FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS test_attempts(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL,category TEXT,score INTEGER,total INTEGER,answers TEXT,attempted_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS applications(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL,company TEXT,role TEXT,status TEXT DEFAULT 'Interested',link TEXT,notes TEXT,FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS interview_practice(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL,question TEXT,answer TEXT,rating INTEGER,created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);'''); c.commit(); c.close()
init_db()

def login_required(f):
    @wraps(f)
    def wrap(*a,**kw):
        if not session.get('uid') or current_user() is None:
            session.clear()
            return redirect(url_for('login'))
        return f(*a,**kw)
    return wrap

def current_user():
    c=connect(); u=c.execute('SELECT * FROM users WHERE id=?',(session['uid'],)).fetchone(); c.close(); return u

def seed_tasks(uid,year):
    c=connect()
    for section,slug,desc,items in CURRICULA[year]:
        for item in items: c.execute('INSERT OR IGNORE INTO tasks(user_id,year,section,title) VALUES(?,?,?,?)',(uid,year,section,item))
    c.commit(); c.close()

def year_guard():
    u=current_user()
    if not u: session.clear(); return redirect(url_for('login'))
    seed_tasks(u['id'],u['year'])
    return u

@app.context_processor
def inject():
    # A browser may retain an old session cookie after the local SQLite DB is
    # recreated or a user record is removed. Never index a missing user row.
    uid = session.get('uid')
    if uid:
        u = current_user()
        if u is not None:
            return {
                'nav_user': u,
                'year_sections': CURRICULA.get(u['year'], []),
                'csrf': session.get('csrf', '')
            }
        session.clear()
    return {'nav_user': None, 'year_sections': [], 'csrf': ''}

@app.route('/')
def index(): return render_template('landing.html')
@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); pw=request.form.get('password',''); year=request.form.get('year','');
        if len(name)<2 or '@' not in email or len(pw)<8 or year not in YEARS: flash('Enter valid details and choose your academic year. Password must be at least 8 characters.','error')
        else:
            c=connect()
            try:
                cur=c.execute('INSERT INTO users(name,email,password,year,department,college) VALUES(?,?,?,?,?,?)',(name,email,generate_password_hash(pw),year,request.form.get('department','').strip(),request.form.get('college','').strip())); uid=cur.lastrowid; c.commit(); c.close(); session.clear(); session['uid']=uid; session['csrf']=secrets.token_hex(16); seed_tasks(uid,year); return redirect(url_for('dashboard'))
            except sqlite3.IntegrityError: c.close(); flash('An account with this email already exists. Please log in.','error')
    return render_template('auth.html',mode='register')
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        c=connect(); u=c.execute('SELECT * FROM users WHERE email=?',(request.form.get('email','').strip().lower(),)).fetchone(); c.close()
        if u and check_password_hash(u['password'],request.form.get('password','')):
            session.clear(); session['uid']=u['id']; session['csrf']=secrets.token_hex(16); seed_tasks(u['id'],u['year']); return redirect(url_for('dashboard'))
        flash('Incorrect email or password.','error')
    return render_template('auth.html',mode='login')
@app.route('/logout',methods=['POST'])
@login_required
def logout(): session.clear(); return redirect(url_for('index'))
@app.route('/profile',methods=['GET','POST'])
@login_required
def profile():
    u=year_guard()
    if request.method=='POST':
        name=request.form.get('name','').strip()
        year=request.form.get('year','')
        department=request.form.get('department','').strip()
        college=request.form.get('college','').strip()
        career=request.form.get('career','').strip()
        if len(name)<2 or year not in YEARS:
            flash('Please enter a valid name and choose an academic year.','error')
        else:
            c=connect()
            c.execute('UPDATE users SET name=?,year=?,department=?,college=?,career=? WHERE id=?',
                      (name,year,department,college,career,u['id']))
            c.commit(); c.close()
            # Seeding only adds missing checklist rows. Existing progress for every
            # academic year remains stored under its own year and is never reset.
            seed_tasks(u['id'],year)
            flash('Profile updated. Your selected academic-year dashboard is ready.','success')
            return redirect(url_for('dashboard'))
    return render_template('profile.html',u=u,years=list(YEARS.keys()))

@app.route('/dashboard')
@login_required
def dashboard():
    u=year_guard(); c=connect(); stats=c.execute('SELECT COUNT(*) total,COALESCE(SUM(done),0) done FROM tasks WHERE user_id=? AND year=?',(u['id'],u['year'])).fetchone(); recent=c.execute('SELECT * FROM journal WHERE user_id=? ORDER BY entry_date DESC,id DESC LIMIT 4',(u['id'],)).fetchall(); projects=c.execute('SELECT COUNT(*) n FROM projects WHERE user_id=?',(u['id'],)).fetchone()['n']; attempts=c.execute('SELECT COUNT(*) n FROM test_attempts WHERE user_id=?',(u['id'],)).fetchone()['n']; c.close(); return render_template('dashboard.html',u=u,stats=stats,recent=recent,projects=projects,attempts=attempts)
@app.route('/roadmap')
@login_required
def roadmap():
    u=year_guard(); c=connect(); rows=c.execute('SELECT section,COUNT(*) total,SUM(done) done FROM tasks WHERE user_id=? AND year=? GROUP BY section ORDER BY MIN(id)',(u['id'],u['year'])).fetchall(); alltasks=c.execute('SELECT * FROM tasks WHERE user_id=? AND year=? ORDER BY id',(u['id'],u['year'])).fetchall(); c.close(); return render_template('roadmap.html',u=u,sections=CURRICULA[u['year']],rows=rows,tasks=alltasks)
@app.route('/task/<int:tid>/toggle',methods=['POST'])
@login_required
def toggle(tid):
    u=year_guard(); c=connect(); row=c.execute('SELECT * FROM tasks WHERE id=? AND user_id=? AND year=?',(tid,u['id'],u['year'])).fetchone()
    if not row: c.close(); abort(404)
    done=0 if row['done'] else 1; c.execute('UPDATE tasks SET done=?,completed_at=? WHERE id=?',(done,datetime.now().isoformat(timespec='seconds') if done else None,tid)); c.commit(); c.close(); return redirect(request.referrer or url_for('roadmap'))
@app.route('/journal',methods=['GET','POST'])
@login_required
def journal():
    u=year_guard(); c=connect()
    if request.method=='POST':
        c.execute('INSERT INTO journal(user_id,entry_date,learned,programs,hours,next_goal) VALUES(?,?,?,?,?,?)',(u['id'],request.form.get('entry_date') or date.today().isoformat(),request.form.get('learned',''),int(request.form.get('programs') or 0),float(request.form.get('hours') or 0),request.form.get('next_goal',''))); c.commit(); flash('Daily progress saved.','success')
    entries=c.execute('SELECT * FROM journal WHERE user_id=? ORDER BY entry_date DESC,id DESC',(u['id'],)).fetchall(); c.close(); return render_template('journal.html',u=u,entries=entries,today=date.today().isoformat())
@app.route('/reports')
@login_required
def reports():
    u=year_guard(); c=connect(); stats=c.execute('SELECT COUNT(*) total,COALESCE(SUM(done),0) done FROM tasks WHERE user_id=? AND year=?',(u['id'],u['year'])).fetchone(); logs=c.execute('SELECT COUNT(*) days,COALESCE(SUM(programs),0) programs,COALESCE(SUM(hours),0) hours FROM journal WHERE user_id=?',(u['id'],)).fetchone(); week=c.execute("SELECT COUNT(*) days,COALESCE(SUM(programs),0) programs,COALESCE(SUM(hours),0) hours FROM journal WHERE user_id=? AND entry_date>=date('now','-6 days')",(u['id'],)).fetchone(); month=c.execute("SELECT COUNT(*) days,COALESCE(SUM(programs),0) programs,COALESCE(SUM(hours),0) hours FROM journal WHERE user_id=? AND strftime('%Y-%m',entry_date)=strftime('%Y-%m','now')",(u['id'],)).fetchone(); attempts=c.execute('SELECT * FROM test_attempts WHERE user_id=? ORDER BY attempted_at DESC LIMIT 10',(u['id'],)).fetchall(); c.close(); return render_template('reports.html',u=u,stats=stats,logs=logs,week=week,month=month,attempts=attempts)
@app.route('/game')
@login_required
def game():
    u=year_guard()
    if u['year']!='First Year': abort(404)
    return render_template('game.html',u=u)

@app.route('/learning-resources')
@login_required
def learning_resources():
    u=year_guard()
    # Curated starter links. Prefer official documentation plus beginner-friendly interactive tutorials.
    resources = [
      ('Programming foundations','Start here if you are new to coding.',[
        ('W3Schools – Learn to Code','Free, short tutorials with editable examples for HTML, CSS, Python, Java, C, SQL and more.','https://www.w3schools.com/'),
        ('freeCodeCamp','Free guided lessons and hands-on projects for web development and programming.','https://www.freecodecamp.org/learn/'),
        ('CS50x – Introduction to Computer Science','A structured university-level introduction; use it when you are ready for a deeper course.','https://cs50.harvard.edu/x/')]),
      ('Web development: HTML, CSS & JavaScript','Useful for First-Year awareness and Second-Year practical learning.',[
        ('W3Schools HTML Tutorial','Begin with headings, paragraphs, links, images, lists and forms.','https://www.w3schools.com/html/'),
        ('W3Schools CSS Tutorial','Learn colours, fonts, spacing, box model, Flexbox and responsive layouts.','https://www.w3schools.com/css/'),
        ('W3Schools JavaScript Tutorial','Learn variables, conditions, loops, functions and DOM basics.','https://www.w3schools.com/js/'),
        ('MDN Learn Web Development','A structured path from beginner concepts to practical web skills.','https://developer.mozilla.org/en-US/docs/Learn_web_development')]),
      ('Python, C and Java', 'Choose the language that matches your current semester and roadmap.',[
        ('Python Official Tutorial','Reference for Python syntax and core language concepts.','https://docs.python.org/3/tutorial/'),
        ('W3Schools Python','Beginner-friendly examples and browser-based practice.','https://www.w3schools.com/python/'),
        ('Programiz C Tutorial','Beginner explanations and examples for C programming.','https://www.programiz.com/c-programming'),
        ('W3Schools Java','Beginner Java lessons and examples.','https://www.w3schools.com/java/'),
        ('dev.java Learn','Java learning material from the Java platform team.','https://dev.java/learn/')]),
      ('Problem solving & DSA','For Second, Third and Final Year practice.',[
        ('VisuAlgo','Visual animations for common data structures and algorithms.','https://visualgo.net/en'),
        ('GeeksforGeeks – DSA','Topic-wise explanations and practice problems.','https://www.geeksforgeeks.org/data-structures/'),
        ('LeetCode','Coding interview practice; start with easy problems and patterns.','https://leetcode.com/problemset/'),
        ('HackerRank','Practice programming, problem solving and language skills.','https://www.hackerrank.com/domains')]),
      ('Git, GitHub & professional profiles','Useful for First-Year profile setup and later project updates.',[
        ('GitHub Skills','Interactive, repository-based lessons for learning GitHub workflows.','https://skills.github.com/'),
        ('GitHub Docs – Get started','Official guide to repositories, commits and collaboration.','https://docs.github.com/en/get-started'),
        ('LinkedIn Help Center','Official help for profile settings, networking and account features.','https://www.linkedin.com/help/linkedin')]),
      ('AI, data and mathematics','Explore these after understanding programming basics.',[
        ('Google Machine Learning Crash Course','Practical introduction to ML concepts and exercises.','https://developers.google.com/machine-learning/crash-course'),
        ('Kaggle Learn','Short practical courses in Python, data visualisation, pandas and ML.','https://www.kaggle.com/learn'),
        ('NumPy Learn','Learning material for numerical computing with Python.','https://numpy.org/learn/'),
        ('SQLBolt','Interactive SQL lessons and exercises.','https://sqlbolt.com/')])]
    resources.extend([
      ('Machine learning & deep learning','Follow a practical sequence: data preparation, model training, evaluation and neural networks.',[
        ('Google Machine Learning Crash Course','Concepts, interactive exercises and ML workflows.','https://developers.google.com/machine-learning/crash-course'),
        ('Scikit-learn User Guide','Supervised learning, clustering, preprocessing, pipelines and evaluation.','https://scikit-learn.org/stable/user_guide.html'),
        ('PyTorch Tutorials','Neural networks, tensors, training loops and deep learning examples.','https://pytorch.org/tutorials/'),
        ('TensorFlow Tutorials','Beginner-to-advanced model building and computer vision examples.','https://www.tensorflow.org/tutorials')]),
      ('Generative AI, LLMs & RAG','Explore LLM fundamentals, prompt design, embeddings, retrieval and application building.',[
        ('Hugging Face Learn','LLMs, transformers, NLP and practical model usage.','https://huggingface.co/learn'),
        ('Pinecone Learn','Embeddings, vector search and retrieval concepts.','https://www.pinecone.io/learn/'),
        ('LangChain RAG tutorials','Document loading, chunking, retrieval and generation workflows.','https://python.langchain.com/docs/tutorials/rag/'),
        ('Google AI for Developers','Generative AI concepts and application guides.','https://ai.google.dev/')]),
      ('Statistics & data analysis','Build the mathematical and data-handling foundations used in AI/ML.',[
        ('Khan Academy Statistics','Statistics and probability foundations.','https://www.khanacademy.org/math/statistics-probability'),
        ('NumPy Learn','Arrays, numerical operations and broadcasting.','https://numpy.org/learn/'),
        ('Pandas Getting Started','DataFrames, filtering, grouping and cleaning.','https://pandas.pydata.org/docs/getting_started/'),
        ('Matplotlib Tutorials','Plotting and visualising data.','https://matplotlib.org/stable/tutorials/')])
    ])
    return render_template('learning_resources.html',u=u,resources=resources)

@app.route('/career',methods=['GET','POST'])
@login_required
def career():
    u=year_guard(); c=connect()
    if request.method=='POST': c.execute('UPDATE users SET career=? WHERE id=?',(request.form.get('career',''),u['id'])); c.commit(); flash('Career interest updated.','success')
    c.close(); u=current_user(); return render_template('career.html',u=u,careers=CAREERS)
@app.route('/companies')
@login_required
def companies():
    u=year_guard()
    if u['year'] not in ('Third Year','Final Year'): abort(404)
    return render_template('companies.html',u=u,companies=COMPANIES,company_directory=COMPANY_DIRECTORY)
FINAL_QUIZ=QUIZ+[
('DSA','Which traversal explores a graph level by level?',['DFS','BFS','Inorder','Postorder'],1,'Breadth-first search explores vertices level by level.'),
('DSA','Which technique avoids recomputing overlapping subproblems?',['Dynamic programming','Bubble sort','Linear search','Hash collision'],0,'Dynamic programming stores results of subproblems.'),
('Aptitude','A product costs ₹800 after a 20% discount. What was its marked price?',['₹900','₹960','₹1,000','₹1,200'],2,'800 is 80% of marked price, so 800 / 0.8 = 1,000.'),
('DBMS','Which SQL clause groups rows with the same values?',['ORDER BY','GROUP BY','WHERE','DISTINCT'],1,'GROUP BY forms groups for aggregate calculations.'),
('Operating Systems','Which condition is necessary for deadlock?',['Compilation','Circular wait','Paging only','Caching'],1,'Circular wait is one of the Coffman conditions for deadlock.'),
('Networks','Which protocol provides reliable, connection-oriented transport?',['UDP','IP','TCP','DNS'],2,'TCP provides connection-oriented reliable delivery.'),
('Programming','What is the purpose of a unit test?',['Test a small unit of code','Deploy an application','Design a database','Compress files'],0,'Unit tests validate individual functions or components.'),
('Verbal Ability','Choose the grammatically correct sentence.',['She have completed it','She has completed it','She completing it','She are completed it'],1,'The singular subject She takes has.'),
('DSA','Which data structure is commonly used for function call management?',['Queue','Call stack','Graph','Hash table'],1,'Function calls and local execution contexts use the call stack.'),
('Aptitude','The average of 12, 18 and 24 is:',['16','18','20','22'],1,'(12 + 18 + 24) / 3 = 18.')]
@app.route('/company-roadmap')
@login_required
def company_roadmap():
    u=year_guard()
    if u['year']!='Final Year': abort(404)
    company=request.args.get('company','Google')
    if company not in [c[0] for c in COMPANIES]: company='Google'
    steps=COMPANY_PREP.get(company,['Review the official job description','Map required skills to your current strengths','Practise role-specific coding and technical topics','Complete mock assessments','Prepare project and behavioural interview examples'])
    return render_template('company_roadmap.html',u=u,companies=COMPANIES,company=company,steps=steps)

@app.route('/tests',methods=['GET','POST'])
@login_required
def tests():
    u=year_guard()
    if u['year'] not in ('Third Year','Final Year'): abort(404)
    bank=QUIZ if u['year']=='Third Year' else FINAL_QUIZ
    if request.method=='POST':
        answers={str(i):request.form.get('q'+str(i)) for i in range(len(bank))}
        score=sum(1 for i,q in enumerate(bank) if answers[str(i)]==str(q[3]))
        c=connect(); c.execute('INSERT INTO test_attempts(user_id,category,score,total,answers) VALUES(?,?,?,?,?)',(u['id'],'Third Year Weekly Quiz' if u['year']=='Third Year' else 'Final Year Placement Mock',score,len(bank),json.dumps(answers))); c.commit(); c.close()
        return render_template('test_result.html',u=u,quiz=bank,answers=answers,score=score)
    return render_template('tests.html',u=u,quiz=bank)
@app.route('/projects',methods=['GET','POST'])
@login_required
def projects():
    u=year_guard(); c=connect()
    if request.method=='POST': c.execute('INSERT INTO projects(user_id,title,category,status,description,link) VALUES(?,?,?,?,?,?)',(u['id'],request.form.get('title',''),request.form.get('category','Software'),request.form.get('status','Planned'),request.form.get('description',''),request.form.get('link',''))); c.commit(); flash('Project added.','success')
    rows=c.execute('SELECT * FROM projects WHERE user_id=? ORDER BY id DESC',(u['id'],)).fetchall(); c.close(); return render_template('projects.html',u=u,projects=rows)
@app.route('/applications',methods=['GET','POST'])
@login_required
def applications():
    u=year_guard()
    if u['year'] not in ('Third Year','Final Year'): abort(404)
    c=connect()
    if request.method=='POST': c.execute('INSERT INTO applications(user_id,company,role,status,link,notes) VALUES(?,?,?,?,?,?)',(u['id'],request.form.get('company',''),request.form.get('role',''),request.form.get('status','Interested'),request.form.get('link',''),request.form.get('notes',''))); c.commit(); flash('Application saved.','success')
    rows=c.execute('SELECT * FROM applications WHERE user_id=? ORDER BY id DESC',(u['id'],)).fetchall(); c.close(); return render_template('applications.html',u=u,applications=rows)
@app.route('/application/<int:aid>/status',methods=['POST'])
@login_required
def application_status(aid):
    u=year_guard(); c=connect(); c.execute('UPDATE applications SET status=? WHERE id=? AND user_id=?',(request.form.get('status','Interested'),aid,u['id'])); c.commit(); c.close(); return redirect(url_for('applications'))
def resource_for_topic(title, slug):
    t=title.lower()
    if 'python' in t: return ('Python Docs','https://docs.python.org/3/tutorial/')
    if 'java' in t: return ('dev.java','https://dev.java/learn/')
    if 'c:' in t or t.startswith('c '): return ('Programiz C','https://www.programiz.com/c-programming')
    if 'sql' in t or 'dbms' in t: return ('W3Schools SQL','https://www.w3schools.com/sql/')
    if any(x in t for x in ['array','string','search','sort','linked list','stack','queue','hash','recursion','tree','heap','graph','greedy','dynamic programming','backtracking','complexity','pointer','trie','segment tree','bit manipulation']): return ('VisuAlgo / DSA','https://visualgo.net/en')
    if any(x in t for x in ['machine learning','regression','decision tree','random forest','nearest neighbours','naive bayes','support vector','k-means','clustering','pca','feature engineering','scikit','supervised','unsupervised','model','metrics','data cleaning','dataset']): return ('Google ML Crash Course','https://developers.google.com/machine-learning/crash-course')
    if any(x in t for x in ['neural','perceptron','activation','backpropagation','convolution','cnn','rnn','lstm','transformer','deep learning']): return ('PyTorch Tutorials','https://pytorch.org/tutorials/')
    if any(x in t for x in ['generative','llm','prompt','embedding','vector','rag','fine-tuning','language model']): return ('Hugging Face Learn','https://huggingface.co/learn')
    if any(x in t for x in ['html','css','javascript','web']): return ('MDN Web Docs','https://developer.mozilla.org/en-US/docs/Learn')
    if any(x in t for x in ['git','github','repository','readme','commit','branch']): return ('GitHub Skills','https://skills.github.com/')
    if any(x in t for x in ['aptitude','percentage','ratio','profit','time and work','probability','reasoning','verbal']): return ('IndiaBIX','https://www.indiabix.com/')
    if any(x in t for x in ['linkedin','network','profile']): return ('LinkedIn Help','https://www.linkedin.com/help/linkedin')
    if any(x in t for x in ['resume','interview','behavioural','behaviour','career']): return ('Career preparation guide','https://www.google.com/about/careers/applications/')
    if any(x in t for x in ['paper','research']): return ('IEEE Author Center','https://ieeeauthorcenter.ieee.org/')
    if any(x in t for x in ['hackathon','prototype','pitch']): return ('Devpost','https://devpost.com/')
    return TOPIC_RESOURCES.get(slug, ('Free learning resource','https://www.geeksforgeeks.org/'))

@app.route('/section/<path:slug>')
@login_required
def section(slug):
    u=year_guard(); found=next((s for s in CURRICULA[u['year']] if s[1]==slug),None)
    if not found: abort(404)
    c=connect(); tasks=c.execute('SELECT * FROM tasks WHERE user_id=? AND year=? AND section=?',(u['id'],u['year'],found[0])).fetchall(); c.close(); resource=TOPIC_RESOURCES.get(found[1], ('Free learning resource', 'https://www.geeksforgeeks.org/')); task_resources={t['id']:resource_for_topic(t['title'],found[1]) for t in tasks}; return render_template('section.html',u=u,section=found,tasks=tasks,resource=resource,task_resources=task_resources)
INTERVIEW_PROMPTS=[
'Introduce yourself and summarise your technical journey.',
'Explain one project you built. What problem does it solve and what was your contribution?',
'Describe a challenging technical bug and how you debugged it.',
'How would you approach a coding problem you have never seen before?',
'Tell me about a time you worked with a team or handled disagreement.',
'Why are you interested in this role and this company?']
@app.route('/mock-interviews',methods=['GET','POST'])
@login_required
def mock_interviews():
    u=year_guard()
    if u['year']!='Final Year': abort(404)
    c=connect()
    if request.method=='POST':
        question=request.form.get('question',''); answer=request.form.get('answer','').strip(); rating=int(request.form.get('rating') or 3)
        if answer:
            c.execute('INSERT INTO interview_practice(user_id,question,answer,rating) VALUES(?,?,?,?)',(u['id'],question,answer,rating)); c.commit(); flash('Your mock interview response was saved. Review and improve it before your next attempt.','success')
    history=c.execute('SELECT * FROM interview_practice WHERE user_id=? ORDER BY id DESC LIMIT 12',(u['id'],)).fetchall(); c.close()
    return render_template('interviews.html',u=u,prompts=INTERVIEW_PROMPTS,history=history)

@app.errorhandler(404)
def not_found(e): return render_template('404.html'),404
if __name__=='__main__': app.run(debug=True)
