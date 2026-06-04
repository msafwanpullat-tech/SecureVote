content = '''<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Admin Dashboard - SecureVote</title>
    <link rel="stylesheet" href="css/style.css" />
    <script src="config.js"></script>
  </head>
  <body>
    <div class="navbar">
      <div class="nav-left site-logo">
        <div class="site-logo-icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2l6 3v5c0 5-3 8-6 10-3-2-6-5-6-10V5l6-3z" opacity="0.3" />
            <path d="M10.5 12.5l1.5 1.5 4-4" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
        </div>
        <div class="site-logo-text">SecureVote</div>
      </div>
      <div class="nav-right">
        <a class="btn btn-secondary" id="logout" href="#">Logout</a>
      </div>
    </div>

    <div class="page-layout" style="display: flex; gap: 1rem; max-width: 1420px; margin: 0 auto; padding: 1rem;">
      <aside class="page-sidebar">
        <nav>
          <ul class="sidebar-menu">
            <li><a class="active" href="admin_dashboard.html">Manage Elections</a></li>
            <li><a href="manage_candidates.html">Manage Candidates</a></li>
            <li><a href="publish_results.html">Publish Results</a></li>
          </ul>
        </nav>
      </aside>

      <main class="content-area">
        <section class="panel">
          <h2>Admin Control Panel</h2>
          <p>Use the sidebar to manage elections, candidates and results.</p>

          <div class="row mt-2">
            <div class="card"><h3>Active Election</h3><p>OPEN</p></div>
            <div class="card"><h3>Total Voters</h3><p id="total-voters">Loading...</p></div>
            <div class="card"><h3>Votes Cast</h3><p id="votes-cast">Loading...</p></div>
          </div>
        </section>
      </main>
    </div>

    <script>
      document.getElementById('logout').addEventListener('click', function(e){
        e.preventDefault();
        try{ localStorage.removeItem('ovms_admin'); }catch(e){}
        window.location.href = 'index.html';
      });

      setTimeout(function(){
        document.getElementById('total-voters').textContent = '1,258';
        document.getElementById('votes-cast').textContent = '732';
      }, 300);
    </script>
  </body>
</html>'''

with open('admin_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('File recreated successfully')