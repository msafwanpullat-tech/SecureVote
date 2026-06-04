# 🗳️ HOW YOUR VOTING SYSTEM WORKS

## 📋 System Overview

Your voting system is a **3-tier architecture** with frontend, backend, and database layers.

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER (VOTER) BROWSER                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Register    │  │    Login     │  │    Vote      │          │
│  │    Page      │  │     Page     │  │     Page     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                            ↓ HTTP API Calls
┌─────────────────────────────────────────────────────────────────┐
│                  FLASK BACKEND (app.py)                         │
│  Receives requests → Validates data → Queries database         │
│  Returns JSON responses with status codes                       │
└─────────────────────────────────────────────────────────────────┘
                            ↓ SQL Queries
┌─────────────────────────────────────────────────────────────────┐
│                    MYSQL DATABASE                               │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐          │
│  │  voter   │ │ election │ │candidate │ │  vote    │          │
│  │ (users)  │ │(contests)│ │(options) │ │(ballots) │          │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘          │
│                                                                  │
│  UNIQUE(voter_id, election_id) ← ONE-VOTE ENFORCEMENT          │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 COMPLETE VOTING WORKFLOW

### Step 1: Voter Registers
```
Browser (register.html)
    ↓
    User fills: email, password, name, age, address
    ↓
POST /api/register → Backend (app.py, lines 200-280)
    ↓
    Validate email not duplicate
    Hash password with SHA256
    Generate 6-digit OTP
    Send OTP email
    Store in pending_registrations{email: otp}
    ↓
Response: {"otp": "123456"} ← Show to user
```

### Step 2: Verify OTP
```
Browser shows OTP prompt
    ↓
    User enters 6 digits
    ↓
POST /api/verify_otp → Backend (app.py, lines 320-380)
    ↓
    Check OTP matches what we sent
    If correct: INSERT voter into database
    If wrong: Return error
    ↓
Response: {"voter_id": 1, "message": "verified"}
```

### Step 3: Voter Logs In
```
Browser (voter_login.html)
    ↓
    User enters: email, password
    ↓
POST /api/voter_login → Backend (app.py, lines 410-440)
    ↓
    Hash password with SHA256
    Query: SELECT voter FROM database WHERE email=? AND password=?
    If found: Return voter_id and name
    If not: Return error "Invalid credentials"
    ↓
Response: {"voter_id": 1, "name": "John Doe"}
↓
Browser stores in localStorage: {"voter_id": 1, "name": "John"}
```

### Step 4: Voter Sees Elections (voter_dashboard.html)
```
GET /api/elections → Backend (app.py, lines 570-590)
    ↓
    Query database: SELECT * FROM election
    ↓
Response: [
    {"election_id": 1, "title": "Student Council", "status": "OPEN"},
    {"election_id": 2, "title": "Class Rep", "status": "CLOSED"}
]
↓
Browser displays list with:
  - Election name
  - Status badge (OPEN/CLOSED)
  - Vote button (only if OPEN)
  - Results button
```

### Step 5: Voter Selects Candidates (vote.html)
```
Browser loads URL: vote.html?election_id=1
    ↓
GET /api/election/1/candidates → Backend (app.py, lines 635-645)
    ↓
    Query: SELECT * FROM candidate WHERE election_id=1
    ↓
Response: [
    {"candidate_id": 1, "name": "Alice Johnson", "description": "..."},
    {"candidate_id": 2, "name": "Bob Smith", "description": "..."},
    {"candidate_id": 3, "name": "Carol White", "description": "..."}
]
↓
Browser displays 3 radio buttons (single selection forced)
User can only pick ONE
```

