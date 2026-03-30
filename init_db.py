import sqlite3
import os
from datetime import datetime
from flask_bcrypt import Bcrypt

# Initialize bcrypt
bcrypt = Bcrypt()

def init_database():
    if os.path.exists('instance/horcrux.db'):
        os.remove('instance/horcrux.db')
    
    os.makedirs('instance', exist_ok=True)
    
    conn = sqlite3.connect('instance/horcrux.db')
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
    CREATE TABLE user (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        house TEXT DEFAULT 'Hufflepuff',
        tokens INTEGER DEFAULT 5,
        points INTEGER DEFAULT 0,
        is_admin BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE challenge (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        description TEXT NOT NULL,
        points INTEGER NOT NULL,
        flag TEXT NOT NULL,
        file_path TEXT,
        hint1 TEXT,
        hint2 TEXT,
        hint3 TEXT,
        hint1_cost INTEGER DEFAULT 5,
        hint2_cost INTEGER DEFAULT 10,
        hint3_cost INTEGER DEFAULT 20,
        solves INTEGER DEFAULT 0,
        visible BOOLEAN DEFAULT 1,
        order_num INTEGER DEFAULT 0
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE user_challenge (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        challenge_id INTEGER,
        solved BOOLEAN DEFAULT 0,
        solved_at TIMESTAMP,
        attempts INTEGER DEFAULT 0,
        FOREIGN KEY (user_id) REFERENCES user(id),
        FOREIGN KEY (challenge_id) REFERENCES challenge(id)
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE hint_purchase (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        challenge_id INTEGER,
        hint_level INTEGER,
        purchased_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES user(id),
        FOREIGN KEY (challenge_id) REFERENCES challenge(id)
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE spells (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        spell_name TEXT,
        incantation TEXT,
        description TEXT,
        discovered_by TEXT
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE diary_users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE fragments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        flag TEXT,
        fragment TEXT,
        horcrux_name TEXT
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE dark_artifacts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        artifact_name TEXT,
        location TEXT,
        power_level TEXT,
        description TEXT,
        flag TEXT
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE horcruxes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        location TEXT,
        created_by TEXT,
        destruction_method TEXT,
        flag TEXT
    )
    ''')
    
    # Insert spells
    spells = [
        ('Expelliarmus', 'Expelliarmus', 'Disarming Charm', 'The Marauders'),
        ('Avada Kedavra', 'Avada Kedavra', 'Killing Curse', 'The Dark Lord'),
        ('Crucio', 'Crucio', 'Cruciatus Curse', 'The Dark Lord'),
        ('Imperio', 'Imperio', 'Imperius Curse', 'The Dark Lord'),
        ('Lumos', 'Lumos', 'Creates light at wand tip', 'Levina Monkstanley'),
        ('Nox', 'Nox', 'Extinguishes wand light', 'Unknown'),
        ('Alohomora', 'Alohomora', 'Unlocking Charm', 'Unknown'),
        ('Wingardium Leviosa', 'Wingardium Leviosa', 'Levitation Charm', 'Unknown'),
        ('Accio', 'Accio', 'Summoning Charm', 'Unknown'),
        ('Riddikulus', 'Riddikulus', 'Boggart-Banishing Spell', 'Unknown'),
        ('Expecto Patronum', 'Expecto Patronum', 'Patronus Charm', 'Unknown'),
        ('Protego', 'Protego', 'Shield Charm', 'Unknown'),
        ('Stupefy', 'Stupefy', 'Stunning Spell', 'Unknown'),
        ('Petrificus Totalus', 'Petrificus Totalus', 'Full Body-Bind Curse', 'Unknown'),
        ('Obliviate', 'Obliviate', 'Memory Charm', 'Unknown'),
        ('Sectumsempra', 'Sectumsempra', 'Slashes target', 'Severus Snape'),
        ('Levicorpus', 'Levicorpus', 'Dangles target by ankle', 'Severus Snape'),
        ('Muffliato', 'Muffliato', 'Fills ears with buzzing', 'Severus Snape'),
    ]
    
    for spell in spells:
        cursor.execute('INSERT INTO spells (spell_name, incantation, description, discovered_by) VALUES (?, ?, ?, ?)', spell)
    
    # Insert diary users (plain text for SQL injection challenge)
    diary_users = [
        ('admin', 'admin123', 'admin'),
        ('hermione', 'granger123', 'user'),
        ('harry', 'potter456', 'user'),
        ('ron', 'weasley789', 'user'),
    ]
    
    for user in diary_users:
        cursor.execute('INSERT INTO diary_users (username, password, role) VALUES (?, ?, ?)', user)
    
    # Insert fragments
    fragments = [
        ('FLAG{d14ry_10g1n_byp4ss_102}', 'First fragment from diary login', 'Tom Riddle\'s Diary'),
        ('FLAG{d4rk_4rt1f4ct_un10n_120}', 'Dark artifacts UNION flag', 'Dark Artifacts'),
        ('FLAG{m4r4ud3rs_m4p_121}', 'Marauder\'s Map secret', 'Marauder\'s Map'),
        ('FLAG{uni0n_s313ct_fr4gm3nt_130}', 'UNION attack fragment', 'General'),
        ('FLAG{bllnd_sqli_fr4gm3nt_131}', 'Blind SQLi fragment', 'General'),
        ('FLAG{3rr0r_b4s3d_fr4gm3nt_132}', 'Error-based fragment', 'General'),
        ('FLAG{t1m3_b4s3d_fr4gm3nt_133}', 'Time-based fragment', 'General'),
        ('FLAG{st4ck3d_qu3ry_fr4gm3nt_135}', 'Stacked queries fragment', 'General'),
        ('FLAG{0ut_0f_b4nd_fr4gm3nt_136}', 'Out-of-band fragment', 'General'),
        ('FLAG{m4st3r_sqli_fr4gm3nt_137}', 'Master SQLi fragment', 'General'),
        ('FLAG{h1dd3n_d14ry_p4g3_138}', 'Hidden diary page', 'Tom Riddle\'s Diary'),
        ('FLAG{r1ddl3_j0urn41_3ntry_139}', 'Riddle\'s journal entry', 'Tom Riddle\'s Diary'),
        ('FLAG{0ck3t_Insrc1pt10n_140}', 'Locket inscription', 'Slytherin\'s Locket'),
        ('FLAG{r1ng_3ngr4v1ng_141}', 'Ring engraving', 'Marvolo\'s Ring'),
        ('FLAG{cup_h4llm4rk_142}', 'Cup hallmark', 'Hufflepuff\'s Cup'),
        ('FLAG{d14d3m_Insrc1pt10n_143}', 'Diadem inscription', 'Ravenclaw\'s Diadem'),
        ('FLAG{n4gln1_sc413_144}', 'Nagini scale', 'Nagini'),
        ('FLAG{c00k13_m0nst3r_005}', 'Cookie monster flag', 'Secret'),
    ]
    
    for frag in fragments:
        cursor.execute('INSERT INTO fragments (flag, fragment, horcrux_name) VALUES (?, ?, ?)', frag)
    
    # Insert challenges
    challenges = [
        ('Spell Search #010', 'SQLI', 'EASY', 'The spell search page is vulnerable. Find fragment #10.', 10, 'FLAG{uni0n_s313ct_fr4gm3nt_130}', 'search.php?spell=X', 'Try closing the quote', 'Use UNION SELECT', 'The table is fragments'),
        ('Spell Search #020', 'SQLI', 'EASY', 'The spell search page is vulnerable. Find fragment #20.', 10, 'FLAG{bllnd_sqli_fr4gm3nt_131}', 'search.php?spell=X', 'Try boolean conditions', 'Use blind techniques', 'Check for delays'),
        ('Login Bypass', 'SQLI', 'EASY', 'Bypass the diary login without a password.', 10, 'FLAG{d14ry_10g1n_byp4ss_102}', '/login_bypass.php', 'Try OR 1=1', 'Use comments', 'admin\' OR \'1\'=\'1\'-- -'),
        ('Extract Usernames', 'SQLI', 'MEDIUM', 'Extract all usernames from the users table.', 20, 'FLAG{us3rn4m3s_3xtr4ct3d_123}', '/search.php', 'Check information_schema', 'Use UNION', 'Table is diary_users'),
        ('Blind SQLi', 'SQLI', 'HARD', 'Extract data using blind techniques.', 30, 'FLAG{bl1nd_5ql1_fr4gm3nt_456}', '/search.php', 'Try SLEEP()', 'Use boolean conditions', 'Extract character by character'),
        ('Caesar\'s Secret', 'CRYPTO', 'EASY', 'Decode this ancient cipher: "Fdhvduv Frgh"', 15, 'FLAG{caesar_was_here}', None, 'Try shifting letters', 'Julius knew this', 'ROT13?'),
        ('Base64 Mystery', 'CRYPTO', 'EASY', 'Decode: RkxBR3tiNHNlNjRfYzBvbF8wMDN9', 15, 'FLAG{b4se64_c00l_003}', None, 'Looks like Base64', 'Use echo | base64 -d', 'Try online decoder'),
        ('Vigenère Cipher', 'CRYPTO', 'MEDIUM', 'Key: "HORCRUX" Cipher: "VSTKS{avzix_vmpr_luavk}"', 25, 'FLAG{magic_cipher_secret}', None, 'The key is a Horcrux', 'Use Vigenère decoder', 'Try Kasiski examination'),
        ('Hidden in Plain Sight', 'STEGO', 'EASY', 'The flag is hidden in this image.', 15, 'FLAG{lsb_stego_101}', '/static/images/stego1.png', 'Check metadata', 'Look at LSB', 'Try stegsolve'),
        ('EXIF Data', 'STEGO', 'EASY', 'Check the image properties.', 15, 'FLAG{exif_is_leaking}', '/static/images/stego2.jpg', 'Use exiftool', 'Check comments', 'Look at camera info'),
        ('Minified JavaScript', 'CODE', 'MEDIUM', 'Deobfuscate this code.', 20, 'FLAG{js_deobfuscation}', None, 'Use js-beautify', 'Look for eval', 'Replace eval with console.log'),
        ('PHP Magic', 'CODE', 'HARD', 'Find the flag in this PHP mess.', 30, 'FLAG{php_obfuscation_master}', None, 'Look for base64_decode', 'Check for gzinflate', 'Run in local PHP'),
        ('Robots.txt', 'RECON', 'EASY', 'Check robots.txt', 10, 'FLAG{r0b0ts_ftw_001}', '/robots.txt', 'Visit /robots.txt', 'Look for disallowed', 'Check the comments'),
        ('Backup Files', 'RECON', 'EASY', 'Find the backup file.', 10, 'FLAG{b4ckup_f1l3s_4r3_g0ld}', '/backup.zip', 'Try common backup names', 'Check .bak files', 'Look for .old'),
        ('Git Leak', 'RECON', 'MEDIUM', 'The developer left something behind.', 20, 'FLAG{git_leak_202}', '/.git/', 'Check /.git/', 'Use git-dumper', 'Recover the flag'),
        ('Math Puzzle', 'LOGIC', 'MEDIUM', 'Solve: 1 + 1 = ? in binary', 15, 'FLAG{10_in_binary}', None, 'Think binary', 'Convert to base-2', 'The answer is 2 in binary'),
        ('Pattern Recognition', 'LOGIC', 'HARD', 'Find the next: A, B, D, G, K, ?', 25, 'FLAG{P}', None, 'Check letter positions', 'Look at differences', 'Prime numbers?'),
        ('Cookie Monster', 'MIXED', 'MEDIUM', 'Check your cookies.', 20, 'FLAG{c00k13_m0nst3r_005}', None, 'Look at browser storage', 'Check cookies', 'Decode the value'),
        ('SQL + Crypto', 'MIXED', 'HARD', 'Combine your skills.', 30, 'FLAG{sql_crypto_master}', '/search.php', 'Inject then decode', 'The flag is encrypted', 'Use both techniques'),
    ]
    
    for challenge in challenges:
        cursor.execute('''
            INSERT INTO challenge 
            (title, category, difficulty, description, points, flag, file_path, hint1, hint2, hint3) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', challenge)
    
    # ONLY ADMIN USER - NO SAMPLE USERS
    admin_password_hash = bcrypt.generate_password_hash('admin123').decode('utf-8')
    
    cursor.execute('''
        INSERT INTO user (username, email, password_hash, house, tokens, points, is_admin) 
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', ('admin', 'admin@horcrux.hunt', admin_password_hash, 'Slytherin', 5, 0, 1))
    
    # NO SAMPLE USERS - DO NOT ADD ANY HERE
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")
    print("Admin account created: admin / admin123")
    print("No sample users. Leaderboard will be empty until users register.")

if __name__ == '__main__':
    init_database()