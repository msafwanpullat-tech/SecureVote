# 🗳️ VOTING SYSTEM - URL QUICK REFERENCE

All URLs for accessing your complete voting system.

---

## 🚀 START HERE

### Main Test Suite (Recommended)
```
http://127.0.0.1:5500/FULL_TEST.html
```
⭐ **Best way to test everything** - Automated test runner with 7-step workflow

---

## 🧪 TESTING INTERFACES

| Purpose | URL | Features |
|---------|-----|----------|
| **Complete Test Suite** | http://127.0.0.1:5500/FULL_TEST.html | Auto-runner, all features |
| **Simple Test** | http://127.0.0.1:5500/simple_test.html | Basic form interface |

---

## 👥 VOTER PAGES

| Feature | URL | Purpose |
|---------|-----|---------|
| **Register** | http://127.0.0.1:5500/register.html | Create voter account |
| **Login** | http://127.0.0.1:5500/voter_login.html | Authenticate voter |
| **Dashboard** | http://127.0.0.1:5500/voter_dashboard.html | View elections, vote |
| **Vote** | http://127.0.0.1:5500/vote.html | Cast vote for election |
| **Results** | http://127.0.0.1:5500/result.html | View election results |

---

## 👨‍💼 ADMIN PAGES (Optional)

| Feature | URL | Status |
|---------|-----|--------|
| **Admin Login** | http://127.0.0.1:5500/admin_login.html | Available |
| **Admin Dashboard** | http://127.0.0.1:5500/admin_dashboard.html | Available |
| **Manage Elections** | http://127.0.0.1:5500/manage_election.html | Available |
| **Manage Candidates** | http://127.0.0.1:5500/manage_candidates.html | Available |

---

## 🔧 API ENDPOINTS

### Backend Location
```
http://127.0.0.1:5000/api/
```

### Voter APIs
| Endpoint | Method | URL |
|----------|--------|-----|
| Register | POST | http://127.0.0.1:5000/api/register |
| Verify OTP | POST | http://127.0.0.1:5000/api/verify_otp |
| Login | POST | http://127.0.0.1:5000/api/voter_login |
| Cast Vote | POST | http://127.0.0.1:5000/api/vote |
| List Elections | GET | http://127.0.0.1:5000/api/elections |
| Get Candidates | GET | http://127.0.0.1:5000/api/election/{id}/candidates |
| Get Results | GET | http://127.0.0.1:5000/api/election/{id}/results |

### Admin APIs
| Endpoint | Method | URL |
|----------|--------|-----|
| Create Election | POST | http://127.0.0.1:5000/api/election/create |
| Create Candidate | POST | http://127.0.0.1:5000/api/candidate/create |
| Admin Login | POST | http://127.0.0.1:5000/api/admin_login |
| Test/Health | GET | http://127.0.0.1:5000/api/test |

---

## 📚 DOCUMENTATION

| Document | Purpose | URL |
|----------|---------|-----|
| **This File** | Quick URL reference | SESSION_COMPLETE.md |
| **Getting Started** | Start here guide | START_HERE.md |
| **System Status** | Completion & readiness | FINAL_STATUS.md |
| **Test Commands** | Copy-paste testing | TESTING_COMMANDS.md |
| **Test Procedures** | Detailed walkthroughs | TESTING_GUIDE.md |
| **Quick Start** | 5-min setup | QUICK_START.md |
| **Features & Schema** | Complete overview | COMPLETION_SUMMARY.md |
| **Architecture** | System design | SYSTEM_GUIDE.md |

---

## ⚡ QUICK TESTING WORKFLOW

### Step 1: Start Services
```powershell
# Terminal 1: Backend
cd c:\safvan\online-voting-system\backend
python app.py

# Terminal 2: Frontend Server
cd c:\safvan\online-voting-system
python -m http.server 5500
```

### Step 2: Open Test Page
```
http://127.0.0.1:5500/FULL_TEST.html
```

