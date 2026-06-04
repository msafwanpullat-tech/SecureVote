// Example: How to Connect Other Pages to Backend

// ============================================================
// STEP 1: Always include config.js in your HTML
// ============================================================
// <script src="config.js"></script>

// ============================================================
// STEP 2: Add new API endpoints to config.js as needed
// ============================================================
// Example endpoints to add:
/*
const API_ENDPOINTS = {
  // ... existing endpoints ...
  VERIFY_OTP: `${API_BASE_URL}/api/verify-otp`,
  CAST_VOTE: `${API_BASE_URL}/api/vote`,
  GET_ELECTIONS: `${API_BASE_URL}/api/elections`,
  GET_CANDIDATES: `${API_BASE_URL}/api/elections/:electionId/candidates`,
};
*/

// ============================================================
// STEP 3: Use apiCall() function to make requests
// ============================================================

// Example 1: POST Request (Registration, Login, Voting)
// async function castVote(voterId, electionId, candidateId) {
//   const result = await apiCall(API_ENDPOINTS.CAST_VOTE, 'POST', {
//     voter_id: voterId,
//     election_id: electionId,
//     candidate_id: candidateId
//   });
//
//   if (result.success) {
//     console.log('Vote cast successfully:', result.data);
//     // Handle success - redirect, show message, etc.
//   } else {
//     console.error('Vote failed:', result.data?.message || result.error);
//     // Show error to user
//   }
// }

// Example 2: GET Request (Fetch data)
// async function getElections() {
//   const result = await apiCall(API_ENDPOINTS.GET_ELECTIONS, 'GET');
//
//   if (result.success) {
//     const elections = result.data.elections || [];
//     // Update UI with elections
//     elections.forEach(election => {
//       console.log(election.title, election.status);
//     });
//   } else {
//     console.error('Failed to load elections:', result.error);
//   }
// }

// Example 3: Form submission with async
// form.addEventListener('submit', async function(e) {
//   e.preventDefault();
//   
//   const voterId = localStorage.getItem('ovms_voter_id');
//   await castVote(voterId, electionId, candidateId);
// });

// ============================================================
// COMMON PATTERNS
// ============================================================

// Pattern 1: Get data from localStorage
// const voterId = localStorage.getItem('ovms_voter_id');
// const voterName = localStorage.getItem('ovms_voter_name');
// const voterEmail = localStorage.getItem('ovms_voter_email');

// Pattern 2: Check if user is logged in
// function isVoterLoggedIn() {
//   return !!localStorage.getItem('ovms_voter_id');
// }

// Pattern 3: Redirect if not logged in
// if (!isVoterLoggedIn()) {
//   window.location.href = 'voter_login.html';
// }

// Pattern 4: Show loading message
// element.textContent = 'Loading...';
// const result = await apiCall(...);
// element.textContent = result.success ? 'Success!' : 'Error!';

// Pattern 5: Handle different error types
// if (!result.success) {
//   if (result.status === 401) {
//     // Unauthorized - redirect to login
//     window.location.href = 'voter_login.html';
//   } else if (result.status === 409) {
//     // Conflict - email already exists, etc.
//     errorDiv.textContent = result.data?.message;
//   } else {
//     // Other error
//     errorDiv.textContent = 'An error occurred. Please try again.';
//   }
// }

// ============================================================
// VOTE.HTML EXAMPLE
// ============================================================
/*
async function submitVote(candidateId) {
  const voterId = localStorage.getItem('ovms_voter_id');
  const electionId = localStorage.getItem('ovms_election_id');
  
  if (!voterId || !electionId) {
    alert('Please log in and select an election first');
    return;
  }

  const loadingMsg = document.getElementById('loading');
  loadingMsg.textContent = 'Submitting your vote...';

  const result = await apiCall(API_ENDPOINTS.CAST_VOTE, 'POST', {
    voter_id: voterId,
    election_id: electionId,
    candidate_id: candidateId
  });

  if (result.success) {
    loadingMsg.textContent = 'Vote submitted successfully!';
    setTimeout(() => {
      window.location.href = 'result.html';
    }, 2000);
  } else {
    loadingMsg.textContent = result.data?.message || 'Failed to submit vote';
  }
}
*/

// ============================================================
// DASHBOARD.HTML EXAMPLE
// ============================================================
/*
(function() {
  // Check if voter is logged in
  const voterId = localStorage.getItem('ovms_voter_id');
  const voterName = localStorage.getItem('ovms_voter_name');

  if (!voterId) {
    window.location.href = 'voter_login.html';
    return;
  }

  // Display voter info
  document.getElementById('voter-name').textContent = voterName;
  document.getElementById('voter-id').textContent = 'ID: ' + voterId;

  // Load elections
  async function loadElections() {
    const result = await apiCall(API_ENDPOINTS.GET_ELECTIONS, 'GET');
    
    if (result.success) {
      const electionsList = document.getElementById('elections-list');
      electionsList.innerHTML = '';
      
      result.data.elections.forEach(election => {
        const li = document.createElement('li');
        li.innerHTML = `
          <h3>${election.title}</h3>
          <p>Status: ${election.status}</p>
          <button onclick="selectElection(${election.election_id})">
            Vote
          </button>
        `;
        electionsList.appendChild(li);
      });
    }
  }

  loadElections();
})();
*/

// ============================================================
// BACKEND API ENDPOINTS TO ADD
// ============================================================
/*
// In backend/app.py, add these endpoints:

@app.route("/api/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    voter_id = data.get("voter_id")
    otp = data.get("otp")
    # Verify OTP logic
    return jsonify({"message": "OTP verified"})

@app.route("/api/elections", methods=["GET"])
def get_elections():
    # Fetch all active elections
    return jsonify({"elections": [...]})

@app.route("/api/elections/<int:election_id>/candidates", methods=["GET"])
def get_candidates(election_id):
    # Fetch candidates for election
    return jsonify({"candidates": [...]})

@app.route("/api/results/<int:election_id>", methods=["GET"])
def get_results(election_id):
    # Get election results
    return jsonify({"results": [...]})

@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    # Admin authentication
    return jsonify({"message": "Login successful"})
*/

// ============================================================
// ERROR HANDLING BEST PRACTICES
// ============================================================

// Helper function for better error handling
async function apiCallWithErrorHandling(endpoint, method = 'GET', data = null) {
  try {
    const result = await apiCall(endpoint, method, data);
    
    if (!result.success) {
      // Handle different HTTP status codes
      switch(result.status) {
        case 400:
          throw new Error(result.data?.message || 'Invalid request');
        case 401:
          throw new Error('Authentication failed. Please log in again.');
        case 409:
          throw new Error(result.data?.message || 'Conflict: Resource already exists');
        case 500:
          throw new Error('Server error. Please try again later.');
        default:
          throw new Error(result.data?.message || result.error || 'Unknown error');
      }
    }
    
    return result.data;
  } catch (error) {
    console.error('API Error:', error.message);
    throw error;
  }
}

// Usage:
// try {
//   const data = await apiCallWithErrorHandling(endpoint, 'POST', payload);
//   // Process data
// } catch (error) {
//   // Show error to user
// }