### Step 6: Voter Casts Vote (THE CRITICAL PART)
```
Browser collects:
    voter_id (from localStorage, retrieved from login)
    election_id (from URL parameter)
    candidate_id (selected radio button)
    ↓
POST /api/vote → Backend (app.py, lines 446-540)
    ↓
    🔍 VALIDATION CHECKS (3-level protection):
    
    Level 1 - Input validation:
        ✓ voter_id, election_id, candidate_id not missing
    
    Level 2 - Database verification:
        ✓ Voter exists: SELECT voter_id FROM voter WHERE voter_id=?
        ✓ Election exists: SELECT election_id FROM election WHERE election_id=?
        ✓ Candidate belongs to election: 
            SELECT candidate_id FROM candidate 
            WHERE candidate_id=? AND election_id=?
    
    Level 3 - ONE-VOTE ENFORCEMENT (Pre-check):
        ✓ Check if already voted:
            SELECT vote_id FROM vote 
            WHERE voter_id=? AND election_id=?
            ↓
            If found: Return HTTP 409 with "You have already voted"
            If not found: Continue...
    
    Level 4 - Database constraint (final safeguard):
        ✓ Insert vote: INSERT INTO vote (voter_id, election_id, candidate_id)
        ✓ UNIQUE(voter_id, election_id) constraint prevents duplicate
            Even if code had bug, database prevents it!
    ↓
Response (First vote):   HTTP 201 "Vote cast successfully"
Response (Duplicate):    HTTP 409 "You have already voted in this election"
```

### Step 7: Voter Views Results (result.html)
```
Browser loads URL: result.html?election_id=1
    ↓
GET /api/election/1/results → Backend (app.py, lines 655-705)
    ↓
    SQL QUERY WITH GROUP BY (THE KEY!):
    
    SELECT 
        c.candidate_id,
        c.name,
        COUNT(v.vote_id) as votes     ← Counts votes per candidate
    FROM candidate c
    LEFT JOIN vote v 
        ON c.candidate_id = v.candidate_id 
        AND v.election_id = 1
    WHERE c.election_id = 1
    GROUP BY c.candidate_id, c.name  ← Groups by candidate
    ORDER BY votes DESC              ← Highest votes first
    ↓
Response: [
    {"candidate_id": 1, "name": "Alice Johnson", "votes": 5},
    {"candidate_id": 3, "name": "Carol White", "votes": 3},
    {"candidate_id": 2, "name": "Bob Smith", "votes": 2}
]
↓
Browser displays:
    - Alice Johnson: ██████████ 5 votes (50%)
    - Carol White:  ██████ 3 votes (30%)
    - Bob Smith:    ████ 2 votes (20%)
```

---

## 🔐 ONE-VOTE ENFORCEMENT (The Security Magic)

This is the **most important feature**. It works in 3 layers:

### Layer 1: Frontend Protection
```javascript
// In vote.html - user can only select ONE candidate
<input type="radio" name="candidate" value="1"> Alice
<input type="radio" name="candidate" value="2"> Bob
<input type="radio" name="candidate" value="3"> Carol
```
**Radio buttons** = only ONE can be selected at a time

### Layer 2: API Protection (Backend Pre-Check)
```python
# app.py lines 515-522
cursor.execute(
    "SELECT vote_id FROM vote WHERE voter_id=%s AND election_id=%s",
    (voter_id, election_id)
)
if cursor.fetchone():  # If existing vote found
    return {
        "message": "You have already voted in this election",
        "error_code": "ALREADY_VOTED"
    }, 409  # HTTP 409 = Conflict
```
**Catches duplicates BEFORE inserting**

### Layer 3: Database Protection (Constraint)
```sql
-- In database schema (db.py)
CREATE TABLE vote (
    vote_id INT PRIMARY KEY AUTO_INCREMENT,
    voter_id INT,
    election_id INT,
    candidate_id INT,
    UNIQUE(voter_id, election_id)  ← THIS PREVENTS DUPLICATES
)
```
**Database ITSELF rejects duplicate insertions**

### Why 3 Layers?
```
Frontend alone: Can be bypassed (user opens developer tools)
API alone: Could have bugs
Database alone: Slow error handling

3 layers = Defense in depth
Even if one fails, others catch it!
```

