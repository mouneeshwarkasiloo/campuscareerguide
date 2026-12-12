import hashlib, hmac, os, sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "career_guide.db")

def get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
            salt BLOB NOT NULL, pw_hash BLOB NOT NULL);
        CREATE TABLE IF NOT EXISTS companies(
            id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, sector TEXT);
        CREATE TABLE IF NOT EXISTS alumni(
            id INTEGER PRIMARY KEY, name TEXT, role TEXT, batch INTEGER,
            branch TEXT, company_id INTEGER REFERENCES companies(id));
        """)
        if c.execute("SELECT COUNT(*) FROM companies").fetchone()[0] == 0:
            seed(c)

def seed(c):
    # SAMPLE DATA: replace with real alumni details before showing anyone
    companies = [("Cognizant", "IT Services"), ("TCS", "IT Services"),
                 ("Infosys", "IT Services"), ("Amazon", "Product"),
                 ("Tata Power", "Energy")]
    c.executemany("INSERT INTO companies(name, sector) VALUES (?, ?)", companies)
    alumni = [("Alumni One", "Programmer Analyst", 2023, "EEE", 1),
              ("Alumni Two", "Systems Engineer", 2022, "EEE", 2),
              ("Alumni Three", "Software Engineer", 2021, "EEE", 4),
              ("Alumni Four", "Graduate Engineer", 2023, "EEE", 5)]
    c.executemany("INSERT INTO alumni(name, role, batch, branch, company_id) "
                  "VALUES (?, ?, ?, ?, ?)", alumni)

def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)

def register(username, password):
    salt = os.urandom(16)
    try:
        with get_conn() as c:
            c.execute("INSERT INTO users(username, salt, pw_hash) VALUES (?, ?, ?)",
                      (username, salt, _hash(password, salt)))
        return True
    except sqlite3.IntegrityError:
        return False  # username already taken

def login(username, password):
    with get_conn() as c:
        row = c.execute("SELECT salt, pw_hash FROM users WHERE username=?",
                        (username,)).fetchone()
    return bool(row) and hmac.compare_digest(row[1], _hash(password, row[0]))

def get_companies(search=""):
    with get_conn() as c:
        return c.execute("SELECT id, name, sector FROM companies "
                         "WHERE name LIKE ? ORDER BY name",
                         (f"%{search}%",)).fetchall()

def get_alumni(company_id):
    with get_conn() as c:
        return c.execute("SELECT name, role, batch, branch FROM alumni "
                         "WHERE company_id=? ORDER BY batch DESC",
                         (company_id,)).fetchall()
