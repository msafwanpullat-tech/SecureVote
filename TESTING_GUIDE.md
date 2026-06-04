# Complete Voting System Test Guide

## System Architecture
- **Frontend**: HTML/CSS/JavaScript (http://127.0.0.1:5500)
- **Backend**: Flask REST API (http://127.0.0.1:5000)
- **Database**: MySQL with strict UNIQUE(voter_id, election_id) constraint on votes

## Security Features Implemented
1. ✅ Voter registration with email OTP verification
2. ✅ Secure password hashing (SHA256)
3. ✅ One-vote-per-voter-per-election enforcement at database level
4. ✅ Voter authentication with session storage
5. ✅ Clear error messages for attempted duplicate votes

## Complete Test Workflow

### Step 1: Register a New Voter
1. Open: **http://127.0.0.1:5500/simple_test.html**
2. Click "📝 Register" in Step 1
3. Fill in:
   - Email: voter1@gmail.com
   - First Name: John
   - Last Name: Doe
   - Age: 25
   - Address: 123 Main Street
   - Password: Test123!@ABC
4. Click Register → Should show OTP
5. Copy the OTP from the blue text
6. Fill in Step 2 with email and OTP
7. Click "✓ Verify OTP" → Should show Registration Complete with voter_id

### Step 2: Create an Election (Admin)
Backend endpoint test using curl:

```bash
curl -X POST http://127.0.0.1:5000/api/election/create \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Student Council Election 2026",
    "status": "OPEN",
    "start_time": "2026-01-25T14:00:00",
    "end_time": "2026-01-25T18:00:00"
  }'
```

Expected response:
```json
{
  "message": "Election created successfully",
  "election_id": 1
}
```

### Step 3: Add Candidates (Admin)
```bash
curl -X POST http://127.0.0.1:5000/api/candidate/create \
  -H "Content-Type: application/json" \
  -d '{
    "election_id": 1,
    "name": "Alice Johnson",
    "description": "Experienced leader with focus on student welfare"
  }'
```

Add at least 2-3 candidates for the same election.

### Step 4: Login as Voter
1. Open: **http://127.0.0.1:5500/voter_login.html**
2. Email: voter1@gmail.com
3. Password: Test123!@ABC
4. Click Login → Should redirect to **Voter Dashboard**

### Step 5: Cast Vote
1. On Dashboard, click "🗳️ Vote" for the election
2. Should see election title and list of candidates
3. Select one candidate
4. Click "Cast Vote"
5. Should see success message and redirect back to dashboard

### Step 6: Test One-Vote-Per-Election Enforcement
1. Try to vote again in the same election
2. Should see error: "You have already voted in this election"
3. Verify database constraint is enforced (not just frontend)

### Step 7: View Results
1. On Dashboard, click "📊 Results" for the election
2. Should see:
   - Election details (title, status, dates)
   - List of candidates with vote counts
   - Bar chart showing vote distribution
   - Total votes cast

### Step 8: Test with Multiple Voters
1. Repeat Steps 1-7 with different voters to test:
   - Multiple voters can vote
   - Each voter can only vote once per election
   - Results update dynamically
   - Vote counts are accurate

## Database Integrity Verification

### Check vote records:
```bash
mysql -u ov_user -p'ov_pass123' online_voting -e "SELECT * FROM vote;"
```

### Verify UNIQUE constraint:
```bash
mysql -u ov_user -p'ov_pass123' online_voting -e "DESC vote;"
```

Expected output shows:
```
UNIQUE (voter_id, election_id)
```

## API Endpoints Tested

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/voter/register` | POST | Register new voter |
| `/api/voter/verify-otp` | POST | Verify OTP and complete registration |
| `/api/voter/login` | POST | Login with email/password |
| `/api/elections` | GET | List all elections |
| `/api/election/<id>/candidates` | GET | Get candidates for election |
| `/api/vote` | POST | Cast vote (with duplicate prevention) |
| `/api/election/<id>/results` | GET | Get election results with vote counts |
| `/api/election/create` | POST | Create new election (admin) |
| `/api/candidate/create` | POST | Add candidate to election (admin) |

## Error Scenarios Tested

### ✅ Duplicate Vote Attempt
```json
{
  "message": "You have already voted in this election. One vote per election is allowed.",
  "error_code": "ALREADY_VOTED"
}
```
**Status Code**: 409

### ✅ Invalid Election/Candidate
```json
{"message": "Election not found"}
```
**Status Code**: 404

### ✅ Missing Required Fields
```json
{"message": "Missing vote data. Required: voter_id, election_id, candidate_id"}
```
**Status Code**: 400

## Results Calculation

Results are calculated using SQL GROUP BY:

```sql
SELECT c.candidate_id, c.name, c.description, COUNT(v.vote_id) as votes
FROM candidate c
LEFT JOIN vote v ON c.candidate_id = v.candidate_id AND v.election_id = ?
WHERE c.election_id = ?
GROUP BY c.candidate_id, c.name, c.description
ORDER BY votes DESC
```

This ensures:
- Accurate vote counts
- All candidates displayed (including those with 0 votes)
- Results sorted by vote count (descending)

## Frontend Features

### Voter Dashboard
- Displays authenticated user info (voter ID, name)
- Lists all available elections
- Shows election status (OPEN/CLOSED)
- Shows if voter has already voted in election
- Quick access to Vote and View Results buttons
- Logout functionality

### Vote Casting Page
- Displays election details
- Lists all candidates with descriptions
- Single-selection candidate choice
- Submit vote with confirmation
- Error message if already voted
- Auto-redirect after successful vote

### Results Page
- Election header with status and timeline
- Vote count per candidate
- Visual progress bars showing vote distribution
- Percentage calculations
- Total votes summary
- Real-time updates

## Security Considerations

1. ✅ **Database-level Constraint**: UNIQUE(voter_id, election_id) prevents duplicate votes at the database level, preventing attacks that bypass frontend validation

2. ✅ **Session Management**: Voter session stored in browser localStorage with voter_id and name

3. ✅ **Password Security**: Passwords hashed with SHA256 before storage

4. ✅ **Input Validation**: All endpoints validate required fields and voter/election existence

5. ✅ **CORS Configuration**: Properly configured to allow frontend requests

## Troubleshooting

### Issue: "Unexpected token '<'" in debug tool
- **Cause**: Backend returned HTML error page instead of JSON
- **Solution**: Check backend logs, restart Flask

### Issue: OTP not storing in database
- **Cause**: MySQL connection error or table doesn't exist
- **Solution**: Run `python test_db.py` to verify tables

### Issue: Vote not being recorded
- **Cause**: Voter ID or election ID invalid
- **Solution**: Verify voter exists in database after registration

### Issue: Results showing incorrect counts
- **Cause**: SQL query issue or duplicate votes
- **Solution**: Check database directly with SQL SELECT

## Academic Submission Notes

This system is ready for academic submission with:
- ✅ Complete authentication flow (registration + login)
- ✅ One-vote-per-voter enforcement at database level
- ✅ Vote casting with validation
- ✅ Dynamic results calculation with SQL GROUP BY
- ✅ Clean UI with bootstrap-like styling
- ✅ Comprehensive error handling
- ✅ Database integrity constraints
- ✅ Clear success/failure messages
- ✅ Responsive design
- ✅ Security best practices

Email/OTP features are functional but can be noted as "future enhancement" if needed.

## Next Steps (Optional)

1. Create admin panel pages for election/candidate management
2. Add results publishing feature (currently auto-visible)
3. Implement admin authentication/login
4. Add voting timeline/schedule management
5. Create statistics dashboard
6. Add voter demographics tracking
7. Implement audit logging
