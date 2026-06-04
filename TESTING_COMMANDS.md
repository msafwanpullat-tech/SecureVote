# 🗳️ TESTING COMMANDS REFERENCE

Quick copy-paste reference for testing all features of the voting system.

---

## ⚡ START SERVICES

### Terminal 1: Start Backend
```powershell
cd c:\safvan\online-voting-system\backend
python app.py
# Expected: Flask running on http://127.0.0.1:5000
```

### Terminal 2: Start Frontend Server
```powershell
cd c:\safvan\online-voting-system
python -m http.server 5500
# Expected: Serving HTTP on 0.0.0.0 port 5500
```

---

## 🧪 AUTOMATED TESTING

### Option 1: Complete Auto Test
1. Open: `http://127.0.0.1:5500/FULL_TEST.html`
2. Click: **"Run Complete Test Workflow"**
3. Watch it automatically execute all 7 steps

### Option 2: Simple Interface
1. Open: `http://127.0.0.1:5500/simple_test.html`
2. Fill forms and test each feature individually

---

## 🔧 MANUAL API TESTING (PowerShell)

### 1. Check Backend Health
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/test" | Select-Object -ExpandProperty Content
```

**Expected Response:**
```json
{"message":"Backend is working! Server time: ..."}
```

---

### 2. Register a New Voter

```powershell
$registerData = @{
    "first_name" = "John"
    "last_name" = "Doe"
    "email" = "john@example.com"
    "age" = 25
    "address" = "123 Main St"
    "password" = "SecurePass123!@"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/register" `
  -Method POST `
  -Body $registerData `
  -ContentType "application/json"

$response.Content | ConvertFrom-Json
```

**Expected Response:**
```json
{
  "message": "OTP sent successfully",
  "otp": "123456"
}
```

**💡 Note:** The OTP is returned in response. For real email, check inbox or console.

---

### 3. Verify OTP

```powershell
$verifyData = @{
    "email" = "john@example.com"
    "otp" = "123456"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/verify_otp" `
  -Method POST `
  -Body $verifyData `
  -ContentType "application/json"

$response.Content | ConvertFrom-Json
```

**Expected Response:**
```json
{
  "message": "Email verified successfully. Voter registration complete!",
  "voter_id": 1
}
```

---

### 4. Login

```powershell
$loginData = @{
    "email" = "john@example.com"
    "password" = "SecurePass123!@"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/voter_login" `
  -Method POST `
  -Body $loginData `
  -ContentType "application/json"

$response.Content | ConvertFrom-Json
```

**Expected Response:**
```json
{
  "message": "Login successful",
  "voter_id": 1,
  "name": "John Doe"
}
```

---

### 5. Create Election

```powershell
$electionData = @{
    "title" = "Student Council 2026"
    "status" = "OPEN"
    "start_time" = "2026-01-25T14:00:00"
    "end_time" = "2026-01-25T18:00:00"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/election/create" `
  -Method POST `
  -Body $electionData `
  -ContentType "application/json"

$response.Content | ConvertFrom-Json
```

**Expected Response:**
```json
{
  "message": "Election created successfully",
  "election_id": 1
}
```

---

### 6. Add Candidate

```powershell
$candidateData = @{
    "election_id" = 1
    "name" = "Alice Johnson"
    "description" = "Experienced leader focused on student welfare"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/candidate/create" `
  -Method POST `
  -Body $candidateData `
  -ContentType "application/json"

$response.Content | ConvertFrom-Json
```

**Expected Response:**
```json
{
  "message": "Candidate created successfully",
  "candidate_id": 1
}
```

**Repeat 2-3 more times with different candidates:**
- Bob Smith
- Carol White

---

### 7. Get Election Candidates

```powershell
$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/election/1/candidates"
$response.Content | ConvertFrom-Json
```

**Expected Response:**
```json
{
  "election_id": 1,
  "election_title": "Student Council 2026",
  "candidates": [
    {"candidate_id": 1, "name": "Alice Johnson", "description": "..."},
    {"candidate_id": 2, "name": "Bob Smith", "description": "..."},
    {"candidate_id": 3, "name": "Carol White", "description": "..."}
  ]
}
```

---

### 8. Cast Vote (First Vote - Should Succeed)

```powershell
$voteData = @{
    "voter_id" = 1
    "election_id" = 1
    "candidate_id" = 1
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/vote" `
  -Method POST `
  -Body $voteData `
  -ContentType "application/json"

Write-Host "Status Code: $($response.StatusCode)"
$response.Content | ConvertFrom-Json
```

**Expected Response (HTTP 201):**
```json
{
  "message": "Vote submitted successfully",
  "voter_id": 1,
  "election_id": 1,
  "candidate_id": 1
}
```

---

### 9. Cast Vote Again (Should Fail - One-Vote Enforcement)

```powershell
$voteData = @{
    "voter_id" = 1
    "election_id" = 1
    "candidate_id" = 2
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/vote" `
  -Method POST `
  -Body $voteData `
  -ContentType "application/json" `
  -ErrorAction SilentlyContinue

Write-Host "Status Code: $($response.StatusCode)"
$response.Content | ConvertFrom-Json
```

**Expected Response (HTTP 409):**
```json
{
  "message": "You have already voted in this election",
  "error_code": "ALREADY_VOTED"
}
```

**✅ This proves one-vote enforcement is working!**

---

### 10. View Election Results

```powershell
$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/election/1/results"
$response.Content | ConvertFrom-Json
```

**Expected Response (SQL GROUP BY):**
```json
{
  "election_id": 1,
  "election_title": "Student Council 2026",
  "total_votes": 1,
  "results": [
    {
      "candidate_id": 1,
      "candidate_name": "Alice Johnson",
      "votes": 1
    },
    {
      "candidate_id": 2,
      "candidate_name": "Bob Smith",
      "votes": 0
    },
    {
      "candidate_id": 3,
      "candidate_name": "Carol White",
      "votes": 0
    }
  ]
}
```

---

### 11. List All Elections

```powershell
$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/elections"
$response.Content | ConvertFrom-Json
```

**Expected Response:**
```json
{
  "elections": [
    {
      "election_id": 1,
      "title": "Student Council 2026",
      "status": "OPEN",
      "start_time": "2026-01-25T14:00:00",
      "end_time": "2026-01-25T18:00:00"
    }
  ]
}
```

---

## 📊 DATABASE VERIFICATION

### Check Tables Exist

```powershell
mysql -u ov_user -p"ov_pass123" online_voting -e "SHOW TABLES;"
```

**Expected Output:**
```
Tables_in_online_voting
admin
candidate
election
pending_otp
vote
voter
```

---

### Verify UNIQUE Constraint on Vote

```powershell
mysql -u ov_user -p"ov_pass123" online_voting -e "DESC vote;"
```

**Look for:**
```
UNIQUE (voter_id, election_id)
```

---

### Check Voters

```powershell
mysql -u ov_user -p"ov_pass123" online_voting -e "SELECT voter_id, email, CONCAT(first_name, ' ', last_name) as name FROM voter;"
```

---

### Check Elections

```powershell
mysql -u ov_user -p"ov_pass123" online_voting -e "SELECT election_id, title, status FROM election;"
```

---

### Check Votes

```powershell
mysql -u ov_user -p"ov_pass123" online_voting -e "SELECT * FROM vote;"
```

---

### Check Vote Count by Candidate (SQL GROUP BY)

```powershell
mysql -u ov_user -p"ov_pass123" online_voting -e "
  SELECT 
    c.candidate_id,
    c.name,
    COUNT(v.vote_id) as votes
  FROM candidate c
  LEFT JOIN vote v ON c.candidate_id = v.candidate_id
  GROUP BY c.candidate_id, c.name
  ORDER BY votes DESC;"
```

---

### Check Candidates for Election

```powershell
mysql -u ov_user -p"ov_pass123" online_voting -e "
  SELECT candidate_id, name, description 
  FROM candidate 
  WHERE election_id = 1;"
```

---

## 🔐 SECURITY TESTS

### Test SQL Injection Prevention

```powershell
$sqlInjectionData = @{
    "email" = "test' OR '1'='1"
    "password" = "' OR '1'='1"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/voter_login" `
  -Method POST `
  -Body $sqlInjectionData `
  -ContentType "application/json" `
  -ErrorAction SilentlyContinue

$response.Content | ConvertFrom-Json
```

**Expected:** Error message, NOT bypassed login

---

### Test One-Vote Enforcement (Direct API)

**First vote:**
```powershell
$vote1 = @{
    "voter_id" = 5
    "election_id" = 1
    "candidate_id" = 1
} | ConvertTo-Json

$r1 = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/vote" `
  -Method POST -Body $vote1 -ContentType "application/json"
$r1.Content | ConvertFrom-Json  # Should succeed (HTTP 201)
```

**Second vote (same election):**
```powershell
$vote2 = @{
    "voter_id" = 5
    "election_id" = 1
    "candidate_id" = 2
} | ConvertTo-Json

$r2 = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/vote" `
  -Method POST -Body $vote2 -ContentType "application/json" -ErrorAction SilentlyContinue
$r2.Content | ConvertFrom-Json  # Should fail (HTTP 409)
```

---

## 🌐 BROWSER-BASED TESTING

### Manual Voter Flow

1. **Register**
   ```
   http://127.0.0.1:5500/register.html
   - Fill form
   - Submit
   - Get OTP
   - Verify OTP
   ```

2. **Login**
   ```
   http://127.0.0.1:5500/voter_login.html
   - Enter email and password
   - See voter dashboard
   ```

3. **Vote**
   ```
   http://127.0.0.1:5500/voter_dashboard.html
   - See available elections
   - Click "Vote" button
   - Select candidate
   - Submit
   ```

4. **Results**
   ```
   http://127.0.0.1:5500/result.html?election_id=1
   - See vote counts
   - See progress bars
   - See percentages
   ```

---

## ✅ COMPLETE TEST CHECKLIST

- [ ] Backend starts without errors
- [ ] Frontend server accessible
- [ ] Registration: Email, password validation works
- [ ] OTP: Generated and can be verified
- [ ] Login: Voter authenticated, session created
- [ ] Elections: Can create multiple elections
- [ ] Candidates: Can add multiple candidates
- [ ] Vote: Can cast vote successfully (HTTP 201)
- [ ] One-Vote: Second vote fails (HTTP 409)
- [ ] Results: Shows correct vote counts
- [ ] Results: Uses SQL GROUP BY aggregation
- [ ] Database: UNIQUE constraint exists
- [ ] Database: All tables have correct data
- [ ] Security: SQL injection prevented
- [ ] Security: Passwords are hashed
- [ ] UI: Pages are responsive
- [ ] UI: Error messages are clear
- [ ] Session: Voter info saved in localStorage

---

## 🎓 FINAL SUBMISSION CHECKLIST

- [ ] All core features working
- [ ] One-vote enforcement proven
- [ ] Test results documented
- [ ] Database integrity verified
- [ ] Security features confirmed
- [ ] Frontend pages styled professionally
- [ ] Documentation complete
- [ ] Ready for presentation

---

## 💾 QUICK SETUP SCRIPT

Copy and run this entire block to test everything:

```powershell
# Verify backend
$test = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/test"
Write-Host "✅ Backend running" -ForegroundColor Green

# Create election
$elec = @{title="Test";status="OPEN";start_time="2026-01-25T14:00:00";end_time="2026-01-25T18:00:00"} | ConvertTo-Json
$e = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/election/create" -Method POST -Body $elec -ContentType "application/json"
$eid = ($e.Content | ConvertFrom-Json).election_id
Write-Host "✅ Election created (ID: $eid)" -ForegroundColor Green

# Add candidate
$cand = @{election_id=$eid;name="Test";description="Test"} | ConvertTo-Json
$c = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/candidate/create" -Method POST -Body $cand -ContentType "application/json"
$cid = ($c.Content | ConvertFrom-Json).candidate_id
Write-Host "✅ Candidate added (ID: $cid)" -ForegroundColor Green

# Cast vote
$vote = @{voter_id=1;election_id=$eid;candidate_id=$cid} | ConvertTo-Json
$v = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/vote" -Method POST -Body $vote -ContentType "application/json"
Write-Host "✅ Vote submitted" -ForegroundColor Green

# View results
$res = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/election/$eid/results"
$results = $res.Content | ConvertFrom-Json
Write-Host "✅ Results loaded" -ForegroundColor Green
Write-Host "Total votes: $($results.total_votes)" -ForegroundColor Green
```

---

**Save this file and use it as a quick reference while testing!** 📝