---

## 📊 HOW RESULTS ARE CALCULATED

### SQL GROUP BY Query (app.py lines 668-680)
```sql
SELECT 
    c.candidate_id,
    c.name,
    COUNT(v.vote_id) as votes
FROM candidate c
LEFT JOIN vote v 
    ON c.candidate_id = v.candidate_id 
    AND v.election_id = 1
WHERE c.election_id = 1
GROUP BY c.candidate_id, c.name
ORDER BY votes DESC
```

### How It Works Step-by-Step:

**Step 1: Candidates Table**
```
candidate_id | name          | election_id
1            | Alice Johnson | 1
2            | Bob Smith     | 1
3            | Carol White   | 1
```

**Step 2: Votes Table**
```
vote_id | voter_id | election_id | candidate_id
1       | 1        | 1           | 1 (Alice)
2       | 2        | 1           | 1 (Alice)
3       | 3        | 1           | 3 (Carol)
4       | 4        | 1           | 1 (Alice)
5       | 5        | 1           | 3 (Carol)
6       | 6        | 1           | 2 (Bob)
```

**Step 3: GROUP BY Aggregation**
```
candidate_id | name          | COUNT(votes)
1            | Alice Johnson | 3
3            | Carol White   | 2
2            | Bob Smith     | 1
```

**Step 4: Frontend Visualization**
```
Alice Johnson: ██████████ 3 votes (50%)
Carol White:   ██████ 2 votes (33%)
Bob Smith:     ███ 1 vote (17%)
```

### Key Points:
- ✅ **COUNT(v.vote_id)** = counts votes for each candidate
- ✅ **LEFT JOIN** = includes candidates with 0 votes
- ✅ **GROUP BY** = groups votes by candidate
- ✅ **ORDER BY votes DESC** = sorts highest to lowest

---

## 🌐 API ENDPOINTS SUMMARY

| Method | Endpoint | What It Does | Returns |
|--------|----------|-------------|---------|
| **POST** | /api/register | Create voter, send OTP | `{otp}` |
| **POST** | /api/verify_otp | Confirm OTP, insert voter | `{voter_id}` |
| **POST** | /api/voter_login | Authenticate voter | `{voter_id, name}` |
| **GET** | /api/elections | List all elections | `[elections]` |
| **POST** | /api/election/create | Create new election | `{election_id}` |
| **POST** | /api/candidate/create | Add candidate | `{candidate_id}` |
| **GET** | /api/election/{id}/candidates | Get candidates | `[candidates]` |
| **POST** | /api/vote | Cast vote | `{voter_id, ...}` |
| **GET** | /api/election/{id}/results | Get SQL GROUP BY results | `[{candidate, votes}]` |

---

## 💾 DATABASE SCHEMA

```
voter table:
  voter_id (PRIMARY KEY)
  email (UNIQUE)
  password (SHA256 hash)
  first_name, last_name, age, address

election table:
  election_id (PRIMARY KEY)
  title
  status (OPEN or CLOSED)
  start_time, end_time

candidate table:
  candidate_id (PRIMARY KEY)
  election_id (FOREIGN KEY)
  name
  description

vote table:
  vote_id (PRIMARY KEY)
  voter_id (FOREIGN KEY)
  election_id (FOREIGN KEY)
  candidate_id (FOREIGN KEY)
  UNIQUE(voter_id, election_id) ← ONE-VOTE ENFORCEMENT!

pending_otp table:
  id (PRIMARY KEY)
  email (UNIQUE)
  otp
  expires_at
```

---

## 📱 Frontend Files (What User Sees)

| File | Purpose | Key Functions |
|------|---------|---|
| **register.html** | Create account | registerVoter(), verifyOTP() |
| **voter_login.html** | Login | loginVoter() stores session |
| **voter_dashboard.html** | Main menu | Lists elections, vote/results buttons |
| **vote.html** | Cast vote | Loads candidates, sends POST /api/vote |
| **result.html** | See results | Fetches from /api/election/{id}/results |