### Step 3: Run Tests
- Click "Run Complete Test Workflow"
- OR test individual features with the cards

### Step 4: Verify Results
- Check output displays
- Verify success messages
- All 7 steps should pass

---

## 🎯 TESTING BY FEATURE

### Want to Test Registration?
1. Go: `http://127.0.0.1:5500/register.html`
2. Fill form with test data
3. Submit
4. Verify OTP when prompted
5. Check success message

### Want to Test Login?
1. Go: `http://127.0.0.1:5500/voter_login.html`
2. Enter registered email/password
3. Submit
4. See "Login successful"
5. Redirects to dashboard

### Want to Test Voting?
1. Go: `http://127.0.0.1:5500/voter_dashboard.html`
2. Login if not already
3. Click "Vote" on any election
4. Select a candidate
5. Submit vote
6. See success message

### Want to Test One-Vote Prevention?
1. Vote once in an election
2. Try to vote again (same election)
3. Get error: "You have already voted"
4. This proves enforcement works! ✅

### Want to Test Results?
1. Go: `http://127.0.0.1:5500/result.html?election_id=1`
2. See vote counts per candidate
3. See progress bars and percentages
4. Verify SQL GROUP BY aggregation

---

## 🔍 BROWSER DEVELOPER TOOLS

### Check Network Requests (F12 → Network)
- Verify API calls are made to :5000
- Check request/response JSON
- See HTTP status codes

### Check Console (F12 → Console)
- See OTP values
- Check error messages
- View API responses

### Check Storage (F12 → Application → Storage)
- See localStorage with voter_session
- Check session data (voter_id, name, email)

### Check Database (MySQL)
```powershell
mysql -u ov_user -p"ov_pass123" online_voting -e "SELECT * FROM voter;"
mysql -u ov_user -p"ov_pass123" online_voting -e "SELECT * FROM vote;"
mysql -u ov_user -p"ov_pass123" online_voting -e "SELECT c.name, COUNT(v.vote_id) as votes FROM candidate c LEFT JOIN vote v ON c.candidate_id = v.candidate_id GROUP BY c.candidate_id;"
```

---

## 📊 EXPECTED RESULTS

### Successful Registration
```
Status: 200 OK
Response: {"message": "OTP sent successfully", "otp": "123456"}
```

### Successful Login
```
Status: 200 OK
Response: {"message": "Login successful", "voter_id": 1, "name": "John Doe"}
```

### Successful Vote
```
Status: 201 Created
Response: {"message": "Vote submitted successfully", ...}
```

### Duplicate Vote (One-Vote Prevention)
```
Status: 409 Conflict
Response: {"message": "You have already voted in this election", "error_code": "ALREADY_VOTED"}
```

### Results
```
Status: 200 OK
Response: {
  "results": [
    {"candidate_name": "Alice", "votes": 5},
    {"candidate_name": "Bob", "votes": 3},
    {"candidate_name": "Carol", "votes": 2}
  ]
}
```

---

## ✅ VERIFICATION CHECKLIST

Use these URLs to verify each feature works:

- [ ] Backend Health: `http://127.0.0.1:5000/api/test`
- [ ] Register Page: `http://127.0.0.1:5500/register.html`
- [ ] Login Page: `http://127.0.0.1:5500/voter_login.html`
- [ ] Dashboard: `http://127.0.0.1:5500/voter_dashboard.html`
- [ ] Voting: `http://127.0.0.1:5500/vote.html`
- [ ] Results: `http://127.0.0.1:5500/result.html`
- [ ] Test Suite: `http://127.0.0.1:5500/FULL_TEST.html`

---

## 🚀 READY TO GO?

Start with:
```
http://127.0.0.1:5500/FULL_TEST.html
```

Click "Run Complete Test Workflow" and watch all tests pass! ✅

---

## 💾 SAVE THIS REFERENCE

Bookmark or save this file for quick access to all URLs!

---

**Questions?** Check the documentation files linked above.

**Ready to test?** Open FULL_TEST.html now! 🎉
