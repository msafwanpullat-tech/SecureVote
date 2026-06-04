import mysql.connector

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="ov_user",
        password="ov_pass123",
        database="online_voting"
    )

def create_tables():
    db = get_db()
    cur = db.cursor()

    # -------- VOTER TABLE --------
    # Add a new voter_code so we can give each voter a unique alphanumeric id.
    cur.execute("""
    CREATE TABLE IF NOT EXISTS voter (
        voter_id INT AUTO_INCREMENT PRIMARY KEY,
        voter_code VARCHAR(20) UNIQUE,
        first_name VARCHAR(50),
        last_name VARCHAR(50),
        email VARCHAR(100) UNIQUE,
        age INT,
        address TEXT,
        password VARCHAR(255),
        admin_id INT
    )
    """)
    # make sure existing databases get the new column
    try:
        cur.execute("ALTER TABLE voter ADD COLUMN IF NOT EXISTS voter_code VARCHAR(20) UNIQUE")
    except Exception:
        # MySQL older versions don’t support IF NOT EXISTS; try plain alter and ignore errors
        try:
            cur.execute("ALTER TABLE voter ADD COLUMN voter_code VARCHAR(20) UNIQUE")
        except Exception:
            # column may already exist, ignore any failure
            pass
    # Add admin_id column if it doesn't exist
    try:
        cur.execute("ALTER TABLE voter ADD COLUMN IF NOT EXISTS admin_id INT")
    except Exception:
        try:
            cur.execute("ALTER TABLE voter ADD COLUMN admin_id INT")
        except Exception:
            pass
    # if the table is currently empty, ensure auto_increment starts at 1
    try:
        cur.execute("SELECT COUNT(*) FROM voter")
        cnt = cur.fetchone()[0]
        if cnt == 0:
            # reset sequence
            cur.execute("ALTER TABLE voter AUTO_INCREMENT = 1")
    except Exception:
        pass

    # -------- ADMIN TABLE --------
    cur.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        admin_id INT AUTO_INCREMENT PRIMARY KEY,
        full_name VARCHAR(100),
        email VARCHAR(100) UNIQUE,
        age INT,
        password VARCHAR(255)
    )
    """)

    # -------- ELECTION TABLE --------
    cur.execute("""
    CREATE TABLE IF NOT EXISTS election (
        election_id INT AUTO_INCREMENT PRIMARY KEY,
        admin_id INT,
        title VARCHAR(100),
        status VARCHAR(20),
        start_time DATETIME,
        end_time DATETIME,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (admin_id) REFERENCES admin(admin_id)
    )
    """)
    # make sure old databases get the new datetime columns if they were
    # created before these fields were added
    try:
        cur.execute("ALTER TABLE election ADD COLUMN IF NOT EXISTS admin_id INT")
    except Exception:
        try:
            cur.execute("ALTER TABLE election ADD COLUMN admin_id INT")
        except Exception:
            pass
    
    try:
        cur.execute("ALTER TABLE election ADD COLUMN IF NOT EXISTS start_time DATETIME")
        cur.execute("ALTER TABLE election ADD COLUMN IF NOT EXISTS end_time DATETIME")
        cur.execute("ALTER TABLE election ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    except Exception:
        # some MySQL versions may not support IF NOT EXISTS; ignore errors
        pass

    # -------- CANDIDATE TABLE --------
    cur.execute("""
    CREATE TABLE IF NOT EXISTS candidate (
        candidate_id INT AUTO_INCREMENT PRIMARY KEY,
        election_id INT,
        name VARCHAR(100),
        description TEXT,
        party_name VARCHAR(100),
        candidate_photo VARCHAR(255),
        party_logo VARCHAR(255),
        FOREIGN KEY (election_id) REFERENCES election(election_id)
    )
    """)
    # make sure older databases get new columns if they were added later
    try:
        # MySQL 8+ supports IF NOT EXISTS
        cur.execute("ALTER TABLE candidate ADD COLUMN IF NOT EXISTS description TEXT")
        cur.execute("ALTER TABLE candidate ADD COLUMN IF NOT EXISTS party_name VARCHAR(100)")
        cur.execute("ALTER TABLE candidate ADD COLUMN IF NOT EXISTS candidate_photo VARCHAR(255)")
        cur.execute("ALTER TABLE candidate ADD COLUMN IF NOT EXISTS party_logo VARCHAR(255)")
    except Exception:
        # ignore syntax errors or already‑exists for MySQL versions without IF NOT EXISTS
        try:
            cur.execute("ALTER TABLE candidate ADD COLUMN party_name VARCHAR(100)")
        except Exception:
            pass
        try:
            cur.execute("ALTER TABLE candidate ADD COLUMN candidate_photo VARCHAR(255)")
        except Exception:
            pass
        try:
            cur.execute("ALTER TABLE candidate ADD COLUMN party_logo VARCHAR(255)")
        except Exception:
            pass

    # -------- VOTE TABLE (IMPORTANT) --------
    # **NOTE**: added foreign key for election_id so the relationship is fully captured.
    # Existing databases may need a migration script to alter the table if it was
    # created earlier without this constraint.
    cur.execute("""
    CREATE TABLE IF NOT EXISTS vote (
        vote_id INT AUTO_INCREMENT PRIMARY KEY,
        voter_id INT,
        election_id INT,
        candidate_id INT,
        UNIQUE (voter_id, election_id),
        FOREIGN KEY (voter_id) REFERENCES voter(voter_id),
        FOREIGN KEY (election_id) REFERENCES election(election_id),
        FOREIGN KEY (candidate_id) REFERENCES candidate(candidate_id)
    )
    """)

    # -------- PENDING OTP TABLE --------
    cur.execute("""
    CREATE TABLE IF NOT EXISTS pending_otp (
        id INT AUTO_INCREMENT PRIMARY KEY,
        email VARCHAR(100),
        otp VARCHAR(6),
        first_name VARCHAR(50),
        last_name VARCHAR(50),
        age INT,
        address TEXT,
        password VARCHAR(255),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        expires_at DATETIME
    )
    """)

    # -------- PASSWORD RESET TABLE --------
    cur.execute("""
    CREATE TABLE IF NOT EXISTS password_reset (
        id INT AUTO_INCREMENT PRIMARY KEY,
        email VARCHAR(100),
        token VARCHAR(128) UNIQUE,
        expires_at DATETIME,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    db.commit()
    db.close()