---

## 🔄 REQUEST/RESPONSE FLOW

### Example: Casting a Vote

**Frontend Sends:**
```json
{
  "voter_id": 1,
  "election_id": 1,
  "candidate_id": 2
}
```
↓ (HTTP POST to /api/vote)

**Backend Processes:**
1. Validates inputs
2. Checks voter exists
3. Checks election exists
4. Checks candidate belongs to election
5. **Pre-checks if already voted** ← Key step!
6. Inserts vote
7. Database UNIQUE constraint final check

**Backend Responds:**

**Success (First vote):**
```json
{
  "message": "Vote cast successfully",
  "voter_id": 1,
  "election_id": 1,
  "candidate_id": 2
}
```
HTTP Status: **201 Created**

**Failure (Already voted):**
```json
{
  "message": "You have already voted in this election",
  "error_code": "ALREADY_VOTED"
}
```
HTTP Status: **409 Conflict**

**Frontend:** Shows appropriate message to user

---

## ✨ KEY DESIGN DECISIONS

### 1. Why POST for voting?
- POST = "create a new resource"
- Vote is a new record in database
- Follows REST conventions

### 2. Why HTTP 409 for duplicate votes?
- 409 = "Conflict"
- Perfect for "already voted" scenario
- Better than 400 (generic error)

### 3. Why SQL GROUP BY instead of counting in code?
```python
# ❌ Bad (slow, error-prone):
candidates = get_all_candidates()
for candidate in candidates:
    count = database.query_votes_for_candidate(candidate)

# ✅ Good (fast, single query):
results = database.query("""
    SELECT candidate, COUNT(votes) 
    FROM vote 
    GROUP BY candidate
""")
```

### 4. Why UNIQUE constraint in database?
- Code can have bugs
- Frontend can be bypassed
- Database constraint = **guaranteed enforcement**

---

## 🎯 COMPLETE EXAMPLE: Casting a Vote

```
USER ACTION:
1. Already logged in (voter_id=1, name="Alice" in localStorage)
2. Clicks "Vote" on election #1
3. Selects candidate #2 (Bob)
4. Clicks "Submit Vote"

FRONTEND JavaScript (vote.html):
function submitVote() {
    const voter = JSON.parse(localStorage.getItem('voter_session'));
    const candidate = document.querySelector('input[name="candidate"]:checked').value;
    
    fetch('http://127.0.0.1:5000/api/vote', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            voter_id: 1,
            election_id: 1,
            candidate_id: 2
        })
    })
    .then(response => {
        if (response.status === 201) {
            alert('Vote submitted successfully!');
            window.location.href = 'voter_dashboard.html';
        } else if (response.status === 409) {
            alert('You have already voted in this election');
        }
    })
}

BACKEND Processing (app.py /api/vote):
1. Extract voter_id=1, election_id=1, candidate_id=2
2. Validate inputs ✓
3. Check voter #1 exists ✓
4. Check election #1 exists ✓
5. Check candidate #2 belongs to election #1 ✓
6. Query: SELECT vote_id FROM vote WHERE voter_id=1 AND election_id=1
   Result: NULL (no previous vote) ✓
7. INSERT INTO vote (1, 1, 2) ✓
8. COMMIT ✓
9. Return HTTP 201 ✓

DATABASE:
vote table now has new row:
vote_id | voter_id | election_id | candidate_id
7       | 1        | 1           | 2

FRONTEND:
User sees "Vote submitted successfully!"
Redirected to dashboard
```

---

## 🚀 THAT'S IT!

Your system is:
- **Simple**: User registers → logs in → votes
- **Secure**: 3-level one-vote protection
- **Efficient**: SQL GROUP BY for fast results
- **Professional**: Proper HTTP status codes and error handling

The backend app.py is 734 lines of code that handles all of this!

---

**Questions?** Each section above explains a part. Ask about any specific area! 🎯
